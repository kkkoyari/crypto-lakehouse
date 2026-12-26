# crypto-lakehouse

A personal data engineering project: an end-to-end pipeline that collects market data and prepares it for analysis.

It starts with crypto: 1-minute candles (klines) from the public Binance API for `BTCUSDT` and `PAXGUSDT` (a gold-backed token). The long-term goal is a single place to analyse both crypto and stocks.

> **Status:** in active development. Ingestion into the raw layer works, data validation is written and will be connected with the bronze layer, which comes next.

## Architecture

```mermaid
flowchart LR
    API[Binance API] --> RAW[Raw<br/>JSON as is]
    RAW --> VAL{Validation<br/>pydantic}
    VAL -->|valid| BRONZE[Bronze<br/>Parquet]
    VAL -->|invalid| Q[Quarantine<br/>JSON Lines]
    BRONZE --> SILVER[Silver<br/>Spark + Delta]
    SILVER --> GOLD[Gold<br/>dbt + ClickHouse]

    classDef done fill:#d1f0d9,stroke:#2e7d32,color:#1b3a20
    classDef planned fill:#f2f2f2,stroke:#9e9e9e,color:#555555,stroke-dasharray:4 4
    class API,RAW,VAL,Q done
    class BRONZE,SILVER,GOLD planned
```

Green: implemented. Grey: planned. Airflow will orchestrate all the steps.

## What works now

- **Ingestion:** time-based pagination over the Binance klines endpoint, with one reused HTTP session
- **Reliability:** connect and read timeouts, retries with exponential backoff for timeouts, connection errors, `429` and `5xx`; other client errors fail immediately
- **Raw layer:** API responses are stored unchanged and partitioned by symbol, interval and date. Files are never overwritten, so data can always be reprocessed
- **Validation:** each candle is checked for types, ranges and consistency (for example, `low <= open <= high`)
- **Quarantine:** invalid candles are kept separately with the reason. If more than 1% of a batch is invalid, validation stops with an error
- **Logging:** UTC timestamps, retry attempts and execution time of API calls

## Roadmap

- [x] Ingestion from the Binance API into the raw layer
- [x] Data validation and quarantine
- [ ] Unit tests with pytest
- [ ] PostgreSQL: staging and upserts
- [ ] Bronze: Parquet, incremental and idempotent loads, backfill
- [ ] Orchestration with Airflow, failure alerts in Telegram
- [ ] Silver: Spark transformations and Delta Lake
- [ ] Gold: dimensional model with dbt, data marts in ClickHouse
- [ ] Data quality checks across all layers
- [ ] More data sources, including stocks

## Tech stack

**In use:** Python 3.12, requests, pydantic, uv, Docker Compose

**Planned:** PostgreSQL, Parquet, Airflow, Spark, Delta Lake, dbt, ClickHouse, pytest

## Getting started

Requirements: [uv](https://docs.astral.sh/uv/). No Binance account or API key is needed.

```bash
git clone https://github.com/kkkoyari/crypto-lakehouse.git
cd crypto-lakehouse
cp .env.example .env
uv sync
uv run python -m crypto_lakehouse.main
```

This loads one full day of candles for both symbols: 1,440 per symbol. The date is currently set in `main.py` and will become a run parameter.

The result is saved in `data/raw`:

```
data/raw/binance/klines/
└── symbol=BTCUSDT/
    └── interval=1m/
        └── date=2026-12-21/
            ├── 0000_2026-12-24T103828Z.json
            └── 1640_2026-12-24T103828Z.json
```

File names contain the time of the first candle and the load time in UTC.

## Project structure

```
src/crypto_lakehouse/
├── main.py                         # entry point: runs the steps
├── ingestion/                      # source API -> raw
│   └── ingest_binance_klines.py    # klines: requests, retries, pages, raw files
├── bronze/                         # raw -> validated data
│   └── bronze_binance_klines.py    # candle model, validation, quarantine
├── decorators.py                   # @timed: logs execution time
└── config.py                       # settings from environment variables
```
