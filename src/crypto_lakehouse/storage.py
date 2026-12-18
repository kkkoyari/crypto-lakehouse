from datetime import UTC, datetime
from pathlib import Path

from crypto_lakehouse.config import DATA_DIR


def write_to_raw(symbol: str, interval: str, text: str) -> Path:

    path = DATA_DIR / "raw" / "binance" / "klines" / f"symbol={symbol}" / f"interval={interval}"
    path.mkdir(parents=True, exist_ok=True)

    dt = datetime.now(UTC).strftime("%Y-%m-%dT%H%M%SZ")

    file_path = path / f"{dt}.json"

    with open(file_path, "x", encoding="utf-8") as f:
        f.write(text)

    return file_path

    



