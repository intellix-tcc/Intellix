# Fiado / contas a receber

Nos testes com gestores de pequenas, micro e médias empresas, boa parte das
anotações é **fiado**: o cliente leva a mercadoria hoje e paga depois, muitas
vezes aos poucos. A mesma planilha mistura dois tipos de linha:

| data_venda | produto | cliente | forma_pagamento | quantidade | valor_total | o que é |
|---|---|---|---|---|---|---|
| 01/10/2026 | Blusa Farm (2308) | Maria Aparecida | A prazo | 1 | 75,00 | **venda** a prazo |
| 22/10/2026 | 0 | Maria Aparecida | À vista (Dinheiro) | 0 | 20,00 | **pagamento** de fiado |

A segunda linha **não é venda**: é a cliente abatendo o que deve. Antes desta
mudança, essa planilha nem era aceita (o cabeçalho estava na linha 4) e, se
fosse, os pagamentos entrariam como venda: o mesmo dinheiro contado duas vezes.

## O modelo (migration 009)

| | Onde fica | Conta no faturamento? |
|---|---|---|
| Venda à vista | `fato_item_venda`, `a_prazo = false` | sim |
| Venda a prazo (fiado) | `fato_item_venda`, `a_prazo = true` | **sim**, no dia da venda (regime de competência) |
| Pagamento de fiado | `fato_recebimento` | **não** |

**Saldo do cliente = vendas a prazo − pagamentos.**

A idade da dívida segue a regra do caderno: cada pagamento abate a compra
fiada **mais antiga** primeiro (FIFO). "Em aberto desde" é a data da compra
mais antiga ainda não quitada; os dias contam até hoje, em faixas de 30, 60 e
90 dias.

Pagamento maior que o fiado registrado (cliente que só aparece pagando) é,
quase sempre, dívida de antes do período da planilha. Ele aparece à parte
("pagaram sem fiado registrado"), não vira crédito do cliente nem venda.

## Como cada linha é classificada

Regras fixas, em [`backend/app/importacao/fiado.py`](../backend/app/importacao/fiado.py):

1. **Coluna `tipo`** (ou "lançamento", "operação", "movimento"): `pagamento`,
   `recebimento`, `abatimento`, `baixa`, `quitação`, `entrada` → pagamento;
   qualquer outro valor → venda. É a forma recomendada: sem adivinhação.
2. **Sem coluna `tipo`:** linha **sem produto, sem quantidade e com valor** →
   pagamento. Se a forma de pagamento dessa linha for a prazo/fiado, é uma
   venda fiada sem descrição (produto "Venda sem descrição").
3. O resto é venda. É **a prazo** quando a forma de pagamento diz: a prazo,
   fiado, crediário, caderneta, caderno, pendura/pendurado, promissória,
   notinha, anotado, "na conta", "paga depois".

Células de texto com `0`, `-` ou `—` contam como vazias (é como a planilha de
exemplo marca campo não preenchido). Pagamento sem cliente é rejeitado com
motivo ("pagamento sem cliente identificado"); venda a prazo sem cliente é
aceita com aviso e aparece como "Cliente não identificado".

O relatório da importação mostra quantas linhas viraram pagamento e por qual
regra, para o gestor conferir. Se a regra 2 errar (uma venda à vista anotada
sem produto), basta acrescentar a coluna `tipo` e importar de novo.

## Formato da planilha

Também passou a ser aceito:

- **cabeçalho abaixo de um título** (procurado nas 30 primeiras linhas);
- **linhas de "TOTAL"/"Subtotal"** no fim (ignoradas, não são vendas);
- **caderno de fiado** só com `data`, `cliente`, `valor` (e `tipo`), sem
  produto e quantidade.

Modelo mínimo de caderno de fiado:

| data | cliente | tipo | produto | valor |
|---|---|---|---|---|
| 01/10/2026 | Maria Aparecida | venda | Blusa | 75,00 |
| 22/10/2026 | Maria Aparecida | pagamento | | 20,00 |

Para a venda ser fiado, ela precisa da forma de pagamento "A prazo"/"Fiado"
(coluna `forma_pagamento`).

## Onde aparece

- **Tela Fiado** (menu lateral): total a receber, clientes devendo, dívida
  mais antiga, idade das dívidas por faixa, lista de devedores com busca e a
  caderneta (extrato com saldo) de cada cliente.
- **Chat:** "Quem está me devendo?", "Quanto a Glaucineia deve?", "Quais
  clientes ainda não pagaram?" (`contas_a_receber`) e "Quanto recebi de fiado
  em outubro?" (`recebimentos_periodo`). São refinamentos sem retreino, como
  `melhor_mes`: o modelo não tem essas classes; regras de palavras-chave em
  [`app/refino.py`](../backend/app/refino.py) escolhem a consulta quando a
  frase fala de dívida/fiado com todas as letras. "Quanto vendi a prazo?"
  continua sendo faturamento com o filtro de forma de pagamento.
- **API:** `GET /fiado` e `GET /fiado/extrato` ([contratos](contratos.md)).

## Limitações conhecidas

- O saldo considera só o que está na planilha importada. Fiado de meses
  anteriores precisa estar na mesma planilha (cada importação é um dataset).
- Não há "saldo anterior" explícito nem data de vencimento combinada: a idade
  conta da data da compra.
- "Quanto vendi fiado?" só recorta as vendas a prazo se a forma de pagamento
  da planilha for literalmente "Fiado" (o filtro usa o catálogo do dataset).

## Testes

- `backend/tests/test_fiado.py` (sem banco): classificação, leitura da
  planilha do gestor, FIFO/faixas e roteamento das perguntas.
- `backend/tests/test_fiado_integracao.py` (com banco, roda no CI): planilha
  no formato da dos gestores → faturamento sem os pagamentos, painel, extrato,
  chat e exclusão da planilha apagando os recebimentos.
