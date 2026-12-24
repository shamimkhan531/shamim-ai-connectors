# Automated Futures Trading Safety Policy

## Scope
Initial supported symbols: BTCUSDT and ETHUSDT on Binance USDⓈ-M Futures. The requested operating workflow is live trading only; demo/testnet trading is not part of the user's requested workflow.

## Strategy gate
A trade signal must not be generated from an unconfirmed wick or while price is in the middle of a range. Require:
1. A confirmed 1-hour breakout or breakdown.
2. A retest or other clear confirmation.
3. 15-minute confirmation aligned with the 1-hour direction.
4. Checks of nearby support/resistance, volume, open interest, and funding.
5. If any required data is missing or contradictory, do not trade.

## Risk limits
- Maximum planned loss per trade: INR 800 before fees and slippage; sizing must include an additional conservative fee/slippage buffer.
- Maximum daily realized plus open-position planned loss: INR 1,500.
- Maximum leverage: 20x; leverage is a ceiling, never a position-sizing method.
- Every position must have a protective stop-loss and take-profit plan.
- Position size must be calculated from entry-to-stop distance and a current INR/USDT conversion rate.
- Do not open a new trade if the daily loss limit has been reached, if a position already exists for the symbol, or if exchange/account state cannot be verified.

## Execution safety
- Automated live execution remains disabled by default. No live order may be submitted until all safeguards, independent code review, deployment monitoring, and explicit user enablement are complete.
- The current project may use local unit tests and mocked Binance responses; these are not demo/testnet trades.
- Use a Binance API key with Futures trading permission only; withdrawals must remain disabled. Prefer IP restrictions where practical.
- Store secrets only in Render environment variables. Never commit API keys, secrets, signatures, or tokens to Git.
- On timeout or ambiguous order response, reconcile order status before retrying. Never blindly resubmit.
- Use reduce-only exits where applicable and verify protective orders after entry.
- Log signal rationale, data timestamp, order identifiers, fills, fees, and risk calculations without logging secrets.
- Include a kill switch, stale-data rejection, duplicate-order prevention, and account/position reconciliation before any future execution capability is enabled.

## Current implementation boundary
- Public ticker and market snapshot retrieval (1h/15m candles, open interest, funding, mark price, book ticker, and exchange filters) are read-only.
- Risk sizing preview is implemented and does not submit orders.
- Signed account status retrieval is read-only and requires BINANCE_API_KEY and BINANCE_API_SECRET.
- No order placement, cancellation, leverage changes, transfers, or withdrawals are implemented.
- An MCP endpoint alone does not run a continuous unattended strategy loop. Continuous automation requires a separately deployed scheduler/worker with monitoring, restart handling, alerting, and a verified operational design. Do not claim unattended trading is active until those components are implemented and verified.