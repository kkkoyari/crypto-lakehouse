import logging
import time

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
    
    logger.info("Start!")
    with requests.Session() as session:
        for symbol in symbols:
            response = fetch_klines(session, symbol, interval, 1)
            logger.info("Response status for %s klines: %s", symbol, response.status_code)
            result = write_to_raw(symbol, interval, response.text)
            logger.info("%s saved to %s", symbol, result)
    logger.info("Success!")

if __name__ == "__main__":
    main()
