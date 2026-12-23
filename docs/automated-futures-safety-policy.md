# Automated Futures Trading Safety Policy

## Scope
Initial supported symbols: BTCUSDT and ETHUSDT on Binance USDⓈ-M Futures.

## Strategy gate
A trade signal must not be generated from an unconfirmed wick or while price is in the middle of a range. Require:
1. A confirmed 1-hour breakout or breakdown.
2. A retest or other clear confirmation.
3. 15-minute confirmation aligned with the 1-hour direction.
4. Checks of nearby support/resistance, volume, open interest, and funding.
5. If any required data is missing or contradictory, do not trade.

## Risk limits
- Maximum planned loss per trade: INR 800 before fees and slippage.
- Maximum daily realized plus open-position planned loss: INR 1,500.
- Maximum leverage: 20x.
- Every position must have a protective stop-loss and take-profit plan.
- Position size must be calculated from entry-to-stop distance and a current INR/USDT conversion rate; never size by leverage alone.
- Do not open a new trade if the daily loss limit has been reached, if a position already exists for the symbol, or if exchange/account state cannot be verified.

## Execution safety
- Demo/testnet is the default environment.
- Live execution must remain disabled unless LIVE_TRADING_ENABLED=true is explicitly configured in the deployment environment.
- Use a Binance API key with Futures trading permission only; withdrawals must remain disabled.
- Never store API keys, secrets, or tokens in Git.
- On timeout or ambiguous order response, reconcile order status before retrying. Never blindly resubmit.
- Use reduce-only exits where applicable and verify protective orders after entry.
- Log signal rationale, data timestamp, order identifiers, fills, fees, and risk calculations without logging secrets.

## Operational limitation
An MCP server responds when called; it does not by itself run a continuous unattended strategy loop. Continuous automation requires a separately deployed scheduler/worker with monitoring, restart handling, and alerting. Do not claim unattended trading is active until that worker is implemented, tested on testnet, and explicitly enabled.
