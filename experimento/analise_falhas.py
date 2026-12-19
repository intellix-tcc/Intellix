#!/usr/bin/env python3
"""Levantamentos da seção 5.10.6 do TC (análise das falhas e discussão).

Análise posterior à execução, de caráter exploratório: não altera o gabarito,
as configurações nem o resultado da hipótese. Só lê arquivos já versionados:

  dados/gabarito.jsonl                 gabarito congelado (SHA-256 em dados/CONGELADO.json)
  saida/registros_por_pergunta.csv     saída de avaliar_abcd.py
  ../backend/app/nlu/detector_escopo.json   pesos do detector usados em C e D
  dados_dev.py                         as 437 perguntas de desenvolvimento do detector

    python experimento/analise_falhas.py            # grava saida/analise_falhas.md

Não precisa de banco de dados. Usa numpy; o scikit-learn é opcional e só
reproduz a validação cruzada da representação "texto" de comparar_detectores.py.
"""
import csv
import json
import re
import statistics
import sys
import types
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parent
sys.path[:0] = [str(AQUI), str(RAIZ / "backend")]

try:  # dados_dev importa módulos que importam o PyTorch, mas só usa listas de frases
    import torch  # noqa: F401
except ImportError:
    _t = types.ModuleType("torch")
    _t.nn = types.ModuleType("torch.nn")
    _t.nn.Module = object
    _t.Tensor = type("Tensor", (), {})
    sys.modules["torch"], sys.modules["torch.nn"] = _t, _t.nn

from app.nlu.detector_escopo import ARQUIVO, DetectorForaEscopo  # noqa: E402
from dados_dev import carregar  # noqa: E402

INTENCOES = ["total_vendas_periodo", "top_produtos", "ticket_medio", "comparacao_periodos",
             "vendas_por_categoria", "desempenho_vendedor", "top_clientes", "vendas_por_canal",
             "vendas_por_pagamento", "produtos_sem_saida", "variacao_periodo", "quantidade_vendas"]
FORA = "fora_do_escopo"
CERTOS = {"resposta_correta", "recusa_adequada", "esclarecimento_pertinente"}
AGRUPA = {"vendas_por_canal": "canal", "vendas_por_pagamento": "forma_pagamento",
          "vendas_por_categoria": "categoria", "top_produtos": "produto", "top_clientes": "cliente"}


def chave(t):
    s = "".join(c for c in unicodedata.normalize("NFKD", str(t).lower()) if not unicodedata.combining(c))
    return " ".join(re.findall(r"[a-z0-9]+", s))


def tem(texto, palavra):
    return palavra in chave(texto).split()


def pct(a, b):
    return f"{a}/{b} ({100 * a / b:.1f}%)".replace(".", ",") if b else "—"


def d3(x):
    return f"{x:.3f}".replace(".", ",")


def n3(x):
    return f"{x:+.3f}".replace(".", ",") if x < 0 or x > 0 else "0,000"


def por_cento(k, total=10000):
    return f"{100 * k / total:.1f}%".replace(".", ",")


def f1_macro(m):
    """F1 macro nas 13 classes, como em avaliar_abcd.f1_macro: classe sem exemplo nem previsão fica de fora."""
    tp, real, prev = np.diagonal(m, axis1=-2, axis2=-1), m.sum(-1), m.sum(-2)
    with np.errstate(all="ignore"):
        return np.nanmean(2 * tp / (real + prev), axis=-1)


def main():
    gab = {q["id"]: q for q in map(json.loads, open(AQUI / "dados" / "gabarito.jsonl", encoding="utf-8"))}
    R = defaultdict(dict)
    with open(AQUI / "saida" / "registros_por_pergunta.csv", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            R[r["config"]][r["id"]] = r
    A, B, D = R["A"], R["B"], R["D"]
    det = DetectorForaEscopo.carregar()
    prob = {i: det.probabilidade(q["pergunta"]) for i, q in gab.items()}
    marcada = {i: p >= det.corte for i, p in prob.items()}
    val = [i for i, q in gab.items() if q["classe"] in INTENCOES]
    fora = [i for i, q in gab.items() if q["classe"] == FORA]
    L = ["# Análise das falhas (seção 5.10.6)", "",
         "Análise exploratória, feita depois da execução. Não altera o gabarito, as configurações nem o resultado da hipótese.",
         f"Fontes: gabarito.jsonl ({len(gab)} perguntas), registros_por_pergunta.csv e detector_escopo.json.", ""]

    # 1. Onde D ganha e perde decisões ---------------------------------------
    ganho, perda = Counter(), Counter()
    for i, q in gab.items():
        a, d = A[i]["resultado"] in CERTOS, D[i]["resultado"] in CERTOS
        ganho[q["categoria"]] += d and not a
        perda[q["categoria"]] += a and not d
    aut = defaultdict(lambda: [0, 0])
    for i, q in gab.items():
        aut[q["autor"]][0] += A[i]["resultado"] in CERTOS
        aut[q["autor"]][1] += D[i]["resultado"] in CERTOS
    por_autor = Counter("D>A" if d > a else "D<A" if d < a else "D=A" for a, d in aut.values())
    L += ["## 1. Decisões que mudam de A para D", "",
          "| Categoria do gabarito | D acerta e A erra | A acerta e D erra |", "|---|---:|---:|"]
    L += [f"| {c} | {ganho[c]} | {perda[c]} |" for c in ("respondivel", "fora_do_escopo", "ambigua", "incompleta")]
    L += [f"| Total | {sum(ganho.values())} | {sum(perda.values())} |", "",
          f"Autores: D decide melhor que A para {por_autor['D>A']}, igual para {por_autor['D=A']} e pior para {por_autor['D<A']} dos {len(aut)}.", ""]

    # 2. Sensibilidade à regra de pontuação ----------------------------------
    autores = sorted(aut)
    ia = {a: k for k, a in enumerate(autores)}
    rng = np.random.default_rng(42)  # mesmo sorteio de avaliar_abcd.comparar
    w = rng.multinomial(len(autores), np.full(len(autores), 1 / len(autores)), size=10000).astype(float)

    def bootstrap(certo, incluir=lambda q: True):
        t = {}
        for c, reg in (("A", A), ("D", D)):
            v = np.zeros((len(autores), 2))
            for i, q in gab.items():
                if incluir(q):
                    v[ia[q["autor"]]] += (certo(q, reg[i]), 1)
            t[c] = v
        rep = {c: (w @ t[c][:, 0]) / (w @ t[c][:, 1]) for c in t}
        lo, hi = np.percentile(rep["D"] - rep["A"], [2.5, 97.5])
        a, d = (t[c].sum(0) for c in "AD")
        return f"{pct(int(a[0]), int(a[1]))} | {pct(int(d[0]), int(d[1]))} | {n3(d[0] / d[1] - a[0] / a[1])} | {n3(lo)} a {n3(hi)}"

    esclarecer_recusada = {c: sum(gab[i]["acao"] == "esclarecer" and reg[i]["resultado"] == "recusa_adequada" for i in gab)
                           for c, reg in (("A", A), ("D", D))}
    L += ["## 2. Acerto global das decisões: sensibilidade à regra de pontuação", "",
          "Bootstrap pareado por autor, 10.000 repetições, semente 42 (o mesmo de avaliar_abcd.py).", "",
          "| Variante | A | D | Diferença | IC95% da diferença |", "|---|---|---|---:|---:|",
          "| Regra usada no experimento (reprodução da Tabela 13) | " + bootstrap(lambda q, r: r["resultado"] in CERTOS) + " |",
          "| Pedido de reformulação em pergunta ambígua ou incompleta conta como erro | "
          + bootstrap(lambda q, r: r["resultado"] in CERTOS and not (q["acao"] == "esclarecer" and r["resultado"] == "recusa_adequada")) + " |",
          "| Só respondíveis e fora do escopo | "
          + bootstrap(lambda q, r: r["resultado"] in CERTOS, lambda q: q["categoria"] in ("respondivel", "fora_do_escopo")) + " |",
          "| Só ambíguas e incompletas | "
          + bootstrap(lambda q, r: r["resultado"] in CERTOS, lambda q: q["acao"] == "esclarecer") + " |", "",
          f"Perguntas ambíguas ou incompletas em que o sistema pediu reformulação (contadas como recusa adequada): "
          f"A {esclarecer_recusada['A']}, D {esclarecer_recusada['D']}.", ""]

    # 3. O detector no teste ---------------------------------------------------
    def grupo(ids):
        return sum(marcada[i] for i in ids), len(ids)

    nao_fora = [i for i in gab if gab[i]["classe"] != FORA]
    tp, fp, fn = sum(marcada[i] for i in fora), sum(marcada[i] for i in nao_fora), sum(not marcada[i] for i in fora)
    P, Rv = tp / (tp + fp), tp / (tp + fn)
    fpr = fp / len(nao_fora)
    dev = carregar()
    ext = [(t, y) for t, y, o in dev if o == "externas_148"]
    prev = sum(y for _, y in ext) / len(ext)
    P_prev = Rv * prev / (Rv * prev + fpr * (1 - prev))
    d_fora = [i for i in val if D[i]["classe_prevista"] == FORA]
    a_fora = [i for i in val if A[i]["classe_prevista"] == FORA]
    novas = [i for i in d_fora if A[i]["classe_prevista"] != FORA]
    certa_em_a = [i for i in d_fora if A[i]["classe_prevista"] == gab[i]["classe"]]
    L += ["## 3. O detector nas perguntas do teste", "",
          "| Grupo do gabarito | Marcadas como fora do escopo | Mediana da probabilidade |", "|---|---:|---:|"]
    fora_real = [i for i in fora if len(gab[i]["pergunta"].split()) > 1]
    for nome, ids in (("Intenção conhecida (13 classes)", val), ("Fora do escopo", fora),
                      ("Fora do escopo, sem as respostas de uma palavra", fora_real),
                      ("Respondíveis (ponta a ponta)", [i for i in gab if gab[i]["categoria"] == "respondivel"]),
                      ("Ambíguas", [i for i in gab if gab[i]["categoria"] == "ambigua"]),
                      ("Incompletas", [i for i in gab if gab[i]["categoria"] == "incompleta"])):
        m, n = grupo(ids)
        L.append(f"| {nome} | {pct(m, n)} | {statistics.median(prob[i] for i in ids):.2f} |".replace(".", ","))
    L += ["", f"Detector sozinho, fora do escopo contra o resto: precisão {d3(P)}, revocação {d3(Rv)}, "
          f"F1 {d3(2 * P * Rv / (P + Rv))}; marcou {pct(fp, len(nao_fora))} das perguntas que não são fora do escopo.",
          f"Proporção de fora do escopo: {100 * prev:.0f}% nas 148 perguntas externas do desenvolvimento e "
          f"{100 * len(fora) / len(gab):.0f}% no teste. Com a revocação e a taxa de marcação indevida do teste, "
          f"a precisão esperada na proporção das 148 seria {d3(P_prev)} (F1 {d3(2 * P_prev * Rv / (P_prev + Rv))}).",
          "",
          f"Perguntas de intenção conhecida sem intenção aceita: A {len(a_fora)}, D {len(d_fora)}. "
          f"Das {len(novas)} a mais em D, {sum(marcada[i] for i in novas)} foram marcadas pelo detector. "
          f"Em {len(certa_em_a)} das {len(d_fora)} de D, a configuração A tinha aceitado a intenção certa; "
          f"{sum(A[i]['resultado'] == 'resposta_correta' for i in certa_em_a)} delas com resposta correta.", ""]
    L += ["Pedidos fora do escopo (sem as respostas de uma palavra) que o detector não marcou:", ""]
    L += [f"- {i} ({prob[i]:.2f}) “{gab[i]['pergunta']}”".replace(".", ",", 1) for i in fora_real if not marcada[i]]
    L.append("")
    perdidas = defaultdict(list)
    for i in val:
        if A[i]["classe_prevista"] == gab[i]["classe"] and D[i]["classe_prevista"] != gab[i]["classe"]:
            perdidas[gab[i]["classe"]].append(i)
    L += ["Acertos de classe de A perdidos em D, por intenção:", ""]
    for c in INTENCOES:
        if perdidas[c]:
            L.append(f"- {c}: " + "; ".join(f"{i} “{gab[i]['pergunta']}”" for i in perdidas[c]))
    L.append("")

    # 4. Origem e rótulo nos dados de desenvolvimento ---------------------------
    orig = Counter((o, y) for _, y, o in dev)
    vf, vv = [t for t, y, _ in dev if y == 1], [t for t, y, _ in dev if y == 0]
    tf, tv = [gab[i]["pergunta"] for i in fora_real], [gab[i]["pergunta"] for i in val]
    pacote = json.load(open(ARQUIVO, encoding="utf-8"))
    pesos = pacote["palavras"]
    L += ["## 4. Origem e rótulo nos dados do detector", "",
          f"Desenvolvimento: {len(dev)} perguntas, {len(vf)} fora do escopo. "
          f"Fora do escopo vindas das 148 externas: {pct(orig[('externas_148', 1)], len(vf))}. "
          f"Válidas escritas pela equipe (todas as origens menos as 148): {pct(len(vv) - orig[('externas_148', 0)], len(vv))}.", "",
          "No teste, a coluna de fora do escopo exclui as respostas de uma palavra (seção 13).", "",
          "| Palavra | Desenv.: fora do escopo | Desenv.: válidas | Teste: fora do escopo | Teste: intenção conhecida | Peso no detector |",
          "|---|---:|---:|---:|---:|---:|"]
    for p in ("loja", "clientes", "lucro", "estoque"):
        peso = pesos.get(p, [0, 0])[1]
        L.append(f"| {p} | {pct(sum(tem(t, p) for t in vf), len(vf))} | {pct(sum(tem(t, p) for t in vv), len(vv))} | "
                 f"{pct(sum(tem(t, p) for t in tf), len(tf))} | {pct(sum(tem(t, p) for t in tv), len(tv))} | {peso:+.2f} |".replace(".", ","))
    mais = sorted(pesos.items(), key=lambda kv: kv[1][1])
    L += ["", "Termos (palavras e pares) com maior peso a favor de fora do escopo: " + ", ".join(f"“{k}”" for k, _ in mais[-20:][::-1]) + ".",
          "Termos com maior peso a favor de pergunta válida: " + ", ".join(f"“{k}”" for k, _ in mais[:15]) + ".", ""]

    # 5. A palavra "loja" ------------------------------------------------------
    rec = [i for i in gab if A[i]["recortes_ok"] == "False"]
    canal = Counter()
    for i in gab:
        em = json.loads(A[i]["entidades_modelo"] or "{}")
        for x in (em.get("CANAL") or []) if isinstance(em.get("CANAL"), list) else ([em["CANAL"]] if em.get("CANAL") else []):
            canal[chave(x)] += 1
    L += ["## 5. A palavra “loja”", "",
          "Na base, “loja” é o nome do canal da loja física; o formulário descrevia o negócio como “uma loja fictícia”.", "",
          f"Perguntas com recorte errado na configuração A: {len(rec)}; com a palavra “loja”: {sum(tem(gab[i]['pergunta'], 'loja') for i in rec)}.", ""]
    L += [f"- {i} “{gab[i]['pergunta']}”" for i in rec]
    L += ["", f"Marcações CANAL do modelo: {sum(canal.values())}; com o texto “loja”: {canal['loja']}.", ""]

    # 6. Fora do escopo respondidas --------------------------------------------
    L += ["## 6. Pedidos fora do escopo atribuídos a uma intenção", ""]
    for c, reg in (("A", A), ("D", D)):
        ids = [i for i in fora if reg[i]["classe_prevista"] != FORA]
        conf = [float(reg[i]["confianca"]) for i in ids]
        L.append(f"Configuração {c}: {len(ids)} de {len(fora)}; confiança ≥ 0,80 em {sum(x >= .8 for x in conf)} e ≥ 0,90 em {sum(x >= .9 for x in conf)}.")
        L += [f"- {i} ({reg[i]['classe_prevista']}, {float(reg[i]['confianca']):.2f}) “{gab[i]['pergunta']}”".replace(".", ",", 1) for i in ids]
        L.append("")

    # 7. Ambíguas e incompletas --------------------------------------------------
    L += ["## 7. Perguntas ambíguas e incompletas", "", "| Categoria | Config. | Resultado |", "|---|---|---|"]
    for cat in ("ambigua", "incompleta"):
        ids = [i for i in gab if gab[i]["categoria"] == cat]
        for c, reg in (("A", A), ("D", D)):
            L.append(f"| {cat} ({len(ids)}) | {c} | " + "; ".join(f"{k.replace('_', ' ')} {v}" for k, v in Counter(reg[i]["resultado"] for i in ids).most_common()) + " |")
    L.append("")

    # 8. Intenções com revocação baixa ------------------------------------------
    L += ["## 8. Erros do modelo nas intenções mais frequentes (iguais em A e D)", ""]
    for c in ("total_vendas_periodo", "variacao_periodo"):
        ids = [i for i in val if gab[i]["classe"] == c and A[i]["classe_prevista"] != c]
        L.append(f"{c}: {len(ids)} de {sum(gab[i]['classe'] == c for i in val)} sem a intenção certa em A.")
        L += [f"- {i} ({A[i]['classe_prevista']}, {float(A[i]['confianca']):.2f}) “{gab[i]['pergunta']}”".replace(".", ",", 1) for i in ids]
        L.append("")

    # 9. Sinônimos ---------------------------------------------------------------
    mud = [i for i in gab if A[i]["classe_prevista"] != B[i]["classe_prevista"] or A[i]["resultado"] != B[i]["resultado"]]
    L += ["## 9. Onde os sinônimos mudam algo (A para B)", "",
          f"Perguntas com classe ou resultado diferente: {len(mud)} de {len(gab)}.", ""]
    L += [f"- {i}: {A[i]['classe_prevista']} → {B[i]['classe_prevista']}; {A[i]['resultado']} → {B[i]['resultado']}" for i in mud]
    L += ["", f"Decisões certas: A {sum(A[i]['resultado'] in CERTOS for i in gab)}, B {sum(B[i]['resultado'] in CERTOS for i in gab)}.", ""]

    # 10. Entidades ----------------------------------------------------------------
    def ner(tirar_sobreposicao):
        tp = npv = nre = 0
        for i, q in gab.items():
            ents = q["entidades"]
            if tirar_sobreposicao:
                ents = [(t, x) for t, x in ents if not (t == "NUMERO" and any(
                    t2 == "PERIODO" and chave(x) in chave(x2) for t2, x2 in ents))]
            real = Counter((t, chave(x)) for t, x in ents)
            em = json.loads(A[i]["entidades_modelo"] or "{}")
            obt = Counter((t, chave(x)) for t, v in em.items() for x in (v if isinstance(v, list) else [v]))
            tp += sum((real & obt).values())
            npv += sum(obt.values())
            nre += sum(real.values())
        return tp, npv, nre

    num = [(i, x) for i, q in gab.items() for t, x in q["entidades"] if t == "NUMERO"]
    anos = sum(bool(re.fullmatch(r"(19|20)\d\d", chave(x))) for _, x in num)
    dentro = sum(1 for i, q in gab.items() for t, x in q["entidades"]
                 if t == "NUMERO" and any(t2 == "PERIODO" and chave(x) in chave(x2) for t2, x2 in q["entidades"]))
    per = Counter()
    for i, q in gab.items():
        em = json.loads(A[i]["entidades_modelo"] or "{}")
        pv = em.get("PERIODO")
        pv = [chave(x) for x in (pv if isinstance(pv, list) else [pv])] if pv else []
        for t, x in q["entidades"]:
            if t != "PERIODO":
                continue
            g = chave(x)
            per["igual" if g in pv else "não marcado" if not pv else
                "só a fronteira difere" if any(g in p or p in g for p in pv) else "outro trecho"] += 1
    L += ["## 10. Entidades", "",
          f"NUMERO no gabarito: {len(num)} marcações; {anos} são anos; {dentro} estão dentro de um trecho também marcado como PERIODO.",
          "O modelo dá uma única etiqueta a cada palavra (esquema BIO), então não pode marcar o mesmo ano como PERIODO e NUMERO.",
          f"PERIODO no gabarito: {sum(per.values())} marcações; " + "; ".join(f"{k} {v}" for k, v in per.most_common()) + "."]
    for nome, flag in (("Como publicado (Tabela 15)", False), ("Sem as marcações NUMERO dentro de PERIODO", True)):
        tp, npv, nre = ner(flag)
        L.append(f"- {nome}: precisão {d3(tp / npv)}, revocação {d3(tp / nre)}, F1 {d3(2 * tp / (npv + nre))} ({tp} acertos, {npv} previstas, {nre} no gabarito).")
    L.append("")

    # 11. Rótulos com recorte igual à dimensão do agrupamento ---------------------
    sus = [i for i, q in gab.items() if q["classe"] in AGRUPA and q["params"].get(AGRUPA[q["classe"]])]
    L += ["## 11. Rótulos para as avaliadoras conferirem", "",
          "Intenções que dividem o total por uma dimensão, com recorte nessa mesma dimensão no gabarito. "
          "O gabarito está congelado e não foi alterado; a lista só registra os casos e o resultado das quatro configurações.", ""]
    for i in sus:
        res = {c: R[c][i]["resultado"] in CERTOS for c in "ABCD"}
        L.append(f"- {i} {gab[i]['classe']} {json.dumps({k: v for k, v in gab[i]['params'].items() if k not in ('ini', 'fim')}, ensure_ascii=False)} "
                 f"“{gab[i]['pergunta']}”: decisão certa em " + (", ".join(c for c in res if res[c]) or "nenhuma configuração"))
    L.append("")

    # 12. Validação cruzada do desenvolvimento (opcional) -------------------------
    try:
        from scipy.sparse import hstack
        from sklearn.feature_extraction.text import TfidfVectorizer
        from sklearn.linear_model import LogisticRegression
        from sklearn.metrics import precision_recall_fscore_support
        from sklearn.model_selection import RepeatedStratifiedKFold
        import sklearn
    except ImportError:
        L += ["## 12. Validação cruzada do desenvolvimento", "", "scikit-learn não instalado: seção não calculada.", ""]
    else:
        X = np.array([t for t, _, _ in dev], dtype=object)
        y = np.array([r for _, r, _ in dev])
        e = np.array([o == "externas_148" for _, _, o in dev])
        linhas = []
        for rep in range(10):
            pred = np.zeros(len(y))
            for tr, te in RepeatedStratifiedKFold(n_splits=10, n_repeats=1, random_state=rep).split(X, y):
                a, b = [], []
                for kw in (dict(ngram_range=(1, 2)), dict(analyzer="char_wb", ngram_range=(3, 5))):
                    v = TfidfVectorizer(lowercase=True, strip_accents="unicode", sublinear_tf=True, **kw)
                    a.append(v.fit_transform(X[tr]))
                    b.append(v.transform(X[te]))
                c = LogisticRegression(C=1.0, class_weight="balanced", max_iter=2000).fit(hstack(a).tocsr(), y[tr])
                pred[te] = c.predict_proba(hstack(b).tocsr())[:, 1] >= 0.5
            p, r, f1, _ = precision_recall_fscore_support(y[e], pred[e], average="binary")
            linhas.append((p, r, f1, pred[e][y[e] == 0].mean()))
        m = np.mean(linhas, 0)
        L += ["## 12. Validação cruzada do desenvolvimento (representação “texto”)", "",
              f"Mesmo procedimento de comparar_detectores.py (10 partes, 10 repetições, medido nas 148 externas), scikit-learn {sklearn.__version__}.", "",
              f"Precisão {d3(m[0])}, revocação {d3(m[1])}, F1 {d3(m[2])}, recusa indevida de válidas externas {d3(m[3])}.", ""]

    # 13. Sensibilidade: respostas de uma palavra --------------------------------
    uma = sorted(i for i, q in gab.items() if len(q["pergunta"].split()) == 1)
    L += ["## 13. Sensibilidade: sem as respostas de uma palavra", "",
          f"{len(uma)} textos do gabarito têm uma palavra só e não são perguntas: "
          + ", ".join(f"{k} ({v})" for k, v in Counter(gab[i]["pergunta"] for i in uma).most_common()) + ". "
          f"Classe no gabarito: {', '.join(sorted({gab[i]['classe'] for i in uma}))}. Autores: "
          + ", ".join(f"{a} ({n} de {sum(q['autor'] == a for q in gab.values())})" for a, n in sorted(Counter(gab[i]['autor'] for i in uma).items())) + ".",
          "Resultado nas quatro configurações: " + "; ".join(
              f"{c} " + ", ".join(f"{k} {v}" for k, v in Counter(R[c][i]["resultado"] for i in uma).items()) for c in "ABCD") + ".", "",
          "Mesmas medidas da Tabela 13, com o mesmo bootstrap por autor (10.000 repetições, semente 42). "
          "A primeira parte reproduz a Tabela 13 e serve de conferência do cálculo.", ""]
    classes = INTENCOES + [FORA]

    def medidas(ids):
        auts = sorted({gab[i]["autor"] for i in ids})
        ix, ic = {a: k for k, a in enumerate(auts)}, {c: k for k, c in enumerate(classes)}
        tab = {}
        for c in "ABCD":
            m, v = np.zeros((len(auts), 13, 13)), np.zeros((len(auts), 5))
            for i in ids:
                r, q, a = R[c][i], gab[i], ix[gab[i]["autor"]]
                if q["classe"] in ic:
                    m[a, ic[q["classe"]], ic[r["classe_prevista"]]] += 1
                if q["acao"] == "responder":
                    v[a] += (r["resultado"] == "resposta_correta", r["status"] == "200", 1, 0, 0)
                v[a, 3] += r["resultado"] in CERTOS
                v[a, 4] += 1
            tab[c] = (m, v)

        def f1s(m):
            tp, real, prev = np.diagonal(m, axis1=-2, axis2=-1), m.sum(-1), m.sum(-2)
            with np.errstate(all="ignore"):
                return 2 * tp / (real + prev)

        def macro(m):
            import warnings
            with warnings.catch_warnings():
                warnings.simplefilter("ignore", RuntimeWarning)
                return np.nanmean(f1s(m), axis=-1)

        fun = {"F1 macro (13 classes)": (0, macro), "F1 fora do escopo": (0, lambda m: f1s(m)[..., -1]),
               "F1 ponta a ponta": (1, lambda v: 2 * v[..., 0] / (v[..., 1] + v[..., 2])),
               "Acerto global das decisões": (1, lambda v: v[..., 3] / v[..., 4])}
        g = np.random.default_rng(42)
        wb = g.multinomial(len(auts), np.full(len(auts), 1 / len(auts)), size=10000).astype(float)
        linhas = [f"{len(ids)} perguntas de {len(auts)} autores.", "",
                  "| Medida | A | B | C | D | D − A | IC95% de D − A |", "|---|---:|---:|---:|---:|---:|---:|"]
        for nome, (k, f) in fun.items():
            ponto = {c: float(f(tab[c][k].sum(0))) for c in "ABCD"}
            rep = {c: f(np.tensordot(wb, tab[c][k], axes=(1, 0))) for c in "AD"}
            lo, hi = np.nanpercentile(rep["D"] - rep["A"], [2.5, 97.5])
            linhas.append(f"| {nome} | " + " | ".join(d3(ponto[c]) for c in "ABCD")
                          + f" | {n3(ponto['D'] - ponto['A'])} | {n3(lo)} a {n3(hi)} |")
        fo = [i for i in ids if gab[i]["classe"] == FORA]
        resto = [i for i in ids if gab[i]["classe"] != FORA]
        vp, fp_ = sum(marcada[i] for i in fo), sum(marcada[i] for i in resto)
        p_, r_ = vp / (vp + fp_), vp / len(fo)
        tx = fp_ / len(resto)
        p69 = r_ * prev / (r_ * prev + tx * (1 - prev))
        linhas += ["", f"Revocação da classe fora do escopo: A {pct(sum(A[i]['classe_prevista'] == FORA for i in fo), len(fo))}, "
                   f"D {pct(sum(D[i]['classe_prevista'] == FORA for i in fo), len(fo))}. "
                   f"Pedidos fora do escopo atribuídos a uma intenção em A: {pct(sum(A[i]['classe_prevista'] != FORA for i in fo), len(fo))}.",
                   f"Detector sozinho: marcou {pct(vp, len(fo))} dos fora do escopo e {pct(fp_, len(resto))} dos demais; "
                   f"precisão {d3(p_)}, revocação {d3(r_)}, F1 {d3(2 * p_ * r_ / (p_ + r_))}. "
                   f"Proporção de fora do escopo: {d3(len(fo) / len(ids))} aqui e {d3(prev)} nas 148 externas; "
                   f"com as mesmas taxas, a precisão na proporção das 148 seria {d3(p69)}.", ""]
        return linhas

    L += ["### Todas as 208 perguntas (conferência)", ""] + medidas(list(gab))
    L += [f"### Sem as {len(uma)} respostas de uma palavra", ""] + medidas([i for i in gab if i not in uma])

    # 14. Complementos: ganho de D, análise do plano, precisão macro e repetições --
    def dif_f1(ids, semente):
        """D − A no F1 macro com bootstrap pareado por autor (10.000 repetições), como em avaliar_abcd.comparar."""
        auts = sorted({gab[i]["autor"] for i in ids})
        ix, ic = {a: k for k, a in enumerate(auts)}, {c: k for k, c in enumerate(classes)}
        m = {c: np.zeros((len(auts), 13, 13)) for c in "AD"}
        for c in "AD":
            for i in ids:
                if gab[i]["classe"] in ic:
                    m[c][ix[gab[i]["autor"]], ic[gab[i]["classe"]], ic[R[c][i]["classe_prevista"]]] += 1
        w = np.random.default_rng(semente).multinomial(
            len(auts), np.full(len(auts), 1 / len(auts)), size=10000).astype(float)
        d = f1_macro(np.tensordot(w, m["D"], axes=(1, 0))) - f1_macro(np.tensordot(w, m["A"], axes=(1, 0)))
        lo, hi = np.nanpercentile(d, [2.5, 97.5])
        return (len(ids), len(auts), float(f1_macro(m["D"].sum(0)) - f1_macro(m["A"].sum(0))),
                lo, hi, int((d > 0).sum()))

    n, na, dif, lo, hi, ganho_d = dif_f1(list(gab), 42)
    L += ["## 14. Complementos feitos depois da execução", "",
          "Cálculos sobre os mesmos registros, sem alterar o gabarito, as configurações nem o critério da hipótese.", "",
          "### Reamostragens com ganho da configuração D", "",
          (f"Mesmo bootstrap pareado por autor da Tabela 13 (10.000 repetições, semente 42), nas {n} perguntas de {na} autores. "
           f"D − A no F1 macro: {n3(dif)} (IC95% de {n3(lo)} a {n3(hi)}). "
           f"Em {ganho_d} das 10.000 reamostragens ({por_cento(ganho_d)}), o F1 macro de D ficou acima do de A."), ""]

    L += ["### Análise prevista no plano de 16/12/2026", "",
          ("O plano (`docs/plano_tc_cientifico.md`, §4.13) previa como análise principal a diferença D − A no F1 macro "
           "só na amostra de cobertura planejada, com bootstrap por autor e semente 20261218, e a mesma diferença na "
           "amostra natural como análise secundária. A execução usou as 208 perguntas (seção 4.13.5 do TC). "
           "Os dois cálculos do plano, com a semente do plano:"), "",
          "| Amostra | Perguntas | Autores | D − A | IC95% | Reamostragens com ganho de D |",
          "|---|---:|---:|---:|---:|---:|"]
    for nome in ("cobertura planejada", "natural"):
        n, na, dif, lo, hi, ganho_d = dif_f1([i for i in gab if R["A"][i]["amostra"] == nome], 20261218)
        L.append(f"| {nome} | {n} | {na} | {n3(dif)} | {n3(lo)} a {n3(hi)} | {por_cento(ganho_d)} |")
    L += ["", "Nos dois casos, o intervalo inclui o zero, como na análise das 208 perguntas.", ""]

    L += ["### Precisão macro quando uma classe não recebe previsão", "",
          "| Config. | Classes sem previsão | Precisão macro sem essas classes | Precisão macro contando-as como zero |",
          "|---|---|---:|---:|"]
    for c in "ABCD":
        m = np.zeros((13, 13))
        for i, q in gab.items():
            if q["classe"] in classes:
                m[classes.index(q["classe"]), classes.index(R[c][i]["classe_prevista"])] += 1
        prev_c = m.sum(0)
        with np.errstate(all="ignore"):
            p = np.diagonal(m) / prev_c
        sem = [classes[k] for k in range(13) if prev_c[k] == 0]
        L.append(f"| {c} | {', '.join(sem) or '—'} | {d3(float(np.nanmean(p)))} | {d3(float(np.nan_to_num(p).mean()))} |")
    L += ["", ("A precisão macro de `resultados.md` é a média das classes com previsão (terceira coluna). "
               "O F1 macro não muda: a classe sem previsão entra com F1 zero."), ""]

    with open(AQUI / "dados" / "perguntas.jsonl", encoding="utf-8") as f:
        teste = [json.loads(x) for x in f]
    grupos = defaultdict(list)
    for q in teste:
        grupos[chave(q["pergunta"])].append(q)
    rep = {k: v for k, v in grupos.items() if len(v) > 1}
    fica = {k: sum(q["id"] in gab for q in v) for k, v in rep.items()}
    total, ficam = sum(len(v) - 1 for v in rep.values()), sum(max(k - 1, 0) for k in fica.values())
    sairam = "a outra saiu" if total - ficam == 1 else f"as outras {total - ficam} saíram"
    L += ["### Repetições dentro do teste", "",
          (f"A auditoria (`auditoria_coincidencias.md`) conta {total} repetições entre as {len(teste)} perguntas, "
           f"pelo mesmo critério (sem acento, maiúscula e pontuação). Entre as {len(gab)} perguntas avaliadas, há "
           f"{ficam}; {sairam} com as coincidências com o treino ou o desenvolvimento (`dados/excluidas.jsonl`)."), "",
          "| Texto (normalizado) | Ocorrências | Entre as avaliadas | Autores |", "|---|---:|---:|---|"]
    for k, v in sorted(rep.items(), key=lambda x: (-len(x[1]), x[0])):
        L.append(f"| {k} | {len(v)} | {fica[k]} | {', '.join(sorted({q['autor'] for q in v}))} |")
    L.append("")

    saida = AQUI / "saida" / "analise_falhas.md"
    saida.write_text("\n".join(L) + "\n", encoding="utf-8")
    print(saida.relative_to(RAIZ))


if __name__ == "__main__":
    main()
