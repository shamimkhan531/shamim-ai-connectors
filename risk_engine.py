"""Pre-trade risk checks for the Binance USDⓈ-M Futures connector.

This module deliberately does NOT place, cancel, or modify exchange orders.
It is a deterministic sizing/guard layer to be reviewed and tested before any
live execution integration is considered.
"""
from dataclasses import dataclass
from decimal import Decimal, ROUND_DOWN
from typing import Literal

ALLOWED_SYMBOLS = {"BTCUSDT", "ETHUSDT"}
MAX_LEVERAGE = Decimal("20")
MAX_TRADE_RISK_INR = Decimal("800")
MAX_DAILY_LOSS_INR = Decimal("1500")


class RiskRejected(ValueError):
    """Raised when a proposed trade violates a configured safety rule."""


@dataclass(frozen=True)
class TradePlan:
    symbol: str
    side: Literal["LONG", "SHORT"]
    entry_price: Decimal
    stop_price: Decimal
    take_profit_price: Decimal
    usdt_inr: Decimal
    quantity_step: Decimal
    leverage: Decimal
    daily_loss_inr: Decimal
    fee_slippage_buffer_pct: Decimal = Decimal("0.20")


@dataclass(frozen=True)
class RiskResult:
    symbol: str
    side: str
    quantity: Decimal
    notional_usdt: Decimal
    isolated_margin_usdt: Decimal
    planned_loss_inr_including_buffer: Decimal
    reward_risk_ratio: Decimal
    leverage: Decimal


def _floor_to_step(value: Decimal, step: Decimal) -> Decimal:
    if step <= 0:
        raise RiskRejected("Quantity step must be greater than zero.")
    units = (value / step).to_integral_value(rounding=ROUND_DOWN)
    return units * step


def calculate_trade_plan(plan: TradePlan) -> RiskResult:
    """Calculate a conservative position size; never sends an exchange order."""
    if plan.symbol not in ALLOWED_SYMBOLS:
        raise RiskRejected("Only BTCUSDT and ETHUSDT are allowed.")
    if plan.side not in ("LONG", "SHORT"):
        raise RiskRejected("Side must be LONG or SHORT.")
    if min(plan.entry_price, plan.stop_price, plan.take_profit_price,
           plan.usdt_inr, plan.quantity_step, plan.leverage) <= 0:
        raise RiskRejected("Prices, conversion, step, and leverage must be positive.")
    if plan.leverage > MAX_LEVERAGE:
        raise RiskRejected("Leverage exceeds the configured 20x ceiling.")
    if plan.daily_loss_inr < 0:
        raise RiskRejected("Daily loss cannot be negative.")
    if plan.daily_loss_inr >= MAX_DAILY_LOSS_INR:
        raise RiskRejected("Daily loss ceiling reached; new trades are blocked.")
    if plan.fee_slippage_buffer_pct < 0 or plan.fee_slippage_buffer_pct >= 100:
        raise RiskRejected("Fee/slippage buffer must be from 0% up to (not including) 100%.")

    if plan.side == "LONG":
        if not (plan.stop_price < plan.entry_price < plan.take_profit_price):
            raise RiskRejected("LONG requires stop < entry < take-profit.")
    else:
        if not (plan.take_profit_price < plan.entry_price < plan.stop_price):
            raise RiskRejected("SHORT requires take-profit < entry < stop.")

    stop_distance = abs(plan.entry_price - plan.stop_price)
    target_distance = abs(plan.take_profit_price - plan.entry_price)
    buffer_multiplier = Decimal("1") + plan.fee_slippage_buffer_pct / Decimal("100")

    remaining_daily_budget = MAX_DAILY_LOSS_INR - plan.daily_loss_inr
    allowed_loss_inr = min(MAX_TRADE_RISK_INR, remaining_daily_budget)
    allowed_loss_usdt = allowed_loss_inr / plan.usdt_inr
    raw_quantity = allowed_loss_usdt / (stop_distance * buffer_multiplier)
    quantity = _floor_to_step(raw_quantity, plan.quantity_step)
    if quantity <= 0:
        raise RiskRejected("Risk budget is too small for the exchange quantity step.")

    notional = quantity * plan.entry_price
    margin = notional / plan.leverage
    planned_loss_inr = quantity * stop_distance * buffer_multiplier * plan.usdt_inr
    if planned_loss_inr > allowed_loss_inr:
        raise RiskRejected("Rounded position still exceeds the allowed risk budget.")

    return RiskResult(
        symbol=plan.symbol,
        side=plan.side,
        quantity=quantity,
        notional_usdt=notional,
        isolated_margin_usdt=margin,
        planned_loss_inr_including_buffer=planned_loss_inr,
        reward_risk_ratio=target_distance / stop_distance,
        leverage=plan.leverage,
    )
