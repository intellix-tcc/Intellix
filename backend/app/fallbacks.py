"""Políticas de tratamento de erros e de fallback (Quadro 11 do TCC).

As seis políticas e onde cada uma mora:

  1. confiança abaixo do limiar ........ aqui, `verificar_confianca` (422 baixa_confianca)
  2. parâmetro obrigatório ausente ..... sql/executor.py (422 parametro_faltando)
  3. banco indisponível ................ main.py / sql/executor.py (503 banco_indisponivel)
  4. consulta sem resultado ............ sql/executor.py (404 sem_resultado)
  5. ambiguidade entre duas intenções .. aqui, `opcoes_de_ambiguidade` (422 ambiguidade)
  6. entidade inexistente na base ...... aqui, `verificar_entidades` (404 sem_resultado,
                                          motivo entidade_inexistente, com sugestões)

As políticas 5 e 6 mantêm o princípio do sistema: nada é adivinhado. Na
ambiguidade, o sistema não escolhe entre as duas leituras: devolve as duas e
o usuário confirma (a mesma pergunta volta com `intencao_confirmada`). Na
entidade inexistente, o sistema não troca o nome por outro parecido: informa
que não encontrou e sugere os valores próximos do catálogo, que o usuário
pode escolher. Em ambos os casos a consulta executada continua sendo um dos
modelos de SQL validados, com parâmetros resolvidos por regras.
"""

from __future__ import annotations

import re
from difflib import SequenceMatcher

from fastapi import HTTPException

from app.filtros import Catalogo, chaves, palavras, sem_acento
from app.models import Interpretacao
from app.sql.templates import TEMPLATES

CONFIANCA_MINIMA = 0.70

EXEMPLOS_PADRAO = [
    "Quanto faturei em março?",
    "Quais os 5 produtos mais vendidos?",
]

# ---- 5. Ambiguidade entre duas intenções -----------------------------------
# Critério fixado ANTES de olhar os resultados (não foi ajustado a nenhum
# conjunto de teste): a pergunta é ambígua quando a rede não atinge o limiar
# com a primeira intenção, mas as DUAS primeiras juntas concentram a maior
# parte da probabilidade e a segunda é uma alternativa real. Com a primeira
# acima do limiar (>= 0,70) a segunda fica, no máximo, em 0,30: a resposta
# segue normal, como antes.
AMBIGUIDADE_MASSA_MINIMA = 0.80     # top1 + top2
AMBIGUIDADE_SEGUNDA_MINIMA = 0.20   # top2


def opcoes_de_ambiguidade(interp: Interpretacao) -> list[dict]:
    """As duas interpretações a oferecer ao usuário, ou [] se não é o caso."""
    if interp.confianca >= CONFIANCA_MINIMA or len(interp.candidatas) < 2:
        return []
    primeira, segunda = interp.candidatas[0], interp.candidatas[1]
    p1, p2 = float(primeira["confianca"]), float(segunda["confianca"])
    if p1 >= CONFIANCA_MINIMA or p2 < AMBIGUIDADE_SEGUNDA_MINIMA:
        return []
    if p1 + p2 < AMBIGUIDADE_MASSA_MINIMA:
        return []
    if primeira["intencao"] not in TEMPLATES or segunda["intencao"] not in TEMPLATES:
        return []
    return [
        {
            "intencao": c["intencao"],
            "titulo": TEMPLATES[c["intencao"]]["titulo"],
            "confianca": round(float(c["confianca"]), 4),
        }
        for c in (primeira, segunda)
    ]


def verificar_confianca(interp: Interpretacao) -> None:
    """Levanta 422 quando a interpretação não é confiável o bastante para
    virar uma consulta. O NLU não "adivinha": pede reformulação ou, se a
    dúvida é entre duas intenções, pede que o usuário escolha uma."""
    if interp.confianca >= CONFIANCA_MINIMA:
        return
    opcoes = opcoes_de_ambiguidade(interp)
    if opcoes:
        raise HTTPException(
            status_code=422,
            detail={
                "tipo": "ambiguidade",
                "mensagem": (
                    "Sua pergunta pode ser lida de duas formas: "
                    f"“{opcoes[0]['titulo']}” ou “{opcoes[1]['titulo']}”. Qual delas você quer?"
                ),
                "opcoes": opcoes,
                "exemplos": EXEMPLOS_PADRAO,
            },
        )
    raise HTTPException(
        status_code=422,
        detail={
            "tipo": "baixa_confianca",
            "mensagem": "Não entendi a pergunta. Tente reformular.",
            "exemplos": EXEMPLOS_PADRAO,
        },
    )


# ---- 6. Entidade inexistente na base ---------------------------------------
# Similaridade textual (difflib, razão de Ratcliff/Obershelp) sobre o texto
# sem acento e em minúsculas, contra os valores cadastrados no catálogo da
# própria empresa. O corte foi fixado em 0,70: aceita erros de digitação e
# variações próximas ("Fernada" -> Fernanda, "Gustav" -> Gustavo,
# "smartwach" -> Smartwatch) e não aproxima nomes diferentes ("João" não
# vira Rodrigo, "Maria" não vira Patrícia).
SIMILARIDADE_MINIMA = 0.70
MAX_SUGESTOES = 3

_ROTULO = {
    "vendedor": ("o(a) vendedor(a)", "vendedor(a)"),
    "produto": ("o produto", "produto"),
    "categoria": ("a categoria", "categoria"),
    "cliente": ("o(a) cliente", "cliente"),
}

# Entidade do modelo (tag BIO) -> dimensão do catálogo, só as de nome livre.
_DIM_DO_MODELO = {"PRODUTO": "produto", "CATEGORIA": "categoria", "CLIENTE": "cliente"}

# Palavras do domínio que o modelo às vezes marca como entidade e que não são
# nome de nada ("vendas", "produtos", "itens"...): nunca disparam a política.
_NAO_E_ENTIDADE = {
    "venda", "vendas", "vendi", "vendeu", "produto", "produtos", "item", "itens",
    "categoria", "categorias", "cliente", "clientes", "vendedor", "vendedores",
    "loja", "total", "faturamento", "pedido", "pedidos", "unidade", "unidades",
}


def _similaridade(alvo: str, valor: str) -> float:
    """Maior razão entre o alvo e o valor inteiro ou cada palavra do valor."""
    a = " ".join(palavras(alvo))
    candidatos = [" ".join(palavras(valor))] + [p for p in palavras(valor) if len(p) >= 3]
    return max((SequenceMatcher(None, a, c).ratio() for c in candidatos), default=0.0)


def sugerir_valores(alvo: str, valores: list[str]) -> list[str]:
    """Valores do catálogo parecidos com `alvo`, do mais ao menos parecido."""
    pontuados = sorted(
        ((_similaridade(alvo, v), v) for v in valores),
        key=lambda par: (-par[0], par[1]),
    )
    return [v for nota, v in pontuados if nota >= SIMILARIDADE_MINIMA][:MAX_SUGESTOES]


def _reescrever(texto: str, trecho: str, valor: str) -> str | None:
    """A pergunta com o trecho trocado pelo valor sugerido (ignora maiúsculas
    e acentos ao procurar), para o usuário só clicar. None se não achar."""
    alvo = sem_acento(texto).lower()
    procura = sem_acento(trecho).lower().strip()
    if not procura:
        return None
    m = re.search(rf"\b{re.escape(procura)}\b", alvo)
    if not m:
        return None
    return texto[: m.start()] + valor + texto[m.end():]


def _erro_entidade(dim: str, trecho: str, sugestoes: list[str], texto: str) -> HTTPException:
    artigo, nome = _ROTULO[dim]
    mensagem = f"Não encontrei {artigo} “{trecho}” nesta base."
    if sugestoes:
        lista = " ou ".join(f"“{s}”" for s in sugestoes)
        mensagem += f" Você quis dizer {lista}?"
    exemplos = [p for p in (_reescrever(texto, trecho, s) for s in sugestoes) if p]
    if dim == "vendedor" and not exemplos:
        exemplos = ["Quem vendeu mais?"]
    return HTTPException(
        status_code=404,
        detail={
            # Mesmo tipo de antes (é uma consulta sem resultado), com o motivo
            # e as sugestões: quem já trata sem_resultado continua funcionando.
            "tipo": "sem_resultado",
            "motivo": "entidade_inexistente",
            "entidade": nome,
            "valor_informado": trecho,
            "mensagem": mensagem,
            "sugestoes": sugestoes,
            "exemplos": exemplos,
        },
    )


def _vendedor_existe(chave: str, catalogo: Catalogo) -> bool:
    # Mesma regra do template (dim_vendedor.nome_norm ILIKE '%chave%').
    return any(chave in sem_acento(item.valor).lower() for item in catalogo.vendedor)


def verificar_entidades(interp: Interpretacao, catalogo: Catalogo) -> None:
    """Levanta 404 (motivo entidade_inexistente) quando a pergunta cita um
    nome que não existe no catálogo desta empresa.

    - Vendedor de `desempenho_vendedor`: sempre que o nome não existe, porque
      o template filtraria por ele e voltaria vazio de qualquer forma; agora
      a resposta diz o porquê e sugere os nomes próximos.
    - Produto, categoria e cliente marcados pelo modelo e não encontrados:
      só quando há valor próximo a sugerir. Sem sugestão, o comportamento
      continua o de antes (a marcação da rede é ruidosa e uma palavra solta
      não deve, sozinha, bloquear a resposta).
    """
    texto = interp.texto_original
    if interp.intencao == "desempenho_vendedor":
        nome = str(interp.entidades.get("vendedor_nome") or "").strip("%").strip()
        if nome and not _vendedor_existe(nome, catalogo):
            original = _trecho_original(texto, nome)
            valores = [item.valor for item in catalogo.vendedor]
            raise _erro_entidade("vendedor", original, sugerir_valores(nome, valores), texto)

    ja_resolvido = {k for k in ("produto", "categoria", "cliente") if interp.entidades.get(k)}
    for tipo, valor in (interp.entidades_modelo or {}).items():
        dim = _DIM_DO_MODELO.get(tipo)
        if not dim:
            continue
        # produto e categoria são o mesmo recorte (o "item"): se um casou, o
        # outro não é procurado.
        if dim in ja_resolvido or (dim in ("produto", "categoria") and ja_resolvido & {"produto", "categoria"}):
            continue
        for trecho in valor if isinstance(valor, list) else [valor]:
            trecho = str(trecho).strip()
            ch = chaves(trecho)
            if not ch or all(c in _NAO_E_ENTIDADE or len(c) < 3 for c in ch):
                continue
            if any(sem_acento(trecho).lower() in sem_acento(str(v)).lower()
                   for v in interp.entidades.values() if isinstance(v, str)):
                continue  # o trecho já é parte de um filtro resolvido
            itens = getattr(catalogo, dim)
            sugestoes = sugerir_valores(trecho, [item.valor for item in itens])
            if sugestoes:
                raise _erro_entidade(dim, _trecho_original(texto, trecho), sugestoes, texto)


def _trecho_original(texto: str, trecho: str) -> str:
    """O trecho como o usuário escreveu (com maiúsculas e acentos)."""
    alvo = sem_acento(texto).lower()
    m = re.search(rf"\b{re.escape(sem_acento(trecho).lower())}\b", alvo)
    return texto[m.start():m.end()] if m else trecho
