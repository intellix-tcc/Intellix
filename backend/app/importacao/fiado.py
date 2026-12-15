"""Fiado na planilha: o que é venda a prazo e o que é pagamento.

Nas anotações de pequenos negócios, o "fiado" aparece de dois jeitos:

  data       produto        cliente          forma_pagamento     valor
  01/10      Blusa (2308)   Maria Aparecida  A prazo             75,00   <- venda a prazo
  22/10      (vazio ou 0)   Maria Aparecida  À vista (Dinheiro)  20,00   <- pagamento

A primeira é venda (entra no faturamento do dia em que aconteceu). A segunda
NÃO é venda: é a cliente abatendo o que deve. Contá-la como venda soma o mesmo
dinheiro duas vezes. Este módulo decide, linha a linha, qual é qual, com
regras fixas e explicáveis (o relatório da importação mostra quantas linhas
caíram em cada regra):

  1. Coluna "tipo" (ou "lançamento", "operação") com "pagamento",
     "recebimento", "abatimento", "baixa"... -> recebimento. Com "venda" ou
     qualquer outra coisa -> venda. É a forma recomendada: sem adivinhação.
  2. Sem essa coluna: linha SEM produto, SEM quantidade e COM valor ->
     recebimento. Se a forma de pagamento da linha for "a prazo"/"fiado",
     é uma venda fiada sem descrição do produto, não um pagamento.
  3. O resto é venda. Venda é "a prazo" quando a forma de pagamento diz
     fiado, a prazo, crediário, caderneta, pendura, promissória...

Funções puras (sem banco), testadas em tests/test_fiado.py.
"""

from __future__ import annotations

import re
import unicodedata
from typing import Any

VENDA = "venda"
RECEBIMENTO = "recebimento"

# Textos que planilhas de pequeno negócio usam para "nada" numa célula de
# texto. O "0" é o mais comum: fórmulas como =SE(...;...;0) ou referências a
# células vazias, como na planilha de exemplo dos testes com gestores.
_VAZIOS = {"", "0", "-", "--", "—", "–", "n/a", "na", "nd", "none", "null", "sem", "x"}

_A_PRAZO = re.compile(
    r"\ba\s*prazo\b|\bprazo\b|\bfiad[oa]s?\b|\bcrediario\b|\bcaderneta\b|\bcaderno\b"
    r"|\bpendur\w*|\bpromissoria\b|\bnotinha\b|\banotad[oa]\b|\bna\s+conta\b"
    r"|\bpagar\s+depois\b|\bpaga\s+depois\b"
)

_TIPO_RECEBIMENTO = re.compile(
    r"\bpag(amento|o|ou)\b|\brecebi\w*|\babat\w*|\bbaixa\b|\bquita\w*"
    r"|\bamortiza\w*|\bentrada\b|\bdevolveu\s+dinheiro\b"
)


def sem_acento(texto: Any) -> str:
    s = "" if texto is None else str(texto)
    s = "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")
    return re.sub(r"\s+", " ", s.strip().lower())


def texto_util(valor: Any) -> str:
    """Texto de célula, com os "vazios" de planilha ("0", "-", "—") como ''.

    Só para colunas de TEXTO (produto, cliente, vendedor...). Números passam
    por outro caminho."""
    if valor is None:
        return ""
    if isinstance(valor, (int, float)) and not isinstance(valor, bool) and valor == 0:
        return ""
    texto = str(valor).strip()
    return "" if sem_acento(texto) in _VAZIOS else texto


def eh_a_prazo(forma_pagamento: Any) -> bool:
    """A forma de pagamento indica venda fiada / a prazo?"""
    t = sem_acento(forma_pagamento)
    if not t:
        return False
    # "À vista (PIX)" não é prazo, mesmo que alguém escreva "à vista, sem prazo"
    if re.search(r"\ba\s*vista\b", t) and not re.search(r"\bfiad|\bcaderneta|\bpendur", t):
        return False
    return bool(_A_PRAZO.search(t))


def tipo_informado(valor: Any) -> str | None:
    """Valor da coluna "tipo" -> VENDA/RECEBIMENTO, ou None se a célula está vazia."""
    t = sem_acento(valor)
    if not t or t in _VAZIOS:
        return None
    return RECEBIMENTO if _TIPO_RECEBIMENTO.search(t) else VENDA


def _sem_quantidade(qtd: float | None) -> bool:
    return qtd is None or qtd == 0


def classificar(
    *,
    tipo: Any,
    produto: str,
    quantidade: float | None,
    forma_pagamento: Any,
    tem_valor: bool,
) -> tuple[str, str]:
    """Devolve (tipo, regra). `regra` explica a decisão no relatório.

    `produto` já deve vir limpo por texto_util; `quantidade` já convertida
    (None quando vazia/ilegível)."""
    informado = tipo_informado(tipo)
    if informado:
        return informado, "coluna tipo"
    if not produto and _sem_quantidade(quantidade) and tem_valor:
        if eh_a_prazo(forma_pagamento):
            return VENDA, "venda a prazo sem produto"
        return RECEBIMENTO, "linha sem produto"
    return VENDA, "padrão"
