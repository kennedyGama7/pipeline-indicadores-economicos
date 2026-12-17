"""
Pipeline ETL de indicadores econômicos do Brasil.

  E (extrair)     -> baixa IPCA, Selic e dólar da API do Banco Central
  T (transformar) -> limpa e calcula acumulados de 12 meses e juro real
  L (carregar)    -> grava num banco SQLite (sem duplicar)
  + relatório     -> gera relatorio/README.md e relatorio/grafico.png

Uso: python pipeline.py
"""
import logging
from pathlib import Path

import pandas as pd

from src import carregar, extrair, relatorio, transformar

BANCO = "dados/indicadores.db"

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")
log = logging.getLogger("pipeline")


def executar():
    Path("dados").mkdir(exist_ok=True)
    Path("relatorio").mkdir(exist_ok=True)

    # E + T
    partes = []
    for nome, codigo in extrair.SERIES.items():
        bruto = extrair.buscar_serie(codigo)
        df = transformar.para_dataframe(nome, bruto)
        log.info("%-6s %4d meses (%s a %s)", nome, len(df), df["data"].min().date(), df["data"].max().date())
        partes.append(df)
    longo = pd.concat(partes, ignore_index=True)

    # L
    total = carregar.salvar(longo, BANCO)
    log.info("%d registros gravados em %s", total, BANCO)

    # Relatório (lendo do banco, como faria qualquer outra aplicação)
    indicadores = transformar.montar_indicadores(carregar.ler(BANCO))
    indicadores.to_csv("dados/indicadores_mensais.csv")
    relatorio.gerar_grafico(indicadores, "relatorio/grafico.png")
    relatorio.gerar_markdown(indicadores, "relatorio/README.md")
    log.info("Relatório gerado em relatorio/README.md")


if __name__ == "__main__":
    executar()
