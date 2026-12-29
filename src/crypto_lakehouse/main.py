import logging
import time

from crypto_lakehouse.ingestion.ingest_binance_klines import ingest_klines
from crypto_lakehouse.ingestion.ingest_coingecko_markets import ingest_markets


def main() -> None:
    logging.Formatter.converter = time.gmtime
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%SZ"
    )

    start_time = 1797811200000   # 2026-12-21 00:00:00 UTC
    end_time = 1797897540000     # 2026-12-21 23:59:00 UTC

    ingest_klines(start_time, end_time)
    ingest_markets()


if __name__ == "__main__":
    main()
