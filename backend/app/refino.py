"""Refino da intenção: perguntas mais específicas sem retreinar o modelo.

O modelo continua escolhendo a intenção entre as 12 em que foi treinado. Aqui
só se ajusta o que a frase deixa explícito e o modelo não tem classe para:

  - "Qual foi o MÊS que mais vendeu (botas)?"  -> melhor_mes
    (o modelo diz "faturamento" ou "produtos mais vendidos"; a pessoa quer o mês)
  - "QUANTAS botas de couro vendemos?"          -> unidades_vendidas
    (peças, não pedidos: "quantas vendas" continua quantidade_vendas)
  - "Quanto vendi no PIX?" (modelo: vendas_por_pagamento) com o pix filtrado
    -> total_vendas_periodo filtrado. Uma rosca com uma fatia só, 100%, não
    responde nada; o total do recorte, com a evolução mês a mês, responde.
  - desempenho_vendedor com o vendedor achado no catálogo -> usa o nome exato.
  - "Quem está me devendo?", "quanto falta a Maria pagar do fiado?"
    -> contas_a_receber; "quanto recebi de fiado em outubro?"
    -> recebimentos_periodo (migration 009, app/fiado.py). O modelo não tem
    essas classes; a frase que fala de dívida/fiado com todas as letras assume.

Regras curtas, determinísticas e testadas (tests/test_refino.py). Se a frase
não bate com nenhuma, a interpretação do modelo segue intacta.
"""

from __future__ import annotations

import re

from app.fallbacks import CONFIANCA_MINIMA
from app.filtros import FILTROS, sem_acento
from app.models import Interpretacao
from app.nlu import regras as R
from app.nlu.adaptador_modelo import _periodo_relativo

_MES_EXTREMO = re.compile(
    r"\b(?:qual|que|em\s+que|em\s+qual)\s+(?:foi\s+|e\s+|era\s+)?(?:o\s+)?mes\b"
    r"|\b(?:melhor|pior)\s+mes\b"
    r"|\bquando\b(?!.*\bmes\s+(?:passado|anterior)\b)"
    r"|\bmes\s+(?:que|com|de|em\s+que)\s+(?:a\s+gente\s+|eu\s+|nos\s+|mais\s+|menos\s+)?"
    r"(?:mais|menos|maior|menor|vend|fatur)",
)
_EXTREMO = re.compile(r"\b(?:mais|menos|maior|menor|melhor|pior|campe|recorde|pico|bombou)")
_MENOR = re.compile(r"\b(?:menos|menor|pior|fraco|baixo)\b")
_UNIDADES = re.compile(r"\bunidades?\b|\bpecas?\b|\bitens\b|\bquantidade\s+de\s+(?!vendas|pedidos)")
_QUANTAS_COISAS = re.compile(r"\bquant[oa]s\b(?!\s+(?:vendas?|pedidos?|transac|compras?|notas?|clientes?))")
_QUANTAS_PEDIDOS = re.compile(
    r"\bquant[oa]s\s+(?:vendas?|pedidos?|transac|compras?)"
    r"|\b(?:numero|quantidade)\s+de\s+(?:vendas|pedidos|transac)"
)
_DINHEIRO = re.compile(r"fatur|receita|r\$|\bvalor|dinheiro|\breais\b|quanto\s+(?:eu\s+|a\s+gente\s+)?vend")

# ---- fiado --------------------------------------------------------------
# Assunto: dívida de cliente / fiado. "a prazo" sozinho não basta ("quanto
# vendi a prazo?" é faturamento com o filtro de forma de pagamento, que o
# catálogo já resolve); só conta junto de uma palavra de dívida ou pagamento.
_FIADO = re.compile(
    r"\bfiad[oa]s?\b|\bcaderneta\b|\bpendur\w*|\bcrediario\b"
    r"|\bdev(e|em|endo|ia|iam|edor|edora|edores|edoras)\b|\bdividas?\b|\binadimpl\w*|\bcalote\w*"
    r"|\ba\s+receber\b|\bpara\s+receber\b|\bem\s+aberto\b|\bsaldo\s+devedor\b|\bfalta\w*\s+(?:\w+\s+){0,3}pagar\b"
    r"|\bnao\s+(?:me\s+)?pag(ou|aram)\b|\bainda\s+nao\s+pag\w*"
)
_A_PRAZO = re.compile(r"\ba\s+prazo\b")
# Dinheiro que ENTROU (pagamento já feito), não o que falta receber.
_RECEBIDO = re.compile(
    r"\b(recebi|recebemos|recebid[oa]s?|recebimentos?|entrou|entraram|abat\w*|quit(ou|aram|ado|ados))\b"
    r"|(?<!nao )\b(pagou|pagaram|pagamentos?)\b"
)
_VENDA = re.compile(r"\bvend\w*|\bfatur\w*|\btick\w*")


def intencao_fiado(t: str) -> str | None:
    """contas_a_receber / recebimentos_periodo, ou None. `t` sem acento, minúscula."""
    fiado = _FIADO.search(t)
    prazo_com_dinheiro = _A_PRAZO.search(t) and (_RECEBIDO.search(t) or "receber" in t)
    if not (fiado or prazo_com_dinheiro):
        return None
    if _RECEBIDO.search(t) and not re.search(r"\b(a|para)\s+receber\b|\bfalta|\bnao\s+(me\s+)?pag|\bainda\s+nao", t):
        return "recebimentos_periodo"
    # "quanto vendi fiado em outubro?": é faturamento das vendas a prazo
    if _VENDA.search(t) and not re.search(r"\bdev|\bdivid|\binadimpl|\bcalote|receber|em\s+aberto|falta", t):
        return None
    return "contas_a_receber"


def pede_fiado(t: str) -> bool:
    return intencao_fiado(t) is not None


def _refinar_fiado(interp: Interpretacao, t: str, intencao: str) -> Interpretacao:
    ent = {k: v for k, v in interp.entidades.items() if k == "cliente" or k.startswith("periodo_")}
    if intencao == "contas_a_receber":
        # posição de hoje: o período da frase não recorta a dívida
        ent = {k: v for k, v in ent.items() if k == "cliente"}
    elif not _um_periodo(ent):
        ent = {k: v for k, v in ent.items() if not k.startswith("periodo_")}
        ent.update(_periodo_da_frase(t))
    else:
        ent = {k: v for k, v in ent.items() if k in ("cliente", *_UM_PERIODO)}
    return interp.model_copy(update={
        "intencao": intencao,
        "entidades": ent,
        "confianca": max(interp.confianca, CONFIANCA_MINIMA),
    })


# Intenção que é a "quebra" por uma dimensão -> filtros que a tornam trivial
# (ranking de produtos de UM produto, categorias de um produto, canais de UM canal).
QUEBRA_POR = {
    "top_produtos": {"produto"},
    "vendas_por_categoria": {"produto", "categoria"},
    "vendas_por_canal": {"canal"},
    "vendas_por_pagamento": {"forma_pagamento"},
    "top_clientes": {"cliente"},
}

_UM_PERIODO = ("periodo_inicio", "periodo_fim")


def pede_refino(t: str) -> bool:
    """A frase (sem acento, minúscula) pede o mês extremo ou unidades?
    Usado pelo contexto: "e qual mês vendeu mais?" é uma continuação válida."""
    return _pede_mes_extremo(t) or bool(_UNIDADES.search(t))


def _tem_item(ent: dict) -> bool:
    return bool(ent.get("produto") or ent.get("categoria"))


def _pede_mes_extremo(t: str) -> bool:
    return bool(_MES_EXTREMO.search(t) and _EXTREMO.search(t))


def _um_periodo(ent: dict) -> bool:
    return all(k in ent for k in _UM_PERIODO)


def _periodo_da_frase(t: str) -> dict:
    """Um período só, tirado da frase ("mês passado", "em 2025", "em março"),
    a partir de hoje (R.referencia()); o ano inteiro quando ela não diz."""
    return _periodo_relativo(t) or R._extrai_periodo(t, ano_completo_se_ausente=True)


def refinar(interp: Interpretacao, texto: str) -> Interpretacao:
    t = sem_acento(texto.lower())
    fiado = intencao_fiado(t)
    if fiado:
        return _refinar_fiado(interp, t, fiado)
    mes_extremo = _pede_mes_extremo(t)
    if not interp.intencao and not mes_extremo:
        return interp
    # O modelo não foi treinado em "qual mês" nem em "unidades": nessas frases
    # ele às vezes fica abaixo do limiar, ou aponta uma classe qualquer
    # ("qual o pior mês de 2025?" sai como desempenho_vendedor a 0,42). Quando
    # a frase pede isso com todas as letras, o refino assume.
    if interp.confianca < CONFIANCA_MINIMA or not interp.intencao:
        if not (mes_extremo or (_UNIDADES.search(t) and _um_periodo(interp.entidades))):
            return interp
        interp = interp.model_copy(update={
            "confianca": max(interp.confianca, CONFIANCA_MINIMA),
            "intencao": interp.intencao or "total_vendas_periodo",
        })
    ent = dict(interp.entidades)
    intencao = interp.intencao

    # 1) "qual mês mais/menos vendeu ..." — vale qualquer que seja a classe que o
    #    modelo escolheu; o período vira um só (o modelo pode ter lido dois).
    if mes_extremo:
        if not _um_periodo(ent):
            ent = {k: v for k, v in ent.items() if not k.startswith("periodo_")}
            ent.update(_periodo_da_frase(t))
        ent.pop("vendedor_nome", None)
        por_unidades = (_tem_item(ent) or _UNIDADES.search(t)) and not re.search(r"fatur|receita", t)
        ent["metrica"] = "unidades" if por_unidades else "faturamento"
        ent["sentido"] = "menor" if _MENOR.search(t) else "maior"
        ent.pop("limite", None)
        # "qual o melhor mês" sobre um mês só não diz nada: olha o ano dele
        ini, fim = str(ent["periodo_inicio"]), str(ent["periodo_fim"])
        if ini[:7] == fim[:7]:
            ent["periodo_inicio"], ent["periodo_fim"] = f"{ini[:4]}-01-01", f"{ini[:4]}-12-31"
        intencao = "melhor_mes"

    # 2) a pergunta é a quebra por uma dimensão, mas já filtrou essa dimensão
    elif intencao in QUEBRA_POR and any(ent.get(k) for k in QUEBRA_POR[intencao]):
        ent.pop("limite", None)
        if "ticket" in t:
            intencao = "ticket_medio"  # "ticket médio no cartão de crédito"
        elif _QUANTAS_PEDIDOS.search(t):
            intencao = "quantidade_vendas"  # "quantas vendas no pix?"
        elif _QUANTAS_COISAS.search(t):
            intencao = "unidades_vendidas"  # "quantas botas pelo site?"
        else:
            intencao = "total_vendas_periodo"

    # 3) "quantas botas", "quantas unidades", "quantos itens"
    elif intencao in ("quantidade_vendas", "total_vendas_periodo", "top_produtos") and (
        _UNIDADES.search(t) or (_tem_item(ent) and _QUANTAS_COISAS.search(t) and not _DINHEIRO.search(t))
    ):
        ent.pop("limite", None)
        intencao = "unidades_vendidas"

    # desempenho_vendedor: o nome exato do catálogo é mais certeiro que a heurística
    if intencao == "desempenho_vendedor" and ent.get("vendedor"):
        ent["vendedor_nome"] = f"%{sem_acento(ent['vendedor'].lower())}%"

    # produtos sem saída: só a categoria faz sentido como recorte
    if intencao == "produtos_sem_saida":
        for k in FILTROS:
            if k != "categoria":
                ent.pop(k, None)

    if intencao == interp.intencao and ent == interp.entidades:
        return interp
    return interp.model_copy(update={"intencao": intencao, "entidades": ent})
