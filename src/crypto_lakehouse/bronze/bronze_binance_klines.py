import json
import logging
from datetime import UTC, datetime
from decimal import Decimal
from pathlib import Path

from pydantic import BaseModel, Field, ValidationError, model_validator

from crypto_lakehouse.config import DATA_DIR

logger = logging.getLogger(__name__)
MAX_BAD_SHARE = 0.01


class Kline(BaseModel):
    open_time: int = Field(gt=0)
    open: Decimal = Field(gt=0)
    high: Decimal = Field(gt=0)
    low: Decimal = Field(gt=0)
    close: Decimal = Field(gt=0)
    volume: Decimal = Field(ge=0)
    close_time: int = Field(gt=0)
    quote_asset_volume: Decimal = Field(ge=0)
    number_of_trades: int = Field(ge=0)
    taker_buy_base_asset_volume: Decimal = Field(ge=0)
    taker_buy_quote_asset_volume: Decimal = Field(ge=0)
    # ignore: str   # index 11 "ignore" is not used by Binance, skipped

    @model_validator(mode="after")
    def check_consistency(self):
        if not self.low <= self.open <= self.high:
            raise ValueError(f"open {self.open} outside low {self.low} - high {self.high}")
        
        if not self.low <= self.close <= self.high:
            raise ValueError(f"close {self.close} outside low {self.low} - high {self.high}")
        
        if not self.taker_buy_base_asset_volume <= self.volume:
            raise ValueError(f"taker buy base {self.taker_buy_base_asset_volume} > volume {self.volume}")
        
        if not self.taker_buy_quote_asset_volume <= self.quote_asset_volume:
            raise ValueError(
                f"taker buy quote {self.taker_buy_quote_asset_volume} > quote volume {self.quote_asset_volume}"
            )
        
        if self.close_time - self.open_time != 59999:
            raise ValueError(f"interval {self.close_time - self.open_time} ms, expected 59999")

        return self


def validate_klines(rows: list[list]) -> tuple[list[Kline], list[dict]]:
    good = []
    bad = []

    for row in rows:
        try:
            data = dict(zip(Kline.model_fields, row))
            kline = Kline(**data)
        except ValidationError as e:
            bad_record = {
                "row": row,
                "error": e.errors(include_url=False, include_context=False, include_input=False),
                "quarantined_at": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
            }
            bad.append(bad_record)
        else:
            good.append(kline)

    if not rows:
        logger.warning("No klines to validate")
        return good, bad

    bad_share = len(bad) / len(rows)
    bad_pct = round(bad_share * 100, 2)
    limit_pct = MAX_BAD_SHARE * 100

    if bad_share > MAX_BAD_SHARE:
        raise ValueError(f"Too many bad klines: {len(bad)}/{len(rows)} ({bad_pct}%), limit {limit_pct}%")
    if bad:
        logger.warning("%s/%s klines sent to quarantine (%s%%)", len(bad), len(rows), bad_pct)

    return good, bad


def write_quarantine(symbol: str, interval: str, kline_date: str, records: list[dict]) -> Path:
    path = DATA_DIR / "quarantine" / "binance" / "klines" / f"symbol={symbol}" / f"interval={interval}" / f"date={kline_date}"
    path.mkdir(parents=True, exist_ok=True)

    dt = datetime.now(UTC).strftime("%Y-%m-%dT%H%M%SZ")
    file_path = path / f"{dt}.jsonl"

    with open(file_path, "x", encoding="utf-8") as f:
        for record in records:
            f.write(json.dumps(record) + "\n")

    return file_path
