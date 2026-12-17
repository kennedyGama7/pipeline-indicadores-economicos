"""Testes da etapa T (transformar)."""
import pandas as pd
import pytest

from src.transformar import acumulado_12_meses, montar_indicadores, para_dataframe


def test_converte_texto_da_api_em_data_e_numero():
    df = para_dataframe("ipca", [{"data": "01/01/2015", "valor": "1.24"},
                                 {"data": "01/02/2015", "valor": "-0.23"}])
    assert df["data"].iloc[0] == pd.Timestamp("2015-01-01")
    assert df["valor"].tolist() == [1.24, -0.23]
    assert set(df["serie"]) == {"ipca"}


def test_valor_invalido_e_descartado():
    df = para_dataframe("ipca", [{"data": "01/01/2015", "valor": ""}, {"data": "01/02/2015", "valor": "0.5"}])
    assert len(df) == 1


def test_resposta_vazia_nao_quebra():
    assert para_dataframe("ipca", []).empty


def test_acumulado_usa_juros_compostos():
    # 1% ao mês por 12 meses = 12,68%, e não 12%
    resultado = acumulado_12_meses(pd.Series([1.0] * 12))
    assert resultado.iloc[-1] == pytest.approx(12.6825, abs=1e-3)
    assert resultado.iloc[:11].isna().all()  # antes de 12 meses não dá para calcular


def test_juro_real_desconta_a_inflacao():
    datas = pd.date_range("2020-01-01", periods=12, freq="MS")
    longo = pd.concat([
        pd.DataFrame({"data": datas, "serie": "ipca", "valor": 0.5}),
        pd.DataFrame({"data": datas, "serie": "selic", "valor": 1.0}),
        pd.DataFrame({"data": datas, "serie": "dolar", "valor": 5.0}),
    ])
    ind = montar_indicadores(longo)
    ultimo = ind.iloc[-1]
    esperado = ((1 + ultimo["selic_12m"] / 100) / (1 + ultimo["ipca_12m"] / 100) - 1) * 100
    assert ultimo["juro_real_12m"] == pytest.approx(esperado, abs=1e-3)
    assert ultimo["juro_real_12m"] > 0
