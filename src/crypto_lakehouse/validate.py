from datetime import UTC, datetime
import logging

from pydantic import ValidationError

from crypto_lakehouse.models import Kline

logger = logging.getLogger(__name__)

MAX_BAD_SHARE = 0.01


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
