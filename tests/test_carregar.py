"""Testes da etapa L (carregar no SQLite)."""
import pandas as pd

from src.carregar import ler, salvar


def tabela(valor):
    return pd.DataFrame({"data": pd.to_datetime(["2024-01-01", "2024-02-01"]),
                         "serie": ["ipca", "ipca"], "valor": [valor, 0.8]})


def test_rodar_duas_vezes_nao_duplica(tmp_path):
    banco = str(tmp_path / "teste.db")
    salvar(tabela(0.4), banco)
    salvar(tabela(0.4), banco)
    assert len(ler(banco)) == 2


def test_valor_revisado_e_atualizado(tmp_path):
    # O Banco Central às vezes revisa um número já publicado: o banco precisa atualizar
    banco = str(tmp_path / "teste.db")
    salvar(tabela(0.4), banco)
    salvar(tabela(0.42), banco)
    assert ler(banco)["valor"].iloc[0] == 0.42
