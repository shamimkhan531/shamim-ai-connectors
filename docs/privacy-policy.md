# Privacy Policy — Shamim Binance Futures

Last updated: 24 December 2026

## Overview
Shamim Binance Futures is an independently developed connector that currently provides read-only Binance USDⓈ-M Futures market data for BTCUSDT and ETHUSDT and an optional authenticated read-only account-status lookup.

## Information and credentials
The connector does not ask users to submit Binance API keys through chat, the connector listing, or public repository files. If a user independently configures API credentials for the hosted service, credentials must be stored as private deployment environment variables and must not be committed to source control. API keys should have read-only permissions only for the currently implemented account-status feature, with withdrawals and trading permissions disabled.

## Data handling
The connector requests public market data from Binance and may request account-status information from Binance when valid credentials are configured. The current implementation is not designed to persist account balances, credentials, or trading history. Operational hosting providers may process standard request and server logs under their own policies.

## Sharing
We do not sell personal information. We do not intentionally share API credentials. Data may be processed by Binance and the hosting provider as required to provide the service.

## Security
Users are responsible for securing their own devices and accounts. Do not send API secrets through email, chat, issue trackers, or public repositories. No online service can guarantee absolute security.

## Children's privacy
This connector is not directed to children.

## Changes and contact
This policy may be updated as the connector changes. For support or privacy questions, use the repository's public issue tracker: https://github.com/shamimkhan531/shamim-ai-connectors/issues

## Current limitations
The connector does not place, modify, or cancel orders, transfer funds, or withdraw assets. Live trading is not currently enabled.