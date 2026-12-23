# Security Policy

## Reporting a vulnerability

Please do not publish API keys, OAuth tokens, personal data, or exploit details in public issues.

Report suspected security issues privately to the repository maintainer through GitHub's private vulnerability reporting feature, if enabled.

## Secret handling

- Never commit credentials or tokens.
- Use environment variables or a hosting provider's secret manager.
- Rotate any credential that may have been exposed.
- Use least-privilege OAuth scopes and API permissions.

## Trading safety

The Binance connector must not support withdrawals. Demo/testnet is the only permitted trading environment during initial development.
