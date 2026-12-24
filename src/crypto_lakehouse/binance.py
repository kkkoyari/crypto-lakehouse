import logging
import time

import requests

from crypto_lakehouse.decorators import timed
from crypto_lakehouse.config import API_BINANCE

logger = logging.getLogger(__name__)
TIMEOUT = (5, 30)
MAX_ATTEMPTS = 4
RETRY_STATUSES = {429, 500, 502, 503, 504}

@timed
def fetch_klines(session: requests.Session, symbol: str, interval: str, limit: int, start_time: int, end_time: int) -> requests.Response:

    url = f"{API_BINANCE}/api/v3/klines"
    params = {
        "symbol": symbol,
        "interval": interval,
        "limit": limit,
        "startTime": start_time,
        "endTime": end_time
    }

    for attempt in range(1, MAX_ATTEMPTS + 1):
        try:
            response = session.get(url, params=params, timeout=TIMEOUT)
            response.raise_for_status()
            return response
        
        except requests.HTTPError:
            if response.status_code not in RETRY_STATUSES or attempt == MAX_ATTEMPTS:
                logger.error(
                    "%s: request failed with status %s: %s",
                    symbol, response.status_code, response.text[:500]
                    )
                raise
            else:
                logger.warning(
                    "%s: attempt %s/%s failed with status %s",
                    symbol, attempt, MAX_ATTEMPTS, response.status_code
                    )

        except requests.Timeout as e:
            if attempt == MAX_ATTEMPTS:
                logger.error(
                    "%s: request timed out after %s attempts: %s",
                    symbol, MAX_ATTEMPTS, e
                    )
                raise
            else:
                logger.warning(
                    "%s: attempt %s/%s timed out: %s",
                    symbol, attempt, MAX_ATTEMPTS, e
                    )

        except requests.ConnectionError as e:
            if attempt == MAX_ATTEMPTS:  
                logger.error(
                    "%s: connection failed after %s attempts: %s",
                    symbol, MAX_ATTEMPTS, e
                    )
                raise
            else:
                logger.warning(
                    "%s: attempt %s/%s connection failed: %s",
                    symbol, attempt, MAX_ATTEMPTS, e
                    )

        delay = 2 ** (attempt - 1)
        logger.info("Attempt %s failed, retry in %s s", attempt, delay)
        time.sleep(delay)

    