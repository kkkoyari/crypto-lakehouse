# crypto-lakehouse

A personal data engineering project: an end-to-end pipeline that collects market data and prepares it for analysis.

It covers tokenized assets: about 100 US-listed and international stocks, the Nasdaq 100 ETF and gold. 1-minute candles (klines) come from the public Binance API, around 150,000 rows per day. CoinGecko adds a snapshot of market cap, total volume and supply, plus silver and oil tokens. The long-term goal is a single place to analyse stocks and commodities.

> **Status:** in active development. Ingestion into the raw layer works, data validation is written and will be connected with the bronze layer, which comes next.

## Architecture

```mermaid
flowchart LR
    API[Binance API] --> RAW[Raw<br/>JSON as is]
    CG[CoinGecko API] --> RAW
    RAW --> VAL{Validation<br/>pydantic}
    VAL -->|valid| BRONZE[Bronze<br/>Parquet]
    VAL -->|invalid| Q[Quarantine<br/>JSON Lines]
    BRONZE --> SILVER[Silver<br/>Spark + Delta]
    SILVER --> GOLD[Gold<br/>dbt + ClickHouse]

    classDef done fill:#d1f0d9,stroke:#2e7d32,color:#1b3a20
    classDef planned fill:#f2f2f2,stroke:#9e9e9e,color:#555555,stroke-dasharray:4 4
    class API,CG,RAW,VAL,Q done
    class BRONZE,SILVER,GOLD planned
```

Green: implemented. Grey: planned. Airflow will orchestrate all the steps.

## What works now

- **Ingestion:** Binance klines with time-based pagination and one reused HTTP session, and a CoinGecko market snapshot
- **Reliability:** connect and read timeouts. Klines requests are retried with exponential backoff after timeouts, connection errors, `429` and `5xx`; other client errors fail immediately
- **Raw layer:** API responses are stored unchanged and partitioned by date, klines also by symbol and interval. Files are never overwritten, so data can always be reprocessed
- **Validation:** each candle is checked for types, ranges and consistency (for example, `low <= open <= high`)
- **Quarantine:** invalid candles are kept separately with the reason. If more than 1% of a batch is invalid, validation stops with an error
- **Logging:** UTC timestamps, retry attempts and execution time of API calls

## Roadmap

- [x] Ingestion from the Binance and CoinGecko APIs into the raw layer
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

Requirements: [uv](https://docs.astral.sh/uv/). No accounts or API keys are needed. A CoinGecko key is optional and raises the rate limit.

```bash
git clone https://github.com/kkkoyari/crypto-lakehouse.git
cd crypto-lakehouse
cp .env.example .env
uv sync
uv run python -m crypto_lakehouse.main
```

This loads one full day of candles for every symbol (1,440 per symbol) and the current CoinGecko snapshot. The date is currently set in `main.py` and will become a run parameter.

The result is saved in `data/raw`:

```
data/raw/binance/klines/
└── symbol=NVDABUSDT/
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
│   ├── ingest_binance_klines.py    # klines: requests, retries, pages, raw files
│   └── ingest_coingecko_markets.py # market cap, total volume, coin supply
├── bronze/                         # raw -> validated data
│   └── bronze_binance_klines.py    # candle model, validation, quarantine
├── decorators.py                   # @timed: logs execution time
└── config.py                       # settings from environment variables
```
