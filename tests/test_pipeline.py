import pandas as pd
import pytest

from pipeline import transform, validate

RAW = [
    {"dataHoraCotacao": "2026-12-01 10:05:00.000", "tipoBoletim": "Abertura",
     "cotacaoCompra": 6.10, "cotacaoVenda": 6.11},
    {"dataHoraCotacao": "2026-12-01 13:06:00.000", "tipoBoletim": "Fechamento",
     "cotacaoCompra": 6.20, "cotacaoVenda": 6.21},
    {"dataHoraCotacao": "2026-12-02 10:05:00.000", "tipoBoletim": "Abertura",
     "cotacaoCompra": 6.15, "cotacaoVenda": 6.16},
    {"dataHoraCotacao": "2026-12-02 13:06:00.000", "tipoBoletim": "Fechamento",
     "cotacaoCompra": 6.25, "cotacaoVenda": 6.26},
]


def test_transform_mantem_so_o_fechamento():
    df = transform.fn(RAW, "EUR")
    assert len(df) == 2
    assert list(df.columns) == ["moeda", "data", "compra", "venda"]
    assert (df["moeda"] == "EUR").all()
    assert df["venda"].tolist() == [6.21, 6.26]


def test_validate_aceita_dados_validos():
    df = transform.fn(RAW, "EUR")
    assert len(validate.fn(df)) == 2


def test_validate_rejeita_venda_menor_que_compra():
    df = pd.DataFrame(
        {"moeda": ["EUR"], "data": ["2026-12-01"],
         "compra": [6.30], "venda": [6.20]}
    )
    with pytest.raises(AssertionError):
        validate.fn(df)


def test_validate_rejeita_moeda_e_data_duplicadas():
    df = pd.DataFrame(
        {"moeda": ["EUR", "EUR"], "data": ["2026-12-01", "2026-12-01"],
         "compra": [6.20, 6.20], "venda": [6.21, 6.21]}
    )
    with pytest.raises(AssertionError):
        validate.fn(df)