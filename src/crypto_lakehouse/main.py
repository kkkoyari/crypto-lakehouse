import logging
import time
from crypto_lakehouse.binance import fetch_klines

logger = logging.getLogger(__name__)

def main() -> None:
    logging.Formatter.converter = time.gmtime
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%SZ"
        )
    
    logger.info("Start!")
    response = fetch_klines("BTCUSDT", "1m", 1)
    logger.info("Response status: %s", response.status_code)
    logger.info("Success!")

if __name__ == "__main__":
    main()
