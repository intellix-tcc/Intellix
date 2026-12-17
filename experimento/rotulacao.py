#!/usr/bin/env python3
"""Da planilha do formulário ao gabarito congelado.

  1. python rotulacao.py planilhas respostas.csv      -> dados/perguntas.jsonl e uma planilha por rotulador
  2. python rotulacao.py concordancia                 -> saida/concordancia.md e dados/consenso.xlsx
  3. python rotulacao.py gabarito                     -> dados/gabarito.jsonl
  4. python rotulacao.py auditar                      -> saida/auditoria_coincidencias.md
     python rotulacao.py auditar excluir              -> tira do gabarito as coincidentes (dados/excluidas.jsonl)
  5. python rotulacao.py congelar                     -> dados/CONGELADO.json (fazer commit em seguida)
"""
import csv
import datetime as dt
import hashlib
import json
import random
import re
import subprocess
import sys
import unicodedata
from collections import Counter
from pathlib import Path

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

AQUI = Path(__file__).resolve().parent
RAIZ, DADOS, SAIDA = AQUI.parent, AQUI / "dados", AQUI / "saida"
# Cada pergunta vai para uma dupla, e as duas pessoas da
# dupla rotulam sem ver o trabalho uma da outra. Para mudar as duplas, altere
# aqui ANTES de gerar as planilhas.
DUPLAS = (("Amanda", "Ilana"),)

DECISOES = ["Responder", "Recusar", "Pedir esclarecimento"]
CLASSES = ["total_vendas_periodo", "top_produtos", "ticket_medio", "quantidade_vendas", "top_clientes",
           "desempenho_vendedor", "produtos_sem_saida", "comparacao_periodos", "variacao_periodo",
           "vendas_por_canal", "vendas_por_categoria", "vendas_por_pagamento",
           "unidades_vendidas", "melhor_mes", "fora_do_escopo", "sem_intencao_unica"]
TIPOS = ["Clara", "Ambígua", "Incompleta"]
TRECHOS = ["PERIODO", "DATA", "PRODUTO", "CATEGORIA", "CLIENTE", "VENDEDOR", "CANAL", "PAGAMENTO", "NUMERO"]
DATAS = ["Início", "Fim", "Início 2", "Fim 2"]
COLUNAS = ["id", "Pergunta", "Decisão", "Classe", "Clareza"] + DATAS + [f"Trecho {t}" for t in TRECHOS] + ["Outra classe possível", "Observação"]
# Colunas do formulário usado na coleta (criar_formulario_intellix.gs): a Parte 1 tem até cinco
# perguntas livres (amostra natural) e a Parte 2, cinco situações de um dos três blocos, escolhido
# pelo mês de aniversário (amostra de cobertura planejada).
AMOSTRA = [("Parte 1", "natural"), ("bloco", "cobertura planejada")]
ACEITE, EQUIPE, EMAIL, MES = "Declaro que tenho 18 anos", "Você faz parte da equipe", "Seu e-mail", "Em que mês"
BLOCOS = {"Janeiro": "bloco A", "Maio": "bloco B", "Setembro": "bloco C"}


def chave(t):
    """Critério da auditoria: sem acento, maiúscula, pontuação e espaço repetido."""
    s = "".join(c for c in unicodedata.normalize("NFKD", str(t).lower()) if not unicodedata.combining(c))
    return " ".join(re.findall(r"[a-z0-9]+", s))


def ler_jsonl(p):
    return [json.loads(x) for x in open(p, encoding="utf-8") if x.strip()]


def gravar_jsonl(p, linhas):
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        f.writelines(json.dumps(x, ensure_ascii=False) + "\n" for x in linhas)


def arquivo_rotulos(nome):
    return DADOS / f"rotulos_{nome.replace(' ', '_')}.xlsx"


# ----------------------------------------------------------------- 1. planilhas
def planilhas(arquivo):
    """Lê o CSV baixado do Forms (que tem e-mails e NÃO vai ao repositório) e aplica as regras de inclusão:
    aceite do termo; quem marcou que faz parte da equipe é excluído; campos vazios não viram pergunta.
    Os e-mails viram códigos de autor (P01, P02...) e não são gravados."""
    with open(arquivo, encoding="utf-8-sig", newline="") as f:
        linhas = list(csv.DictReader(f))
    col = lambda pref: next(c for c in linhas[0] if c.startswith(pref))
    aceite, equipe, email, mes = col(ACEITE), col(EQUIPE), col(EMAIL), col(MES)
    sem_aceite = [x for x in linhas if not x[aceite].startswith("Concordo")]
    da_equipe = [x for x in linhas if x[aceite].startswith("Concordo") and x[equipe].strip() == "Sim"]
    validos = [x for x in linhas if x[aceite].startswith("Concordo") and x[equipe].strip() != "Sim"]
    autores, perguntas, vazias = {}, [], 0
    for x in validos:
        autor = autores.setdefault(x[email].strip().lower(), f"P{len(autores) + 1:02d}")
        bloco = next(b for m, b in BLOCOS.items() if x[mes].startswith(m))
        for c, txt in x.items():
            am = next((a for pref, a in AMOSTRA if c.startswith(pref)), None)
            if am is None or (am != "natural" and not c.startswith(bloco)):
                continue
            txt = " ".join((txt or "").split())
            if not txt:
                vazias += 1
                continue
            perguntas.append({"id": f"T{len(perguntas) + 1:03d}", "autor": autor, "amostra": am,
                              "origem": c, "pergunta": txt})
    # cada dupla recebe a mesma quantidade de cada campo do formulário
    for k, q in enumerate(sorted(perguntas, key=lambda z: (z["origem"], z["autor"]))):
        q["dupla"] = k % len(DUPLAS)
    gravar_jsonl(DADOS / "perguntas.jsonl", perguntas)
    for k, (d, nome) in enumerate((d, n) for d, dupla in enumerate(DUPLAS) for n in dupla):
        ordem = [q for q in perguntas if q["dupla"] == d]
        random.Random(2026 + k).shuffle(ordem)   # ordens diferentes, sem mostrar autor nem origem
        planilha(arquivo_rotulos(nome), nome, [{"id": q["id"], "Pergunta": q["pergunta"]} for q in ordem])
        print(f"{arquivo_rotulos(nome).name}: {len(ordem)} perguntas")
    por = Counter(q["amostra"] for q in perguntas)
    resumo = [f"# Preparação das perguntas ({dt.datetime.now():%d/%m/%Y %H:%M})", "",
              f"- Arquivo de origem (SHA-256): `{hashlib.sha256(open(arquivo, 'rb').read()).hexdigest()}`",
              f"- Envios: {len(linhas)}; sem aceite do termo: {len(sem_aceite)}; "
              f"excluídos por marcar que fazem parte da equipe: {len(da_equipe)}",
              f"- Envios válidos: {len(validos)}, de {len(autores)} participantes",
              f"- Perguntas: {len(perguntas)} (natural: {por['natural']}; "
              f"cobertura planejada: {por['cobertura planejada']}); campos vazios: {vazias}"]
    SAIDA.mkdir(exist_ok=True)
    (SAIDA / "preparacao.md").write_text("\n".join(resumo) + "\n", encoding="utf-8")
    print("\n".join(resumo[2:]))


def planilha(caminho, titulo, linhas, extras=()):
    wb, cab = Workbook(), COLUNAS[:2] + list(extras) + COLUNAS[2:]
    ws = wb.active
    ws.title = "Rotular"
    fonte, azul, amarelo = "Arial", PatternFill("solid", fgColor="1F3864"), PatternFill("solid", fgColor="FFF9DB")
    ws.append(cab)
    for c in ws[1]:
        c.font, c.fill = Font(name=fonte, bold=True, color="FFFFFF", size=10), azul
        c.alignment = Alignment(wrap_text=True, vertical="center")
    for x in linhas:
        ws.append([x.get(c) for c in cab])
    for row in ws.iter_rows(min_row=2):
        for c in row:
            nome = cab[c.column - 1]
            c.font = Font(name=fonte, size=10)
            c.alignment = Alignment(wrap_text=nome in ("Pergunta", "Observação") or nome in extras, vertical="top")
            if nome in COLUNAS[2:]:
                c.fill = amarelo
            if nome in DATAS:
                c.number_format = "dd/mm/yyyy"
    larg = {"id": 7, "Pergunta": 60, "Decisão": 20, "Classe": 24, "Clareza": 13, "Outra classe possível": 24, "Observação": 30}
    for i, nome in enumerate(cab, 1):
        ws.column_dimensions[get_column_letter(i)].width = larg.get(nome, 34 if nome in extras else 15)
    n = max(len(linhas) + 1, 2)
    opc = wb.create_sheet("Opções")
    for j, (nome, vals) in enumerate((("Decisão", DECISOES), ("Classe", CLASSES), ("Clareza", TIPOS)), 1):
        for i, v in enumerate([nome] + vals, 1):
            opc.cell(i, j, v).font = Font(name=fonte, size=10, bold=i == 1)
        opc.column_dimensions[get_column_letter(j)].width = 26
        faixa = f"'Opções'!${get_column_letter(j)}$2:${get_column_letter(j)}${len(vals) + 1}"
        dv = DataValidation(type="list", formula1=faixa, allow_blank=True, showErrorMessage=True,
                            errorTitle="Opção inválida", error="Escolha um item da lista.")
        ws.add_data_validation(dv)
        for col in [nome] + (["Outra classe possível"] if nome == "Classe" else []):
            L = get_column_letter(cab.index(col) + 1)
            dv.add(f"{L}2:{L}{n}")
    aj = wb.create_sheet("Como preencher")
    for t in ("Preencha só as colunas amarelas. O manual de rotulação tem as regras completas.",
              "Não converse com ninguém do grupo sobre as perguntas antes de todos terminarem.",
              "Datas no formato dia/mês/ano. Deixe em branco quando a pergunta não tem período.",
              "Nos trechos, copie a parte da pergunta exatamente como foi escrita. Se houver dois do mesmo tipo, separe com ponto e vírgula.", "",
              "EXEMPLO: Quanto a Carla vendeu de tênis em maio de 2025?",
              "Decisão: Responder | Classe: desempenho_vendedor | Clareza: Clara",
              "Início: 01/05/2025 | Fim: 31/05/2025",
              "Trecho VENDEDOR: Carla | Trecho PRODUTO: tênis | Trecho PERIODO: maio de 2025"):
        aj.append([t])
        aj.cell(aj.max_row, 1).font = Font(name=fonte, size=11, bold=t.startswith("EXEMPLO"))
        aj.cell(aj.max_row, 1).alignment = Alignment(wrap_text=True, vertical="top")
    aj.column_dimensions["A"].width = 100
    ws.freeze_panes = "C2"
    ws.auto_filter.ref = f"A1:{get_column_letter(len(cab))}{n}"
    caminho.parent.mkdir(parents=True, exist_ok=True)
    wb.save(caminho)


def ler_planilha(p):
    ws = load_workbook(p, data_only=True)["Rotular"]
    cab = [c.value for c in ws[1]]
    out = {}
    for lin in ws.iter_rows(min_row=2, values_only=True):
        x = dict(zip(cab, lin))
        if x["id"]:
            out[x["id"]] = {k: (v.strip() if isinstance(v, str) else v) or None for k, v in x.items()}
    return out


# -------------------------------------------------------------- 2. concordância
def kappa(a, b):
    n = len(a)
    po = sum(x == y for x, y in zip(a, b)) / n
    ca, cb = Counter(a), Counter(b)
    pe = sum(ca[k] * cb[k] for k in ca) / n ** 2
    return po, (po - pe) / (1 - pe) if pe < 1 else 1.0


def normal(col, v):
    if v is None:
        return ""
    if isinstance(v, (dt.datetime, dt.date)):
        return v.strftime("%Y-%m-%d")
    if col in DATAS:
        m = re.fullmatch(r"(\d{1,2})/(\d{1,2})/(\d{4})", str(v))
        if not m:
            raise SystemExit(f"Data inválida: {v!r}. Use dia/mês/ano.")
        return f"{m[3]}-{int(m[2]):02d}-{int(m[1]):02d}"
    if col.startswith("Trecho"):
        return "; ".join(sorted(chave(x) for x in str(v).split(";") if x.strip()))
    return str(v)


def concordancia():
    qs = ler_jsonl(DADOS / "perguntas.jsonl")
    lidas = [tuple(ler_planilha(arquivo_rotulos(n)) for n in dupla) for dupla in DUPLAS]
    a, b = ({q["id"]: lidas[q["dupla"]][lado][q["id"]] for q in qs} for lado in (0, 1))
    falta = [(DUPLAS[q["dupla"]][lado], q["id"]) for lado, r in enumerate((a, b)) for q in qs
             if not (r[q["id"]]["Decisão"] and r[q["id"]]["Classe"] and r[q["id"]]["Clareza"])]
    if falta:
        raise SystemExit(f"{len(falta)} perguntas sem Decisão, Classe ou Clareza, por exemplo: {falta[:8]}")
    L = ["# Concordância antes do consenso", "",
         f"{len(qs)} perguntas. Cada uma foi rotulada por duas pessoas, sem comunicação entre elas.", "",
         "| Rótulo | Grupo | Perguntas | Concordância | Kappa de Cohen |", "|---|---|---:|---:|---:|"]
    for col in ("Decisão", "Classe", "Clareza"):
        for d, nomes in [*enumerate(" e ".join(x) for x in DUPLAS), (None, "Todas")]:
            g = [q["id"] for q in qs if d is None or q["dupla"] == d]
            if not g:
                continue
            po, k = kappa([a[i][col] for i in g], [b[i][col] for i in g])
            L.append(f"| {col} | {nomes} | {len(g)} | {100 * po:.1f}% | {k:.2f} |".replace(".", ","))
    for nome, cols in (("Período em datas", DATAS), ("Trechos de entidade", [f"Trecho {t}" for t in TRECHOS])):
        iguais = sum(all(normal(c, a[q["id"]][c]) == normal(c, b[q["id"]][c]) for c in cols) for q in qs)
        L.append(f"| {nome} (todas as colunas iguais) | Todas | {len(qs)} | {100 * iguais / len(qs):.1f}% | — |".replace(".", ","))
    cons, n_div = [], 0
    for q in qs:
        x, y = a[q["id"]], b[q["id"]]
        dif = [c for c in COLUNAS[2:-1] if normal(c, x[c]) != normal(c, y[c])]
        lin = {"id": q["id"], "Pergunta": q["pergunta"]}
        lin.update({c: x[c] for c in COLUNAS[2:-1] if c not in dif})
        lin["Divergências"] = "\n".join(f"{c}: {normal(c, x[c]) or '(vazio)'} × {normal(c, y[c]) or '(vazio)'}" for c in dif)
        n_div += bool(dif)
        cons.append(lin)
    cons.sort(key=lambda z: not z["Divergências"])
    planilha(DADOS / "consenso.xlsx", "Consenso", cons, extras=("Divergências",))
    L += ["", f"Perguntas com alguma divergência: {n_div}. Cada divergência está em `dados/consenso.xlsx` "
          "(primeira pessoa da dupla × segunda) e foi decidida em conjunto."]
    SAIDA.mkdir(exist_ok=True)
    (SAIDA / "concordancia.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))


# ------------------------------------------------------------------ 3. gabarito
def catalogo():
    sys.path.insert(0, str(RAIZ / "database"))
    import seed
    return {"PRODUTO": ("produto", [n for it in seed.CATALOGO.values() for n, _ in it]), "CATEGORIA": ("categoria", list(seed.CATALOGO)),
            "VENDEDOR": ("vendedor", seed.VENDEDORES),
            "CLIENTE": ("cliente", sorted({v["cliente"] for v in seed.gerar()[2]})),
            "CANAL": ("canal", {"loja": "loja", "loja fisica": "loja", "fisica": "loja", "balcao": "loja", "presencial": "loja", "site": "site",
                                "internet": "site", "online": "site", "on line": "site", "loja online": "site", "pela internet": "site",
                                "whatsapp": "whatsapp", "zap": "whatsapp", "whats": "whatsapp", "mensagem": "whatsapp", "marketplace": "marketplace"}),
            "PAGAMENTO": ("forma_pagamento", {"pix": "pix", "cartao de credito": "cartao_credito", "credito": "cartao_credito",
                                              "cartao de debito": "cartao_debito", "debito": "cartao_debito", "dinheiro": "dinheiro", "boleto": "boleto"})}


def recorte(tipo, trecho, cat):
    """Trecho -> valor cadastrado. Devolve None quando não é um valor único da base."""
    if tipo not in cat:
        return None, None
    dim, vals = cat[tipo]
    k = chave(trecho)
    if isinstance(vals, dict):
        return dim, vals.get(k)
    sing = lambda s: {p[:-1] if len(p) > 3 and p.endswith("s") else p for p in chave(s).split()} - {"de", "do", "da", "o", "a"}
    achados = [v for v in vals if sing(v) == sing(k)] or [v for v in vals if sing(k) and sing(k) <= sing(v)]
    return dim, achados[0] if len(achados) == 1 else None


def gabarito():
    cons, qs, cat = ler_planilha(DADOS / "consenso.xlsx"), ler_jsonl(DADOS / "perguntas.jsonl"), catalogo()
    out, avisos = [], []
    for q in qs:
        x = cons[q["id"]]
        if not (x["Decisão"] and x["Classe"]):
            raise SystemExit(f"{q['id']}: divergência ainda sem decisão em consenso.xlsx")
        acao = {"Responder": "responder", "Recusar": "recusar", "Pedir esclarecimento": "esclarecer"}[x["Decisão"]]
        classe = None if x["Classe"] == "sem_intencao_unica" else x["Classe"]
        ents = [[t, p.strip()] for t in TRECHOS for p in str(x[f"Trecho {t}"] or "").split(";") if p.strip()]
        for t, p in ents:
            if chave(p) not in chave(q["pergunta"]):
                avisos.append(f"{q['id']}: o trecho {p!r} não está na pergunta")
        params = {k: normal(c, x[c]) for k, c in zip(("ini", "fim", "ini2", "fim2"), DATAS) if x[c]}
        if acao == "responder":
            if classe in (None, "fora_do_escopo"):
                raise SystemExit(f"{q['id']}: decisão Responder exige uma intenção")
            if "ini" not in params:
                avisos.append(f"{q['id']}: Responder sem período preenchido")
            for t, p in ents:
                dim, v = recorte(t, p, cat)
                if dim and v:
                    params[dim] = v
                elif dim:
                    avisos.append(f"{q['id']}: {t} {p!r} não corresponde a um valor único da base; conferir")
        categoria = ("fora_do_escopo" if acao == "recusar" else "respondivel" if acao == "responder"
                     else "incompleta" if x["Clareza"] == "Incompleta" else "ambigua")
        # Pelo manual, "Outra classe possível" só vale para perguntas ambíguas; nas demais o campo é ignorado.
        outra = x["Outra classe possível"] if x["Clareza"] == "Ambígua" else None
        alt = [c for c in (classe, outra) if c and c not in ("sem_intencao_unica", "fora_do_escopo")]
        out.append({**q, "acao": acao, "classe": "fora_do_escopo" if acao == "recusar" else classe, "categoria": categoria,
                    "params": params, "entidades": ents, "alternativas": alt})
    gravar_jsonl(DADOS / "gabarito.jsonl", out)
    print(f"{len(out)} perguntas no gabarito: {dict(Counter(g['categoria'] for g in out))}")
    print("\n".join(["", f"{len(avisos)} pontos a conferir:"] + avisos) if avisos else "Nenhum aviso.")


# ------------------------------------------------------------------ 4. auditoria
def auditar(excluir=False):
    teste = ler_jsonl(DADOS / "perguntas.jsonl")
    ds = RAIZ / "ia training" / "dados" / "dataset.jsonl"
    if not ds.exists():
        subprocess.run([sys.executable, "gerar_dataset.py"], cwd=RAIZ / "ia training", check=True, stdout=subprocess.DEVNULL)
    treino = [x.get("texto") or " ".join(x["tokens"]) for x in ler_jsonl(ds)]
    from dados_dev import carregar
    L = ["# Auditoria de coincidências do teste final", "", "Critério: frases iguais sem acento, maiúscula e pontuação.", "",
         "| Comparação | Frases de referência | Coincidências |", "|---|---:|---:|"]
    achadas = []
    for nome, ref in (("Treino do modelo 1.2.1", treino), ("Desenvolvimento (inclui as 148)", [t for t, _, _ in carregar()])):
        ks = {chave(t) for t in ref}
        ig = [q for q in teste if chave(q["pergunta"]) in ks]
        achadas += [(nome, q) for q in ig]
        L.append(f"| {nome} | {len(ks)} | {len(ig)} |")
    rep = Counter(chave(q["pergunta"]) for q in teste)
    L += [f"| Repetidas dentro do teste | {len(teste)} | {sum(v - 1 for v in rep.values())} |", ""]
    L += [f"- {n}: {q['id']} “{q['pergunta']}”" for n, q in achadas]
    SAIDA.mkdir(exist_ok=True)
    (SAIDA / "auditoria_coincidencias.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))
    if excluir:
        if (DADOS / "CONGELADO.json").exists():
            raise SystemExit("O teste já foi congelado: o gabarito não pode mais mudar.")
        fora, gab = {q["id"] for _, q in achadas}, ler_jsonl(DADOS / "gabarito.jsonl")
        tiradas = [g for g in gab if g["id"] in fora]
        if tiradas:
            gravar_jsonl(DADOS / "excluidas.jsonl", tiradas)
            gravar_jsonl(DADOS / "gabarito.jsonl", [g for g in gab if g["id"] not in fora])
        print(f"\n{len(tiradas)} excluídas; {len(gab) - len(tiradas)} no gabarito")


# ------------------------------------------------------------------ 5. congelar
def congelar():
    h = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
    reg = {"congelado_em": dt.datetime.now().astimezone().isoformat(timespec="seconds"),
           "gabarito_sha256": h(DADOS / "gabarito.jsonl"), "perguntas_sha256": h(DADOS / "perguntas.jsonl"),
           "commit_anterior": subprocess.check_output(["git", "-C", str(RAIZ), "rev-parse", "HEAD"], text=True).strip()}
    (DADOS / "CONGELADO.json").write_text(json.dumps(reg, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(reg, indent=1))


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "planilhas":
        planilhas(sys.argv[2])
    elif cmd == "auditar":
        auditar(sys.argv[2:] == ["excluir"])
    elif cmd in ("concordancia", "gabarito", "congelar"):
        globals()[cmd]()
    else:
        print(__doc__)
