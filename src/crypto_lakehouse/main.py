import logging
import time
from datetime import UTC, datetime

import requests

from crypto_lakehouse.binance import fetch_klines
from crypto_lakehouse.storage import write_to_raw

logger = logging.getLogger(__name__)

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
    
    logger.info("Start!")
    with requests.Session() as session:
        for symbol in symbols:

            start_time = 1797724800000
            end_time = 1797811140000
            
            while start_time <= end_time:
                response = fetch_klines(session, symbol, interval, limit, start_time, end_time)
                logger.info("Response status for %s klines: %s", symbol, response.status_code)

                klines = response.json()

                if not klines:
                    logger.warning(
                        "The response is empty for %s from %s to %s. Limit: %s",
                        symbol,
                        datetime.fromtimestamp(start_time / 1000, tz=UTC).strftime("%Y-%m-%d %H:%M:%SZ"),
                        datetime.fromtimestamp(end_time / 1000, tz=UTC).strftime("%Y-%m-%d %H:%M:%SZ"),
                        limit      
                        )
                    break
                
                result = write_to_raw(symbol, interval, start_time, response.text)
                logger.info("%s saved to %s", symbol, result)

                start_time = klines[-1][6] + 1
                logger.info(
                    "Next startTime is %s", 
                    datetime.fromtimestamp(start_time / 1000, tz=UTC).strftime("%Y-%m-%d %H:%M:%SZ")
                    )

    logger.info("Success!")

if __name__ == "__main__":
    main()
