#!/usr/bin/env python3
"""
latencia_producao.py — latência ponta a ponta na versão publicada, em
configuração normal (limitador de requisições LIGADO) e com partida a frio.

Parecer da banca (correções para a nota final): "medir latência ponta a ponta
em produção com rate limit ativo e cenário de cold start". Os testes anteriores
desligaram o limitador (LIMITE_REQUISICOES=0) para medir capacidade; este não
mexe em nada no servidor.

Três fases, medidas do computador de quem roda o script até a API publicada
(rede pública, TLS e login incluídos, como o usuário real):

  1. Partida a frio: a 1ª pergunta depois de o serviço ficar parado. A camada
     gratuita do Render suspende a instância após ~15 min sem requisições; a
     1ª pergunta inclui acordar a instância, carregar o modelo e abrir o pool.
     Deixe o sistema SEM USO por pelo menos 20 minutos antes de rodar.
  2. Operação normal: as 100 perguntas de validação, espaçadas para ficar
     abaixo do limite de 30 por minuto (padrão: 1 a cada 2,2 s, ~27/min).
     Nenhuma deve receber 429.
  3. Limitador: uma rajada de perguntas seguidas; acima de 30 no minuto, a
     API deve responder 429 (limite_requisicoes).

Uso (na raiz do repositório, com frontend/.env.local preenchido):
    python scripts/latencia_producao.py --email voce@exemplo.com \\
        --minutos-parado 25 --saida docs/evidencias
A senha é pedida no terminal e não é gravada.
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import statistics
import sys
import time
import urllib.request
from collections import Counter
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "scripts"))
from avaliar_100_perguntas import ARQ_PERGUNTAS, _post, ler_perguntas, obter_token  # noqa: E402

URL_PADRAO = "https://intellix-backend-3fu4.onrender.com"


def _q(valores, p):
    v = sorted(valores)
    if not v:
        return float("nan")
    k = (len(v) - 1) * p
    i = int(k)
    return v[i] + (v[min(i + 1, len(v) - 1)] - v[i]) * (k - i)


def _estado(status, dados):
    det = dados.get("detail") if isinstance(dados.get("detail"), dict) else {}
    tipo = det.get("tipo") or dados.get("tipo") or ""
    return f"{status} {tipo}".strip()


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    ap.add_argument("--url", default=URL_PADRAO)
    ap.add_argument("--email", default="", help="login do site (obrigatório em produção)")
    ap.add_argument("--minutos-parado", type=int, default=None,
                    help="há quantos minutos o sistema estava sem uso antes de rodar (vai para o relatório)")
    ap.add_argument("--intervalo", type=float, default=2.2, help="segundos entre perguntas na fase 2")
    ap.add_argument("--n", type=int, default=100, help="quantas perguntas na fase 2")
    ap.add_argument("--rajada", type=int, default=35, help="perguntas na fase 3 (0 = pular)")
    ap.add_argument("--timeout", type=float, default=120.0)
    ap.add_argument("--saida", default=None)
    args = ap.parse_args()

    base = args.url.rstrip("/")
    chat = f"{base}/chat"
    perguntas = ler_perguntas(ARQ_PERGUNTAS)[: args.n]
    token = obter_token(args.email) if args.email else ""
    linhas = []

    # Fase 1: partida a frio (a 1ª requisição já é o /chat, como o usuário faria)
    print("Fase 1: partida a frio...", flush=True)
    st, dados, ms_fria = _post(chat, perguntas[0]["pergunta"], args.timeout, token)
    linhas.append(dict(fase="fria", n=perguntas[0]["n"], pergunta=perguntas[0]["pergunta"],
                       estado=_estado(st, dados), ms=round(ms_fria, 1)))
    t_ok = time.perf_counter()
    with urllib.request.urlopen(f"{base}/health", timeout=30) as r:
        r.read()
    ms_health = (time.perf_counter() - t_ok) * 1000
    print(f"  1ª pergunta: {ms_fria/1000:.2f} s ({_estado(st, dados)}); /health logo depois: {ms_health:.0f} ms")
    if st in (401, 403):
        sys.exit("\nA API recusou o login (HTTP %d). O token veio de outro projeto do Supabase: defina\n"
                 "$env:SUPABASE_URL e $env:SUPABASE_ANON_KEY com os dados do Supabase de PRODUÇÃO\n"
                 "(os mesmos do site publicado) e rode de novo, depois de outros 20 minutos sem uso." % st)

    # Fase 2: operação normal, abaixo do limite
    print(f"Fase 2: {len(perguntas)} perguntas, 1 a cada {args.intervalo} s...", flush=True)
    time.sleep(args.intervalo)
    for i, q in enumerate(perguntas, 1):
        t0 = time.perf_counter()
        st, dados, ms = _post(chat, q["pergunta"], args.timeout, token)
        linhas.append(dict(fase="normal", n=q["n"], pergunta=q["pergunta"], estado=_estado(st, dados), ms=round(ms, 1)))
        if i % 20 == 0:
            print(f"  {i}/{len(perguntas)}", flush=True)
        resto = args.intervalo - (time.perf_counter() - t0)
        if resto > 0:
            time.sleep(resto)

    # Fase 3: rajada contra o limitador
    if args.rajada:
        print(f"Fase 3: rajada de {args.rajada} perguntas...", flush=True)
        time.sleep(61)  # janela limpa: o limite é por minuto
        for k in range(args.rajada):
            q = perguntas[k % len(perguntas)]
            st, dados, ms = _post(chat, q["pergunta"], args.timeout, token)
            linhas.append(dict(fase="rajada", n=q["n"], pergunta=q["pergunta"], estado=_estado(st, dados), ms=round(ms, 1)))

    normal = [l for l in linhas if l["fase"] == "normal"]
    lat = [l["ms"] for l in normal if not l["estado"].startswith("429")]
    n429_normal = sum(l["estado"].startswith("429") for l in normal)
    rajada = [l for l in linhas if l["fase"] == "rajada"]
    n429_raj = sum(l["estado"].startswith("429") for l in rajada)
    acima3 = sum(x > 3000 for x in lat)
    agora = dt.datetime.now().astimezone()
    md = [
        f"# Latência ponta a ponta em produção, limitador ligado — {agora:%d/%m/%Y %H:%M} (UTC{agora:%z})",
        "",
        f"- **Alvo:** `{base}` (versão publicada) · **login:** {'sim' if token else 'não'} · "
        f"**limitador:** ligado (configuração normal; nada foi alterado no servidor)",
        f"- **Medido de:** computador do avaliador, pela internet (rede, TLS, API, modelo e banco incluídos)",
        f"- **Sem uso antes da execução:** {args.minutos_parado} min" if args.minutos_parado is not None
        else "- **Sem uso antes da execução:** não informado",
        "",
        "## 1. Partida a frio",
        "",
        f"- **1ª pergunta:** {ms_fria/1000:.2f} s (`{linhas[0]['estado']}`)",
        f"- **/health logo em seguida:** {ms_health:.0f} ms (instância já acordada)",
        "",
        "> Na camada gratuita, a instância é suspensa após cerca de 15 minutos sem uso;",
        "> a 1ª pergunta inclui reativá-la, carregar o modelo e abrir as conexões.",
        "",
        f"## 2. Operação normal ({len(normal)} perguntas, 1 a cada {args.intervalo} s)",
        "",
        "| Medida | Valor |",
        "|---|---:|",
        f"| Mediana | {statistics.median(lat):.0f} ms |" if lat else "| Mediana | — |",
        f"| Média | {statistics.mean(lat):.0f} ms |" if lat else "| Média | — |",
        f"| Percentil 95 | {_q(lat, 0.95):.0f} ms |",
        f"| Máximo | {max(lat):.0f} ms |" if lat else "| Máximo | — |",
        f"| Acima de 3 s | {acima3} de {len(lat)} |",
        f"| Bloqueadas pelo limitador (429) | {n429_normal} |",
        "",
        "Respostas por estado: " + ", ".join(f"{k}: {v}" for k, v in Counter(l["estado"] for l in normal).most_common()) + ".",
        "",
    ]
    if rajada:
        md += [f"## 3. Limitador ({len(rajada)} perguntas seguidas)", "",
               f"- **{len(rajada) - n429_raj}** atendidas e **{n429_raj}** bloqueadas com 429 "
               f"(limite de 30 perguntas por minuto por cliente).",
               "- Respostas por estado: " + ", ".join(f"{k}: {v}" for k, v in Counter(l["estado"] for l in rajada).most_common()) + ".", ""]
    md += ["## Reproduzir", "", "```bash",
           "python scripts/latencia_producao.py --email <login> --minutos-parado <min> --saida docs/evidencias",
           "```", ""]
    rel = "\n".join(md)
    print("\n" + rel)
    if args.saida:
        d = Path(args.saida)
        d.mkdir(parents=True, exist_ok=True)
        stamp = agora.strftime("%Y-%m-%d_%H%M")
        (d / f"latencia_producao_{stamp}.md").write_text(rel, encoding="utf-8")
        with open(d / f"latencia_producao_{stamp}.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=["fase", "n", "pergunta", "estado", "ms"])
            w.writeheader()
            w.writerows(linhas)
        print(f"Relatório: {d / f'latencia_producao_{stamp}.md'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
