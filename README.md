# Crypto ETL → Snowflake (Airflow + Docker)

Production ETL that ingests crypto market data, transforms it, and loads into Snowflake. Orchestrated by Airflow in Docker; can run locally or deploy to AWS.

## What’s included
- Extract: Kaggle historicals, CoinGecko top 100 + 2025 OHLCV, news scraping.
- Transform: cleaning, feature engineering, dataset merge, analytics export.
- Load: SnowSQL PUT + COPY into `CRYPTO_DB.PUBLIC.CRYPTO_DATA`, with row counts + sample verification.
- Orchestration: Airflow DAG `crypto_etl_pipeline`, daily at 02:00 UTC, 2 retries (5 min), 2h timeout.

## Quick start (local Docker)
1) Copy env: `cp .env.example .env` and fill Snowflake + Kaggle values (keep `.env` untracked).
2) Start stack: `docker-compose up -d` (Airflow UI http://localhost:8080, user/pass: airflow/airflow).
3) Unpause + trigger DAG: `crypto_etl_pipeline` in the UI.
4) Verify load: check task `load_to_snowflake` logs and query `CRYPTO_DB.PUBLIC.CRYPTO_DATA`.

## Environment (see .env.example)
- Airflow UI: `_AIRFLOW_WWW_USER_USERNAME`, `_AIRFLOW_WWW_USER_PASSWORD`
- Snowflake: `SNOWFLAKE_ACCOUNT`, `SNOWFLAKE_USER`, `SNOWFLAKE_PASSWORD`, `SNOWFLAKE_DATABASE`, `SNOWFLAKE_SCHEMA`, `SNOWFLAKE_WAREHOUSE`, optional `SNOWSQL_PATH`
- Kaggle: `KAGGLE_USERNAME`, `KAGGLE_KEY`, `KAGGLE_API_TOKEN`

## Project layout
- Extract: [extract](extract)
- Transform: [transform](transform)
- Load: [load/load_actual_data.py](load/load_actual_data.py)
- Orchestration: [dags/crypto_etl_dag.py](dags/crypto_etl_dag.py)
- Guides: [QUICKSTART.md](QUICKSTART.md), [AWS_DEPLOYMENT.md](AWS_DEPLOYMENT.md)

## Manual run (fallback)
```bash
# Extract
python extract/1_extract_kaggle.py
python extract/4_extract_top100_cryptos.py
python extract/5_extract_2025_historical.py
python extract/3_extract_scraping.py

# Transform
python transform/1_clean_historical.py
python transform/2_engineer_features.py
python transform/3_merge_datasets.py
python transform/4_export_analytics.py

# Load
python load/load_actual_data.py
```

## Snowflake table
`crypto_data`: date, crypto_id, price, market_cap, volume, timestamp, open, high, low, close.

## Notes
- Secrets stay out of git (`.env`, `.kaggle/` ignored).
- SnowSQL must be available (set `SNOWSQL_PATH` if not on PATH).
- Current run loads ~22,946 rows for 11 assets (2025 coverage) and verifies counts + sample rows.