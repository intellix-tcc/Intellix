"""Gera saida/textos_tc.md: os trechos do TC que dependem dos resultados, prontos para colar.

Lê apenas arquivos produzidos pelos outros programas do experimento:
  saida/preparacao.md, saida/concordancia.md, saida/auditoria_coincidencias.md,
  dados/CONGELADO.json, <saida>/resultados.md e <saida>/comparacao.json.
Não calcula nenhuma métrica nova: copia tabelas e números desses arquivos.
O que não existir ainda sai como [PENDENTE]. A análise das falhas (5.10.6) e a
conclusão são escritas pelo grupo e não são geradas aqui.

Uso: python gerar_textos_tc.py [--saida saida]
"""
import argparse
import datetime as dt
import json
import re
from pathlib import Path

AQUI = Path(__file__).resolve().parent
DADOS, SAIDA_PADRAO = AQUI / "dados", AQUI / "saida"
PEND = "[PENDENTE]"


def ler(p):
    return p.read_text(encoding="utf-8") if p.exists() else None


def secao(md, titulo):
    """Trecho de um .md que começa no cabeçalho `titulo` e vai até o próximo cabeçalho de mesmo nível."""
    if not md:
        return None
    m = re.search(rf"^(#+) {re.escape(titulo)}.*?$", md, re.M)
    if not m:
        return None
    nivel = len(m.group(1))
    resto = md[m.end():]
    fim = re.search(rf"^#{{1,{nivel}}} ", resto, re.M)
    return resto[: fim.start() if fim else len(resto)].strip()


def br(x, casas=3):
    return f"{x:.{casas}f}".replace(".", ",")


def comp_item(comp, medida, config):
    return next((c for c in comp if c["medida"] == medida and c["config"] == config), None)


def veredito(d):
    """Regra fixada antes dos resultados (seção 4.13.5): IC95% da diferença D - A no F1 macro."""
    if d["dif_inf"] > 0:
        return "sustentada", "supported"
    if d["dif_sup"] < 0:
        return "refutada, com desempenho inferior da configuração D", "refuted, with lower performance for configuration D"
    return "inconclusiva", "inconclusive"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--saida", default=str(SAIDA_PADRAO))
    out = Path(ap.parse_args().saida)

    prep, conc = ler(SAIDA_PADRAO / "preparacao.md"), ler(SAIDA_PADRAO / "concordancia.md")
    aud, res = ler(SAIDA_PADRAO / "auditoria_coincidencias.md"), ler(out / "resultados.md")
    cong = json.loads(ler(DADOS / "CONGELADO.json")) if (DADOS / "CONGELADO.json").exists() else None
    comp = json.loads(ler(out / "comparacao.json")) if (out / "comparacao.json").exists() else None

    n_pessoas = re.search(r"de (\d+) participantes", prep or "")
    n_pessoas = n_pessoas.group(1) if n_pessoas else PEND
    n_aval = re.search(r"\*\*Perguntas:\*\* (\d+)", res or "")
    n_aval = n_aval.group(1) if n_aval else PEND
    kap = {r: re.search(rf"\| {r} \| Todas \| \d+ \| ([\d,]+%) \| ([\d,]+) \|", conc or "") for r in ("Decisão", "Classe", "Clareza")}
    kap = {r: (m.group(1), m.group(2)) if m else (PEND, PEND) for r, m in kap.items()}
    coinc = re.findall(r"\| (Treino do modelo 1\.2\.1|Desenvolvimento \(inclui as 148\)|Repetidas dentro do teste) \| \d+ \| (\d+) \|", aud or "")
    coinc = dict(coinc)
    # perguntas excluídas: contadas no arquivo de exclusão (uma pergunta pode coincidir com treino e desenvolvimento)
    excl = len((ler(DADOS / "excluidas.jsonl") or "").splitlines()) if (DADOS / "excluidas.jsonl").exists() else PEND
    quando = dt.datetime.fromisoformat(cong["congelado_em"]).strftime("%d/%m/%Y, às %Hh%M") if cong else PEND

    L = ["# Textos para o TC gerados a partir dos resultados", "",
         f"Gerado em {dt.datetime.now():%d/%m/%Y %H:%M}. Cada bloco indica onde colar. Confira cada número contra o arquivo de origem citado.",
         "A análise das falhas (5.10.6), a conclusão e a resposta à pergunta de pesquisa são escritas pelo grupo.", ""]

    # Hipótese
    v_pt = v_en = PEND
    frase_h = PEND
    if comp:
        a, d = comp_item(comp, "F1 macro (13 classes)", "A"), comp_item(comp, "F1 macro (13 classes)", "D")
        v_pt, v_en = veredito(d)
        frase_h = (f"O F1 macro foi de {br(a['valor'])} na configuração A e de {br(d['valor'])} na configuração D, "
                   f"uma diferença de {br(d['dif_A'])} (IC95% de {br(d['dif_inf'])} a {br(d['dif_sup'])}). "
                   f"Pelo critério definido antes da execução, a hipótese H1 é considerada {v_pt}.")

    L += ["## Resumo (substituir os [PENDENTE])", "",
          f"- perguntas: **{n_aval}**; pessoas: **{n_pessoas}**",
          f"- concordância: kappa de Cohen de **{kap['Decisão'][1]}** na decisão e de **{kap['Classe'][1]}** na classe",
          f"- resultados: {frase_h}", "",
          "## Abstract", "",
          f"- questions: **{n_aval}**; people: **{n_pessoas}**",
          f"- agreement: Cohen's kappa of **{kap['Decisão'][1].replace(',', '.')}** for the decision and **{kap['Classe'][1].replace(',', '.')}** for the class",
          (f"- results: macro F1 was {a['valor']:.3f} for configuration A and {d['valor']:.3f} for configuration D, a difference of "
           f"{d['dif_A']:.3f} (95% CI {d['dif_inf']:.3f} to {d['dif_sup']:.3f}); by the criterion set before the run, H1 is {v_en}.") if comp else f"- results: {PEND}",
          "",
          "## 4.13.1", "", f"Trocar \"Do total, [PENDENTE: número] perguntas foram excluídas\" por: Do total, **{excl}** perguntas foram excluídas.",
          f"Fonte: saida/auditoria_coincidencias.md. Perguntas avaliadas: {n_aval}.", "",
          "## 4.13.2", "",
          f"- congelado em: **{quando}** (dados/CONGELADO.json)",
          f"- coincidências com o treino: **{coinc.get('Treino do modelo 1.2.1', PEND)}**; com o desenvolvimento: **{coinc.get('Desenvolvimento (inclui as 148)', PEND)}**", ""]

    L += ["## 5.10.1 Amostra e concordância", "",
          f"Foram avaliadas {n_aval} perguntas de {n_pessoas} participantes, depois da exclusão de {excl} perguntas que coincidiam com o treino ou com o desenvolvimento. "
          f"A concordância entre as avaliadoras, antes do consenso, foi de {kap['Decisão'][0]} na decisão (kappa {kap['Decisão'][1]}), "
          f"de {kap['Classe'][0]} na classe (kappa {kap['Classe'][1]}) e de {kap['Clareza'][0]} na clareza (kappa {kap['Clareza'][1]}). "
          "As divergências foram resolvidas em conjunto, e o gabarito final foi congelado antes do ajuste do detector.", "",
          "Tabela: composição da amostra (de saida/resultados.md)", "", secao(res, "Composição") or PEND, "",
          "Tabela: concordância antes do consenso (de saida/concordancia.md)", "",
          "\n".join(l for l in (conc or PEND).splitlines() if l.startswith("|") and ("Todas" in l or l.startswith("| Rótulo") or l.startswith("|---"))), ""]

    L += ["## 5.10.2 Classificação de intenções", "",
          "Tabelas de precisão, revocação, F1 e exemplos por classe (de saida/resultados.md). Figuras: saida/matriz_A.png a matriz_D.png.", ""]
    for c in "AD":
        L += [f"### Configuração {c}", "", secao(res, f"Classificação por classe: configuração {c}") or PEND, ""]
    L += ["As tabelas das configurações B e C estão em saida/resultados.md; se couberem, entram também, ou vão para o Apêndice C.", ""]

    L += ["## 5.10.3 Comparação entre as configurações", "", frase_h, ""]
    if comp:
        for c in "BC":
            x = comp_item(comp, "F1 macro (13 classes)", c)
            L.append(f"- Configuração {c}: F1 macro {br(x['valor'])}, diferença para A de {br(x['dif_A'])} (IC95% de {br(x['dif_inf'])} a {br(x['dif_sup'])}).")
        for med in ("F1 fora do escopo", "Acerto global das decisões", "F1 ponta a ponta"):
            a_, d_ = comp_item(comp, med, "A"), comp_item(comp, med, "D")
            L.append(f"- {med}: A {br(a_['valor'])}, D {br(d_['valor'])}, diferença {br(d_['dif_A'])} (IC95% de {br(d_['dif_inf'])} a {br(d_['dif_sup'])}).")
    L += ["", "Tabela: comparação (de saida/resultados.md). Figura: saida/diferencas.png.", "", secao(res, "Comparação entre configurações") or PEND, ""]

    L += ["## 5.10.4 Entidades e parâmetros", "", secao(res, "Reconhecimento de entidades") or f"{PEND}: tabela de entidades (aparece em resultados.md quando o gabarito tem trechos)", "",
          secao(res, "Resolução dos parâmetros") or PEND, ""]
    L += ["## 5.10.5 Avaliação ponta a ponta", "", secao(res, "Avaliação ponta a ponta") or PEND, "",
          "Rodada assistida, com uma confirmação do usuário:", "", secao(res, "Rodada assistida") or PEND, ""]
    L += ["## Identificação da execução (para o Apêndice C)", "", (res or PEND).split("## Composição")[0].strip(), ""]

    destino = out / "textos_tc.md"
    destino.write_text("\n".join(str(x) for x in L) + "\n", encoding="utf-8")
    print(destino)


if __name__ == "__main__":
    main()
