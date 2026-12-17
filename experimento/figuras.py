#!/usr/bin/env python3
"""Figuras do experimento, a partir dos arquivos gerados por avaliar_abcd.py.

    python figuras.py --saida saida

  diferencas.png          diferença de B, C e D para A, com IC95%
  matriz_A.png ... _D.png  matrizes de confusão das 13 classes
"""
import argparse
import csv
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap  # noqa: E402
from matplotlib.font_manager import fontManager  # noqa: E402

TINTA, SUAVE, GRADE, AZUL = "#1f1f1f", "#5f5f5f", "#dcdcdc", "#2370cd"
ESCALA = LinearSegmentedColormap.from_list("azul", ["#ffffff", "#9dc8f7", "#519ced", "#2370cd", "#0e3d7e"])
CLASSES = [("total_vendas_periodo", "Faturamento"), ("top_produtos", "Produtos mais vendidos"), ("ticket_medio", "Ticket médio"),
           ("comparacao_periodos", "Comparação"), ("vendas_por_categoria", "Por categoria"),
           ("desempenho_vendedor", "Vendedor"), ("top_clientes", "Principais clientes"),
           ("vendas_por_canal", "Por canal"), ("vendas_por_pagamento", "Por pagamento"),
           ("produtos_sem_saida", "Sem saída"), ("variacao_periodo", "Variação"),
           ("quantidade_vendas", "Quantidade"), ("fora_do_escopo", "Fora do escopo")]
DISPONIVEIS = {f.name for f in fontManager.ttflist}
FONTE = next(f for f in ("Arial", "Liberation Sans", "DejaVu Sans") if f in DISPONIVEIS)
NOMES = {"B": "B: sinônimos", "C": "C: fora do escopo", "D": "D: combinação"}
plt.rcParams.update({"font.family": FONTE, "font.size": 10, "text.color": TINTA,
                     "axes.labelcolor": TINTA, "xtick.color": SUAVE, "ytick.color": TINTA})


def num(x, sinal=False):
    x = 0.0 if abs(x) < 0.005 else x
    return (f"{x:+.2f}" if sinal and x else f"{x:.2f}").replace(".", ",").replace("-", "−")


def diferencas(comp, destino):
    medidas = list(dict.fromkeys(c["medida"] for c in comp))
    fig, eixos = plt.subplots(len(medidas), 1, figsize=(6.3, 1.25 * len(medidas) + 0.5), sharex=True)
    for ax, m in zip(np.atleast_1d(eixos), medidas, strict=True):
        for y, cfg in enumerate("DCB"):
            c = next(x for x in comp if x["medida"] == m and x["config"] == cfg)
            ax.plot([c["dif_inf"], c["dif_sup"]], [y, y], color=AZUL, lw=2, solid_capstyle="round")
            ax.plot(c["dif_A"], y, "o", color=AZUL, ms=7, mec="white", mew=1)
            ax.text(1.02, y, f"{num(c['dif_A'], True)} ({num(c['dif_inf'], True)} a {num(c['dif_sup'], True)})",
                    transform=ax.get_yaxis_transform(), va="center", fontsize=9)
        ax.axvline(0, color=SUAVE, lw=1)
        ax.set_yticks(range(3), [NOMES[k] for k in "DCB"])
        ax.set_ylim(-0.6, 2.6)
        ax.set_title(m, loc="left", fontsize=10, fontweight="bold")
        ax.grid(axis="x", color=GRADE, lw=0.6)
        ax.set_axisbelow(True)
        ax.tick_params(length=0)
        for s in ax.spines.values():
            s.set_visible(False)
        ax.xaxis.set_major_formatter(lambda v, _p: num(v, True) if abs(v) > 1e-9 else "0")
    ax.set_xlabel("Diferença em relação à configuração A (IC95%)", color=SUAVE)
    fig.tight_layout()
    fig.savefig(destino, dpi=220, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def matriz(registros, cfg, destino):
    pos = {k: i for i, (k, _) in enumerate(CLASSES)}
    m = np.zeros((13, 13), int)
    for r in registros:
        if r["config"] == cfg and r["classe"] in pos:
            m[pos[r["classe"]], pos[r["classe_prevista"]]] += 1
    tot = m.sum(1, keepdims=True)
    cor = np.divide(m, tot, out=np.zeros(m.shape), where=tot > 0)
    rot = [n for _, n in CLASSES]
    fig, ax = plt.subplots(figsize=(6.3, 5.9))
    ax.imshow(cor, cmap=ESCALA, vmin=0, vmax=1)
    for i in range(13):
        for j in range(13):
            if m[i, j]:
                ax.text(j, i, m[i, j], ha="center", va="center", fontsize=9, color="white" if cor[i, j] > 0.55 else TINTA)
    ax.set_xticks(range(13), rot, rotation=45, ha="right", rotation_mode="anchor", color=TINTA)
    ax.set_yticks(range(13), [f"{n} ({t})" for n, t in zip(rot, tot[:, 0], strict=True)])
    ax.set_xticks(np.arange(-0.5, 13), minor=True)
    ax.set_yticks(np.arange(-0.5, 13), minor=True)
    ax.grid(which="minor", color=GRADE, lw=0.6)
    ax.tick_params(which="both", length=0)
    ax.set_xlabel("Classe atribuída pelo sistema")
    ax.set_ylabel("Classe do gabarito (número de exemplos)")
    for s in ax.spines.values():
        s.set_visible(False)
    fig.tight_layout()
    fig.savefig(destino, dpi=220, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--saida", default=str(Path(__file__).resolve().parent / "saida"))
    d = Path(ap.parse_args().saida)
    diferencas(json.loads((d / "comparacao.json").read_text(encoding="utf-8")), d / "diferencas.png")
    with open(d / "registros_por_pergunta.csv", encoding="utf-8-sig", newline="") as f:
        regs = list(csv.DictReader(f))
    for c in "ABCD":
        matriz(regs, c, d / f"matriz_{c}.png")
    print("figuras em", d)


if __name__ == "__main__":
    main()
