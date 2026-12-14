from pathlib import Path

import pandas as pd

df = pd.read_parquet("data/silver_tmp/observacoes.parquet")
linhas_bronze = len(df)

# 1. Colunas comuns a todas as séries
comuns = [
    "Fonte", "Métrica", "Periodicidade", "Território de referência",
    "Unidade de medida", "Data", "value",
]
extras = [c for c in df.columns if c not in comuns]

# 2. Descrição da série: junta as colunas que cada série preenche
df["serie"] = df[extras].apply(
    lambda r: " | ".join(r.dropna().astype(str)), axis=1
)

# 3. Nomes simples e tipos corretos
silver = df.rename(
    columns={
        "Fonte": "fonte",
        "Métrica": "metrica",
        "Periodicidade": "periodicidade",
        "Território de referência": "territorio",
        "Unidade de medida": "unidade_medida",
        "Data": "data",
        "value": "valor",
    }
)[["serie", "fonte", "metrica", "periodicidade", "territorio",
   "unidade_medida", "data", "valor"]]

silver["data"] = pd.to_datetime(silver["data"])
silver["valor"] = pd.to_numeric(silver["valor"], errors="coerce")

# 4. Qualidade: sem valores vazios e sem duplicados
silver = silver.dropna(subset=["valor"])
silver = silver.drop_duplicates(subset=["serie", "periodicidade", "data"])

Path("data/silver").mkdir(parents=True, exist_ok=True)
silver.to_parquet("data/silver/observacoes.parquet", index=False)

print(f"Bronze: {linhas_bronze} linhas -> Silver: {len(silver)} linhas")
print(silver.dtypes)
print(silver.head())