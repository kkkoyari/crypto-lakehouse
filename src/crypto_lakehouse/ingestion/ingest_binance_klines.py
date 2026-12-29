import logging
import time
from datetime import UTC, datetime
from pathlib import Path

import requests

from crypto_lakehouse.config import API_BINANCE, DATA_DIR
from crypto_lakehouse.decorators import timed

logger = logging.getLogger(__name__)
SYMBOLS = [
    # tokenized gold
    "PAXGUSDT", "XAUTUSDT",
    # tokenized Nasdaq 100 ETF
    "QQQBUSDT",
    # tokenized stocks: ticker + B, for example NVDAB is NVIDIA
    "AAOIBUSDT", "AAPLBUSDT", "ADBEBUSDT", "AGPUBUSDT", "ALABBUSDT", "AMATBUSDT",
    "AMCBUSDT", "AMDBUSDT", "AMZNBUSDT", "ANTBUSDT", "APPBUSDT", "ARMBUSDT",
    "ASMLBUSDT", "ASTSBUSDT", "AVGOBUSDT", "AXTIBUSDT", "BBBUSDT", "BEBUSDT",
    "BMNRBUSDT", "BNCBUSDT", "BOTBUSDT", "BRKBBUSDT", "BSPBUSDT", "BYDBUSDT",
    "CBRSBUSDT", "COHRBUSDT", "COINBUSDT", "COSTBUSDT", "CRCLBUSDT", "CRDOBUSDT",
    "CRMBUSDT", "CRWDBUSDT", "CRWVBUSDT", "CYPHBUSDT", "DELLBUSDT", "DJTBUSDT",
    "FLNCBUSDT", "FRHCBUSDT", "FWDIBUSDT", "GEVBUSDT", "GIGADEVBUSDT", "GLWBUSDT",
    "GMEBUSDT", "GOOGLBUSDT", "GPROBUSDT", "GSBUSDT", "HIMSBUSDT", "HOODBUSDT",
    "HPEBUSDT", "IBMBUSDT", "INTCBUSDT", "IRENBUSDT", "JPMBUSDT", "KUAISHOUBUSDT",
    "LITEBUSDT", "LLYBUSDT", "MDBBUSDT", "MEITUANBUSDT", "MELIBUSDT", "METABUSDT",
    "MINIMAXBUSDT", "MRNABUSDT", "MRVLBUSDT", "MSFTBUSDT", "MSTRBUSDT", "MUBUSDT",
    "NBISBUSDT", "NFLXBUSDT", "NOKBUSDT", "NUBUSDT", "NVDABUSDT", "ORCLBUSDT",
    "PDDBUSDT", "PENGBUSDT", "PLTRBUSDT", "POPMARTBUSDT", "PYPLBUSDT", "QCOMBUSDT",
    "QNTBUSDT", "RDDTBUSDT", "RKLBBUSDT", "SECZBUSDT", "SHAZBUSDT", "SKHYBUSDT",
    "SMCIBUSDT", "SNDKBUSDT", "SPCXBUSDT", "STXBUSDT", "TENCENTBUSDT", "TSLABUSDT",
    "TSMBUSDT", "TTWOBUSDT", "USARBUSDT", "USDEBUSDT", "VSTBUSDT", "WDCBUSDT",
    "WENBUSDT", "XIAOMIBUSDT", "ZHIPUBUSDT", "ZHONGJIBUSDT", "ZMBUSDT",
]
INTERVAL = "1m"
LIMIT = 1000
TIMEOUT = (5, 30)
MAX_ATTEMPTS = 4
RETRY_STATUSES = {429, 500, 502, 503, 504}


def ms_to_str(ms: int) -> str:
    return datetime.fromtimestamp(ms / 1000, tz=UTC).strftime("%Y-%m-%d %H:%M:%SZ")


@timed
def fetch_klines(session: requests.Session, symbol: str, interval: str, limit: int, start_time: int, end_time: int) -> requests.Response:

    url = f"{API_BINANCE}/api/v3/klines"
    params = {
        "symbol": symbol,
        "interval": interval,
        "limit": limit,
        "startTime": start_time,
        "endTime": end_time
    }

    for attempt in range(1, MAX_ATTEMPTS + 1):
        try:
            response = session.get(url, params=params, timeout=TIMEOUT)
            response.raise_for_status()
            return response
        
        except requests.HTTPError:
            if response.status_code not in RETRY_STATUSES or attempt == MAX_ATTEMPTS:
                logger.error(
                    "%s: request failed with status %s: %s",
                    symbol, response.status_code, response.text[:500]
                    )
                raise
            else:
                logger.warning(
                    "%s: attempt %s/%s failed with status %s",
                    symbol, attempt, MAX_ATTEMPTS, response.status_code
                    )

        except requests.Timeout as e:
            if attempt == MAX_ATTEMPTS:
                logger.error(
                    "%s: request timed out after %s attempts: %s",
                    symbol, MAX_ATTEMPTS, e
                    )
                raise
            else:
                logger.warning(
                    "%s: attempt %s/%s timed out: %s",
                    symbol, attempt, MAX_ATTEMPTS, e
                    )

        except requests.ConnectionError as e:
            if attempt == MAX_ATTEMPTS:  
                logger.error(
                    "%s: connection failed after %s attempts: %s",
                    symbol, MAX_ATTEMPTS, e
                    )
                raise
            else:
                logger.warning(
                    "%s: attempt %s/%s connection failed: %s",
                    symbol, attempt, MAX_ATTEMPTS, e
                    )

        delay = 2 ** (attempt - 1)
        logger.info("Attempt %s failed, retry in %s s", attempt, delay)
        time.sleep(delay)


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


def ingest_klines(start_time: int, end_time: int) -> None:
    logger.info("Load started: %s symbols, interval=%s", len(SYMBOLS), INTERVAL)

    with requests.Session() as session:
        for symbol in SYMBOLS:
            page_start = start_time

            while page_start <= end_time:
                response = fetch_klines(session, symbol, INTERVAL, LIMIT, page_start, end_time)
                klines = response.json()

                if not klines:
                    logger.warning(
                        "%s: no klines from %s to %s",
                        symbol, ms_to_str(page_start), ms_to_str(end_time)
                    )
                    break

                result = write_to_raw(symbol, INTERVAL, page_start, response.text)
                logger.info("%s: saved %s klines to %s", symbol, len(klines), result)

                page_start = klines[-1][6] + 1
                logger.debug("%s: next start %s", symbol, ms_to_str(page_start))

    logger.info("Load finished")
