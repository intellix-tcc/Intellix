"""As configurações A, B, C e D do experimento diferem só nas duas intervenções."""
import pytest

pytest.importorskip("torch")

from app.nlu.adaptador_modelo import ModeloTreinadoNLU
from app.nlu.detector_escopo import DetectorForaEscopo


def _nlu(monkeypatch, sinonimos, fora):
    monkeypatch.setenv("NLU_SINONIMOS", sinonimos)
    monkeypatch.setenv("NLU_FORA_ESCOPO", fora)
    return ModeloTreinadoNLU()


def test_padrao_e_o_da_producao(monkeypatch):
    monkeypatch.delenv("NLU_SINONIMOS", raising=False)
    monkeypatch.delenv("NLU_FORA_ESCOPO", raising=False)
    nlu = ModeloTreinadoNLU()
    assert nlu.usar_sinonimos is True
    assert nlu.detector is None


def test_sinonimos_desligados_devolvem_a_intencao_da_rede(monkeypatch):
    frase = "qual meio de pagamento apareceu mais em 2025"
    assert _nlu(monkeypatch, "1", "0").parse(frase).intencao == "vendas_por_pagamento"
    sem = _nlu(monkeypatch, "0", "0")
    assert sem.parse(frase).intencao == sem._modelo.prever(frase)["intencao"]


def test_detector_veta_antes_dos_sinonimos(monkeypatch):
    frase = "Qual categoria mais dá lucro nas vendas?"
    assert _nlu(monkeypatch, "1", "0").parse(frase).intencao == "vendas_por_categoria"
    vetada = _nlu(monkeypatch, "1", "1").parse(frase)
    assert vetada.intencao is None
    assert vetada.confianca == 0.0


def test_detector_nao_veta_pergunta_comum():
    d = DetectorForaEscopo.carregar()
    assert not d.fora_do_escopo("quanto vendi em março de 2025")
    assert d.fora_do_escopo("qual é a margem de lucro da loja?")
