# BPstat Data Platform

[![CI](https://github.com/Shallanacamargo/bpstat-data-platform/actions/workflows/ci.yml/badge.svg)](https://github.com/Shallanacamargo/bpstat-data-platform/actions/workflows/ci.yml)

Data engineering project using open data from Banco de Portugal (BPstat API).

## Architecture
BPstat API -> Bronze (raw JSON) -> Silver (clean Parquet) -> SQL analysis

## Stack
Python, pandas, DuckDB, SQL, Git

## What it does
- `ingestion/extract.py`: pulls raw series from the API into the Bronze layer (idempotent)
- `ingestion/to_table.py` and `to_silver.py`: flattens JSON-stat, types the data, removes duplicates
- `sql/`: analytical queries using CTEs and window functions (LAG, rolling average)

## How to run

```
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install duckdb pyjstat pandas pyarrow requests
python ingestion/extract.py
python ingestion/to_table.py
python ingestion/to_silver.py
python ingestion/quality.py
python sql/run_sql.py sql/02_variacao_pib.sql
```
## Data quality

`ingestion/quality.py` is a gate between Silver and Gold. It checks completeness, uniqueness, timeliness and validity, and exits with code 1 on failure so an orchestrator can stop the pipeline. Each rule has a unit test that breaks the data on purpose.

## Power BI report

![Power BI report](docs/powerbi.png)

`docs/bpstat.pbix` is built on the Gold star schema (`fact_observacao`, `dim_serie`, `dim_data`) exported to CSV. DAX measures pick the right aggregation for each series: sum for annual GDP, average for the monthly deposit rate. GDP growth is nominal, since the series is at current prices.

## Machine learning

`notebooks/03_ml_mlflow.ipynb` forecasts next month's deposit rate from the previous three months, with runs tracked in MLflow. The last 24 months are held out as a time-based test set.

| Model | MAE (percentage points) |
|---|---|
| Linear regression | 0.047 |
| Baseline (same as last month) | 0.074 |
| Random forest | 0.091 |

Linear regression cuts the error by about 36% against the baseline, while the random forest does worse than the baseline. Limitation: a single test window, one month ahead.

## Snowflake

`sql/snowflake_gold.sql` recreates the Gold star schema in Snowflake and computes GDP growth with `LAG` and `QUALIFY`. The 2025 result (5.97%) matches the Power BI report. The warehouse is `XSMALL` and suspends after 60 seconds idle to control cost.

## Infrastructure as code
Terraform (azurerm) in `infra/` creates the Azure resource group, ADLS Gen2 storage with bronze/silver/gold containers and a Data Factory. Tested with plan, apply and destroy.