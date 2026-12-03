#!/usr/bin/env python3
"""
avaliar_ineditas_externas.py — Generalização em perguntas escritas por pessoas
de FORA da equipe (parecer da banca final, F01).

Diferença para `avaliar_ineditas.py` (I01–I30, redigidas pela equipe): aqui as
148 perguntas vieram de um formulário anônimo respondido por 32 pessoas, sem
exemplos do sistema, e o gabarito foi feito por dois rotuladores independentes,
com as divergências decididas em conjunto (ver docs/evidencias/concordancia_rotuladores_ineditas_externas.md).

Cada pergunta tem uma decisão esperada:
  - RESPONDER (uma das 12 intenções): o sistema deve devolver 200 com a intenção
    do gabarito; quando há período e recorte definidos, o valor principal é
    recomputado pelo mesmo oráculo independente de `gabarito_numerico.py`;
  - NÃO RESPONDER (fora_de_escopo ou nao_se_encaixa): o sistema não deve
    devolver uma consulta (qualquer resposta diferente de 200 conta como acerto;
    o relatório separa os tipos: baixa confiança, parâmetro ausente...).

Níveis (parecer: técnico × semântico × numérico):
  DECISÃO   — respondeu quando devia e não respondeu quando não devia;
  SEMÂNTICO — nas que devia responder, a intenção é a do gabarito;
  NUMÉRICO  — nas que devia responder com valor conferível, o valor bate.

Uso:
    DATABASE_URL=postgresql://... NLU_BACKEND=modelo \\
    EMPRESA_ID=00000000-0000-0000-0000-000000000001 \\
        python scripts/avaliar_ineditas_externas.py --saida docs/evidencias
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import json
import os
import sys
from collections import Counter, defaultdict
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
sys.path.insert(0, str(RAIZ / "backend"))
sys.path.insert(0, str(RAIZ / "database"))

from scripts.avaliar_ineditas import (  # noqa: E402
    LIMIAR, TITULO_PARA_INTENCAO, _argmax_grupo, _col, _git, _sha_modelo,
    confere_valor, esperado, obtido, wilson,
)
from scripts.gabarito_numerico import carregar_oraculo, no_periodo  # noqa: E402

ARQ = RAIZ / "docs" / "perguntas_ineditas_externas.jsonl"
NAO_RESPONDER = {"fora_de_escopo", "nao_se_encaixa"}
DOIS_PERIODOS = {"variacao_periodo", "comparacao_periodos"}


def esperado_ext(check, params, orac):
    if check == "top_vendedor":
        filtros = {k: params[k] for k in ("canal", "categoria", "forma_pagamento") if k in params}
        return _argmax_grupo(no_periodo(orac, params["ini"], params["fim"], **filtros), "vendedor")
    return esperado(check, params, orac)


def obtido_ext(check, d):
    if check == "top_vendedor":
        return d["linhas"][0][_col(d, "vendedor")]
    return obtido(check, d)


def avaliar(perguntas):
    import warnings
    warnings.filterwarnings("ignore")
    from fastapi.testclient import TestClient
    from app.main import app
    c = TestClient(app)
    orac = carregar_oraculo()
    res = []
    for q in perguntas:
        resp = c.post("/chat", json={"pergunta": q["pergunta"]})
        st = resp.status_code
        if st == 429 or st >= 500:
            # limite de requisições ou falha de infraestrutura não é decisão do
            # agente: a bateria é inválida (rode com LIMITE_REQUISICOES=0).
            sys.exit(f"{q['id']}: HTTP {st} ({resp.text[:120]}). Bateria interrompida; "
                     "rode com LIMITE_REQUISICOES=0 e o banco no ar.")
        d = resp.json()
        det = d.get("detail") if isinstance(d.get("detail"), dict) else {}
        tipo = det.get("tipo", "") if det else ""
        titulo = (d.get("titulo") or "").split(" · ")[0] if st == 200 else ""
        # a intenção vem no próprio corpo da resposta (inclui os refinamentos
        # unidades_vendidas e melhor_mes); o título é só o plano B.
        intencao_obt = (d.get("intencao") or TITULO_PARA_INTENCAO.get(titulo)) if st == 200 else None
        conf = d.get("confianca", det.get("confianca") if det else None)
        r = dict(q, status=st, tipo=tipo, intencao_obtida=intencao_obt, confianca=conf,
                 decisao=False, semantico=None, numerico=None, detalhe="", confirmacao=None)
        opcoes = [o.get("intencao") for o in det.get("opcoes", [])] if tipo == "ambiguidade" else []
        if opcoes:
            r["intencao_obtida"] = "ambiguidade: " + " / ".join(opcoes)
        if q["intencao"] in NAO_RESPONDER:
            r["decisao"] = st != 200
            r["detalhe"] = (f"não respondeu ({st}/{tipo or '-'})" if r["decisao"]
                            else f"respondeu {intencao_obt} (confiança {conf})")
        else:
            pediu_periodo = (q["check"] == "so_intencao" and q["intencao"] in DOIS_PERIODOS
                             and st == 422 and tipo in ("parametro_ausente", "parametro_faltando"))
            r["decisao"] = st == 200 or pediu_periodo
            r["semantico"] = (st == 200 and intencao_obt == q["intencao"]) or pediu_periodo
            if opcoes:
                # política de ambiguidade (Quadro 11): métrica SEPARADA, com uma
                # confirmação do usuário; não entra no acerto "respondendo sozinho"
                r["confirmacao"] = False
                r["detalhe"] = f"pediu confirmação entre {' e '.join(opcoes)}"
                if q["intencao"] in opcoes:
                    if q["check"] == "so_intencao":
                        r["confirmacao"] = True
                    else:
                        d2 = c.post("/chat", json={"pergunta": q["pergunta"],
                                                   "intencao_confirmada": q["intencao"]}).json()
                        esp = esperado_ext(q["check"], q["params"], orac)
                        try:
                            obt = obtido_ext(q["check"], d2)
                        except Exception:  # noqa: BLE001
                            obt = None
                        r["confirmacao"] = confere_valor(q["check"], esp, obt)
                        r["detalhe"] += f"; confirmada `{q['intencao']}`: esp={esp} obt={obt}"
                else:
                    r["detalhe"] += " (a certa não estava entre as opções)"
            elif pediu_periodo:
                r["detalhe"] = "pediu o período (422)"
            elif st != 200:
                r["detalhe"] = f"não respondeu ({st}/{tipo or '-'})"
            elif not r["semantico"]:
                r["detalhe"] = f"respondeu {intencao_obt} ≠ {q['intencao']}"
            if r["semantico"] and st == 200 and q["check"] != "so_intencao":
                esp = esperado_ext(q["check"], q["params"], orac)
                try:
                    obt = obtido_ext(q["check"], d)
                except Exception as e:  # noqa: BLE001
                    obt = None
                    r["detalhe"] = f"erro ao extrair valor: {type(e).__name__}"
                r["numerico"] = confere_valor(q["check"], esp, obt)
                r["detalhe"] = r["detalhe"] or f"esp={esp} · obt={obt}"
            elif r["semantico"]:
                r["detalhe"] = r["detalhe"] or "intenção certa (sem gabarito numérico)"
        res.append(r)
    return res


def _pct(k, n):
    if n == 0:
        return "—"
    lo, hi = wilson(k, n)
    return f"{k}/{n} ({100*k/n:.1f}%) · IC95% [{100*lo:.1f}% – {100*hi:.1f}%]"


def _s(v):
    return "—" if v is None else ("✅" if v else "❌")


def relatorio(res):
    agora = dt.datetime.now().astimezone().strftime("%d/%m/%Y %H:%M (UTC%z)")
    resp = [r for r in res if r["intencao"] not in NAO_RESPONDER]
    nao = [r for r in res if r["intencao"] in NAO_RESPONDER]
    dec_ok = sum(r["decisao"] for r in res)
    sem_ok = sum(bool(r["semantico"]) for r in resp)
    num = [r for r in resp if r["numerico"] is not None]
    num_ok = sum(r["numerico"] for r in num)
    resp_certa = [r for r in resp if r["semantico"] and r["numerico"] is not False]
    nao_ok = sum(r["decisao"] for r in nao)
    L = [
        "# Avaliação de generalização: perguntas de pessoas de fora da equipe",
        "",
        "Parecer da banca final, F01. Gerado por `scripts/avaliar_ineditas_externas.py`.",
        "",
        f"- **Data:** {agora} · **alvo:** FastAPI TestClient (ponta a ponta, base demo SEED=42)",
        f"- **Congelamento:** commit `{_git('rev-parse', '--short', 'HEAD')}` · modelo "
        f"`intellix_nlu_v1.2.0.pt` SHA-256 `{_sha_modelo()[:16]}…` · limiar {LIMIAR}",
        f"- **Perguntas:** {len(res)} de 32 pessoas · {len(resp)} deveriam ser respondidas "
        f"(uma das 12 intenções) · {len(nao)} não deveriam "
        f"({sum(r['intencao']=='fora_de_escopo' for r in nao)} fora do escopo, "
        f"{sum(r['intencao']=='nao_se_encaixa' for r in nao)} sem intenção correspondente)",
        "",
        "## Resumo",
        "",
        "| Medida | Resultado |",
        "|---|---|",
        f"| **Decisão certa** (respondeu ou não respondeu como devia), todas | **{_pct(dec_ok, len(res))}** |",
        f"| Não responder, nas que não deviam ser respondidas | {_pct(nao_ok, len(nao))} |",
        f"| Intenção certa, nas que deviam ser respondidas | {_pct(sem_ok, len(resp))} |",
        f"| Valor confere, nas respondidas com a intenção certa e valor conferível | {_pct(num_ok, len(num))} |",
        f"| **Resposta certa** (intenção certa e, quando conferível, valor certo), nas que deviam ser respondidas | **{_pct(len(resp_certa), len(resp))}** |",
        f"| Resposta certa admitida uma confirmação do usuário (política de ambiguidade; métrica separada) | {_pct(len(resp_certa) + sum(1 for r in resp if r['confirmacao']), len(resp))} |",
        f"| Pedidos de confirmação: nas que deviam ser respondidas / nas que não deviam | {sum(1 for r in resp if r['confirmacao'] is not None)} / {sum(1 for r in nao if r['tipo'] == 'ambiguidade')} |",
        "",
        "> Intervalos de Wilson (95%). A amostra de perguntas respondíveis é pequena,",
        "> então o intervalo é largo: ele expressa a incerteza real da medida.",
        "",
    ]
    # não responder: por tipo e erros
    L += ["## Perguntas que não deviam ser respondidas", "",
          "| Rótulo | Não respondeu | Respondeu (erro) |", "|---|---:|---:|"]
    for rot in ("fora_de_escopo", "nao_se_encaixa"):
        g = [r for r in nao if r["intencao"] == rot]
        L.append(f"| `{rot}` | {sum(r['decisao'] for r in g)}/{len(g)} | {sum(not r['decisao'] for r in g)} |")
    tipos = Counter(f"{r['status']}/{r['tipo'] or '-'}" for r in nao if r["decisao"])
    L += ["", "Como o sistema deixou de responder: " +
          ", ".join(f"{k}: {v}" for k, v in tipos.most_common()) + ".", ""]
    errados = [r for r in nao if not r["decisao"]]
    if errados:
        L += ["Respondidas indevidamente (o filtro de domínio aceitou e o modelo classificou "
              "com confiança acima do limiar):", "",
              "| ID | Pergunta | Rótulo | Respondeu como | Confiança |", "|---|---|---|---|---:|"]
        for r in errados:
            L.append(f"| {r['id']} | {r['pergunta']} | `{r['intencao']}` | `{r['intencao_obtida']}` | "
                     f"{r['confianca'] if r['confianca'] is not None else '—'} |")
        L.append("")
    # responder: por intenção
    porint = defaultdict(lambda: [0, 0])
    for r in resp:
        porint[r["intencao"]][1] += 1
        porint[r["intencao"]][0] += r in resp_certa
    L += ["## Perguntas que deviam ser respondidas", "",
          "| Intenção do gabarito | Resposta certa |", "|---|---:|"]
    for k, (a, t) in sorted(porint.items(), key=lambda kv: -kv[1][1]):
        L.append(f"| `{k}` | {a}/{t} |")
    L += ["", "| ID | Pergunta | Esperado | Decisão | Intenção | Valor | Obtido / detalhe |",
          "|---|---|---|:-:|:-:|:-:|---|"]
    for r in resp:
        L.append(f"| {r['id']} | {r['pergunta']} | `{r['intencao']}` | {_s(r['decisao'])} | "
                 f"{_s(r['semantico'])} | {_s(r['numerico'])} | {r['detalhe']} |")
    L += ["", "## Todas as perguntas que não deviam ser respondidas", "",
          "| ID | Pergunta | Rótulo | Decisão | Obtido |", "|---|---|---|:-:|---|"]
    for r in nao:
        L.append(f"| {r['id']} | {r['pergunta']} | `{r['intencao']}` | {_s(r['decisao'])} | {r['detalhe']} |")
    L += ["", "## Método", "",
          "- **Coleta:** formulário anônimo (Google Forms), divulgado a colegas de trabalho dos "
          "integrantes, sem exemplos de perguntas do sistema; 32 respostas, 148 perguntas "
          "(1 campo sem pergunta excluído; nenhuma pergunta corrigida).",
          "- **Gabarito:** dois rotuladores independentes (14 opções: as 12 intenções, "
          "`fora_de_escopo` e `nao_se_encaixa`); divergências decididas em conjunto. A "
          "concordância está em `docs/evidencias/concordancia_rotuladores_ineditas_externas.md`.",
          "- **Períodos:** explícitos como escritos; relativos resolvidos com a referência do "
          "/chat na data da execução (hoje, limitado à última venda da base); não informados "
          "seguem o padrão documentado do sistema (ano corrente). As resoluções estão no campo "
          "`nota` de `docs/perguntas_ineditas_externas.jsonl`.",
          "- **Valor:** recomputado em Python puro a partir do seed (mesmo oráculo de "
          "`gabarito_numerico.py`), independente do SQL. Nos rankings, confere o 1º colocado.",
          "- **Limite:** o gabarito aponta a intenção mais próxima do que a pessoa quis saber; "
          "em perguntas compostas ou mais específicas que a intenção (\"ticket por canal\"), "
          "acertar a intenção não significa responder tudo o que foi perguntado.",
          "", "## Reproduzir", "", "```bash",
          "PGPASSWORD=... ./scripts/configurar_reproducao.sh",
          "DATABASE_URL=postgresql://... NLU_BACKEND=modelo \\",
          "EMPRESA_ID=00000000-0000-0000-0000-000000000001 \\",
          "    python scripts/avaliar_ineditas_externas.py --saida docs/evidencias",
          "```", ""]
    return "\n".join(L) + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    ap.add_argument("--arquivo", default=str(ARQ))
    ap.add_argument("--saida", default=None)
    args = ap.parse_args()
    if not os.environ.get("DATABASE_URL"):
        sys.exit("precisa de DATABASE_URL (banco semeado) e NLU_BACKEND=modelo.")
    perguntas = [json.loads(l) for l in Path(args.arquivo).read_text(encoding="utf-8").splitlines() if l.strip()]
    res = avaliar(perguntas)
    resp = [r for r in res if r["intencao"] not in NAO_RESPONDER]
    print(f"decisão certa: {sum(r['decisao'] for r in res)}/{len(res)}")
    print(f"resposta certa (respondíveis): "
          f"{sum(1 for r in resp if r['semantico'] and r['numerico'] is not False)}/{len(resp)}")
    if args.saida:
        destino = Path(args.saida)
        destino.mkdir(parents=True, exist_ok=True)
        stamp = dt.datetime.now().strftime("%Y-%m-%d_%H%M")
        md = destino / f"avaliacao_ineditas_externas_{stamp}.md"
        md.write_text(relatorio(res), encoding="utf-8")
        with open(destino / f"avaliacao_ineditas_externas_{stamp}.csv", "w", newline="", encoding="utf-8") as f:
            cols = ["id", "pergunta", "intencao", "check", "status", "tipo", "intencao_obtida",
                    "confianca", "decisao", "semantico", "numerico", "confirmacao", "detalhe"]
            w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
            w.writeheader()
            w.writerows(res)
        print(f"Relatório: {md}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
