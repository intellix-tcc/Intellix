"""Adaptador que pluga o modelo treinado no contrato NLUService (base.py).

Divisão de trabalho:
  - o MODELO (ModeloIntellix.prever) decide a INTENÇÃO — é o forte dele,
    cobre as 12 intenções (o RuleBasedNLU só cobre 3);
  - as REGRAS determinísticas (reaproveitadas de regras.py) RESOLVEM os
    slots que os templates exigem (mês -> datas ISO, limite, vendedor_nome).

Por que resolver slot com regra e não com as entidades cruas do modelo?
Porque "março -> 2024-03-01..2024-03-31" é determinístico e o regras.py já
faz certo; o BIO tagging do modelo (F1 ~0.85) é mais ruidoso. Assim o
Interpretacao continua idêntico ao contrato (docs/contratos.md, seção 1) —
nada muda para quem consome a NLU.

Falha segura: quando não dá para resolver os obrigatórios (ex.: uma
comparação sem dois meses claros), devolve entidades incompletas de
propósito — o executor.py responde 422 "parametro_faltando" e o usuário é
convidado a reformular, em vez de rodar um SQL errado.
"""

import os
import re
import unicodedata

from app.models import Interpretacao
from app.nlu import regras as R

# O import de ModeloIntellix (que puxa torch) é feito dentro de __init__, não
# aqui no topo: assim outros módulos podem reaproveitar os helpers de slot
# deste arquivo (ex.: app/contexto.py) sem pagar o custo do torch, e o modo
# NLU_BACKEND=regras continua sem carregar a rede.

# Intenções que exigem DOIS períodos, e os nomes de parâmetro de cada uma
# (conferidos contra os "obrigatorios" em sql/templates.py).
_DOIS_PERIODOS = {
    "comparacao_periodos": (
        "periodo_a_inicio", "periodo_a_fim",
        "periodo_b_inicio", "periodo_b_fim",
    ),
    "variacao_periodo": (
        "periodo_atual_inicio", "periodo_atual_fim",
        "periodo_anterior_inicio", "periodo_anterior_fim",
    ),
}

_COM_LIMITE = {"top_produtos", "top_clientes"}


def _meses_em_ordem(texto: str) -> list[int]:
    """Todos os meses citados, na ordem em que aparecem no texto."""
    achados = []
    for nome_mes, numero_mes in R.MESES.items():
        for m in re.finditer(rf"\b{nome_mes}\b", texto):
            achados.append((m.start(), numero_mes))
    achados.sort()
    # remove repetição do mesmo mês (ex.: citado duas vezes)
    vistos, ordenados = set(), []
    for _, num in achados:
        if num not in vistos:
            vistos.add(num)
            ordenados.append(num)
    return ordenados


def _nome_vendedor(entidades_modelo: dict) -> str | None:
    v = entidades_modelo.get("VENDEDOR")
    if isinstance(v, list):
        v = v[0] if v else None
    # o modelo às vezes marca a própria palavra "vendedor" como nome
    # ("desempenho do vendedor"): sem nome de verdade, não há entidade.
    if v and all(p in _NAO_E_NOME or p in ("o", "a", "do", "da") for p in v.lower().split()):
        return None
    return v


# Palavras que casam o padrão mas NÃO são nome de pessoa: substantivos do
# domínio e, principalmente, os interrogativos/pronomes que iniciam a frase
# ("Quem vendeu mais?" não pode virar o vendedor "Quem").
_NAO_E_NOME = {
    "time", "equipe", "vendas", "venda", "loja", "mês", "mes", "ano",
    "período", "periodo", "trimestre", "semestre", "empresa", "setor",
    "quem", "quanto", "quantos", "quanta", "quantas", "qual", "quais",
    "como", "quando", "onde", "performance", "desempenho",
    "ranking", "me", "todos", "cada", "vendedor", "vendedora", "vendedores",
}

# O modelo erra o nome do vendedor em ~metade dos casos (BIO F1 ~0,85): "da
# Fernanda", "vendedor Carlos" escapavam e a pergunta virava 422. Como o nome
# aqui é sempre um próprio capitalizado logo após um "cue" claro (vendedor(a),
# da/do/de) ou antes de "vendeu/faturou", uma heurística determinística sobre
# o TEXTO ORIGINAL (com maiúsculas) recupera esses casos sem tocar no modelo.
_NOME_POS_CUE = re.compile(
    r"\b(?:vendedor|vendedora|d[aeo])\s+([A-ZÀ-Ý][a-zà-ÿ]+)",
)
_NOME_ANTES_VERBO = re.compile(
    r"\b([A-ZÀ-Ý][a-zà-ÿ]+)\s+(?:vendeu|vende|faturou|fatura)\b",
)


def _nome_por_heuristica(texto_original: str) -> str | None:
    """Extrai um nome próprio de vendedor do texto como o usuário digitou.
    Usada só quando o modelo não devolveu a entidade VENDEDOR."""
    for padrao in (_NOME_POS_CUE, _NOME_ANTES_VERBO):
        for m in padrao.finditer(texto_original):
            candidato = m.group(1)
            if candidato.lower() not in _NAO_E_NOME:
                return candidato
    return None


# ---- item 4: resolução de DOIS períodos (relativos, anos, trimestres) -------
# O modelo acerta a intenção (comparacao_periodos / variacao_periodo), mas os
# templates exigem quatro datas ISO. Antes só resolvíamos quando a frase citava
# dois meses por extenso; "mês anterior", "ano passado", "esse mês", trimestres
# e comparação entre anos ("2023 com 2024") ficavam sem resolução e viravam 422
# (variacao_periodo caiu 0/7 na API). Aqui cobrimos essas formas.

def _anos_distintos(texto: str) -> list[int]:
    """Anos de 4 dígitos citados, sem repetir, na ordem em que aparecem."""
    vistos, ordem = set(), []
    for m in re.finditer(r"\b(20\d{2})\b", texto):
        ano = int(m.group(1))
        if ano not in vistos:
            vistos.add(ano)
            ordem.append(ano)
    return ordem


def _trimestres(texto: str) -> list[int]:
    """Números de trimestre (1..4) citados. 'primeiro trimestre com o segundo'
    -> [1, 2] (o 'segundo' aparece com o 'trimestre' elíptico)."""
    if "trimestre" not in texto:
        return []
    achados = []
    for palavra, n in (("primeiro", 1), ("segundo", 2), ("terceiro", 3), ("quarto", 4)):
        for m in re.finditer(rf"\b{palavra}\b", texto):
            achados.append((m.start(), n))
    for m in re.finditer(r"\b([1-4])[ºo]?\s*trimestre", texto):
        achados.append((m.start(), int(m.group(1))))
    achados.sort()
    vistos, ordenados = set(), []
    for _, n in achados:
        if n not in vistos:
            vistos.add(n)
            ordenados.append(n)
    return ordenados


def _ordenar(p: tuple[str, str], q: tuple[str, str]) -> tuple[str, str, str, str]:
    """Ordena dois períodos por data: o mais recente vira 'atual'/A, o mais
    antigo vira 'anterior'/B. Para variacao_periodo a variação fica no sentido
    anterior -> atual; para comparacao_periodos a ordem de A/B é apenas visual."""
    atual, anterior = (p, q) if p[0] >= q[0] else (q, p)
    return (atual[0], atual[1], anterior[0], anterior[1])


def _dois_periodos(texto: str) -> tuple[str, str, str, str] | None:
    """Resolve (atual_inicio, atual_fim, anterior_inicio, anterior_fim) ou None
    quando a frase não dá para montar dois períodos (falha segura -> 422)."""
    ano_m = re.search(r"\b(20\d{2})\b", texto)
    ano = int(ano_m.group(1)) if ano_m else R.ano_atual()

    # 1) dois anos distintos: "2023 comparado com 2024"
    anos = _anos_distintos(texto)
    if len(anos) >= 2:
        return _ordenar(R._ano_inteiro(anos[0]), R._ano_inteiro(anos[1]))

    # 2) dois meses por extenso: "março com abril", "janeiro versus fevereiro"
    meses = _meses_em_ordem(texto)
    if len(meses) >= 2:
        return _ordenar(R._periodo_do_mes(meses[0], ano), R._periodo_do_mes(meses[1], ano))

    # 3) dois trimestres: "primeiro trimestre com o segundo"
    tris = _trimestres(texto)
    if len(tris) >= 2:
        return _ordenar(R._trimestre(tris[0], ano), R._trimestre(tris[1], ano))

    # 4) mês relativo: "esse mês com o mês passado", "em relação ao mês anterior"
    if re.search(r"\bm[eê]s\s+(passad|anterior)", texto) or "último mês" in texto or "ultimo mes" in texto:
        return _ordenar(R._mes_relativo(0), R._mes_relativo(-1))

    # 5) ano relativo: "em relação ao ano passado", "variação ... esse ano"
    if re.search(r"\bano\s+(passad|anterior)", texto) or re.search(r"\b(es[st]e|des[st]e)\s+ano\b", texto):
        return _ordenar(R._ano_inteiro(R.ano_atual() - 1), R._ano_inteiro(R.ano_atual()))

    # 6) trimestres genéricos: "variação de vendas entre os trimestres"
    if "trimestre" in texto:
        t_ant, a_ant = R.trimestre_anterior()
        return _ordenar(R._trimestre(t_ant, a_ant), R._trimestre(R.trimestre_atual(), R.ano_atual()))

    # 7) um único mês por extenso: "crescimento em março de 2024" -> mês vs anterior
    if len(meses) == 1:
        atual = R._periodo_do_mes(meses[0], ano)
        anterior_mes = meses[0] - 1 or 12
        anterior_ano = ano if meses[0] > 1 else ano - 1
        return _ordenar(R._periodo_do_mes(anterior_mes, anterior_ano), atual)

    return None


# ---- um período relativo: "mês passado", "último trimestre", "1º semestre" --
# Antes só as intenções de DOIS períodos entendiam essas formas; nas de um
# período, "quanto vendi no mês passado?" caía no ano inteiro (ou em 422).
# Mesma âncora (R.referencia(): no /chat, a data de hoje limitada à última
# venda do dataset) e mesma regra de ano do _dois_periodos.
_ORDINAIS = {"primeiro": 1, "segundo": 2, "terceiro": 3, "quarto": 4, "1": 1, "2": 2, "3": 3, "4": 4}


def _periodo_relativo(texto: str) -> dict[str, str] | None:
    if _meses_em_ordem(texto):
        return None  # mês por extenso: R._extrai_periodo resolve
    ano_m = re.search(r"\b(20\d{2})\b", texto)
    ano = int(ano_m.group(1)) if ano_m else R.ano_atual()
    par = None
    m = re.search(r"\b(primeiro|segundo|terceiro|quarto|[1-4])[ºo°]?\s+trimestre", texto)
    s = re.search(r"\b(primeiro|segundo|[12])[ºo°]?\s+semestre", texto)
    if m:
        par = R._trimestre(_ORDINAIS[m.group(1)], ano)
    elif re.search(r"[úu]ltimo\s+trimestre|trimestre\s+passado", texto):
        # o último trimestre COMPLETO (em novembro, julho a setembro)
        par = R._trimestre(4, ano) if ano_m else R._trimestre(*R.trimestre_anterior())
    elif s:
        primeiro = _ORDINAIS[s.group(1)] == 1
        par = (f"{ano}-01-01", f"{ano}-06-30") if primeiro else (f"{ano}-07-01", f"{ano}-12-31")
    elif ano_m:
        return None  # "em 2025": R._extrai_periodo resolve
    elif re.search(r"\bm[eê]s\s+(passad|anterior)|[úu]ltimo\s+m[eê]s", texto):
        par = R._mes_relativo(-1)
    elif re.search(r"\b(es[st]e|nes[st]e|d?es[st]e)\s+m[eê]s\b|\bm[eê]s\s+atual\b", texto):
        par = R._mes_relativo(0)
    elif re.search(r"\bano\s+(passad|anterior)", texto):
        par = R._ano_inteiro(R.ano_atual() - 1)
    if par is None:
        return None
    return {"periodo_inicio": par[0], "periodo_fim": par[1]}


# ---- item 6: filtro de domínio antes de aceitar a classificação -------------
# Um classificador fechado em 12 classes sempre escolhe uma delas, e às vezes
# com confiança alta ("capital da França" saiu como variacao_periodo a 0,92).
# Exigimos ao menos um termo do domínio (venda, faturamento, produto...) antes
# de aceitar — o mesmo efeito que já protege o baseline de regras.
_TERMOS_DOMINIO = re.compile(
    r"vend|fatur|produt|client|ticket|receita|pedid|categoria|"
    r"canai|canal|pagament|pix|cart[aã]o|boleto|dinheiro|d[eé]bito|cr[eé]dito|"
    r"estoque|encalhad|parad|sa[ií]da|giro|compr|gast|loja|lucr|desempenho|"
    r"per[ií]odo|varia[cç]|cresc|unidad|transa[cç]|nota",
    re.IGNORECASE,
)


def _tem_termo_dominio(texto: str) -> bool:
    return bool(_TERMOS_DOMINIO.search(texto))


# ---- desambiguação por sinônimos de domínio (robustez a paráfrases) ---------
# Três intenções de "quebra por atributo" (forma de pagamento, categoria e
# canal) concentram a confusão do modelo em formulações inéditas: "linha de
# produtos" sai como top_produtos, "meio de pagamento" como quantidade, etc.
# Quando a frase traz um desses termos de forma INEQUÍVOCA, a intenção é essa,
# independentemente do rótulo do modelo. São sinônimos reais do domínio de
# vendas (não ajustes a um conjunto de teste): a camada léxica complementa a
# rede, no mesmo espírito do filtro de domínio e da resolução de slots por regra.
def _sem_acento(s: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", s.lower())
                   if not unicodedata.combining(c))


_CUES_DOMINIO = [
    ("vendas_por_pagamento", re.compile(
        r"\b(form\w*|mei\w*|metod\w*|mod\w*) de pagamento\b"
        r"|\bcomo (os |as )?(client\w+ )?pag(aram|ou|a|avam)\b"
        r"|\bcomo foi pago\b|\b(meio|forma|metodo)s? de pagamento mais")),
    ("vendas_por_categoria", re.compile(
        r"\bpor categoria\b|\blinha de produtos?\b|\btipo de produtos?\b"
        r"|\bgrupo de produtos?\b|\bdepartament\w*\b"
        r"|\bcategorias?\b.{0,30}\b(mais|vend\w*|fatur\w*|lider\w*|lucrativ\w*)")),
    ("vendas_por_canal", re.compile(
        r"\bpor canal\b|\bcanal de venda\b|\bpor onde (eu |a gente |nos |n[óo]s )?vend"
        r"|\bcanais?\b.{0,30}\b(mais|vend\w*|fatur\w*)")),
]


def _desambiguar_por_dominio(texto: str) -> str | None:
    """Intenção imposta por sinal léxico de alta precisão, ou None se não houver."""
    sa = _sem_acento(texto)
    for alvo, rx in _CUES_DOMINIO:
        if rx.search(sa):
            return alvo
    return None


# ---- item 5: vendedor sem nome em perguntas de ranking/agregadas ------------
# "Quem vendeu mais?" não traz nome, mas pede o ranking de todos; já "Como foi o
# desempenho do vendedor?" (singular, sem nome) é ambíguo e deve pedir o nome.
_SINAIS_TODOS_VENDEDORES = re.compile(
    r"\bquem\b|\bmelhor(es)?\b|\bmais\b|\branking\b|\btop\b|\btodos\b|"
    r"\bcada\b|\btime\b|\bequipe\b|vendedores|\bdestaque\b|\bcampe",
    re.IGNORECASE,
)


def _chave_busca(nome: str) -> str:
    """Mesma forma de dim_vendedor.nome_norm (norm_key no banco): minúsculas,
    sem acento e sem espaços nas pontas. Tira também % e _, que no ILIKE são
    curingas e não fazem parte de nome de pessoa."""
    s = unicodedata.normalize("NFKD", str(nome))
    s = "".join(c for c in s if not unicodedata.combining(c))
    return s.replace("%", "").replace("_", "").strip().lower()


def _pede_todos_vendedores(texto: str) -> bool:
    return bool(_SINAIS_TODOS_VENDEDORES.search(texto))


def _resolver_entidades(intencao: str, texto: str, entidades_modelo: dict,
                        texto_original: str) -> dict:
    # ---- intenções de DOIS períodos ----------------------------------
    if intencao in _DOIS_PERIODOS:
        par = _dois_periodos(texto)
        if par is None:
            return {}  # falha segura -> executor devolve 422 parametro_faltando
        k = _DOIS_PERIODOS[intencao]
        return {k[0]: par[0], k[1]: par[1], k[2]: par[2], k[3]: par[3]}

    # ---- intenções de UM período -------------------------------------
    entidades = _periodo_relativo(texto) or R._extrai_periodo(texto, ano_completo_se_ausente=True)

    if intencao in _COM_LIMITE:
        entidades["limite"] = R._extrai_limite(texto)

    if intencao == "desempenho_vendedor":
        # 1ª escolha: entidade do modelo; 2ª: heurística sobre o texto original.
        nome = _nome_vendedor(entidades_modelo) or _nome_por_heuristica(texto_original)
        if nome:
            # templates.py espera o % do ILIKE já montado pela NLU. A busca é
            # contra dim_vendedor.nome_norm, guardado SEM acento (norm_key):
            # "%José%" nunca casava com "jose", e todo vendedor com acento
            # (José, Fátima, Antônio) voltava "sem resultado".
            entidades["vendedor_nome"] = f"%{_chave_busca(nome)}%"
        elif _pede_todos_vendedores(texto):
            # sem nome, mas pergunta por ranking/todos -> lista todos (ILIKE '%')
            entidades["vendedor_nome"] = "%"
        # senão: sem vendedor_nome -> executor pede o nome (422 parametro_faltando)

    return entidades


def _ligado(variavel: str, padrao: bool) -> bool:
    valor = os.environ.get(variavel)
    if valor is None or not valor.strip():
        return padrao
    return valor.strip().lower() in ("1", "true", "sim")


class ModeloTreinadoNLU:
    """Implementa NLUService (base.py) usando o .pt treinado."""

    def __init__(self, caminho_pt: str | None = None):
        from app.nlu.modelo_nlu import ModeloIntellix  # lazy: só aqui paga torch

        # NLU_MODELO: outro .pt sem novo deploy de código (comparar versões,
        # ou voltar à anterior se a nova se comportar mal em produção).
        caminho_pt = caminho_pt or os.environ.get("NLU_MODELO") or None
        if caminho_pt is None:
            base = os.path.dirname(__file__)
            # v1.2.0: moldes v3 (períodos relativos, detalhe de produto em
            # vendedor/cliente/canal, contagem de peças e mês de maior venda,
            # nas mesmas 12 intenções): 92,2% vs 85,6% do v1.1.0 nas 90
            # perguntas offline.
            # O v1.1.0 continua no repositório: NLU_MODELO aponta para ele.
            caminho_pt = os.path.join(base, "intellix_nlu_v1.2.0.pt")
        self._modelo = ModeloIntellix(caminho_pt)

        # Intervenções avaliadas no experimento do TC (configurações A, B, C e D).
        # São as únicas diferenças entre as quatro: pesos, limiar, filtro de
        # palavras do domínio, SQL e regras de parametrização não mudam.
        #   NLU_SINONIMOS=0/1     sinônimos do domínio (padrão 1, como na produção)
        #   NLU_FORA_ESCOPO=0/1   detector explícito (padrão 0: a produção não o usa)
        self.usar_sinonimos = _ligado("NLU_SINONIMOS", True)
        self.detector = None
        if _ligado("NLU_FORA_ESCOPO", False):
            from app.nlu.detector_escopo import DetectorForaEscopo
            self.detector = DetectorForaEscopo.carregar()

    def _sinonimo(self, texto: str) -> str | None:
        return _desambiguar_por_dominio(texto) if self.usar_sinonimos else None

    def parse(self, texto: str) -> Interpretacao:
        r = self._modelo.prever(texto)

        # Detecção explícita (configurações C e D): o veto vem antes dos
        # sinônimos, para que um termo do domínio não resgate um pedido que o
        # sistema não atende ("qual categoria dá mais lucro?").
        if self.detector is not None and self.detector.fora_do_escopo(texto):
            return Interpretacao(
                intencao=None,
                confianca=0.0,
                entidades={},
                texto_original=texto,
                entidades_modelo=r["entidades"],
            )

        # fallback do modelo (baixa confiança) ou nada reconhecido:
        # devolve confiança baixa e deixa o verificar_confianca/executor cuidarem.
        if r["fallback"] or r["intencao"] is None:
            # Resgate por sinal léxico: se a rede ficou insegura mas a frase traz
            # um termo de domínio inequívoco (ex.: "forma de pagamento"), a camada
            # de regras aceita com essa intenção. A confiança reportada passa a
            # refletir a certeza da REGRA léxica (>= limiar), não a da rede.
            cue = self._sinonimo(texto)
            if cue and _tem_termo_dominio(texto):
                entidades = _resolver_entidades(cue, texto.lower(), r["entidades"], texto)
                return Interpretacao(
                    intencao=cue,
                    confianca=max(r["confianca"], 0.80),
                    entidades=entidades,
                    texto_original=texto,
                    entidades_modelo=r["entidades"],
                    candidatas=r.get("candidatas", []),
                )
            # Os slots são resolvidos mesmo assim (é determinístico e barato):
            # a confiança baixa continua barrando a resposta, mas o contexto da
            # conversa e o refino (app/refino.py) podem completá-la.
            entidades = {}
            if r["intencao"] and _tem_termo_dominio(texto):
                entidades = _resolver_entidades(r["intencao"], texto.lower(), r["entidades"], texto)
            return Interpretacao(
                intencao=r["intencao"],
                confianca=r["confianca"],
                entidades=entidades,
                texto_original=texto,
                entidades_modelo=r["entidades"],
                # Só com termo do domínio: fora dele não há o que desambiguar,
                # a recusa continua sendo de baixa confiança.
                candidatas=r.get("candidatas", []) if _tem_termo_dominio(texto) else [],
            )

        # item 6: mesmo confiante, rejeita se a frase não tem termo do domínio.
        # O executor/verificar_confianca tratam como baixa_confianca (422).
        if not _tem_termo_dominio(texto):
            return Interpretacao(
                intencao=None,
                confianca=0.0,
                entidades={},
                texto_original=texto,
                entidades_modelo=r["entidades"],
            )

        # sinal léxico de domínio de alta precisão corrige a intenção quando o
        # modelo confunde as quebras por atributo (pagamento/categoria/canal).
        intencao = self._sinonimo(texto) or r["intencao"]
        entidades = _resolver_entidades(intencao, texto.lower(), r["entidades"], texto)
        return Interpretacao(
            intencao=intencao,
            confianca=r["confianca"],
            entidades=entidades,
            texto_original=texto,
            entidades_modelo=r["entidades"],
            candidatas=r.get("candidatas", []),
        )


def confirmar_intencao(interp: Interpretacao, intencao: str) -> Interpretacao:
    """Fixa a intenção escolhida pelo usuário numa pergunta de ambiguidade.

    O usuário confirmou entre as opções oferecidas (app/fallbacks.py); a
    intenção deixa de depender da rede e os parâmetros são resolvidos de novo,
    pelas mesmas regras determinísticas, para a intenção confirmada. A
    confiança passa a 1,0 porque a decisão é do usuário, não do modelo. Se
    faltar algum parâmetro, o executor pede (422 parametro_faltando)."""
    texto = interp.texto_original
    entidades = _resolver_entidades(intencao, texto.lower(), interp.entidades_modelo, texto)
    return interp.model_copy(update={
        "intencao": intencao,
        "confianca": 1.0,
        "entidades": entidades,
        "candidatas": [],
    })
