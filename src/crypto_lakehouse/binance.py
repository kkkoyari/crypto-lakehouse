import logging
import requests
from crypto_lakehouse.config import API_BINANCE

logger = logging.getLogger(__name__)


def fetch_klines(symbol: str, interval: str, limit: int) -> requests.Response:

    url = f"{API_BINANCE}/api/v3/klines"
    params = {
        "symbol": symbol,
        "interval": interval,
        "limit": limit
    }

    response = requests.get(url, params=params, timeout=10)

    try:
        response.raise_for_status()
    except requests.HTTPError:
        logger.error("Response status %s: %s", response.status_code, response.text[:500])
        raise

    return response