import json
from datetime import UTC, datetime
from pathlib import Path

from crypto_lakehouse.config import DATA_DIR


def write_to_raw(symbol: str, interval: str, start_time: int, text: str) -> Path:

    kline_dt = datetime.fromtimestamp(start_time / 1000, tz=UTC)
    kline_date = kline_dt.strftime("%Y-%m-%d")
    kline_time = kline_dt.strftime("%H%M")

    path = DATA_DIR / "raw" / "binance" / "klines" / f"symbol={symbol}" / f"interval={interval}" / f"date={kline_date}"
    path.mkdir(parents=True, exist_ok=True)

    dt = datetime.now(UTC).strftime("%Y-%m-%dT%H%M%SZ")

    file_path = path / f"{kline_time}_{dt}.json"

    with open(file_path, "x", encoding="utf-8") as f:
        f.write(text)

    return file_path


def write_quarantine(symbol: str, interval: str, kline_date: str, records: list[dict]) -> Path:
    path = DATA_DIR / "quarantine" / "binance" / "klines" / f"symbol={symbol}" / f"interval={interval}" / f"date={kline_date}"
    path.mkdir(parents=True, exist_ok=True)

    dt = datetime.now(UTC).strftime("%Y-%m-%dT%H%M%SZ")
    file_path = path / f"{dt}.jsonl"

    with open(file_path, "x", encoding="utf-8") as f:
        for record in records:
            f.write(json.dumps(record) + "\n")

    return file_path