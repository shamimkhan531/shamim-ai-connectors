# Live Trading Integration Plan

The requested deployment target is Binance USDⓈ-M Futures live trading only. Demo/testnet is not part of the requested operating workflow.

## Current implementation status

- Public market-data MCP tool: implemented in `server.py`.
- Live order execution: NOT implemented.
- Continuous autonomous strategy worker: NOT implemented.
- API credentials: NOT configured.
- No live orders have been placed.

## Required before enabling live execution

1. Implement authenticated Binance Futures REST requests with timestamp/recvWindow validation and HMAC signing.
2. Implement exchange metadata checks (symbol filters, quantity step, tick size, minimum notional).
3. Implement account/position/order reconciliation before any new order.
4. Implement INR-to-USDT conversion and conservative sizing so stop-loss risk is at most INR 800, including a fee/slippage buffer.
5. Enforce a hard daily loss ceiling of INR 1,500, max 20x leverage, BTCUSDT/ETHUSDT allowlist, one position per symbol, and mandatory protective exits.
6. Add kill switch, stale-data rejection, duplicate-order prevention, and audit logs.
7. Configure Binance API key with Futures trading only and withdrawals disabled. Store secrets only in Render environment variables.
8. Keep live execution disabled until the implementation has been independently reviewed and the user explicitly enables it in Render.

## Environment variables (names only; never commit values)

- `BINANCE_API_KEY`
- `BINANCE_API_SECRET`
- `LIVE_TRADING_ENABLED` (must remain `false` until all safeguards are implemented and verified)
- `MAX_LEVERAGE` (20)
- `MAX_TRADE_RISK_INR` (800)
- `MAX_DAILY_LOSS_INR` (1500)

## Important

An MCP endpoint alone does not run an autonomous trading loop. A separate worker/scheduler, monitoring, and failure handling are required before unattended live trading can be considered operational. This document is a plan, not a claim that live trading is ready.
