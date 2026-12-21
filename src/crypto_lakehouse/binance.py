import logging
import requests
from crypto_lakehouse.config import API_BINANCE

logger = logging.getLogger(__name__)
TIMEOUT = (5, 30)

def fetch_klines(session: requests.Session, symbol: str, interval: str, limit: int, start_time: int, end_time: int) -> requests.Response:

    url = f"{API_BINANCE}/api/v3/klines"
    params = {
        "symbol": symbol,
        "interval": interval,
        "limit": limit,
        "startTime": start_time,
        "endTime": end_time
    }

    try:
        response = session.get(url, params=params, timeout=TIMEOUT)
        response.raise_for_status()
    except requests.HTTPError:
        logger.error("Response status %s: %s", response.status_code, response.text[:500])
        raise
    except requests.Timeout as e:
        logger.error("Timeout: %s. Params: %s, %s, %s", e, symbol, interval, limit)
        raise
    except requests.ConnectionError as e:
        logger.error("Connection Error: %s. Params: %s, %s", e, symbol, interval)
        raise

    return response