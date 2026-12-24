# Live Trading Integration Plan

The requested deployment target is Binance USDⓈ-M Futures live trading only. Demo/testnet is not part of the requested operating workflow.

## Current implementation status

- Public 24-hour ticker MCP tool: implemented in `server.py`.
- Read-only 1h/15m candles, open interest, funding/mark price, best bid/ask, and exchange-filter snapshot tool: implemented in `server.py`.
- Risk sizing preview MCP tool using `risk_engine.py`: implemented; preview only, no order submission.
- Signed read-only account status tool: implemented in `server.py` using Binance USER_DATA `/fapi/v3/account`.
- Live order execution: NOT implemented.
- Continuous autonomous strategy worker: NOT implemented.
- API credentials: NOT configured.
- No live orders have been placed.

## Required before enabling live execution

1. Validate market-snapshot parsing and use exchange symbol filters for quantity step, tick size, and minimum notional checks in the execution preflight.
2. Implement robust account/position/order reconciliation before any new order.
3. Implement and validate INR-to-USDT conversion and conservative sizing so stop-loss risk is at most INR 800, including a fee/slippage buffer.
4. Enforce a hard daily loss ceiling of INR 1,500, max 20x leverage, BTCUSDT/ETHUSDT allowlist, one position per symbol, and verified protective exits.
5. Add kill switch, stale-data rejection, duplicate-order prevention, and audit logs.
6. Add independent code review and deployment monitoring.
7. Only then consider a separately reviewed order-execution component; keep it disabled until explicit user enablement.

## Environment variables (names only; never commit values)

- `BINANCE_API_KEY` (read-only key for current account-status feature)
- `BINANCE_API_SECRET` (store only in Render; never share in chat)
- `LIVE_TRADING_ENABLED` (must remain `false` until all safeguards are implemented and verified)
- `MAX_LEVERAGE` (20)
- `MAX_TRADE_RISK_INR` (800)
- `MAX_DAILY_LOSS_INR` (1500)

## Important

An MCP endpoint alone does not run an autonomous trading loop. A separate worker/scheduler, monitoring, and failure handling are required before unattended live trading can be considered operational. This document is a plan, not a claim that live trading is ready.
