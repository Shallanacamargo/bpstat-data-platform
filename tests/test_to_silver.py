import pandas as pd

from ingestion.to_silver import transformar


def criar_bronze() -> pd.DataFrame:
    """Tabela pequena e inventada: 1 linha boa, 1 duplicada e 1 sem valor."""
    return pd.DataFrame(
        {
            "Fonte": ["BdP", "BdP", "BdP"],
            "Métrica": ["Valor", "Valor", "Valor"],
            "Periodicidade": ["Anual", "Anual", "Anual"],
            "Território de referência": ["Portugal", "Portugal", "Portugal"],
            "Unidade de medida": ["Euro", "Euro", "Euro"],
            "Data": ["2023-12-31", "2023-12-31", "2024-12-31"],
            "Indicador": ["PIB", "PIB", "PIB"],
            "Prazo": [None, None, None],
            "value": [100.0, 100.0, None],
        }
    )


def test_remove_duplicados_e_vazios():
    silver = transformar(criar_bronze())
    assert len(silver) == 1
    assert silver["valor"].tolist() == [100.0]


def test_colunas_da_silver():
    silver = transformar(criar_bronze())
    assert silver.columns.tolist() == [
        "serie", "fonte", "metrica", "periodicidade",
        "territorio", "unidade_medida", "data", "valor",
    ]


def test_tipos_corretos():
    silver = transformar(criar_bronze())
    assert pd.api.types.is_datetime64_any_dtype(silver["data"])
    assert pd.api.types.is_float_dtype(silver["valor"])


def test_serie_ignora_colunas_vazias():
    silver = transformar(criar_bronze())
    assert silver["serie"].iloc[0] == "PIB"