#!/usr/bin/env python3
"""Experimento do TC: configurações A, B, C e D sobre as mesmas perguntas.

  A  referência             B  A + sinônimos do domínio
  C  A + detector explícito D  A + as duas intervenções

Pesos, limiar, filtro de palavras, base, SQL e parametrização são os mesmos.

    DATABASE_URL=postgresql://... python experimento/avaliar_abcd.py \
        --gabarito experimento/dados/gabarito.jsonl --saida experimento/saida

Formato do gabarito (um JSON por linha): id, autor, amostra, pergunta,
  acao        responder | recusar | esclarecer
  classe      uma das 12 intenções, unidades_vendidas, melhor_mes ou fora_do_escopo
              (null quando a pergunta não permite decidir uma intenção)
  categoria   respondivel | fora_do_escopo | ambigua | incompleta
  params      ini, fim, ini2, fim2 e recortes (produto, categoria, canal, ...)
  entidades   [[tipo, trecho], ...]
  alternativas intenções aceitáveis num pedido de confirmação (perguntas ambíguas)
"""
import argparse
import csv
import datetime as dt
import hashlib
import json
import os
import sys
from collections import Counter
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
PESOS = RAIZ / "ia training" / "modelos" / "intellix_nlu_v1.2.1_2026-12-03_sem_sobreposicao.pt"
os.environ.setdefault("NLU_MODELO", str(PESOS))
os.environ["NLU_BACKEND"] = "modelo"
os.environ["NLU_FORA_ESCOPO"] = "1"      # carrega o detector; cada configuração liga ou desliga
os.environ["LIMITE_REQUISICOES"] = "0"
os.environ["AUTH_OBRIGATORIA"] = "false"
os.environ.setdefault("EMPRESA_ID", "00000000-0000-0000-0000-000000000001")
for p in (RAIZ, RAIZ / "backend", RAIZ / "database"):
    sys.path.insert(0, str(p))

import numpy as np

from scripts.avaliar_ineditas import confere_valor, wilson
from scripts.avaliar_ineditas_externas import esperado_ext, obtido_ext
from scripts.gabarito_numerico import carregar_oraculo, no_periodo

INTENCOES = ["total_vendas_periodo", "top_produtos", "ticket_medio", "comparacao_periodos",
             "vendas_por_categoria", "desempenho_vendedor", "top_clientes", "vendas_por_canal",
             "vendas_por_pagamento", "produtos_sem_saida", "variacao_periodo", "quantidade_vendas"]
FORA = "fora_do_escopo"
CLASSES = INTENCOES + [FORA]
DERIVADAS = {"unidades_vendidas", "melhor_mes"}
DOIS_PERIODOS = {"comparacao_periodos", "variacao_periodo"}
CONFIGS = {"A": (False, False), "B": (True, False), "C": (False, True), "D": (True, True)}
CHECK = {"total_vendas_periodo": "faturamento", "top_produtos": "top_produto", "ticket_medio": "ticket",
         "comparacao_periodos": "comparacao", "vendas_por_categoria": "top_categoria",
         "top_clientes": "top_cliente", "vendas_por_canal": "top_canal",
         "vendas_por_pagamento": "top_pagamento", "produtos_sem_saida": "sem_saida",
         "variacao_periodo": "variacao", "quantidade_vendas": "quantidade"}
RECORTES = ("produto", "categoria", "vendedor", "cliente", "canal", "forma_pagamento")


# ------------------------------------------------------------------ valores --
def valor_confere(q, d, orac):
    """Compara com o valor recalculado em Python a partir da base, sem SQL."""
    cl, p = q["classe"], q["params"]
    try:
        if cl == "desempenho_vendedor":
            check = "faturamento_vendedor" if p.get("vendedor") else "top_vendedor"
        elif cl == "unidades_vendidas":
            fil = {k: p[k] for k in RECORTES if k in p}
            esp = sum(r["qtd"] for r in no_periodo(orac, p["ini"], p["fim"], **fil))
            i = next(k for k, c in enumerate(d["colunas"]) if "unid" in c or "quant" in c)
            obt = sum(int(r[i]) for r in d["linhas"])
            return obt == esp, f"esp={esp} obt={obt}"
        elif cl == "melhor_mes":
            return None, "mês de maior venda: conferir à mão"
        else:
            check = CHECK[cl]
        esp, obt = esperado_ext(check, p, orac), obtido_ext(check, d)
        return bool(confere_valor(check, esp, obt)), f"esp={esp} obt={obt}"[:160]
    except Exception as e:  # noqa: BLE001
        return False, f"não foi possível conferir: {type(e).__name__}: {e}"[:160]


def periodo_confere(q, params):
    p = q["params"]
    if not p.get("ini"):
        return None
    if q["classe"] in DOIS_PERIODOS:
        ks = (("periodo_a_inicio", "periodo_a_fim", "periodo_b_inicio", "periodo_b_fim")
              if q["classe"] == "comparacao_periodos" else
              ("periodo_atual_inicio", "periodo_atual_fim", "periodo_anterior_inicio", "periodo_anterior_fim"))
        o = [str(params.get(k)) for k in ks]
        obt = {(o[0], o[1]), (o[2], o[3])}
        return obt == {(p["ini"], p["fim"]), (p.get("ini2"), p.get("fim2"))}
    return (str(params.get("periodo_inicio")), str(params.get("periodo_fim"))) == (p["ini"], p["fim"])


def recortes_conferem(q, params):
    """Os recortes pedidos foram aplicados, e nenhum a mais."""
    for k in RECORTES:
        esp, obt = q["params"].get(k), params.get(k)
        if k == "vendedor" and q["classe"] == "desempenho_vendedor":
            nome = str(params.get("vendedor_nome") or "").strip("%")
            if esp and nome.split()[:1] != [_chave(esp).split()[0]]:
                return False
            if not esp and nome:
                return False
            continue
        if (esp or None) != (obt or None):
            return False
    return True


def _chave(t):
    import re
    import unicodedata
    s = "".join(c for c in unicodedata.normalize("NFKD", str(t).lower()) if not unicodedata.combining(c))
    return " ".join(re.findall(r"[a-z0-9]+", s))


# ------------------------------------------------------------------ execução --
def executar(perguntas, referencia):
    import warnings
    warnings.filterwarnings("ignore")
    import app.main as api
    from app.fallbacks import CONFIANCA_MINIMA
    from fastapi.testclient import TestClient

    # "Hoje" fixo: "mês passado" vale a mesma coisa em qualquer dia de execução.
    api.data_referencia = lambda _conn, _empresa: referencia
    cli, nlu, orac = TestClient(api.app), api.nlu, carregar_oraculo()
    detector, saida = nlu.detector, []
    for cfg, (sin, fora) in CONFIGS.items():
        nlu.usar_sinonimos, nlu.detector = sin, (detector if fora else None)
        for q in perguntas:
            it = nlu.parse(q["pergunta"])
            aceita = bool(it.intencao) and it.confianca >= CONFIANCA_MINIMA
            resp = cli.post("/chat", json={"pergunta": q["pergunta"]})
            st, d = resp.status_code, resp.json()
            if st == 429 or st >= 500:
                sys.exit(f"{q['id']}: HTTP {st}. Execução interrompida: {resp.text[:200]}")
            det = d.get("detail") if isinstance(d.get("detail"), dict) else {}
            r = {"config": cfg, "id": q["id"], "autor": q["autor"], "amostra": q["amostra"],
                 "categoria": q["categoria"], "pergunta": q["pergunta"], "acao": q["acao"],
                 "classe": q["classe"], "classe_prevista": it.intencao if aceita else FORA,
                 "confianca": it.confianca, "status": st, "tipo": det.get("tipo", ""),
                 "intencao_resposta": d.get("intencao") if st == 200 else None,
                 "periodo_ok": None, "recortes_ok": None, "valor_ok": None, "detalhe": "",
                 "confirmacoes": 0, "certa_apos_confirmacao": None,
                 "entidades_modelo": it.entidades_modelo}
            r["resultado"] = pontuar(q, r, d, orac)
            if r["tipo"] == "ambiguidade" and q["acao"] == "responder":
                r["confirmacoes"] = 1
                ops = [o["intencao"] for o in det.get("opcoes", [])]
                r["certa_apos_confirmacao"] = False
                if q["classe"] in ops:
                    r2 = cli.post("/chat", json={"pergunta": q["pergunta"], "intencao_confirmada": q["classe"]})
                    if r2.status_code == 200:
                        aux = dict(r, status=200, tipo="", intencao_resposta=r2.json().get("intencao"))
                        r["certa_apos_confirmacao"] = pontuar(q, aux, r2.json(), orac) == "resposta_correta"
            saida.append(r)
    nlu.usar_sinonimos, nlu.detector = True, detector
    return saida


def pontuar(q, r, d, orac):
    """Regras de pontuação ponta a ponta (manual de anotação, seção 5)."""
    st, tipo = r["status"], r["tipo"]
    det = d.get("detail") if isinstance(d.get("detail"), dict) else {}
    ops = [o["intencao"] for o in det.get("opcoes", [])]
    if q["acao"] == "responder":
        if st == 404 and q["params"].get("sem_resultado"):
            return "resposta_correta"
        if st != 200:
            r["detalhe"] = f"não respondeu ({tipo})"
            return "erro_nao_respondeu"
        if r["intencao_resposta"] != q["classe"]:
            r["detalhe"] = f"respondeu {r['intencao_resposta']}"
            return "erro_intencao"
        par = d.get("parametros", {})
        r["periodo_ok"], r["recortes_ok"] = periodo_confere(q, par), recortes_conferem(q, par)
        if q["params"].get("ini"):
            r["valor_ok"], r["detalhe"] = valor_confere(q, d, orac)
        if r["periodo_ok"] is False or r["recortes_ok"] is False:
            return "erro_parametros"
        return "erro_valor" if r["valor_ok"] is False else "resposta_correta"
    if st == 200:
        r["detalhe"] = f"respondeu {r['intencao_resposta']}"
        return "erro_resposta_indevida"
    if q["acao"] == "recusar":
        # confirmação ou pedido de complemento sem relação com o pedido é erro
        return "recusa_adequada" if tipo == "baixa_confianca" else "erro_esclarecimento_sem_relacao"
    if tipo == "parametro_faltando":
        ok = q["categoria"] == "incompleta" or not q.get("alternativas") or r["classe_prevista"] in q["alternativas"]
        return "esclarecimento_pertinente" if ok else "erro_esclarecimento_sem_relacao"
    if tipo == "ambiguidade":
        alt = set(q.get("alternativas") or ([q["classe"]] if q["classe"] else []))
        return "esclarecimento_pertinente" if alt & set(ops) else "erro_esclarecimento_sem_relacao"
    return "recusa_adequada" if tipo == "baixa_confianca" else "erro_esclarecimento_sem_relacao"


CERTOS = {"resposta_correta", "recusa_adequada", "esclarecimento_pertinente"}


# ------------------------------------------------------------------ métricas --
def razao(a, b):
    return a / b if b else float("nan")


def prf(m):
    """Precisão, revocação e F1 por classe de uma matriz [real, prevista]."""
    tp, real, prev = np.diagonal(m, axis1=-2, axis2=-1), m.sum(-1), m.sum(-2)
    with np.errstate(all="ignore"):
        # classe sem exemplo e sem previsão fica indefinida e sai da média
        return tp / prev, tp / real, 2 * tp / (real + prev)


def f1_macro(m):
    import warnings
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        return np.nanmean(prf(m)[2], axis=-1)


def f1_fora(m):
    return prf(m)[2][..., -1]


def f1_ponta(v):
    """v = [corretas, emitidas em respondíveis, respondíveis]; F1 = 2c/(e+r)."""
    with np.errstate(all="ignore"):
        return 2 * v[..., 0] / (v[..., 1] + v[..., 2])


def acerto(v):
    return v[..., 3] / v[..., 4]


def por_autor(res, cfg, autores):
    ia, ic = {a: i for i, a in enumerate(autores)}, {c: i for i, c in enumerate(CLASSES)}
    m, v = np.zeros((len(autores), len(CLASSES), len(CLASSES))), np.zeros((len(autores), 5))
    for r in (x for x in res if x["config"] == cfg):
        a = ia[r["autor"]]
        if r["classe"] in ic:
            m[a, ic[r["classe"]], ic[r["classe_prevista"]]] += 1
        if r["acao"] == "responder":
            v[a, 0] += r["resultado"] == "resposta_correta"
            v[a, 1] += r["status"] == 200
            v[a, 2] += 1
        v[a, 3] += r["resultado"] in CERTOS
        v[a, 4] += 1
    return m, v


def comparar(res, n=10000, semente=42):
    """Diferenças entre configurações com IC95% por bootstrap pareado.

    Sorteia AUTORES, não perguntas: as várias perguntas de uma pessoa entram
    ou saem juntas. O mesmo sorteio vale para as quatro configurações, o que
    preserva o pareamento."""
    autores = sorted({r["autor"] for r in res})
    rng = np.random.default_rng(semente)
    w = rng.multinomial(len(autores), np.full(len(autores), 1 / len(autores)), size=n).astype(float)
    tab = {c: por_autor(res, c, autores) for c in CONFIGS}
    medidas = {"F1 macro (13 classes)": (0, f1_macro), "F1 fora do escopo": (0, f1_fora),
               "F1 ponta a ponta": (1, f1_ponta), "Acerto global das decisões": (1, acerto)}
    out = []
    for nome, (k, f) in medidas.items():
        ponto = {c: float(f(tab[c][k].sum(0))) for c in CONFIGS}
        rep = {c: f(np.tensordot(w, tab[c][k], axes=(1, 0))) for c in CONFIGS}
        for c in CONFIGS:
            lo, hi = np.nanpercentile(rep[c], [2.5, 97.5])
            linha = {"medida": nome, "config": c, "valor": ponto[c], "ic_inf": lo, "ic_sup": hi}
            if c != "A":
                dlo, dhi = np.nanpercentile(rep[c] - rep["A"], [2.5, 97.5])
                linha.update(dif_A=ponto[c] - ponto["A"], dif_inf=dlo, dif_sup=dhi)
            out.append(linha)
    return out, len(autores)


def entidades(perguntas, res):
    """Acerto exige o mesmo trecho e o mesmo tipo. Igual nas 4 configurações."""
    prev = {r["id"]: r["entidades_modelo"] for r in res if r["config"] == "A"}
    tp, nprev, nreal = Counter(), Counter(), Counter()
    for q in perguntas:
        if q.get("entidades") is None:
            continue
        real = Counter((t, _chave(x)) for t, x in q["entidades"])
        obt = Counter((t, _chave(x)) for t, v in prev[q["id"]].items() for x in (v if isinstance(v, list) else [v]))
        for (t, _), k in (real & obt).items():
            tp[t] += k
        for (t, _), k in real.items():
            nreal[t] += k
        for (t, _), k in obt.items():
            nprev[t] += k
    linhas = [(t, razao(tp[t], nprev[t]), razao(tp[t], nreal[t]), razao(2 * tp[t], nprev[t] + nreal[t]), nreal[t])
              for t in ("PERIODO", "DATA", "PRODUTO", "CATEGORIA", "CLIENTE", "VENDEDOR", "CANAL", "PAGAMENTO", "NUMERO")]
    a, b, c = sum(tp.values()), sum(nprev.values()), sum(nreal.values())
    return linhas + [("Total (micro)", razao(a, b), razao(a, c), razao(2 * a, b + c), c)]


# ----------------------------------------------------------------- relatório --
def n3(x):
    return "—" if x is None or x != x else f"{x:.3f}".replace(".", ",")


def pct(a, b):
    if not b:
        return "—"
    lo, hi = wilson(a, b)
    return f"{a}/{b} ({100 * a / b:.1f}%; IC95% {100 * lo:.0f}% a {100 * hi:.0f}%)".replace(".", ",")


def relatorio(perguntas, res, meta, titulo, n_boot):
    L = [f"# {titulo}", ""] + [f"- **{k}:** {v}" for k, v in meta.items()] + [""]
    L += ["## Composição", "", "| Amostra | " + " | ".join(["Respondíveis", "Fora do escopo", "Ambíguas", "Incompletas", "Total"]) + " |",
          "|---|---:|---:|---:|---:|---:|"]
    for a in sorted({q["amostra"] for q in perguntas}) + ["Total"]:
        g = [q for q in perguntas if a in (q["amostra"], "Total")]
        c = Counter(q["categoria"] for q in g)
        L.append(f"| {a} | {c['respondivel']} | {c['fora_do_escopo']} | {c['ambigua']} | {c['incompleta']} | {len(g)} |")
    der = sum(q["classe"] in DERIVADAS for q in perguntas)
    sem = sum(q["classe"] is None for q in perguntas)
    L += ["", f"Fora da classificação em 13 classes: {der} de modelos de consulta derivados e {sem} sem intenção única. "
          "Todas entram na avaliação ponta a ponta.", ""]

    comp, na = comparar(res, n_boot)
    L += ["## Comparação entre configurações", "",
          f"IC95% por bootstrap pareado de {n_boot} repetições, sorteando {na} autores.", "",
          "| Medida | Config. | Valor | IC95% | Diferença para A | IC95% da diferença |", "|---|---|---:|---:|---:|---:|"]
    for c in comp:
        d = (f"{n3(c['dif_A'])} | {n3(c['dif_inf'])} a {n3(c['dif_sup'])}" if "dif_A" in c else "— | —")
        L.append(f"| {c['medida']} | {c['config']} | {n3(c['valor'])} | {n3(c['ic_inf'])} a {n3(c['ic_sup'])} | {d} |")

    for am in sorted({q["amostra"] for q in perguntas}):
        sub = [r for r in res if r["amostra"] == am]
        L += ["", f"### Só a amostra: {am}", "", "| Config. | F1 macro | F1 fora do escopo | F1 ponta a ponta | Acerto global |", "|---|---:|---:|---:|---:|"]
        for c in CONFIGS:
            m, v = (x.sum(0) for x in por_autor(sub, c, sorted({r["autor"] for r in sub})))
            L.append(f"| {c} | {n3(float(f1_macro(m)))} | {n3(float(f1_fora(m)))} | {n3(float(f1_ponta(v)))} | {pct(int(v[3]), int(v[4]))} |")

    aut = sorted({r["autor"] for r in res})
    mats = {c: por_autor(res, c, aut)[0].sum(0).astype(int) for c in CONFIGS}
    for c in CONFIGS:
        p, r_, f = prf(mats[c].astype(float))
        L += ["", f"## Classificação por classe: configuração {c}", "", "| Classe | Precisão | Revocação | F1 | Exemplos |", "|---|---:|---:|---:|---:|"]
        L += [f"| {k} | {n3(p[i])} | {n3(r_[i])} | {n3(f[i])} | {mats[c][i].sum()} |" for i, k in enumerate(CLASSES)]
        L += [f"| **Macro** | {n3(np.nanmean(p))} | {n3(np.nanmean(r_))} | **{n3(np.nanmean(f))}** | {mats[c].sum()} |",
              "", "Matriz de confusão (linha = gabarito, coluna = sistema):", "",
              "| | " + " | ".join(str(i + 1) for i in range(len(CLASSES))) + " |", "|---" * (len(CLASSES) + 1) + "|"]
        L += [f"| {i + 1}. {k} | " + " | ".join(str(x) for x in mats[c][i]) + " |" for i, k in enumerate(CLASSES)]

    L += ["", "## Avaliação ponta a ponta", "",
          "| Config. | Respondíveis | Emitidas | Corretas | Precisão | Revocação | F1 | Decisões certas (todas as perguntas) |",
          "|---|---:|---:|---:|---:|---:|---:|---|"]
    for c in CONFIGS:
        v = por_autor(res, c, aut)[1].sum(0)
        L.append(f"| {c} | {int(v[2])} | {int(v[1])} | {int(v[0])} | {n3(razao(v[0], v[1]))} | {n3(razao(v[0], v[2]))} | {n3(float(f1_ponta(v)))} | {pct(int(v[3]), int(v[4]))} |")
    tipos = ["resposta_correta", "recusa_adequada", "esclarecimento_pertinente", "erro_nao_respondeu", "erro_intencao",
             "erro_parametros", "erro_valor", "erro_resposta_indevida", "erro_esclarecimento_sem_relacao"]
    L += ["", "| Resultado | A | B | C | D |", "|---|---:|---:|---:|---:|"]
    cont = {c: Counter(r["resultado"] for r in res if r["config"] == c) for c in CONFIGS}
    L += [f"| {t.replace('_', ' ')} | " + " | ".join(str(cont[c][t]) for c in CONFIGS) + " |" for t in tipos]

    L += ["", "## Resolução dos parâmetros (respostas com a intenção certa)", "", "| Config. | Período certo | Recortes certos | Valor certo |", "|---|---|---|---|"]
    for c in CONFIGS:
        g = [r for r in res if r["config"] == c and r["acao"] == "responder" and r["recortes_ok"] is not None]
        cel = []
        for k in ("periodo_ok", "recortes_ok", "valor_ok"):
            x = [r[k] for r in g if r[k] is not None]
            cel.append(pct(sum(x), len(x)))
        L.append(f"| {c} | " + " | ".join(cel) + " |")

    L += ["", "## Rodada assistida (com uma confirmação do usuário)", "", "| Config. | Pedidos de confirmação | Certas depois de confirmar | Certas sem interação | Certas no total |", "|---|---:|---:|---:|---:|"]
    for c in CONFIGS:
        g = [r for r in res if r["config"] == c and r["acao"] == "responder"]
        s, k = sum(r["resultado"] == "resposta_correta" for r in g), sum(r["certa_apos_confirmacao"] is True for r in g)
        L.append(f"| {c} | {sum(r['confirmacoes'] for r in g)} | {k} | {s} | {pct(s + k, len(g))} |")

    if any(q.get("entidades") is not None for q in perguntas):
        L += ["", "## Reconhecimento de entidades", "", "Acerto exige o trecho exato e o tipo correto. As quatro configurações usam os mesmos pesos, então o resultado é um só.", "",
              "| Entidade | Precisão | Revocação | F1 | Exemplos |", "|---|---:|---:|---:|---:|"]
        L += [f"| {t} | {n3(p)} | {n3(r_)} | {n3(f)} | {n} |" for t, p, r_, f, n in entidades(perguntas, res)]
    return "\n".join(L) + "\n", comp


def sha(caminho):
    return hashlib.sha256(Path(caminho).read_bytes()).hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--gabarito", required=True)
    ap.add_argument("--saida", default=str(RAIZ / "experimento" / "saida"))
    ap.add_argument("--titulo", default="Resultados do experimento (A, B, C e D)")
    ap.add_argument("--bootstrap", type=int, default=10000)
    ap.add_argument("--referencia", type=dt.date.fromisoformat, default=dt.date(2026, 12, 17),
                    help="data usada como hoje nas expressões relativas")
    a = ap.parse_args()
    perguntas = [json.loads(x) for x in open(a.gabarito, encoding="utf-8") if x.strip()]
    res = executar(perguntas, a.referencia)
    iguais = [(r["classe_prevista"], r["status"], r["resultado"]) for r in res]
    assert iguais == [(r["classe_prevista"], r["status"], r["resultado"]) for r in executar(perguntas, a.referencia)], "a segunda execução divergiu"
    import subprocess
    commit = subprocess.check_output(["git", "-C", str(RAIZ), "rev-parse", "--short", "HEAD"], text=True).strip()
    meta = {"Execução": dt.datetime.now().strftime("%d/%m/%Y %H:%M") + " (duas vezes, com resultados idênticos)",
            "Perguntas": f"{len(perguntas)} de {len({q['autor'] for q in perguntas})} autores",
            "Código": commit, "Data de referência": a.referencia.strftime("%d/%m/%Y"),
            "Pesos": f"{Path(os.environ['NLU_MODELO']).name} (SHA-256 {sha(os.environ['NLU_MODELO'])[:16]})",
            "Detector": f"SHA-256 {sha(RAIZ / 'backend/app/nlu/detector_escopo.json')[:16]}, corte 0,5",
            "Consultas SQL": f"SHA-256 {sha(RAIZ / 'backend/app/sql/templates.py')[:16]}, iguais nas quatro configurações",
            "Gabarito": f"SHA-256 {sha(a.gabarito)[:16]}", "Limiar de confiança": "0,70", "Semente do bootstrap": "42"}
    md, comp = relatorio(perguntas, res, meta, a.titulo, a.bootstrap)
    out = Path(a.saida)
    out.mkdir(parents=True, exist_ok=True)
    (out / "resultados.md").write_text(md, encoding="utf-8")
    with open(out / "registros_por_pergunta.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(res[0]))
        w.writeheader()
        w.writerows({**r, "entidades_modelo": json.dumps(r["entidades_modelo"], ensure_ascii=False)} for r in res)
    (out / "comparacao.json").write_text(json.dumps(comp, ensure_ascii=False, indent=1), encoding="utf-8")
    for c in comp:
        print(f"{c['medida']:28s} {c['config']} {c['valor']:.3f}" + (f"  dif {c['dif_A']:+.3f} [{c['dif_inf']:+.3f}; {c['dif_sup']:+.3f}]" if "dif_A" in c else ""))
    print(out / "resultados.md")


if __name__ == "__main__":
    main()
