"""E de ETL: busca as séries na API pública do Banco Central (SGS)."""
import logging
import time

import requests

log = logging.getLogger(__name__)

URL_SGS = "https://api.bcb.gov.br/dados/serie/bcdata.sgs.{codigo}/dados"

# Séries mensais usadas no projeto (código no SGS do Banco Central)
SERIES = {
    "ipca": 433,    # IPCA: inflação do mês (% a.m.)
    "selic": 4390,  # Selic acumulada no mês (% a.m.)
    "dolar": 3698,  # Dólar PTAX venda: média do mês (R$ por US$)
}


def buscar_serie(codigo: int, data_inicial: str = "01/01/2015", tentativas: int = 3) -> list[dict]:
    """Baixa uma série e devolve a lista crua: [{"data": "01/01/2015", "valor": "1.24"}, ...].

    Tenta de novo algumas vezes se a API falhar (ela às vezes fica instável).
    """
    params = {"formato": "json", "dataInicial": data_inicial}
    for tentativa in range(1, tentativas + 1):
        try:
            resposta = requests.get(URL_SGS.format(codigo=codigo), params=params, timeout=30)
            resposta.raise_for_status()
            return resposta.json()
        except requests.RequestException as erro:
            log.warning("Série %s, tentativa %s/%s falhou: %s", codigo, tentativa, tentativas, erro)
            if tentativa == tentativas:
                raise
            time.sleep(2 * tentativa)  # espera um pouco mais a cada tentativa
    return []
