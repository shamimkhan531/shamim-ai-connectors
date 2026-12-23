# shamim-ai-connectors

MCP connector project for Binance Futures public market data, Gmail, and Google Calendar.

## Current status

- Binance USDⓈ-M Futures: initial read-only ticker tool for BTCUSDT and ETHUSDT.
- Gmail: planned; Google OAuth and least-privilege scopes are not configured yet.
- Google Calendar: planned; Google OAuth and least-privilege scopes are not configured yet.
- No order placement, withdrawals, email sending, or calendar modifications are enabled.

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

## Safety

This first version uses public Binance market data only. It does not request API keys and cannot trade or withdraw funds. Do not add secrets to GitHub.
