# Shamim AI Connectors — Architecture

This repository is the development home for three independently deployable MCP connectors.

## Planned services

1. **Binance MCP** — public market data first; demo/testnet trading only after authentication and risk controls are implemented and tested.
2. **Gmail MCP** — Google OAuth 2.0; least-privilege scopes; email search/read and draft creation before any send capability.
3. **Google Calendar MCP** — Google OAuth 2.0; least-privilege scopes; read events and availability before event creation or updates.

## Deployment requirements

- Each public MCP endpoint must use HTTPS.
- Secrets must be stored in the hosting provider's secret manager or environment variables, never in Git.
- OAuth redirect URIs must be registered with Google Cloud.
- Add privacy policy, terms, support contact, and data-retention disclosures before directory submission.
- Add automated tests and document all tools exposed by each connector.

## Safety defaults

- Binance withdrawals are never supported.
- Binance starts with public read-only market data. Trading, if later added, is restricted to demo/testnet until separately reviewed.
- Gmail sending and destructive actions are not enabled by default.
- Calendar event creation or modification requires explicit user authorization.
- Never commit API keys, OAuth client secrets, refresh tokens, access tokens, or personal data.
