import pandas as pd

from ingestion.quality import validar


def criar_silver() -> pd.DataFrame:
    """Silver pequena e correta: uma linha de cada série."""
    return pd.DataFrame(
        {
            "serie": ["PIB", "Taxa"],
            "periodicidade": ["Anual", "Mensal"],
            "unidade_medida": ["Milhões de euros", "Percentagem"],
            "data": pd.to_datetime(["2023-12-31", "2024-01-31"]),
            "valor": [270000.0, 2.6],
        }
    )


def test_dados_bons_passam():
    assert validar(criar_silver()) == []


def test_apanha_serie_em_falta():
    assert validar(criar_silver().head(1)) == ["esperava 2 séries, encontrei 1"]


def test_apanha_valor_vazio():
    df = criar_silver()
    df.loc[0, "valor"] = None
    assert validar(df) == ["1 vazios na coluna valor"]


def test_apanha_duplicados():
    df = criar_silver()
    df = pd.concat([df, df.head(1)])
    assert validar(df) == ["1 linhas duplicadas"]


def test_apanha_data_no_futuro():
    df = criar_silver()
    df.loc[0, "data"] = pd.Timestamp("2999-12-31")
    assert validar(df) == ["1 datas no futuro"]


def test_apanha_taxa_impossivel():
    df = criar_silver()
    df.loc[1, "valor"] = 260.0
    assert validar(df) == ["1 valores fora do intervalo em Percentagem"]


def test_apanha_unidade_desconhecida():
    df = criar_silver()
    df.loc[1, "unidade_medida"] = "Dólares"
    assert validar(df) == ["unidades desconhecidas: ['Dólares']"]