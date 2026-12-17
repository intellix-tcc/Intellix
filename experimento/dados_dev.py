"""Conjunto de desenvolvimento do detector de fora do escopo.

Reúne só perguntas ANTERIORES à coleta de dezembro de 2026. Nenhuma pergunta
do teste final entra aqui: `auditar()` em avaliar_abcd.py confere isso.
"""
import json
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
for p in (RAIZ, RAIZ / "backend", RAIZ / "scripts", RAIZ / "ia training", RAIZ / "database"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

FORA = {"fora_de_escopo", "nao_se_encaixa", "recusa", None}


def _jsonl(caminho):
    with open(caminho, encoding="utf-8") as f:
        return [json.loads(x) for x in f if x.strip()]


def carregar():
    """Lista de (texto, 1 se fora do escopo, origem)."""
    from avaliar_100_perguntas import (
        ARQ_PERGUNTAS,
        FORA_DE_ESCOPO,
        PARAM_FALTANDO,
        ler_perguntas,
    )
    from medir_confianca import FORA_EXTRA, VALIDAS_SEM_PALAVRA_CHAVE

    d = [(q["pergunta"], int(q["intencao"] in FORA), "externas_148")
         for q in _jsonl(RAIZ / "docs" / "perguntas_ineditas_externas.jsonl")]
    for q in ler_perguntas(ARQ_PERGUNTAS):
        if q["categoria"] != PARAM_FALTANDO:
            d.append((q["pergunta"], int(q["categoria"] == FORA_DE_ESCOPO), "validacao_100"))
    d += [(q["texto"], 0, "manual_120") for q in _jsonl(RAIZ / "ia training" / "teste_manual.jsonl")]
    for arq in ("perguntas_ineditas.jsonl", "perguntas_ineditas_representativo.jsonl"):
        for q in _jsonl(RAIZ / "docs" / arq):
            d.append((q["pergunta"], int(q["check"] in ("recusa", "nao_responder") or q["intencao"] in FORA), arq))
    d += [(t, 1, "fora_extra") for t in FORA_EXTRA]
    d += [(t, 0, "validas_sem_palavra") for t in VALIDAS_SEM_PALAVRA_CHAVE]
    vistos, unicos = set(), []
    for t, y, o in d:
        k = " ".join(t.lower().split())
        if k not in vistos:
            vistos.add(k)
            unicos.append((t, y, o))
    return unicos


if __name__ == "__main__":
    from collections import Counter
    print(Counter((o, y) for _, y, o in carregar()))
