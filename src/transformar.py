"""T de ETL: limpa os dados crus e calcula novos indicadores."""
import pandas as pd


def para_dataframe(nome: str, registros: list[dict]) -> pd.DataFrame:
    """Converte a resposta da API numa tabela com tipos corretos.

    A API devolve data como texto "dd/mm/aaaa" e valor como texto "1.24".
    """
    df = pd.DataFrame(registros)
    if df.empty:
        return pd.DataFrame(columns=["data", "serie", "valor"])
    df["data"] = pd.to_datetime(df["data"], format="%d/%m/%Y")
    df["valor"] = pd.to_numeric(df["valor"], errors="coerce")
    df["serie"] = nome
    return df.dropna(subset=["valor"])[["data", "serie", "valor"]]


def acumulado_12_meses(taxas_mensais: pd.Series) -> pd.Series:
    """Juros compostos: transforma taxas mensais (%) no acumulado dos últimos 12 meses (%).

    Ex.: 1% ao mês por 12 meses NÃO é 12%, é (1,01^12 - 1) = 12,68%.
    """
    fator = (1 + taxas_mensais / 100).rolling(12).apply(lambda x: x.prod(), raw=True)
    return (fator - 1) * 100


def montar_indicadores(longo: pd.DataFrame) -> pd.DataFrame:
    """Tabela larga (uma linha por mês) com os indicadores calculados."""
    largo = longo.pivot_table(index="data", columns="serie", values="valor").sort_index()
    largo["ipca_12m"] = acumulado_12_meses(largo["ipca"])
    largo["selic_12m"] = acumulado_12_meses(largo["selic"])
    # Juro real: quanto a Selic rendeu ACIMA da inflação (fórmula de Fisher)
    largo["juro_real_12m"] = ((1 + largo["selic_12m"] / 100) / (1 + largo["ipca_12m"] / 100) - 1) * 100
    return largo.round(4)
