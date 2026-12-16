"""Detecção explícita de perguntas fora do escopo (configurações C e D do TC).

Classificador linear sobre as palavras e os trechos de palavras da pergunta
(TF-IDF + regressão logística). Não escolhe intenção e não toca em SQL: só
responde se o pedido está fora do que as doze intenções atendem. Os pesos ficam
em detector_escopo.json, gerado por experimento/ajustar_detector.py; aqui só há
a conta, em Python puro, para a API não depender do scikit-learn.
"""

from __future__ import annotations

import json
import math
import re
import unicodedata
from collections import Counter
from pathlib import Path

ARQUIVO = Path(__file__).with_name("detector_escopo.json")
_PALAVRA = re.compile(r"\b\w\w+\b")


def _limpo(texto: str) -> str:
    nfkd = unicodedata.normalize("NFKD", texto.lower())
    return "".join(c for c in nfkd if not unicodedata.combining(c))


def _palavras(texto: str) -> list[str]:
    p = _PALAVRA.findall(_limpo(texto))
    return p + [f"{a} {b}" for a, b in zip(p, p[1:])]


def _trechos(texto: str) -> list[str]:
    """Sequências de 3 a 5 caracteres dentro de cada palavra, com as bordas."""
    out = []
    for w in _limpo(texto).split():
        w = f" {w} "
        for n in (3, 4, 5):
            out.append(w[:n])
            if len(w) <= n:
                break  # palavra curta conta uma vez só
            out += [w[i:i + n] for i in range(1, len(w) - n + 1)]
    return out


class DetectorForaEscopo:
    def __init__(self, pacote: dict):
        self.corte = pacote["corte"]
        self.vies = pacote["vies"]
        self.blocos = [(_palavras, pacote["palavras"]), (_trechos, pacote["trechos"])]
        self.metadados = pacote.get("metadados", {})

    @classmethod
    def carregar(cls, caminho: Path = ARQUIVO) -> DetectorForaEscopo:
        with open(caminho, encoding="utf-8") as f:
            return cls(json.load(f))

    def probabilidade(self, texto: str) -> float:
        z = self.vies
        for extrair, tabela in self.blocos:
            termos = {t: (1 + math.log(n)) * tabela[t][0]
                      for t, n in Counter(extrair(texto)).items() if t in tabela}
            norma = math.sqrt(sum(v * v for v in termos.values()))
            if norma:
                z += sum(v * tabela[t][1] for t, v in termos.items()) / norma
        return 1 / (1 + math.exp(-z))

    def fora_do_escopo(self, texto: str) -> bool:
        return self.probabilidade(texto) >= self.corte
