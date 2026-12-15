"""Fiado / contas a receber (GET /fiado e GET /fiado/extrato).

Quem vende fiado quer saber três coisas: quem está devendo, quanto, e há
quanto tempo. As três saem de duas tabelas (migration 009):

  - fato_item_venda com a_prazo = true   -> o que cada cliente levou fiado;
  - fato_recebimento                     -> o que cada cliente já pagou.

Saldo = levou fiado - pagou. A "idade" da dívida segue a regra do caderno:
cada pagamento abate a compra fiada MAIS ANTIGA primeiro (FIFO). O que sobra
em aberto tem a data da compra mais antiga ainda não quitada; os dias contam
dessa data até hoje.

Pagamento maior que o fiado registrado (saldo negativo) quase sempre é dívida
de antes do período da planilha. Não vira "crédito" do cliente: aparece à
parte, para o gestor saber que falta o saldo anterior.

O cálculo é função pura (calcular_posicao), testada sem banco em
tests/test_fiado.py. As consultas são SQL fixo e parametrizado.
"""

from __future__ import annotations

from collections import defaultdict
from datetime import date, datetime
from decimal import Decimal
from typing import Any
from zoneinfo import ZoneInfo

import psycopg

SEM_CLIENTE = "Cliente não identificado"

# Faixas de atraso (dias desde a compra fiada mais antiga em aberto)
FAIXAS = [(30, "até 30 dias"), (60, "31 a 60 dias"), (90, "61 a 90 dias"), (None, "mais de 90 dias")]

_CENTAVO = 0.005


def hoje_brasil() -> date:
    return datetime.now(ZoneInfo("America/Sao_Paulo")).date()


def faixa_de(dias: int) -> str:
    for limite, nome in FAIXAS:
        if limite is None or dias <= limite:
            return nome
    return FAIXAS[-1][1]


def _f(valor: Any) -> float:
    return float(valor) if isinstance(valor, Decimal) else float(valor or 0)


def calcular_posicao(movimentos: list[tuple[str, date, str, float]], hoje: date) -> dict[str, Any]:
    """movimentos: (cliente, data, "compra"|"pagamento", valor).

    Devolve o painel de fiado: resumo, devedores (maior saldo primeiro),
    quitados e pagamentos sem fiado registrado."""
    por_cliente: dict[str, list[tuple[date, str, float]]] = defaultdict(list)
    for cliente, data, tipo, valor in movimentos:
        por_cliente[cliente or SEM_CLIENTE].append((data, tipo, _f(valor)))

    devedores, quitados, sem_divida = [], [], []
    for cliente, movs in por_cliente.items():
        compras = sorted((d, v) for d, t, v in movs if t == "compra")
        pagamentos = [(d, v) for d, t, v in movs if t == "pagamento"]
        comprado = round(sum(v for _, v in compras), 2)
        pago = round(sum(v for _, v in pagamentos), 2)
        saldo = round(comprado - pago, 2)
        linha = {
            "cliente": cliente,
            "comprado_a_prazo": comprado,
            "pago": pago,
            "saldo": saldo,
            "ultima_compra": max((d for d, _ in compras), default=None),
            "ultimo_pagamento": max((d for d, _ in pagamentos), default=None),
        }
        if saldo > _CENTAVO:
            # FIFO: os pagamentos quitam as compras mais antigas primeiro
            restante = pago
            aberto_desde = None
            for d, v in compras:
                if restante + _CENTAVO >= v:
                    restante -= v
                    continue
                aberto_desde = d
                break
            dias = max(0, (hoje - aberto_desde).days) if aberto_desde else 0
            linha.update({"em_aberto_desde": aberto_desde, "dias_em_aberto": dias, "faixa": faixa_de(dias)})
            devedores.append(linha)
        elif saldo < -_CENTAVO:
            linha["pago_sem_fiado_registrado"] = -saldo
            sem_divida.append(linha)
        elif comprado:
            quitados.append(linha)

    devedores.sort(key=lambda r: (-r["saldo"], r["cliente"]))
    sem_divida.sort(key=lambda r: (-r["pago_sem_fiado_registrado"], r["cliente"]))
    quitados.sort(key=lambda r: r["cliente"])

    por_faixa = []
    for _, nome in FAIXAS:
        da_faixa = [r for r in devedores if r["faixa"] == nome]
        por_faixa.append({
            "faixa": nome,
            "valor": round(sum(r["saldo"] for r in da_faixa), 2),
            "clientes": len(da_faixa),
        })

    vendido = round(sum(_f(v) for _, _, t, v in movimentos if t == "compra"), 2)
    recebido = round(sum(_f(v) for _, _, t, v in movimentos if t == "pagamento"), 2)
    return {
        "referencia": hoje,
        "resumo": {
            "a_receber": round(sum(r["saldo"] for r in devedores), 2),
            "clientes_devendo": len(devedores),
            "vendido_a_prazo": vendido,
            "recebido": recebido,
            "maior_devedor": devedores[0]["cliente"] if devedores else None,
            "mais_antigo_dias": max((r["dias_em_aberto"] for r in devedores), default=0),
            "por_faixa": por_faixa,
            "pago_sem_fiado_registrado": round(sum(r["pago_sem_fiado_registrado"] for r in sem_divida), 2),
        },
        "devedores": devedores,
        "quitados": quitados,
        "pagamentos_sem_fiado": sem_divida,
    }


_SQL_MOVIMENTOS = """
    select c.nome, d.data, 'compra' as tipo, sum(f.valor_total)
    from fato_item_venda f
    join dim_data d on d.id = f.data_id
    left join dim_cliente c on c.id = f.cliente_id
    where f.empresa_id = %(empresa_id)s and f.a_prazo
    group by c.nome, d.data
    union all
    select c.nome, d.data, 'pagamento' as tipo, sum(r.valor)
    from fato_recebimento r
    join dim_data d on d.id = r.data_id
    left join dim_cliente c on c.id = r.cliente_id
    where r.empresa_id = %(empresa_id)s
    group by c.nome, d.data
"""


def _iso(v: Any) -> Any:
    return v.isoformat() if isinstance(v, date) else v


def _serializar(obj: Any) -> Any:
    if isinstance(obj, dict):
        return {k: _serializar(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [_serializar(v) for v in obj]
    return _iso(obj)


def painel(conn: psycopg.Connection, empresa_id: str, hoje: date | None = None) -> dict[str, Any]:
    linhas = conn.execute(_SQL_MOVIMENTOS, {"empresa_id": empresa_id}).fetchall()
    return _serializar(calcular_posicao([tuple(li) for li in linhas], hoje or hoje_brasil()))


_SQL_EXTRATO = """
    select d.data, 'compra' as tipo, p.nome as descricao, f.forma_pagamento, f.valor_total as valor,
           f.id as ordem
    from fato_item_venda f
    join dim_data d on d.id = f.data_id
    join dim_produto p on p.id = f.produto_id
    left join dim_cliente c on c.id = f.cliente_id
    where f.empresa_id = %(empresa_id)s and f.a_prazo
      and ((%(sem_cliente)s and f.cliente_id is null)
           or (not %(sem_cliente)s and c.nome_norm = norm_key(%(cliente)s)))
    union all
    select d.data, 'pagamento' as tipo, null, r.forma_pagamento, r.valor, r.id
    from fato_recebimento r
    join dim_data d on d.id = r.data_id
    left join dim_cliente c on c.id = r.cliente_id
    where r.empresa_id = %(empresa_id)s
      and ((%(sem_cliente)s and r.cliente_id is null)
           or (not %(sem_cliente)s and c.nome_norm = norm_key(%(cliente)s)))
    order by 1, 2, 6
"""


def extrato(conn: psycopg.Connection, empresa_id: str, cliente: str) -> dict[str, Any]:
    """Caderneta de um cliente: compras fiadas e pagamentos, com o saldo após
    cada lançamento (compra antes de pagamento no mesmo dia)."""
    sem_cliente = cliente.strip() == SEM_CLIENTE
    linhas = conn.execute(
        _SQL_EXTRATO, {"empresa_id": empresa_id, "cliente": cliente, "sem_cliente": sem_cliente}
    ).fetchall()
    saldo = 0.0
    movimentos = []
    # no mesmo dia, compra antes de pagamento; e na ordem da planilha
    for data, tipo, descricao, forma, valor, _ in linhas:
        v = _f(valor)
        saldo = round(saldo + (v if tipo == "compra" else -v), 2)
        movimentos.append({
            "data": _iso(data), "tipo": tipo, "descricao": descricao,
            "forma_pagamento": forma, "valor": v, "saldo": saldo,
        })
    return {"cliente": cliente, "movimentos": movimentos, "saldo": saldo}
