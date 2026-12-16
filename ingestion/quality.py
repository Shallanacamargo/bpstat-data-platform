import sys
from pathlib import Path

import pandas as pd

SILVER = Path("data/silver/observacoes.parquet")
TOTAL_SERIES = 2

# Intervalo aceitável do valor, por unidade de medida (mínimo, máximo)
LIMITES = {
    "Percentagem": (-5, 25),
    "Milhões de euros": (0, 1_000_000),
}


def validar(df: pd.DataFrame) -> list[str]:
    """Devolve a lista de problemas encontrados. Lista vazia = dados bons."""
    problemas = []

    # 1. Completude: estão cá todas as séries e não há campos vazios
    if df["serie"].nunique() != TOTAL_SERIES:
        problemas.append(
            f"esperava {TOTAL_SERIES} séries, encontrei {df['serie'].nunique()}"
        )
    for coluna in ["serie", "unidade_medida", "data", "valor"]:
        vazios = int(df[coluna].isna().sum())
        if vazios:
            problemas.append(f"{vazios} vazios na coluna {coluna}")

    # 2. Unicidade: uma linha por série e por data
    duplicados = int(df.duplicated(subset=["serie", "periodicidade", "data"]).sum())
    if duplicados:
        problemas.append(f"{duplicados} linhas duplicadas")

    # 3. Atualidade: nenhuma data no futuro
    futuras = int((df["data"] > pd.Timestamp.today()).sum())
    if futuras:
        problemas.append(f"{futuras} datas no futuro")

    # 4. Validade: unidades conhecidas e valores dentro do intervalo
    desconhecidas = set(df["unidade_medida"].dropna()) - set(LIMITES)
    if desconhecidas:
        problemas.append(f"unidades desconhecidas: {sorted(desconhecidas)}")
    for unidade, (minimo, maximo) in LIMITES.items():
        valores = df.loc[df["unidade_medida"] == unidade, "valor"].dropna()
        fora = int((~valores.between(minimo, maximo)).sum())
        if fora:
            problemas.append(f"{fora} valores fora do intervalo em {unidade}")

    return problemas


if __name__ == "__main__":
    silver = pd.read_parquet(SILVER)
    erros = validar(silver)

    if erros:
        print("QUALIDADE: FALHOU")
        for erro in erros:
            print(" -", erro)
        sys.exit(1)

    print(f"QUALIDADE: OK ({len(silver)} linhas verificadas)")