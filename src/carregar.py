"""L de ETL: grava os dados num banco SQLite (um arquivo .db, sem precisar de servidor)."""
import sqlite3

import pandas as pd

CRIAR_TABELA = """
CREATE TABLE IF NOT EXISTS indicadores (
    data   TEXT NOT NULL,     -- primeiro dia do mês (aaaa-mm-dd)
    serie  TEXT NOT NULL,     -- ipca, selic ou dolar
    valor  REAL NOT NULL,
    PRIMARY KEY (data, serie) -- impede linha repetida do mesmo mês e série
)
"""


def salvar(longo: pd.DataFrame, caminho_banco: str) -> int:
    """Insere ou atualiza (upsert) os registros. Rodar duas vezes NÃO duplica nada."""
    linhas = [(d.strftime("%Y-%m-%d"), s, float(v))
              for d, s, v in longo[["data", "serie", "valor"]].itertuples(index=False)]
    with sqlite3.connect(caminho_banco) as conexao:
        conexao.execute(CRIAR_TABELA)
        conexao.executemany(
            "INSERT INTO indicadores (data, serie, valor) VALUES (?, ?, ?) "
            "ON CONFLICT(data, serie) DO UPDATE SET valor = excluded.valor",
            linhas,
        )
    return len(linhas)


def ler(caminho_banco: str) -> pd.DataFrame:
    """Lê tudo de volta do banco no formato longo (data, serie, valor)."""
    with sqlite3.connect(caminho_banco) as conexao:
        df = pd.read_sql("SELECT data, serie, valor FROM indicadores ORDER BY data, serie", conexao)
    df["data"] = pd.to_datetime(df["data"])
    return df
