import logging
import time
from datetime import UTC, datetime

import requests

from crypto_lakehouse.binance import fetch_klines
from crypto_lakehouse.storage import write_to_raw

logger = logging.getLogger(__name__)


def ms_to_str(ms: int) -> str:
    return datetime.fromtimestamp(ms / 1000, tz=UTC).strftime("%Y-%m-%d %H:%M:%SZ")

def main() -> None:
    logging.Formatter.converter = time.gmtime
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%SZ"
        )

    symbols = ["BTCUSDT", "PAXGUSDT"]
    interval = "1m"
    limit = 1000
    
    logger.info("Load started: symbols=%s, interval=%s", symbols, interval)
    with requests.Session() as session:
        for symbol in symbols:

            start_time = 1797811200000   # 2026-12-21 00:00:00 UTC
            end_time = 1797897540000     # 2026-12-21 23:59:00 UTC
            
            while start_time <= end_time:
                response = fetch_klines(session, symbol, interval, limit, start_time, end_time)

                klines = response.json()

                if not klines:
                    logger.warning(
                        "%s: no klines from %s to %s",
                        symbol,
                        ms_to_str(start_time),
                        ms_to_str(end_time)   
                        )
                    break
                
                result = write_to_raw(symbol, interval, start_time, response.text)
                logger.info("%s: saved %s klines to %s", symbol, len(klines), result)

                start_time = klines[-1][6] + 1
                logger.debug(
                    "%s: next start %s",
                    symbol,
                    ms_to_str(start_time)
                    )

    logger.info("Load finished")

if __name__ == "__main__":
    main()
