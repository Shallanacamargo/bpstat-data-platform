# Data model (Gold layer)

Star schema following Kimball's dimensional modeling.

**Grain:** one row per series per date.

```mermaid
erDiagram
    dim_serie ||--o{ fact_observacao : serie_key
    dim_data ||--o{ fact_observacao : data_key
```

| Table | Role | Key columns |
|---|---|---|
| fact_observacao | Measurements | serie_key, data_key, valor |
| dim_serie | What is measured | serie_key, nome_curto, unidade_medida, periodicidade |
| dim_data | When | data_key, ano, trimestre, mes |

## Why Kimball

| Approach | Idea | When it fits |
|---|---|---|
| Kimball | Star schemas built per business area, bottom-up | Fast delivery for BI, small to mid-size teams |
| Inmon | Central normalized warehouse first, data marts after | Large organizations needing one integrated source of truth |
| Data Vault | Hubs, links and satellites with full history | Many sources, frequent changes, strict auditing |

This project has few sources and a BI focus, so a star schema is the simplest model that answers the questions well.

## Data quality check

fact_observacao has the same number of rows as the Silver table (359), so the join does not duplicate or drop data.