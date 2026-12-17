"""Teste de ponta a ponta: roda o pipeline inteiro com a API simulada."""
import pandas as pd

import pipeline
from src import extrair


def api_falsa(codigo, data_inicial="01/01/2015", tentativas=3):
    meses = pd.date_range("2020-01-01", periods=30, freq="MS")
    valor = {433: "0.40", 4390: "0.80", 3698: "5.10"}[codigo]
    return [{"data": m.strftime("%d/%m/%Y"), "valor": valor} for m in meses]


def test_pipeline_gera_banco_csv_grafico_e_relatorio(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(extrair, "buscar_serie", api_falsa)

    pipeline.executar()

    assert (tmp_path / "dados" / "indicadores.db").exists()
    assert (tmp_path / "dados" / "indicadores_mensais.csv").exists()
    assert (tmp_path / "relatorio" / "grafico.png").exists()
    texto = (tmp_path / "relatorio" / "README.md").read_text(encoding="utf-8")
    assert "Inflação (IPCA) em 12 meses" in texto
