import json
import hashlib
import hmac
import time
import os
from decimal import Decimal
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

from mcp.server.fastmcp import FastMCP
from starlette.responses import PlainTextResponse
from starlette.routing import Route
from risk_engine import TradePlan, RiskRejected, calculate_trade_plan
import uvicorn

mcp = FastMCP(
    "Shamim AI Connectors",
    host="0.0.0.0",
    port=int(os.environ.get("PORT", "10000")),
    stateless_http=True,
    json_response=True,
)

BINANCE_FUTURES_API = "https://fapi.binance.com"
ALLOWED_SYMBOLS = {"BTCUSDT", "ETHUSDT"}


def _binance_public_get(path: str, params: dict | None = None) -> dict | list:
    query = urlencode(params or {})
    url = f"{BINANCE_FUTURES_API}{path}" + (f"?{query}" if query else "")
    request = Request(url, headers={"User-Agent": "Shamim-AI-Connectors/0.2"})
    try:
        with urlopen(request, timeout=10) as response:
            return json.loads(response.read().decode("utf-8"))
    except (HTTPError, URLError, TimeoutError) as exc:
        raise RuntimeError(f"Binance public request failed: {exc}") from exc


@mcp.tool()
def get_futures_ticker(symbol: str = "BTCUSDT") -> dict:
    """Get the latest public Binance USDⓈ-M Futures 24-hour ticker for BTCUSDT or ETHUSDT. Read-only."""
    symbol = symbol.upper().strip()
    if symbol not in ALLOWED_SYMBOLS:
        raise ValueError("Only BTCUSDT and ETHUSDT are supported.")
    data = _binance_public_get("/fapi/v1/ticker/24hr", {"symbol": symbol})
    return {
        "symbol": data.get("symbol"),
        "last_price": data.get("lastPrice"),
        "price_change_percent_24h": data.get("priceChangePercent"),
        "high_price_24h": data.get("highPrice"),
        "low_price_24h": data.get("lowPrice"),
        "volume_24h": data.get("volume"),
        "quote_volume_24h": data.get("quoteVolume"),
        "source": "Binance USDⓈ-M Futures public market data",
        "trading_enabled": False,
    }


def _binance_signed_get(path: str, params: dict | None = None) -> dict | list:
    """Signed USER_DATA GET only. No order/trade methods are exposed."""
    api_key = os.environ.get("BINANCE_API_KEY", "").strip()
    api_secret = os.environ.get("BINANCE_API_SECRET", "").strip()
    if not api_key or not api_secret:
        raise RuntimeError("Binance read-only API credentials are not configured in Render.")
    query_params = dict(params or {})
    query_params["recvWindow"] = 5000
    query_params["timestamp"] = int(time.time() * 1000)
    query = urlencode(query_params)
    signature = hmac.new(api_secret.encode("utf-8"), query.encode("utf-8"), hashlib.sha256).hexdigest()
    url = f"{BINANCE_FUTURES_API}{path}?{query}&signature={signature}"
    request = Request(url, headers={"X-MBX-APIKEY": api_key, "User-Agent": "Shamim-AI-Connectors/0.3"}, method="GET")
    try:
        with urlopen(request, timeout=10) as response:
            return json.loads(response.read().decode("utf-8"))
    except HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")[:500]
        raise RuntimeError(f"Binance USER_DATA request rejected (HTTP {exc.code}): {detail}") from exc
    except (URLError, TimeoutError) as exc:
        raise RuntimeError(f"Binance USER_DATA request failed: {type(exc).__name__}") from exc


@mcp.tool()
def get_futures_account_status() -> dict:
    """Read-only Binance USDⓈ-M Futures account status. Never places orders."""
    data = _binance_signed_get("/fapi/v3/account")
    positions = []
    for item in data.get("positions", []):
        if item.get("symbol") in ALLOWED_SYMBOLS:
            positions.append({
                "symbol": item.get("symbol"),
                "position_amt": item.get("positionAmt"),
                "entry_price": item.get("entryPrice"),
                "unrealized_profit": item.get("unrealizedProfit"),
                "leverage": item.get("leverage"),
                "margin_type": item.get("marginType"),
            })
    return {
        "can_trade_flag_reported_by_exchange": data.get("canTrade"),
        "total_wallet_balance_usdt": data.get("totalWalletBalance"),
        "available_balance_usdt": data.get("availableBalance"),
        "total_unrealized_profit_usdt": data.get("totalUnrealizedProfit"),
        "allowed_symbol_positions": positions,
        "permission_scope": "read-only USER_DATA endpoint; cannot place orders",
    }


@mcp.tool()
def get_futures_market_snapshot(symbol: str = "BTCUSDT") -> dict:
    """Fetch public BTCUSDT/ETHUSDT USDⓈ-M data for strategy review; read-only, no orders."""
    symbol = symbol.upper().strip()
    if symbol not in ALLOWED_SYMBOLS:
        raise ValueError("Only BTCUSDT and ETHUSDT are supported.")

    one_hour = _binance_public_get("/fapi/v1/klines", {
        "symbol": symbol, "interval": "1h", "limit": 30
    })
    fifteen_min = _binance_public_get("/fapi/v1/klines", {
        "symbol": symbol, "interval": "15m", "limit": 30
    })
    open_interest = _binance_public_get("/fapi/v1/openInterest", {"symbol": symbol})
    premium = _binance_public_get("/fapi/v1/premiumIndex", {"symbol": symbol})
    book = _binance_public_get("/fapi/v1/ticker/bookTicker", {"symbol": symbol})
    exchange_info = _binance_public_get("/fapi/v1/exchangeInfo")
    symbol_info = next(
        (item for item in exchange_info.get("symbols", []) if item.get("symbol") == symbol),
        None,
    )
    if not symbol_info:
        raise RuntimeError(f"Exchange metadata unavailable for {symbol}.")

    filters = {}
    for item in symbol_info.get("filters", []):
        if item.get("filterType") in {"LOT_SIZE", "PRICE_FILTER", "MIN_NOTIONAL", "NOTIONAL"}:
            filters[item.get("filterType")] = item

    def candle(row):
        return {
            "open_time": row[0],
            "open": row[1],
            "high": row[2],
            "low": row[3],
            "close": row[4],
            "base_volume": row[5],
            "close_time": row[6],
            "quote_volume": row[7],
            "trade_count": row[8],
            "taker_buy_base_volume": row[9],
            "taker_buy_quote_volume": row[10],
        }

    return {
        "symbol": symbol,
        "retrieved_at_ms": int(time.time() * 1000),
        "one_hour_candles": [candle(row) for row in one_hour],
        "fifteen_minute_candles": [candle(row) for row in fifteen_min],
        "open_interest": open_interest,
        "funding_and_mark_price": {
            "last_funding_rate": premium.get("lastFundingRate"),
            "next_funding_time": premium.get("nextFundingTime"),
            "mark_price": premium.get("markPrice"),
            "index_price": premium.get("indexPrice"),
        },
        "best_bid_ask": book,
        "exchange_filters": filters,
        "source": "Binance USDⓈ-M public endpoints",
        "read_only": True,
        "trading_enabled": False,
    }


@mcp.tool()
def calculate_futures_risk_preview(
    symbol: str,
    side: str,
    entry_price: str,
    stop_price: str,
    take_profit_price: str,
    usdt_inr: str,
    quantity_step: str,
    leverage: str,
    daily_loss_inr: str = "0",
) -> dict:
    """Calculate a BTC/ETH Futures position size under INR risk limits. Preview only; never places an order."""
    try:
        plan = TradePlan(
            symbol=symbol.upper().strip(),
            side=side.upper().strip(),
            entry_price=Decimal(entry_price),
            stop_price=Decimal(stop_price),
            take_profit_price=Decimal(take_profit_price),
            usdt_inr=Decimal(usdt_inr),
            quantity_step=Decimal(quantity_step),
            leverage=Decimal(leverage),
            daily_loss_inr=Decimal(daily_loss_inr),
        )
        result = calculate_trade_plan(plan)
    except (ArithmeticError, ValueError) as exc:
        if isinstance(exc, RiskRejected):
            raise
        raise ValueError(f"Invalid risk input: {exc}") from exc

    return {
        "symbol": result.symbol,
        "side": result.side,
        "quantity": str(result.quantity),
        "notional_usdt": str(result.notional_usdt),
        "estimated_isolated_margin_usdt": str(result.isolated_margin_usdt),
        "planned_loss_inr_including_buffer": str(result.planned_loss_inr_including_buffer),
        "reward_risk_ratio": str(result.reward_risk_ratio),
        "leverage_ceiling": str(result.leverage),
        "risk_limits": {
            "max_per_trade_inr": "800",
            "max_daily_loss_inr": "1500",
            "max_leverage": "20",
        },
        "execution": "PREVIEW_ONLY_NO_ORDER_SENT",
    }


MUSE_CHALLENGE_TOKEN = "e5e71116bf4575955c6b3205ded10c9edc79b3f7d150fbec0c5fc08dd9094fd6"


async def _muse_challenge(request):
    return PlainTextResponse(
        "muse-challenge=" + MUSE_CHALLENGE_TOKEN,
        status_code=200,
        media_type="text/plain",
    )


if __name__ == "__main__":
    app = mcp.streamable_http_app()
    app.routes.append(
        Route(
            "/.well-known/muse-challenge/" + MUSE_CHALLENGE_TOKEN,
            _muse_challenge,
            methods=["GET"],
        )
    )
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=int(os.environ.get("PORT", "10000")),
    )
