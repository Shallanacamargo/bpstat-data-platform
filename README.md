# BPstat Data Platform

[![CI](https://github.com/Shallanacamargo/bpstat-data-platform/actions/workflows/ci.yml/badge.svg)](https://github.com/Shallanacamargo/bpstat-data-platform/actions/workflows/ci.yml)

End-to-end data platform built on open data from Banco de Portugal (BPstat API): ingestion, Medallion layers, a Kimball star schema, data quality, BI and machine learning.

It follows two series: Portugal's annual nominal GDP and the monthly interest rate on new deposits of up to one year.

![Power BI report](docs/powerbi.png)

## Architecture

```mermaid
flowchart LR
    API[BPstat API] --> PY[Python ingestion]
    API --> ADF[Azure Data Factory]
    ADF --> LAKE[(ADLS Gen2 Bronze)]
    PY --> BRONZE[Bronze raw JSON]
    BRONZE --> SILVER[Silver clean Parquet]
    SILVER --> DQ{Quality gate}
    SILVER --> DUCK[DuckDB SQL]
    DQ --> DBX[Databricks Delta]
    DBX --> GOLD[Gold star schema]
    GOLD --> PBI[Power BI]
    GOLD --> ML[MLflow forecast]
    GOLD --> SNOW[Snowflake]
```

## Tools and why

| Tool | Used for | Why |
|---|---|---|
| Python, pandas | API ingestion, Silver cleaning | Simple and enough for small volumes |
| DuckDB | SQL directly on Parquet | Analytical SQL with no server to manage |
| Databricks, Spark, Delta Lake | Silver and Gold tables | Scales out, with ACID tables and time travel |
| Azure Data Factory, ADLS Gen2 | Scheduled cloud ingestion to Bronze | Managed orchestration, one parameterised pipeline for all series |
| Terraform | Azure infrastructure | Reproducible environments, reviewed as code |
| GitHub Actions | ruff, pytest, terraform validate | Every push is checked on a clean machine |
| Power BI | Report on the Gold layer | Star schemas are its natural model |
| MLflow | Experiment tracking | Compares models and keeps runs reproducible |
| Snowflake | Gold star schema | Separates storage from compute |

## Data model

Star schema with one row per series per date: `fact_observacao`, `dim_serie` and `dim_data`. The design and the comparison with Inmon and Data Vault are in [docs/modelacao.md](docs/modelacao.md).

## Data quality

`ingestion/quality.py` is a gate between Silver and Gold. It checks completeness, uniqueness, timeliness and validity, and exits with code 1 on failure so an orchestrator can stop the pipeline. Each rule has a unit test that breaks the data on purpose.

## Results

**GDP:** nominal growth was 5.97% in 2025. Power BI (DAX) and Snowflake (SQL) give the same figure.

**Deposit rate forecast:** next month's rate from the previous three months, tested on the last 24 months.

| Model | MAE (percentage points) |
|---|---|
| Linear regression | 0.047 |
| Baseline (same as last month) | 0.074 |
| Random forest | 0.091 |

Linear regression cuts the error by about 36% against the baseline. The random forest does worse than the baseline, so the simpler model is the better choice here.

## How to run

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install duckdb pyjstat requests -r requirements-dev.txt
python ingestion/extract.py
python ingestion/to_table.py
python ingestion/to_silver.py
python ingestion/quality.py
python sql/run_sql.py sql/02_variacao_pib.sql
```

Run the checks:

```powershell
ruff check .
pytest
```

## Repository

| Folder | Content |
|---|---|
| `ingestion/` | API extraction, Silver transformation, quality gate |
| `sql/` | DuckDB queries and the Snowflake script |
| `notebooks/` | Spark and Delta, Gold layer, MLflow |
| `infra/` | Terraform for the resource group, data lake and Data Factory |
| `factory/`, `pipeline/`, `dataset/`, `linkedService/`, `trigger/` | Data Factory definitions |
| `tests/` | Unit tests |
| `docs/` | Data model notes and the Power BI report |

## Known limitations

- The local, Azure and Databricks parts are not yet chained by one orchestrator. Moving Silver to Databricks and Gold to Power BI and Snowflake is a manual step.
- The quality gate is run by hand and is not yet called by Data Factory.
- CI validates Terraform but does not deploy. Plan, apply and destroy were tested manually.
- GDP growth is nominal, so it includes inflation.
- The forecast has a single test window and looks one month ahead.
- Azure resources are temporary. Their definitions are kept in this repository.