"""Fiado sem banco: classificação das linhas, leitura da planilha do gestor,
saldo por cliente (FIFO) e roteamento das perguntas (migration 009)."""

import io
from datetime import date

import pytest
from app.fiado import SEM_CLIENTE, calcular_posicao, faixa_de
from app.importacao.fiado import (
    RECEBIMENTO,
    VENDA,
    classificar,
    eh_a_prazo,
    texto_util,
    tipo_informado,
)
from app.importacao.leitor_excel import ErroImportacao, ler_planilha
from app.refino import intencao_fiado
from openpyxl import Workbook


def _xlsx(linhas):
    wb = Workbook()
    ws = wb.active
    for linha in linhas:
        ws.append(linha)
    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()


# ---- forma de pagamento e células "vazias" ----------------------------------

@pytest.mark.parametrize("forma", [
    "A prazo", "a prazo", "Fiado", "FIADO", "Crediário", "caderneta", "Pendura",
    "pendurado", "Promissória", "na conta", "Boleto a prazo",
])
def test_formas_a_prazo(forma):
    assert eh_a_prazo(forma)


@pytest.mark.parametrize("forma", [
    "À vista (PIX)", "À vista (Dinheiro)", "à vista (cartão)", "pix", "cartao_credito", "", None,
])
def test_formas_a_vista(forma):
    assert not eh_a_prazo(forma)


def test_zero_e_traco_em_coluna_de_texto_sao_vazios():
    assert texto_util(0) == ""
    assert texto_util("0") == ""
    assert texto_util(" - ") == ""
    assert texto_util("—") == ""
    assert texto_util(None) == ""
    assert texto_util("Blusa (2308)") == "Blusa (2308)"


def test_coluna_tipo():
    assert tipo_informado("Pagamento") == RECEBIMENTO
    assert tipo_informado("recebimento") == RECEBIMENTO
    assert tipo_informado("Abatimento") == RECEBIMENTO
    assert tipo_informado("baixa") == RECEBIMENTO
    assert tipo_informado("Venda") == VENDA
    assert tipo_informado("Camiseta") == VENDA  # "tipo" com outro sentido: venda
    assert tipo_informado("") is None
    assert tipo_informado(None) is None


# ---- classificação da linha --------------------------------------------------

def _cls(**kw):
    base = {"tipo": None, "produto": "", "quantidade": None, "forma_pagamento": "", "tem_valor": True}
    return classificar(**{**base, **kw})


def test_linha_sem_produto_com_valor_e_pagamento():
    assert _cls(forma_pagamento="À vista (PIX)", quantidade=0) == (RECEBIMENTO, "linha sem produto")


def test_linha_sem_produto_mas_a_prazo_e_venda_fiada():
    assert _cls(forma_pagamento="Fiado") == (VENDA, "venda a prazo sem produto")


def test_linha_com_produto_e_venda():
    assert _cls(produto="Blusa", quantidade=1, forma_pagamento="A prazo")[0] == VENDA


def test_coluna_tipo_manda_mesmo_com_produto():
    assert _cls(tipo="pagamento", produto="Blusa", quantidade=1)[0] == RECEBIMENTO


def test_linha_sem_valor_nao_vira_pagamento():
    assert _cls(tem_valor=False)[0] == VENDA  # vai ser rejeitada como venda sem produto


# ---- leitura da planilha do gestor -------------------------------------------

CAB = ["data_venda", "produto", "categoria", "cliente", "vendedor", "canal", "forma_pagamento",
       "quantidade", "valor_unitario", "desconto", "valor_total"]


def _planilha_gestor():
    """Mesmo formato do registro_vendas_diarias.xlsx dos testes com gestores:
    título e totais acima do cabeçalho, zeros nas colunas vazias e uma linha
    TOTAL GERAL no fim."""
    return _xlsx([
        ["Registro Financeiro de Vendas Diárias — Outubro/2026", None, None, None, "Gerado em 15/12/2026"],
        ["Total de Registros:", 4, None, "Valor Total Geral:", 999],
        [],
        CAB,
        [date(2026, 10, 1), 0, 0, "Gracilda", 0, 0, "À vista (Dinheiro)", 0, 0, 0, 150],
        [date(2026, 10, 1), "Tênis Coca-Cola", 0, "Maria Aparecida", 0, 0, "A prazo", 1, 289.99, 0, 289.99],
        [date(2026, 10, 1), "Blusa Farm (2308)", 0, "Maria Aparecida", 0, 0, "A prazo", 1, 75, 0, 75],
        [date(2026, 10, 22), 0, 0, "Maria Aparecida", 0, 0, "À vista (Dinheiro)", 0, 0, 0, 20],
        ["TOTAL GERAL", None, None, None, None, None, None, 2, None, 0, 534.99],
    ])


def test_cabecalho_abaixo_do_titulo_e_linha_de_total_ignorada():
    r = ler_planilha(_planilha_gestor(), "registro.xlsx")
    assert r["linha_cabecalho"] == 4
    assert r["total_linhas"] == 4
    assert r["linhas_total_ignoradas"] == 1
    assert r["linhas"][0]["_linha"] == 5  # número da linha no Excel
    assert r["linhas"][1]["produto"] == "Tênis Coca-Cola"


def test_caderno_de_fiado_sem_produto_e_quantidade_e_aceito():
    r = ler_planilha(_xlsx([
        ["Data", "Cliente", "Tipo", "Valor"],
        ["2026-10-01", "Maria", "Fiado", 100],
        ["2026-10-20", "Maria", "Pagamento", 40],
    ]), "caderno.xlsx")
    assert {"data_venda", "cliente", "tipo_lancamento", "valor_total"} <= set(r["colunas_encontradas"])


def test_sem_produto_e_sem_cliente_continua_recusada():
    with pytest.raises(ErroImportacao, match="produto"):
        ler_planilha(_xlsx([["data", "valor"], ["2026-10-01", 10]]), "x.xlsx")


# ---- saldo por cliente --------------------------------------------------------

HOJE = date(2026, 12, 15)


def test_saldo_fifo_e_faixa_de_atraso():
    p = calcular_posicao([
        ("Maria", date(2026, 10, 1), "compra", 289.99),
        ("Maria", date(2026, 10, 1), "compra", 75.0),
        ("Maria", date(2026, 11, 20), "compra", 50.0),
        ("Maria", date(2026, 10, 22), "pagamento", 300.0),
    ], HOJE)
    maria = p["devedores"][0]
    assert maria["saldo"] == pytest.approx(114.99)
    # 300 quita a compra de 289,99 inteira; a de 75 (01/10) ficou em aberto
    assert maria["em_aberto_desde"] == date(2026, 10, 1)
    assert maria["dias_em_aberto"] == 75
    assert maria["faixa"] == "61 a 90 dias"
    assert p["resumo"]["a_receber"] == pytest.approx(114.99)


def test_quitado_pago_a_mais_e_sem_cliente():
    p = calcular_posicao([
        ("Ana", date(2026, 10, 1), "compra", 100),
        ("Ana", date(2026, 10, 9), "pagamento", 100),
        ("Thaina", date(2026, 10, 6), "pagamento", 500),
        (None, date(2026, 10, 21), "compra", 107),
    ], HOJE)
    assert [q["cliente"] for q in p["quitados"]] == ["Ana"]
    assert p["pagamentos_sem_fiado"][0]["cliente"] == "Thaina"
    assert p["pagamentos_sem_fiado"][0]["pago_sem_fiado_registrado"] == 500
    assert [d["cliente"] for d in p["devedores"]] == [SEM_CLIENTE]
    assert p["resumo"]["recebido"] == 600
    assert p["resumo"]["vendido_a_prazo"] == 207


def test_faixas():
    assert faixa_de(0) == "até 30 dias"
    assert faixa_de(31) == "31 a 60 dias"
    assert faixa_de(90) == "61 a 90 dias"
    assert faixa_de(400) == "mais de 90 dias"


def test_sem_fiado_nenhum():
    p = calcular_posicao([], HOJE)
    assert p["devedores"] == [] and p["resumo"]["a_receber"] == 0


# ---- perguntas -----------------------------------------------------------------

@pytest.mark.parametrize("frase", [
    "quem esta me devendo?", "quanto a maria deve?", "quanto tenho a receber de fiado?",
    "quais clientes ainda nao pagaram?", "clientes inadimplentes", "como esta o fiado?",
    "qual o saldo devedor da glaucineia?", "lista dos devedores", "contas a receber",
    "quanto falta a maria pagar?",
])
def test_perguntas_de_divida(frase):
    assert intencao_fiado(frase) == "contas_a_receber"


@pytest.mark.parametrize("frase", [
    "quanto recebi de fiado em outubro?", "quanto os clientes pagaram de fiado em 2026?",
    "pagamentos de fiado recebidos em marco", "quanto entrou de pagamento a prazo esse mes?",
])
def test_perguntas_de_recebimento(frase):
    assert intencao_fiado(frase) == "recebimentos_periodo"


@pytest.mark.parametrize("frase", [
    "quanto faturei em marco de 2024?", "quanto vendi a prazo em outubro?",
    "quanto vendi fiado em outubro?", "top 5 produtos de 2024", "vendas por forma de pagamento",
    "quanto recebi em marco?",
])
def test_perguntas_que_nao_sao_de_fiado(frase):
    assert intencao_fiado(frase) is None
