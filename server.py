import json
import os
from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError

from mcp.server.fastmcp import FastMCP

mcp = FastMCP(
    "Shamim AI Connectors",
    host="0.0.0.0",
    port=int(os.environ.get("PORT", "10000")),
    stateless_http=True,
    json_response=True,
)

BINANCE_FUTURES_API = "https://fapi.binance.com"


@mcp.tool()
def get_futures_ticker(symbol: str = "BTCUSDT") -> dict:
    """Get the latest public Binance USDⓈ-M Futures ticker for BTCUSDT or ETHUSDT. Read-only; does not place trades."""
    symbol = symbol.upper().strip()
    if symbol not in {"BTCUSDT", "ETHUSDT"}:
        raise ValueError("Only BTCUSDT and ETHUSDT are supported.")
    url = f"{BINANCE_FUTURES_API}/fapi/v1/ticker/24hr?symbol={symbol}"
    request = Request(url, headers={"User-Agent": "Shamim-AI-Connectors/0.1"})
    try:
        with urlopen(request, timeout=10) as response:
            data = json.loads(response.read().decode("utf-8"))
    except (HTTPError, URLError, TimeoutError) as exc:
        raise RuntimeError(f"Binance market-data request failed: {exc}") from exc

    return {
        "symbol": data.get("symbol"),
        "last_price": data.get("lastPrice"),
        "price_change_percent_24h": data.get("priceChangePercent"),
        "high_price_24h": data.get("highPrice"),
        "low_price_24h": data.get("lowPrice"),
        "volume_24h": data.get("volume"),
        "quote_volume_24h": data.get("quoteVolume"),
        "source": "Binance USDⓈ-M Futures public market data",
        "trading_enabled": False,
    }


if __name__ == "__main__":
    mcp.run(transport="streamable-http")
