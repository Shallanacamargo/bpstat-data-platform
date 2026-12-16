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
python sql/run_sql.py sql/02_variacao_pib.sql
```
## Roadmap
Spark and Delta Lake on Databricks, Azure Data Lake, Terraform, CI/CD, Kimball model, Power BI
## Infrastructure as code
Terraform (azurerm) in `infra/` creates the Azure resource group, ADLS Gen2 storage with bronze/silver/gold containers and a Data Factory. Tested with plan, apply and destroy.