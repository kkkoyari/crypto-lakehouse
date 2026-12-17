import logging
import time
import requests
from crypto_lakehouse.binance import fetch_klines

logger = logging.getLogger(__name__)

def main() -> None:
    logging.Formatter.converter = time.gmtime
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%SZ"
        )

    symbols = ["BTCUSDT", "PAXGUSDT"]
    
    logger.info("Start!")
    with requests.Session() as session:
        for symbol in symbols:
            response = fetch_klines(session, symbol, "1m", 1)
            logger.info("Response status for %s klines: %s", symbol, response.status_code)
    logger.info("Success!")

if __name__ == "__main__":
    main()
