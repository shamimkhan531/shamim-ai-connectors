import hashlib
import hmac
import json
import os
import time
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

from mcp.server.fastmcp import FastMCP
from starlette.responses import PlainTextResponse
from starlette.routing import Route
import uvicorn

mcp = FastMCP(
    "Shamim AI Connectors",
    host="0.0.0.0",
    port=int(os.environ.get("PORT", "10000")),
    stateless_http=True,
    json_response=True,
)

BINANCE_FUTURES_API = "https://fapi.binance.com"
ALLOWED_SYMBOLS = {"BTCUSDT", "ETHUSDT"}


def _binance_public_get(path: str, params: dict | None = None) -> dict:
    query = urlencode(params or {})
    url = f"{BINANCE_FUTURES_API}{path}" + (f"?{query}" if query else "")
    request = Request(url, headers={"User-Agent": "Shamim-AI-Connectors/0.2"})
    try:
        with urlopen(request, timeout=10) as response:
            return json.loads(response.read().decode("utf-8"))
    except (HTTPError, URLError, TimeoutError) as exc:
        raise RuntimeError(f"Binance public request failed: {exc}") from exc


def _binance_signed_get(path: str, params: dict | None = None) -> dict:
    api_key = os.environ.get("BINANCE_API_KEY", "").strip()
    api_secret = os.environ.get("BINANCE_API_SECRET", "").strip()
    if not api_key or not api_secret:
        raise RuntimeError(
            "Binance credentials are not configured. Add them only in Render environment variables."
        )

    signed_params = dict(params or {})
    signed_params["recvWindow"] = 5000
    signed_params["timestamp"] = int(time.time() * 1000)
    query = urlencode(signed_params)
    signature = hmac.new(
        api_secret.encode("utf-8"), query.encode("utf-8"), hashlib.sha256
    ).hexdigest()
    url = f"{BINANCE_FUTURES_API}{path}?{query}&signature={signature}"
    request = Request(
        url,
        headers={
            "X-MBX-APIKEY": api_key,
            "User-Agent": "Shamim-AI-Connectors/0.2",
        },
    )
    try:
        with urlopen(request, timeout=10) as response:
            return json.loads(response.read().decode("utf-8"))
    except HTTPError as exc:
        # Do not expose request URLs, signatures, or credentials in error output.
        detail = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"Binance authenticated read request failed (HTTP {exc.code}): {detail}") from None
    except (URLError, TimeoutError) as exc:
        raise RuntimeError(f"Binance authenticated read request failed: {type(exc).__name__}") from None


@mcp.tool()
def get_futures_ticker(symbol: str = "BTCUSDT") -> dict:
    """Get the latest public Binance USDⓈ-M Futures 24-hour ticker for BTCUSDT or ETHUSDT. Read-only."""
    symbol = symbol.upper().strip()
    if symbol not in ALLOWED_SYMBOLS:
        raise ValueError("Only BTCUSDT and ETHUSDT are supported.")
    data = _binance_public_get("/fapi/v1/ticker/24hr", {"symbol": symbol})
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


@mcp.tool()
def get_futures_account_status() -> dict:
    """Read Binance USDⓈ-M Futures account summary using a signed read-only request. Never places or cancels orders."""
    data = _binance_signed_get("/fapi/v3/account")
    return {
        "can_trade": data.get("canTrade"),
        "total_wallet_balance_usdt": data.get("totalWalletBalance"),
        "available_balance_usdt": data.get("availableBalance"),
        "total_unrealized_profit_usdt": data.get("totalUnrealizedProfit"),
        "total_margin_balance_usdt": data.get("totalMarginBalance"),
        "positions_count": len(data.get("positions", [])),
        "source": "Binance USDⓈ-M Futures Account Information V3",
        "read_only": True,
        "order_placement_enabled": False,
        "live_trading_enabled": False,
    }


MUSE_CHALLENGE_TOKEN = "e5e71116bf4575955c6b3205ded10c9edc79b3f7d150fbec0c5fc08dd9094fd6"


async def _muse_challenge(request):
    return PlainTextResponse(
        "muse-challenge=" + MUSE_CHALLENGE_TOKEN,
        status_code=200,
        media_type="text/plain",
    )


if __name__ == "__main__":
    app = mcp.streamable_http_app()
    app.routes.append(
        Route(
            "/.well-known/muse-challenge/" + MUSE_CHALLENGE_TOKEN,
            _muse_challenge,
            methods=["GET"],
        )
    )
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=int(os.environ.get("PORT", "10000")),
    )
