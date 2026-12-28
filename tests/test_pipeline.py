import pandas as pd
import pytest

from pipeline import transform, validate

RAW = [
    {"dataHoraCotacao": "2026-12-01 13:06:00.000",
     "cotacaoCompra": 5.40, "cotacaoVenda": 5.41},
    {"dataHoraCotacao": "2026-12-02 13:06:00.000",
     "cotacaoCompra": 5.42, "cotacaoVenda": 5.43},
    {"dataHoraCotacao": "2026-12-02 10:00:00.000",
     "cotacaoCompra": 5.42, "cotacaoVenda": 5.43},
]


def test_transform_remove_datas_duplicadas():
    df = transform.fn(RAW)
    assert len(df) == 2
    assert list(df.columns) == ["data", "compra", "venda"]


def test_validate_aceita_dados_validos():
    df = transform.fn(RAW)
    assert len(validate.fn(df)) == 2


def test_validate_rejeita_venda_menor_que_compra():
    df = pd.DataFrame(
        {"data": ["2026-12-01"], "compra": [5.50], "venda": [5.40]}
    )
    with pytest.raises(AssertionError):
        validate.fn(df)