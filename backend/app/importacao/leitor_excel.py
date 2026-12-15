"""Leitura e validação de planilhas de venda no servidor.

Espelha deliberadamente a validação que o frontend já faz em
`frontend/src/servicos/importacao.js` (mesmas colunas, mesmos sinônimos):
o navegador barra o óbvio antes de gastar upload, e aqui a gente confere de
novo porque o servidor nunca confia no cliente. As duas listas precisam
dizer a mesma coisa -- se mudar uma, mude a outra.

Só `.xlsx` (openpyxl não lê o `.xls` binário antigo). O leitor devolve as
linhas já mapeadas para as colunas canônicas de `staging_venda`; a conversão
de tipo e a carga no star schema ficam no `etl.py`.
"""

from __future__ import annotations

import io
import unicodedata
from typing import Any

TAMANHO_MAX_MB = 10
# Teto de linhas de venda por arquivo. Uma pequena empresa raramente passa
# disso num ano; acima, o arquivo é dividido. Protege a memória do servidor.
LIMITE_LINHAS = 50_000

# Colunas da staging_venda (001_schema.sql). A planilha pode vir com acento,
# maiúscula ou espaço -- normalizamos antes de comparar.
COLUNAS_CONHECIDAS = [
    "data_venda",
    "produto",
    "categoria",
    "cliente",
    "vendedor",
    "canal",
    "forma_pagamento",
    "quantidade",
    "valor_unitario",
    "desconto",
    "valor_total",
    "venda_id",
    "tipo_lancamento",
]

COLUNAS_OBRIGATORIAS = ["data_venda", "produto", "quantidade"]
COLUNAS_VALOR = ["valor_unitario", "valor_total"]  # pelo menos uma
# Caderno de fiado (data, cliente, valor, tipo): sem produto/quantidade, mas
# com cliente, a planilha também é aceita (ver importacao/fiado.py).
COLUNAS_OBRIGATORIAS_FIADO = ["data_venda", "cliente"]

# O cabeçalho é procurado nas primeiras linhas: planilha de gestor costuma ter
# título ("Registro de vendas — Outubro"), data de geração e totais antes dele.
LINHAS_PROCURA_CABECALHO = 30

# Sinônimos aceitos (mesmo conjunto do frontend + "venda_id").
SINONIMOS = {
    "data_venda": ["data", "data da venda", "dt venda", "emissao", "data emissao"],
    "produto": ["item", "descricao", "descricao do produto", "mercadoria"],
    "categoria": ["grupo", "linha", "departamento"],
    "cliente": ["comprador", "nome do cliente"],
    "vendedor": ["atendente", "responsavel"],
    "canal": ["origem", "canal de venda"],
    "forma_pagamento": ["pagamento", "forma de pagamento", "meio de pagamento"],
    "quantidade": ["qtd", "qtde", "quant"],
    "valor_unitario": ["preco", "preco unitario", "valor unit", "unitario"],
    "desconto": ["descontos", "abatimento"],
    "valor_total": ["total", "valor", "valor da venda", "faturamento"],
    "venda_id": ["id venda", "id da venda", "pedido", "nota", "cupom", "numero da venda"],
    # venda | pagamento (fiado). Opcional; ver importacao/fiado.py.
    "tipo_lancamento": ["tipo", "tipo de lancamento", "lancamento", "operacao", "movimento",
                        "tipo de operacao", "tipo do lancamento"],
}

# .xlsx é um ZIP -> começa com "PK\x03\x04".
_ASSINATURA_ZIP = b"PK\x03\x04"


class ErroImportacao(Exception):
    """Erro com mensagem pronta para o usuário (não vaza stack trace)."""

    def __init__(self, mensagem: str):
        super().__init__(mensagem)
        self.mensagem = mensagem


def normalizar(texto: Any) -> str:
    s = "" if texto is None else str(texto)
    s = s.strip().lower()
    # tira acentos (NFD + remove marcas de combinação)
    s = "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")
    out = []
    for ch in s:
        if ch.isalnum() or ch == "_":
            out.append(ch)
        elif ch in (" ", "-"):
            out.append("_")
    # colapsa underscores repetidos
    resultado = "".join(out)
    while "__" in resultado:
        resultado = resultado.replace("__", "_")
    return resultado.strip("_")


def mapear_coluna(cabecalho: Any) -> str | None:
    """Cabeçalho da planilha -> coluna canônica, ou None se não bater."""
    alvo = normalizar(cabecalho)
    if not alvo:
        return None
    if alvo in COLUNAS_CONHECIDAS:
        return alvo
    for coluna, apelidos in SINONIMOS.items():
        if any(normalizar(a) == alvo for a in apelidos):
            return coluna
    return None


def _faltando(encontradas: list[str]) -> list[str]:
    """Colunas obrigatórias que faltam ([] = cabeçalho aceito)."""
    tem_valor = any(c in encontradas for c in COLUNAS_VALOR)
    if all(c in encontradas for c in COLUNAS_OBRIGATORIAS_FIADO) and tem_valor:
        return []  # caderno de fiado: produto e quantidade são opcionais
    faltando = [c for c in COLUNAS_OBRIGATORIAS if c not in encontradas]
    if not tem_valor:
        faltando.append("valor_total")
    return faltando


def _escolher_cabecalho(linhas_brutas: list[tuple[int, tuple]]) -> int:
    """Índice (em linhas_brutas) da linha de cabeçalho.

    A primeira linha, entre as primeiras LINHAS_PROCURA_CABECALHO, que tem
    todas as colunas obrigatórias. Sem nenhuma assim, a que mais reconhece
    colunas (para a mensagem de erro dizer o que falta nela); empate fica com a
    primeira, que era o comportamento antigo."""
    melhor, melhor_qtd = 0, -1
    for i, (_, linha) in enumerate(linhas_brutas[:LINHAS_PROCURA_CABECALHO]):
        encontradas = [m for m in (mapear_coluna(c) for c in linha) if m]
        if len(encontradas) >= 2 and not _faltando(encontradas):
            return i
        if len(encontradas) > melhor_qtd:
            melhor, melhor_qtd = i, len(encontradas)
    return melhor


def _linha_de_total(linha: tuple) -> bool:
    """"TOTAL GERAL", "Total", "Subtotal" na primeira célula preenchida: é a
    linha de soma que o gestor põe no fim, não uma venda."""
    for c in linha:
        if c is None or str(c).strip() == "":
            continue
        t = normalizar(c)
        return t in ("total", "totais", "subtotal", "soma") or t.startswith(("total_", "subtotal_"))
    return False


def _assinatura_valida(conteudo: bytes) -> bool:
    return conteudo[:4] == _ASSINATURA_ZIP


def ler_planilha(conteudo: bytes, nome_arquivo: str = "") -> dict:
    """Abre o .xlsx e devolve:

        {
          "aba": str,
          "cabecalho": list[str],
          "colunas_encontradas": list[str],   # canônicas
          "colunas_faltando": list[str],
          "extras": list[str],                 # ignoradas
          "linhas": list[dict],                # {coluna_canonica: valor, "_linha": n}
          "total_linhas": int,
        }

    Levanta ErroImportacao (mensagem de usuário) quando não dá para ler.
    """
    nome = (nome_arquivo or "").lower()
    if nome.endswith(".xls"):
        raise ErroImportacao(
            "O formato .xls antigo não é aceito no envio. Abra no Excel e salve "
            "como .xlsx."
        )
    if len(conteudo) == 0:
        raise ErroImportacao("Esse arquivo está vazio.")
    if len(conteudo) > TAMANHO_MAX_MB * 1024 * 1024:
        raise ErroImportacao(f"A planilha precisa ter no máximo {TAMANHO_MAX_MB} MB.")
    if not _assinatura_valida(conteudo):
        raise ErroImportacao(
            "Não conseguimos processar esse arquivo. Verifique se ele está em "
            "formato Excel (.xlsx) válido e se não está protegido por senha."
        )

    try:
        from openpyxl import load_workbook

        wb = load_workbook(io.BytesIO(conteudo), read_only=True, data_only=True)
    except Exception:  # noqa: BLE001 -- qualquer falha de leitura vira mensagem de usuário
        raise ErroImportacao(
            "Não conseguimos abrir essa planilha. Verifique se o arquivo é um "
            "Excel válido e se não está protegido por senha."
        )

    if not wb.sheetnames:
        raise ErroImportacao("Essa planilha não tem nenhuma aba.")

    aba = wb.sheetnames[0]
    ws = wb[aba]

    # descarta linhas totalmente vazias do fim/meio
    def _vazia(linha) -> bool:
        return all(c is None or str(c).strip() == "" for c in linha)

    # (número da linha NO EXCEL, valores). O número é o da planilha, contando
    # as linhas vazias: antes elas eram removidas antes da numeração e, com
    # uma linha em branco no meio, o erro da linha 8 aparecia como "linha 7".
    #
    # Leitura em fluxo, com teto de linhas: um .xlsx de 10 MB comprimido pode
    # ter centenas de milhares de linhas e, carregado inteiro, estourar os
    # 512 MB do servidor gratuito antes de qualquer validação.
    linhas_brutas: list[tuple[int, tuple]] = []
    try:
        for numero, linha in enumerate(ws.iter_rows(values_only=True), start=1):
            if _vazia(linha):
                continue
            if len(linhas_brutas) > LIMITE_LINHAS:  # cabeçalho + LIMITE_LINHAS vendas
                raise ErroImportacao(
                    f"A planilha tem mais de {LIMITE_LINHAS:,} linhas de venda".replace(",", ".")
                    + ". Divida o arquivo (por exemplo, um por ano) e importe cada parte."
                )
            linhas_brutas.append((numero, linha))
    finally:
        wb.close()

    if len(linhas_brutas) == 0:
        raise ErroImportacao(
            f'A aba "{aba}" está vazia. Salve a planilha com os dados e tente de novo.'
        )
    # Cabeçalho pode não estar na 1ª linha (título, totais acima dele): as
    # linhas antes dele são descartadas, e as de "TOTAL" depois, ignoradas.
    i_cab = _escolher_cabecalho(linhas_brutas)
    linha_cabecalho = linhas_brutas[i_cab][0]
    cabecalho = list(linhas_brutas[i_cab][1])
    corpo = linhas_brutas[i_cab + 1:]
    linhas_total = sum(1 for _, linha in corpo if _linha_de_total(linha))
    corpo = [(n, linha) for n, linha in corpo if not _linha_de_total(linha)]

    if not corpo:
        raise ErroImportacao(
            f'A aba "{aba}" só tem o cabeçalho, sem nenhuma linha de venda.'
        )

    mapa = [mapear_coluna(c) for c in cabecalho]
    encontradas = [c for c in mapa if c]
    faltando = _faltando(encontradas)

    extras = [str(c) for c, m in zip(cabecalho, mapa) if c and not m]

    if faltando:
        raise ErroImportacao(
            "Faltam colunas obrigatórias na planilha: "
            + ", ".join(faltando)
            + ". Use o template oficial ou renomeie os cabeçalhos."
        )

    linhas: list[dict] = []
    # _linha = número da linha no Excel (a mesma que a pessoa vê na planilha).
    for n, linha in corpo:
        registro: dict[str, Any] = {"_linha": n}
        for idx, coluna in enumerate(mapa):
            if coluna and idx < len(linha):
                registro[coluna] = linha[idx]
        linhas.append(registro)

    return {
        "aba": aba,
        "cabecalho": [str(c) for c in cabecalho],
        "colunas_encontradas": encontradas,
        "colunas_faltando": [],
        "extras": extras,
        "linhas": linhas,
        "total_linhas": len(linhas),
        # nº da linha do cabeçalho no Excel (1 = primeira) e linhas de total
        # ignoradas, para o relatório explicar o que não foi lido
        "linha_cabecalho": linha_cabecalho,
        "linhas_total_ignoradas": linhas_total,
    }
