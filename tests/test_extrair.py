"""Testes da etapa E (extrair), com a API simulada."""
import pytest
import requests

from src import extrair


class RespostaFalsa:
    def __init__(self, dados):
        self.dados = dados

    def raise_for_status(self):
        pass

    def json(self):
        return self.dados


def test_devolve_os_dados_da_api(monkeypatch):
    monkeypatch.setattr(requests, "get", lambda *a, **k: RespostaFalsa([{"data": "01/01/2024", "valor": "0.42"}]))
    assert extrair.buscar_serie(433) == [{"data": "01/01/2024", "valor": "0.42"}]


def test_tenta_de_novo_quando_a_api_falha(monkeypatch):
    chamadas = []

    def get_instavel(*args, **kwargs):
        chamadas.append(1)
        if len(chamadas) < 3:
            raise requests.ConnectionError("API fora do ar")
        return RespostaFalsa([])

    monkeypatch.setattr(requests, "get", get_instavel)
    monkeypatch.setattr(extrair.time, "sleep", lambda s: None)  # não esperar de verdade no teste
    extrair.buscar_serie(433)
    assert len(chamadas) == 3


def test_desiste_depois_de_todas_as_tentativas(monkeypatch):
    def get_quebrado(*args, **kwargs):
        raise requests.ConnectionError("API fora do ar")

    monkeypatch.setattr(requests, "get", get_quebrado)
    monkeypatch.setattr(extrair.time, "sleep", lambda s: None)
    with pytest.raises(requests.ConnectionError):
        extrair.buscar_serie(433, tentativas=2)
