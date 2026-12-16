from pathlib import Path

import pandas as pd

ORIGEM = Path("data/silver_tmp/observacoes.parquet")
DESTINO = Path("data/silver/observacoes.parquet")

# Colunas comuns a todas as séries e o nome simples de cada uma
NOMES = {
    "Fonte": "fonte",
    "Métrica": "metrica",
    "Periodicidade": "periodicidade",
    "Território de referência": "territorio",
    "Unidade de medida": "unidade_medida",
    "Data": "data",
    "value": "valor",
}


def transformar(df: pd.DataFrame) -> pd.DataFrame:
    """Recebe a tabela Bronze e devolve a tabela Silver limpa."""
    df = df.copy()

    # 1. Descrição da série: junta as colunas que cada série preenche
    extras = [c for c in df.columns if c not in NOMES]
    df["serie"] = df[extras].apply(
        lambda r: " | ".join(r.dropna().astype(str)), axis=1
    )

    # 2. Nomes simples e tipos corretos
    silver = df.rename(columns=NOMES)[["serie", *NOMES.values()]]
    silver["data"] = pd.to_datetime(silver["data"])
    silver["valor"] = pd.to_numeric(silver["valor"], errors="coerce")

    # 3. Qualidade: sem valores vazios e sem duplicados
    silver = silver.dropna(subset=["valor"])
    return silver.drop_duplicates(subset=["serie", "periodicidade", "data"])


if __name__ == "__main__":
    bronze = pd.read_parquet(ORIGEM)
    silver = transformar(bronze)

    DESTINO.parent.mkdir(parents=True, exist_ok=True)
    silver.to_parquet(DESTINO, index=False)

    print(f"Bronze: {len(bronze)} linhas -> Silver: {len(silver)} linhas")