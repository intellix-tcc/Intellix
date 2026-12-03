import pytest
from app.fallbacks import (
    opcoes_de_ambiguidade,
    sugerir_valores,
    verificar_confianca,
    verificar_entidades,
)
from app.filtros import Catalogo, Item, chaves
from app.models import Interpretacao
from fastapi import HTTPException


def test_confianca_baixa_levanta_422():
    interp = Interpretacao(intencao=None, confianca=0.0, texto_original="oi")
    with pytest.raises(HTTPException) as exc:
        verificar_confianca(interp)
    assert exc.value.status_code == 422
    assert exc.value.detail["tipo"] == "baixa_confianca"


def test_confianca_suficiente_nao_levanta():
    interp = Interpretacao(
        intencao="total_vendas_periodo", confianca=0.93, texto_original="quanto faturei em março"
    )
    verificar_confianca(interp)  # nao deve levantar


# ---- Política 5 do Quadro 11: ambiguidade entre duas intenções -------------


def _ambigua(p1, p2, i1="desempenho_vendedor", i2="top_clientes"):
    return Interpretacao(
        intencao=i1, confianca=p1, texto_original="quem mais comprou em 2025",
        candidatas=[{"intencao": i1, "confianca": p1}, {"intencao": i2, "confianca": p2},
                    {"intencao": "ticket_medio", "confianca": round(1 - p1 - p2, 4)}],
    )


def test_duas_intencoes_provaveis_pedem_confirmacao():
    with pytest.raises(HTTPException) as exc:
        verificar_confianca(_ambigua(0.64, 0.26))
    d = exc.value.detail
    assert exc.value.status_code == 422
    assert d["tipo"] == "ambiguidade"
    assert [o["intencao"] for o in d["opcoes"]] == ["desempenho_vendedor", "top_clientes"]
    assert d["opcoes"][1]["titulo"] == "Clientes que mais compraram"


def test_segunda_fraca_continua_baixa_confianca():
    # segunda intenção abaixo de 0,20: não há duas leituras plausíveis
    with pytest.raises(HTTPException) as exc:
        verificar_confianca(_ambigua(0.66, 0.15))
    assert exc.value.detail["tipo"] == "baixa_confianca"


def test_probabilidade_espalhada_continua_baixa_confianca():
    # três intenções empatadas (~0,33 cada): top1 + top2 < 0,80
    with pytest.raises(HTTPException) as exc:
        verificar_confianca(_ambigua(0.34, 0.33))
    assert exc.value.detail["tipo"] == "baixa_confianca"


def test_confiante_nao_pergunta_nada():
    assert opcoes_de_ambiguidade(_ambigua(0.75, 0.24)) == []
    verificar_confianca(_ambigua(0.75, 0.24))  # não levanta


def test_sem_candidatas_baseline_de_regras_nao_muda():
    interp = Interpretacao(intencao="ticket_medio", confianca=0.5, texto_original="x")
    assert opcoes_de_ambiguidade(interp) == []


def test_confirmar_intencao_resolve_parametros_por_regra():
    from app.nlu.adaptador_modelo import confirmar_intencao

    base = _ambigua(0.46, 0.39, "comparacao_periodos", "variacao_periodo").model_copy(
        update={"texto_original": "As vendas de 2025 superaram as de 2024?", "entidades": {}}
    )
    conf = confirmar_intencao(base, "comparacao_periodos")
    assert conf.intencao == "comparacao_periodos"
    assert conf.confianca == 1.0
    assert conf.entidades == {
        "periodo_a_inicio": "2025-01-01", "periodo_a_fim": "2025-12-31",
        "periodo_b_inicio": "2024-01-01", "periodo_b_fim": "2024-12-31",
    }


# ---- Política 6 do Quadro 11: entidade inexistente, sugestão por similaridade


def _catalogo():
    def itens(nomes):
        return [Item(n, tuple(chaves(n))) for n in nomes]
    return Catalogo(
        produto=itens(["Smartwatch", "Bota couro", "Cinto de couro"]),
        categoria=itens(["Calçados", "Eletrônicos"]),
        vendedor=itens(["Fernanda Dias", "Gustavo Pinto", "Rodrigo Melo"]),
        cliente=itens(["Ana Ribeiro"]),
    )


def test_similaridade_aproxima_erros_de_digitacao_e_nao_nomes_diferentes():
    vendedores = ["Fernanda Dias", "Gustavo Pinto", "Rodrigo Melo"]
    assert sugerir_valores("fernada", vendedores) == ["Fernanda Dias"]
    assert sugerir_valores("joao", vendedores) == []
    assert sugerir_valores("roberto", vendedores) == []  # Rodrigo fica em 0,57
    assert sugerir_valores("smartwach", ["Smartwatch", "Bota couro"]) == ["Smartwatch"]


def test_vendedor_inexistente_informa_e_sugere():
    interp = Interpretacao(
        intencao="desempenho_vendedor", confianca=0.9,
        texto_original="Como foi o desempenho da Fernada em março de 2024?",
        entidades={"vendedor_nome": "%fernada%"},
    )
    with pytest.raises(HTTPException) as exc:
        verificar_entidades(interp, _catalogo())
    d = exc.value.detail
    assert exc.value.status_code == 404
    assert d["tipo"] == "sem_resultado"  # contrato antigo preservado
    assert d["motivo"] == "entidade_inexistente"
    assert d["valor_informado"] == "Fernada"
    assert d["sugestoes"] == ["Fernanda Dias"]
    assert d["exemplos"] == ["Como foi o desempenho da Fernanda Dias em março de 2024?"]


def test_vendedor_inexistente_sem_parecido_so_informa():
    interp = Interpretacao(
        intencao="desempenho_vendedor", confianca=0.9,
        texto_original='Desempenho do vendedor "Roberto" em 2015?',
        entidades={"vendedor_nome": "%roberto%"},
    )
    with pytest.raises(HTTPException) as exc:
        verificar_entidades(interp, _catalogo())
    assert exc.value.detail["sugestoes"] == []
    assert "Roberto" in exc.value.detail["mensagem"]


def test_vendedor_existente_e_ranking_seguem_normais():
    for nome in ("%fernanda%", "%gustav%", "%"):
        interp = Interpretacao(intencao="desempenho_vendedor", confianca=0.9,
                               texto_original="x", entidades={"vendedor_nome": nome})
        verificar_entidades(interp, _catalogo())  # não levanta


def test_produto_marcado_pelo_modelo_com_erro_de_digitacao_sugere():
    interp = Interpretacao(
        intencao="quantidade_vendas", confianca=0.9,
        texto_original="Quantos smartwach vendemos em 2024?",
        entidades={"periodo_inicio": "2024-01-01", "periodo_fim": "2024-12-31"},
        entidades_modelo={"PRODUTO": "smartwach"},
    )
    with pytest.raises(HTTPException) as exc:
        verificar_entidades(interp, _catalogo())
    assert exc.value.detail["entidade"] == "produto"
    assert exc.value.detail["exemplos"] == ["Quantos Smartwatch vendemos em 2024?"]


def test_produto_sem_parecido_ou_ja_resolvido_nao_bloqueia():
    sem_parecido = Interpretacao(
        intencao="quantidade_vendas", confianca=0.9, texto_original="quantas vendas em 2024",
        entidades_modelo={"PRODUTO": "vendas"},
    )
    verificar_entidades(sem_parecido, _catalogo())
    resolvido = Interpretacao(
        intencao="quantidade_vendas", confianca=0.9, texto_original="quantas botas de couro",
        entidades={"produto": "Bota couro"}, entidades_modelo={"PRODUTO": "botas de couro"},
    )
    verificar_entidades(resolvido, _catalogo())
