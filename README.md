# shamim-ai-connectors

MCP connector project for Binance USDⓈ-M Futures, Gmail, and Google Calendar.

## Current status

- Binance public market data: read-only ticker tool for BTCUSDT and ETHUSDT.
- Binance authenticated account check: signed read-only Account Information V3 tool.
- Binance live order execution: NOT implemented; no orders can be placed.
- Continuous autonomous strategy worker: NOT implemented.
- Gmail and Google Calendar: planned; OAuth and scopes are not configured.
- No email sending, calendar modifications, transfers, or withdrawals are enabled.

## Local run

Python 3.11 or later is recommended.

```bash
python -m pip install -r requirements.txt
python server.py
```

The MCP Streamable HTTP endpoint is `/mcp`.

## Render settings

- Runtime: Python 3
- Build command: `pip install -r requirements.txt`
- Start command: `python server.py`
- Environment: Render provides `PORT`; the app binds to `0.0.0.0`.

Optional environment variables for the read-only account check:

- `BINANCE_API_KEY`
- `BINANCE_API_SECRET`

Set these only in Render's Environment settings, never in GitHub or chat. Use a Binance API key with Futures read permission only for this stage; keep trading and withdrawals permissions disabled.

## Safety boundary

The current implementation can read public ticker data and, when credentials are configured, query account information. It cannot place, modify, or cancel orders. Live trading is disabled and no live order has been placed. A separate monitored worker is still required for continuous autonomous trading.
