import logging
from datetime import UTC, datetime
from pathlib import Path

import requests

from crypto_lakehouse.config import API_COINGECKO, COINGECKO_API_KEY, DATA_DIR
from crypto_lakehouse.decorators import timed

logger = logging.getLogger(__name__)
COMMODITIES = [
    "pax-gold", "tether-gold",              # tokenized gold
    "kinesis-silver",                       # tokenized silver
    "energy-substantiation-wti-crude-oil",  # tokenized oil
]
STOCKS_CATEGORY = "bstocks-ecosystem"       # all Binance tokenized stocks and ETFs
CURRENCY = "usd"
PER_PAGE = 250                              # API maximum
TIMEOUT = (5, 30)


@timed
def fetch_markets(filters: dict) -> requests.Response:
    url = f"{API_COINGECKO}/api/v3/coins/markets"
    params = {"vs_currency": CURRENCY, "per_page": PER_PAGE, **filters}

    # The key is optional: without it the API works with a lower rate limit
    headers = {}
    if COINGECKO_API_KEY:
        headers["x-cg-demo-api-key"] = COINGECKO_API_KEY

    response = requests.get(url, params=params, headers=headers, timeout=TIMEOUT)
    response.raise_for_status()
    return response


def write_to_raw(name: str, text: str) -> Path:
    # The API returns only the current state, so the partition is the load date
    now = datetime.now(UTC)
    load_date = now.strftime("%Y-%m-%d")
    load_time = now.strftime("%Y-%m-%dT%H%M%SZ")

    path = DATA_DIR / "raw" / "coingecko" / "markets" / f"date={load_date}"
    path.mkdir(parents=True, exist_ok=True)
    file_path = path / f"{name}_{load_time}.json"

    with open(file_path, "x", encoding="utf-8") as f:
        f.write(text)

    return file_path


def ingest_markets() -> None:
    logger.info("Load started: commodities=%s, stocks category=%s", COMMODITIES, STOCKS_CATEGORY)

    response = fetch_markets({"ids": ",".join(COMMODITIES)})
    # An unknown id is not an error for the API: it is just missing in the response
    missing = set(COMMODITIES) - {coin["id"] for coin in response.json()}
    if missing:
        logger.warning("No data for: %s", sorted(missing))
    result = write_to_raw("commodities", response.text)
    logger.info("Commodities: saved %s rows to %s", len(response.json()), result)

    response = fetch_markets({"category": STOCKS_CATEGORY})
    stocks = response.json()
    if not stocks or len(stocks) == PER_PAGE:
        logger.warning("Stocks: got %s rows, the category may be empty or need a second page", len(stocks))
    result = write_to_raw("stocks", response.text)
    logger.info("Stocks: saved %s rows to %s", len(stocks), result)

    logger.info("Load finished")
