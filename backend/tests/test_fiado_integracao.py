"""Fiado de ponta a ponta (precisa de DATABASE_URL, como no CI).

A planilha tem o formato da que veio dos testes com gestores: título acima do
cabeçalho, zeros nas colunas vazias, vendas "A prazo" e pagamentos sem
produto. Confere que:
  - pagamento de fiado NÃO entra no faturamento (vai para fato_recebimento);
  - o saldo por cliente e o extrato batem com a planilha;
  - o chat responde "quem está me devendo?" e "quanto recebi de fiado?";
  - apagar a planilha (Minhas planilhas) apaga também os recebimentos.
"""

import io
import os
import uuid
from datetime import date

import psycopg
import pytest
from app.auth import Usuario, usuario_atual
from app.main import app
from fastapi.testclient import TestClient
from openpyxl import Workbook

pytestmark = pytest.mark.skipif(not os.environ.get("DATABASE_URL"), reason="precisa de DATABASE_URL")

DEMO = "00000000-0000-0000-0000-000000000001"
CAB = ["data_venda", "produto", "categoria", "cliente", "vendedor", "canal", "forma_pagamento",
       "quantidade", "valor_unitario", "desconto", "valor_total"]


@pytest.fixture(autouse=True)
def _ambiente(monkeypatch):
    monkeypatch.setenv("EMPRESA_ID", DEMO)
    monkeypatch.setenv("AUTH_OBRIGATORIA", "false")
    monkeypatch.setenv("LIMITE_REQUISICOES", "0")
    yield
    app.dependency_overrides.clear()


def _sql(comando, params=()):
    with psycopg.connect(os.environ["DATABASE_URL"], prepare_threshold=None) as conn:
        cur = conn.execute(comando, params)
        return cur.fetchall() if cur.description else None


def _xlsx():
    wb = Workbook()
    ws = wb.active
    for linha in [
        ["Registro Financeiro de Vendas Diárias — Outubro/2026"],
        ["Total de Registros:", 7, None, "Valor Total Geral:", 1015.98],
        [],
        CAB,
        [date(2026, 10, 1), 0, 0, "Gracilda", 0, 0, "À vista (Dinheiro)", 0, 0, 0, 150],
        [date(2026, 10, 1), "Tênis Coca-Cola", 0, "Maria Aparecida", 0, 0, "A prazo", 1, 289.99, 0, 289.99],
        [date(2026, 10, 1), "Blusa Farm (2308)", 0, "Maria Aparecida", 0, 0, "A prazo", 1, 75, 0, 75],
        [date(2026, 10, 5), "Calça (00040)", 0, "Glaucineia", 0, 0, "A prazo", 1, 220, 0, 220],
        [date(2026, 10, 21), "Sapato (01367)", 0, 0, 0, 0, "A prazo", 1, 107, 0, 107],
        [date(2026, 10, 22), 0, 0, "Maria Aparecida", 0, 0, "À vista (Dinheiro)", 0, 0, 0, 20],
        [date(2026, 10, 23), "Meia", 0, "Cibelly", 0, 0, "À vista (PIX)", 1, 30, 0, 30],
        ["TOTAL GERAL", None, None, None, None, None, None, 4, None, 0, 891.99],
    ]:
        ws.append(linha)
    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()


@pytest.fixture
def dataset():
    dono = str(uuid.uuid4())
    try:
        _sql("insert into auth.users (id) values (%s)", (dono,))
    except psycopg.Error:
        pytest.skip("auth.users não aceita inserção direta (banco do Supabase)")
    app.dependency_overrides[usuario_atual] = lambda: Usuario(id=dono)
    cliente = TestClient(app)
    r = cliente.post("/import", files={"arquivo": ("registro_vendas_diarias.xlsx", _xlsx())})
    assert r.status_code == 200, r.text
    yield cliente, r.json()
    for (emp,) in _sql("select id from empresa where dono_id = %s", (dono,)):
        cliente.delete(f"/planilhas/{emp}")
    _sql("delete from auth.users where id = %s", (dono,))


def test_importacao_separa_venda_e_pagamento(dataset):
    _, r = dataset
    assert r["linhas_lidas"] == 7
    assert r["linhas_rejeitadas"] == 0
    assert r["linha_cabecalho"] == 4
    assert r["linhas_total_ignoradas"] == 1
    assert r["vendas"] == 5
    assert r["vendas_a_prazo"] == 4
    assert r["recebimentos"] == 2
    assert r["valor_recebimentos"] == 170
    # faturamento = só vendas (antes, os pagamentos somariam mais 170)
    assert r["faturamento"] == pytest.approx(721.99)
    assert r["avisos"] == {"venda a prazo sem cliente (não entra no saldo de ninguém)": 1}

    emp = r["empresa_id"]
    (fat,), = _sql("select sum(valor_total) from fato_item_venda where empresa_id = %s", (emp,))
    assert float(fat) == pytest.approx(721.99)
    (receb,), = _sql("select sum(valor) from fato_recebimento where empresa_id = %s", (emp,))
    assert float(receb) == 170


def test_painel_de_fiado(dataset):
    cliente, r = dataset
    p = cliente.get("/fiado", params={"empresa_id": r["empresa_id"]}).json()
    devedores = {d["cliente"]: d["saldo"] for d in p["devedores"]}
    assert devedores == {
        "Maria Aparecida": pytest.approx(344.99),
        "Glaucineia": 220,
        "Cliente não identificado": 107,
    }
    assert p["resumo"]["a_receber"] == pytest.approx(671.99)
    assert p["resumo"]["maior_devedor"] == "Maria Aparecida"
    # Gracilda pagou sem fiado registrado na planilha: dívida anterior
    assert [x["cliente"] for x in p["pagamentos_sem_fiado"]] == ["Gracilda"]
    # quem comprou à vista não aparece
    assert "Cibelly" not in devedores


def test_extrato_do_cliente(dataset):
    cliente, r = dataset
    e = cliente.get("/fiado/extrato", params={"empresa_id": r["empresa_id"], "cliente": "maria aparecida"}).json()
    assert [(m["tipo"], m["valor"]) for m in e["movimentos"]] == [
        ("compra", 289.99), ("compra", 75.0), ("pagamento", 20.0),
    ]
    assert e["saldo"] == pytest.approx(344.99)


def test_chat_responde_sobre_fiado(dataset):
    cliente, r = dataset
    emp = r["empresa_id"]
    q = cliente.post("/chat", json={"pergunta": "Quem está me devendo?", "empresa_id": emp}).json()
    assert q["intencao"] == "contas_a_receber"
    assert q["colunas"] == ["cliente", "comprado_a_prazo", "pago", "saldo_devedor"]
    assert q["linhas"][0][0] == "Maria Aparecida"

    q = cliente.post("/chat", json={"pergunta": "Quanto a Glaucineia deve?", "empresa_id": emp}).json()
    assert q["linhas"] == [["Glaucineia", 220.0, 0.0, 220.0]]

    q = cliente.post("/chat", json={"pergunta": "Quanto recebi de fiado em outubro de 2026?",
                                    "empresa_id": emp}).json()
    assert q["intencao"] == "recebimentos_periodo"
    assert q["linhas"] == [["2026-10", 170.0]]

    q = cliente.post("/chat", json={"pergunta": "Quanto faturei em outubro de 2026?", "empresa_id": emp}).json()
    assert q["linhas"] == [["2026-10", pytest.approx(721.99)]]


def test_base_demo_sem_fiado_responde_vazio():
    p = TestClient(app).get("/fiado").json()
    assert p["devedores"] == [] and p["resumo"]["a_receber"] == 0


def test_apagar_planilha_apaga_recebimentos(dataset):
    cliente, r = dataset
    emp = r["empresa_id"]
    assert cliente.delete(f"/planilhas/{emp}").status_code == 200
    assert _sql("select count(*) from fato_recebimento where empresa_id = %s", (emp,)) == [(0,)]
