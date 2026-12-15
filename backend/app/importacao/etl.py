"""ETL da planilha para o star schema.

Mesmo padrão do `database/seed.py`: dedupe de dimensões via
`on conflict (empresa_id, nome_norm) do nothing`, montagem da fato e
`refresh materialized view` no fim. A diferença é a fonte (planilha do
cliente, não dados sintéticos) e o registro de controle em `importacao` +
`staging_venda`.

Carga tolerante a sujeira: linha inválida (data fora do calendário, número
ilegível, produto em branco) é **rejeitada** com motivo gravado em
`staging_venda.erros`, sem derrubar o lote. A resposta devolve quantas
entraram e quantas caíram, para a tela ser honesta com o usuário.
"""

from __future__ import annotations

import hashlib
import re
import unicodedata
import uuid
from datetime import date, datetime
from typing import Any

import psycopg

from app.db import declarar_empresa
from app.importacao import fiado
from app.importacao.leitor_excel import ler_planilha


def _norm_key(txt: Any) -> str:
    """Equivalente em Python da função norm_key() do banco (001_schema.sql):
    lower(btrim(unaccent(txt))). Usado para casar um nome vindo da planilha
    com a linha de dimensão já deduplicada por `nome_norm`, mesmo quando a
    grafia difere em acento/caixa/espaço."""
    s = "" if txt is None else str(txt)
    s = "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")
    return s.strip().lower()


def _parse_data(valor: Any) -> date | None:
    if valor is None:
        return None
    if isinstance(valor, datetime):
        return valor.date()
    if isinstance(valor, date):
        return valor
    texto = str(valor).strip()
    if not texto:
        return None
    try:
        return date.fromisoformat(texto)  # 2026-03-05
    except ValueError:
        pass
    for fmt in ("%d/%m/%Y", "%d-%m-%Y", "%d/%m/%y"):
        try:
            # data de calendário (sem hora/fuso); só o .date() interessa
            return datetime.strptime(texto, fmt).date()  # noqa: DTZ007
        except ValueError:
            continue
    return None


def _parse_numero(valor: Any) -> float | None:
    if valor is None:
        return None
    if isinstance(valor, (int, float)):
        return float(valor)
    texto = str(valor).strip()
    if not texto:
        return None
    # tira símbolo de moeda e espaços
    texto = re.sub(r"[^\d,.\-]", "", texto)
    if not texto:
        return None
    if "," in texto and "." in texto:
        # formato pt-BR: 1.234,56 -> ponto é milhar, vírgula é decimal
        texto = texto.replace(".", "").replace(",", ".")
    elif "," in texto:
        texto = texto.replace(",", ".")
    try:
        return float(texto)
    except ValueError:
        return None


def _parse_int(valor: Any) -> int | None:
    n = _parse_numero(valor)
    if n is None:
        return None
    return round(n)


def _texto(valor: Any) -> str:
    return "" if valor is None else str(valor).strip()


# Nome usado quando a venda a prazo não diz o que foi vendido ("Fiado: R$ 50").
PRODUTO_SEM_DESCRICAO = "Venda sem descrição"


def importar(
    conteudo: bytes, nome_arquivo: str, conn: psycopg.Connection, dono_id: str | None = None
) -> dict:
    """Lê a planilha e carrega no star schema, num dataset próprio.

    Cada importação cria uma **empresa nova** (dataset isolado) e devolve o
    `empresa_id` no relatório, para o frontend reenviar nas perguntas — assim
    o chat responde sobre os dados importados, não sobre a base demo (ver
    docs/plano-ingestao-dados.md, seção multi-tenant).

    Levanta ErroImportacao (do leitor) quando a planilha é inválida como um
    todo; erros de linha isolada viram linhas rejeitadas, não exceção.
    """
    leitura = ler_planilha(conteudo, nome_arquivo)
    linhas = leitura["linhas"]
    hash_arq = hashlib.sha256(conteudo).hexdigest()

    with conn.cursor() as cur:
        # Dataset próprio deste upload: isola os dados da planilha dos demais.
        nome_empresa = f"Importação: {nome_arquivo or 'planilha.xlsx'}"
        # O id é gerado aqui, e não pelo banco, para poder ser declarado ANTES
        # do insert: com RLS (migration 006), o usuário da aplicação só grava
        # e lê linhas da empresa declarada na transação, e um "returning id"
        # da empresa ainda não declarada seria recusado.
        empresa_id = str(uuid.uuid4())
        declarar_empresa(conn, empresa_id)
        # dono_id: usuário logado que importou (None = sem login; ver acesso.py)
        cur.execute(
            "insert into empresa (id, nome, dono_id) values (%s, %s, %s)",
            (empresa_id, nome_empresa, dono_id),
        )

        cur.execute(
            "insert into importacao (empresa_id, nome_arquivo, hash_arquivo, status) "
            "values (%s, %s, %s, 'pendente') returning id",
            (empresa_id, nome_arquivo or "planilha.xlsx", hash_arq),
        )
        importacao_id = cur.fetchone()[0]

        # ---- valida/transforma cada linha em memória ----
        validas: list[dict] = []
        recebimentos: list[dict] = []
        staging_rows: list[tuple] = []
        motivos: dict[str, int] = {}
        # avisos: linha aceita, mas com algo que o gestor deveria saber
        avisos: dict[str, int] = {}
        # como as linhas foram classificadas (ver importacao/fiado.py)
        regras_fiado: dict[str, int] = {}
        # Sem coluna de quantidade (caderno de fiado), cada linha com produto é 1 item.
        tem_coluna_qtd = "quantidade" in leitura["colunas_encontradas"]

        # Calendário do banco (dim_data). Carregado ANTES de validar as linhas
        # para que uma data fora dele seja rejeitada com motivo, gravado em
        # staging_venda.erros e devolvido na resposta. Antes a linha passava na
        # validação e sumia na hora de montar a fato, sem explicação.
        cur.execute("select id, data from dim_data")
        data_id = {d: i for i, d in cur.fetchall()}
        cal_ini, cal_fim = (min(data_id), max(data_id)) if data_id else (None, None)

        for reg in linhas:
            n = reg["_linha"]
            d = _parse_data(reg.get("data_venda"))
            # "0", "-" e afins em colunas de texto = célula vazia (fiado.texto_util)
            produto = fiado.texto_util(reg.get("produto"))
            cliente = fiado.texto_util(reg.get("cliente"))
            forma = fiado.texto_util(reg.get("forma_pagamento"))
            qtd = _parse_int(reg.get("quantidade"))
            v_unit = _parse_numero(reg.get("valor_unitario"))
            desconto = _parse_numero(reg.get("desconto")) or 0.0
            v_total = _parse_numero(reg.get("valor_total"))

            tipo, regra = fiado.classificar(
                tipo=reg.get("tipo_lancamento"), produto=produto, quantidade=qtd,
                forma_pagamento=forma,
                tem_valor=bool(v_total) or bool(v_unit),
            )
            a_prazo = tipo == fiado.VENDA and fiado.eh_a_prazo(forma)
            if regra == "venda a prazo sem produto":
                produto, qtd = PRODUTO_SEM_DESCRICAO, 1
            if tipo == fiado.VENDA and produto and qtd is None and not tem_coluna_qtd:
                qtd = 1

            erro = None
            if tipo == fiado.RECEBIMENTO:
                # Pagamento: o valor recebido é o total (ou o unitário, se só ele veio)
                valor = v_total if v_total else v_unit
                if d is None:
                    erro = "data inválida ou ausente"
                elif valor is None or valor <= 0:
                    erro = "pagamento sem valor"
                elif not cliente:
                    erro = "pagamento sem cliente identificado"
                elif cal_ini is None or not (cal_ini <= d <= cal_fim):
                    erro = (
                        f"data fora do período aceito ({cal_ini.year} a {cal_fim.year})"
                        if cal_ini else "calendário do banco vazio"
                    )
                staging_rows.append((
                    importacao_id, empresa_id, n,
                    _texto(reg.get("data_venda")), produto, _texto(reg.get("categoria")),
                    cliente, _texto(reg.get("vendedor")), _texto(reg.get("canal")), forma,
                    _texto(reg.get("quantidade")), _texto(reg.get("valor_unitario")),
                    _texto(reg.get("desconto")), _texto(reg.get("valor_total")),
                    erro, tipo,
                ))
                if erro:
                    motivos[erro] = motivos.get(erro, 0) + 1
                    continue
                regras_fiado[regra] = regras_fiado.get(regra, 0) + 1
                recebimentos.append({
                    "linha": n, "data": d, "cliente": cliente,
                    "forma_pagamento": forma or None, "valor": round(valor, 2),
                })
                continue

            if d is None:
                erro = "data inválida ou ausente"
            elif not produto:
                erro = "produto em branco"
            elif qtd is None or qtd <= 0:
                erro = "quantidade inválida"
            elif v_total is None and v_unit is None:
                erro = "sem valor (unitário ou total)"
            elif (v_total is not None and v_total < 0) or (v_unit is not None and v_unit < 0) or desconto < 0:
                erro = "valor negativo"
            elif cal_ini is None or not (cal_ini <= d <= cal_fim):
                erro = (
                    f"data fora do período aceito ({cal_ini.year} a {cal_fim.year})"
                    if cal_ini else "calendário do banco vazio"
                )

            if v_total is None and v_unit is not None and qtd is not None:
                v_total = round(qtd * v_unit - desconto, 2)
            if v_unit is None and v_total is not None and qtd:
                v_unit = round((v_total + desconto) / qtd, 2)
            # total calculado do unitário pode sair negativo (desconto maior que
            # o valor dos itens): faturamento negativo não é venda
            if erro is None and v_total is not None and v_total < 0:
                erro = "valor negativo"

            # venda_id: usa o informado ou sintetiza por linha (idempotente via hash)
            venda_id = _texto(reg.get("venda_id")) or f"XLS-{hash_arq[:8]}-{n}"

            staging_rows.append((
                importacao_id, empresa_id, n,
                _texto(reg.get("data_venda")), produto, _texto(reg.get("categoria")),
                _texto(reg.get("cliente")), _texto(reg.get("vendedor")),
                _texto(reg.get("canal")), _texto(reg.get("forma_pagamento")),
                _texto(reg.get("quantidade")), _texto(reg.get("valor_unitario")),
                _texto(reg.get("desconto")), _texto(reg.get("valor_total")),
                erro, tipo,
            ))

            if erro:
                motivos[erro] = motivos.get(erro, 0) + 1
                continue

            if regra != "padrão":
                regras_fiado[regra] = regras_fiado.get(regra, 0) + 1
            if a_prazo and not cliente:
                aviso = "venda a prazo sem cliente (não entra no saldo de ninguém)"
                avisos[aviso] = avisos.get(aviso, 0) + 1

            validas.append({
                "venda_id": venda_id,
                "data": d,
                "produto": produto,
                "categoria": fiado.texto_util(reg.get("categoria")) or None,
                "cliente": cliente or None,
                "vendedor": fiado.texto_util(reg.get("vendedor")) or None,
                "canal": fiado.texto_util(reg.get("canal")) or None,
                "forma_pagamento": forma or None,
                "quantidade": qtd,
                "valor_unitario": v_unit,
                "desconto": desconto,
                "valor_total": v_total,
                "a_prazo": a_prazo,
            })

        # ---- staging: grava tudo como texto (auditoria) ----
        if staging_rows:
            cur.executemany(
                "insert into staging_venda "
                "(importacao_id, empresa_id, linha_origem, data_venda, produto, categoria, "
                " cliente, vendedor, canal, forma_pagamento, quantidade, valor_unitario, "
                " desconto, valor_total, erros, tipo_lancamento) "
                "values (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)",
                staging_rows,
            )

        # ---- dimensões (dedupe por nome_norm) ----
        produtos = {}
        for r in validas:
            produtos.setdefault(r["produto"], r["categoria"])
        clientes = {r["cliente"] for r in validas if r["cliente"]}
        clientes |= {r["cliente"] for r in recebimentos}
        vendedores = {r["vendedor"] for r in validas if r["vendedor"]}

        if produtos:
            cur.executemany(
                "insert into dim_produto (empresa_id, nome, categoria) values (%s,%s,%s) "
                "on conflict (empresa_id, nome_norm) do nothing",
                [(empresa_id, nome, cat) for nome, cat in produtos.items()],
            )
        if clientes:
            cur.executemany(
                "insert into dim_cliente (empresa_id, nome) values (%s,%s) "
                "on conflict (empresa_id, nome_norm) do nothing",
                [(empresa_id, c) for c in clientes],
            )
        if vendedores:
            cur.executemany(
                "insert into dim_vendedor (empresa_id, nome) values (%s,%s) "
                "on conflict (empresa_id, nome_norm) do nothing",
                [(empresa_id, v) for v in vendedores],
            )

        # ---- mapas nome_norm -> id ----
        # Chaveados pela chave canônica (nome_norm, gerado pelo banco), não
        # pelo nome cru: "Camiseta" e "camiseta " apontam para a MESMA linha
        # de dimensão, então a busca precisa normalizar igual.
        cur.execute("select id, nome_norm from dim_produto where empresa_id=%s", (empresa_id,))
        prod_id = {nk: i for i, nk in cur.fetchall()}
        cur.execute("select id, nome_norm from dim_cliente where empresa_id=%s", (empresa_id,))
        cli_id = {nk: i for i, nk in cur.fetchall()}
        cur.execute("select id, nome_norm from dim_vendedor where empresa_id=%s", (empresa_id,))
        vend_id = {nk: i for i, nk in cur.fetchall()}
        # ---- fato ----
        # Mesmo produto duas vezes na mesma venda (duas linhas na planilha):
        # vira UM item com quantidade e valores somados. A chave única da fato
        # é (empresa, venda, produto); antes a segunda linha era descartada em
        # silêncio pelo "on conflict do nothing", contada como válida, e o
        # faturamento ficava menor que o da planilha.
        itens: dict[tuple[str, str], dict] = {}
        for r in validas:
            chave = (r["venda_id"], _norm_key(r["produto"]))
            atual = itens.get(chave)
            if atual is None:
                itens[chave] = dict(r)
                continue
            atual["quantidade"] += r["quantidade"]
            atual["a_prazo"] = atual["a_prazo"] or r["a_prazo"]
            atual["desconto"] = round(atual["desconto"] + r["desconto"], 2)
            atual["valor_total"] = round(atual["valor_total"] + r["valor_total"], 2)
            atual["valor_unitario"] = round(
                (atual["valor_total"] + atual["desconto"]) / atual["quantidade"], 2
            )
        linhas_agrupadas = len(validas) - len(itens)

        fato_rows = []
        for r in itens.values():
            did = data_id[r["data"]]  # garantido: datas fora do calendário já foram rejeitadas
            fato_rows.append((
                empresa_id, r["venda_id"], did, prod_id[_norm_key(r["produto"])],
                cli_id.get(_norm_key(r["cliente"])) if r["cliente"] else None,
                vend_id.get(_norm_key(r["vendedor"])) if r["vendedor"] else None,
                r["canal"], r["forma_pagamento"], r["quantidade"],
                r["valor_unitario"], r["desconto"], r["valor_total"],
                importacao_id, r["a_prazo"],
            ))

        if fato_rows:
            cur.executemany(
                "insert into fato_item_venda "
                "(empresa_id, venda_id, data_id, produto_id, cliente_id, vendedor_id, "
                " canal, forma_pagamento, quantidade, valor_unitario, desconto, valor_total, "
                " origem_importacao, a_prazo) "
                "values (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s) "
                "on conflict (empresa_id, venda_id, produto_id) do nothing",
                fato_rows,
            )

        # ---- recebimentos (pagamentos de fiado): NÃO são faturamento ----
        if recebimentos:
            cur.executemany(
                "insert into fato_recebimento "
                "(empresa_id, data_id, cliente_id, forma_pagamento, valor, "
                " origem_importacao, linha_origem) "
                "values (%s,%s,%s,%s,%s,%s,%s) "
                "on conflict (empresa_id, origem_importacao, linha_origem) do nothing",
                [
                    (empresa_id, data_id[r["data"]], cli_id.get(_norm_key(r["cliente"])),
                     r["forma_pagamento"], r["valor"], importacao_id, r["linha"])
                    for r in recebimentos
                ],
            )

        # linhas da planilha aproveitadas (as agrupadas contam: os valores delas
        # estão no item somado)
        linhas_validas = len(validas) + len(recebimentos)
        linhas_rejeitadas = leitura["total_linhas"] - linhas_validas

        cur.execute(
            "update importacao set status='processada', linhas_lidas=%s, "
            "linhas_validas=%s, linhas_rejeitadas=%s where id=%s",
            (leitura["total_linhas"], linhas_validas, linhas_rejeitadas, importacao_id),
        )

        # views materializadas (ajudam a meta de < 3s). Só o dono da view pode
        # dar refresh; a função refresh_views() (migration 006) faz isso com
        # os direitos do dono, para o usuário da aplicação não precisar ser.
        cur.execute("select refresh_views()")

    conn.commit()

    return {
        "importacao_id": str(importacao_id),
        "empresa_id": empresa_id,
        "status": "processada",
        "linhas_lidas": leitura["total_linhas"],
        "linhas_validas": linhas_validas,
        "linhas_rejeitadas": linhas_rejeitadas,
        "colunas_encontradas": leitura["colunas_encontradas"],
        "colunas_ignoradas": leitura["extras"],
        # por que cada grupo de linhas ficou de fora, para a tela explicar
        # ("data fora do período aceito (2023 a 2032)": 12)
        "motivos_rejeicao": motivos,
        # linhas que repetiam produto na mesma venda e foram somadas
        "linhas_agrupadas": linhas_agrupadas,
        # ---- fiado (ver importacao/fiado.py) ----
        # vendas: linhas de venda aceitas; recebimentos: pagamentos de fiado
        # aceitos (não entram no faturamento)
        "vendas": len(validas),
        "faturamento": round(sum(r["valor_total"] for r in validas), 2),
        "vendas_a_prazo": sum(1 for r in validas if r["a_prazo"]),
        "valor_a_prazo": round(sum(r["valor_total"] for r in validas if r["a_prazo"]), 2),
        "recebimentos": len(recebimentos),
        "valor_recebimentos": round(sum(r["valor"] for r in recebimentos), 2),
        # por que linhas viraram pagamento ("linha sem produto": 33)
        "regras_fiado": regras_fiado,
        "avisos": avisos,
        "linha_cabecalho": leitura.get("linha_cabecalho", 1),
        "linhas_total_ignoradas": leitura.get("linhas_total_ignoradas", 0),
    }
