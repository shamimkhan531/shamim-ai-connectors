import unittest
from decimal import Decimal as D

from risk_engine import TradePlan, RiskRejected, calculate_trade_plan


class RiskEngineTests(unittest.TestCase):
    def base(self):
        return TradePlan(
            symbol="BTCUSDT",
            side="LONG",
            entry_price=D("100000"),
            stop_price=D("99000"),
            take_profit_price=D("102000"),
            usdt_inr=D("85"),
            quantity_step=D("0.001"),
            leverage=D("10"),
            daily_loss_inr=D("0"),
        )

    def test_position_is_sized_within_trade_risk_cap(self):
        result = calculate_trade_plan(self.base())
        self.assertLessEqual(result.planned_loss_inr_including_buffer, D("800"))
        self.assertGreater(result.quantity, D("0"))
        self.assertEqual(result.symbol, "BTCUSDT")

    def test_daily_loss_cap_blocks_new_trade(self):
        plan = self.base()
        plan = TradePlan(**{**plan.__dict__, "daily_loss_inr": D("1500")})
        with self.assertRaises(RiskRejected):
            calculate_trade_plan(plan)

    def test_leverage_above_ceiling_is_rejected(self):
        plan = self.base()
        plan = TradePlan(**{**plan.__dict__, "leverage": D("21")})
        with self.assertRaises(RiskRejected):
            calculate_trade_plan(plan)

    def test_symbol_not_in_allowlist_is_rejected(self):
        plan = self.base()
        plan = TradePlan(**{**plan.__dict__, "symbol": "SOLUSDT"})
        with self.assertRaises(RiskRejected):
            calculate_trade_plan(plan)

    def test_invalid_long_levels_are_rejected(self):
        plan = self.base()
        plan = TradePlan(**{**plan.__dict__, "stop_price": D("101000")})
        with self.assertRaises(RiskRejected):
            calculate_trade_plan(plan)


if __name__ == "__main__":
    unittest.main()
