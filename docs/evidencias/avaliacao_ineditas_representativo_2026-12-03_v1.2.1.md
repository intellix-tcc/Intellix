# Avaliação de generalização — perguntas inéditas

Conjunto redigido fora dos moldes de treino e das 100 perguntas, com
gabarito de intenção e de valor (parecer da banca final, F01 e item nº 1 da
defesa). Gerado por `scripts/avaliar_ineditas.py`.

- **Data:** 03/12/2026 00:11 (UTC+0000)  ·  **modo:** `app`  ·  **alvo:** FastAPI TestClient (ponta a ponta)
- **Congelamento:** commit `a9c734d` · modelo `intellix_nlu_v1.2.1_2026-12-03_sem_sobreposicao.pt` SHA-256 `f90f5e979818cd3c…` · limiar 0.7
- **Perguntas:** 30 (24 respondíveis + 6 de recusa)

## Resumo

| Nível | Métrica |
|---|---|
| Semântico (intenção/decisão certa) | 28/30 (93.3%) |
| Numérico (valor confere, quando aplicável) | 22/24 (91.7%) |
| **Acerto combinado** | **28/30 (93.3%)** · IC95% Wilson [78.7% – 98.2%] |

> O intervalo de Wilson é largo de propósito: a amostra é pequena. Ele
> expressa a incerteza honesta sobre a generalização, não um ponto único.

### Política de ambiguidade (Quadro 11)

- Perguntas em que o sistema ofereceu duas interpretações: **2**; em **1** a intenção certa estava entre as opções e, confirmada, o valor conferiu com o gabarito.
- Acerto **com uma confirmação do usuário**: **29/30 (96.7%)** · IC95% Wilson [83.3% – 99.4%].
- Métrica separada de propósito: o acerto combinado acima mede o sistema
  respondendo sozinho; esta mede o sistema com a confirmação prevista na
  política (o usuário escolhe uma das duas leituras, nada é adivinhado).

## Por pergunta

| ID | Intenção esperada | Téc | Sem | Num | Obtido / detalhe |
|---|---|:-:|:-:|:-:|---|
| R01 | `total_vendas_periodo` | ❌ | ❌ | ❌ | pediu confirmação entre comparacao_periodos e total_vendas_periodo; confirmada `total_vendas_periodo`: esp=51359.18 obt=51359.18 |
| R02 | `total_vendas_periodo` | ✅ | ✅ | ✅ | esp=681130.94 obt=681130.94 |
| R03 | `top_produtos` | ✅ | ✅ | ✅ | esp=Smartwatch obt=Smartwatch |
| R04 | `top_produtos` | ✅ | ✅ | ✅ | esp=Smartwatch obt=Smartwatch |
| R05 | `ticket_medio` | ✅ | ✅ | ✅ | esp=770.51 obt=770.51 |
| R06 | `ticket_medio` | ✅ | ✅ | ✅ | esp=770.51 obt=770.51 |
| R07 | `quantidade_vendas` | ✅ | ✅ | ✅ | esp=57 obt=57 |
| R08 | `quantidade_vendas` | ✅ | ✅ | ✅ | esp=884 obt=884 |
| R09 | `top_clientes` | ✅ | ✅ | ✅ | esp=Ana Ribeiro obt=Ana Ribeiro |
| R10 | `top_clientes` | ✅ | ✅ | ✅ | esp=Isabela Ferreira obt=Isabela Ferreira |
| R11 | `desempenho_vendedor` | ✅ | ✅ | ✅ | esp=101487.15 obt=101487.15 |
| R12 | `desempenho_vendedor` | ✅ | ✅ | ✅ | esp=124385.32 obt=124385.32 |
| R13 | `produtos_sem_saida` | ✅ | ✅ | ✅ | esp=['Batom matte', 'Bota couro', 'Caixa de som portátil', 'Creme hidratante', 'Kit organizador', 'Power bank', 'Vestido casual'] obt=['Batom matte', 'Bota couro', 'Caixa de som portátil', 'Creme hidratante', 'Kit organizador', 'Power bank', 'Vestido casual'] |
| R14 | `produtos_sem_saida` | ✅ | ✅ | ✅ | esp=[] obt=[] |
| R15 | `comparacao_periodos` | ❌ | ❌ | ❌ | pediu confirmação entre comparacao_periodos e total_vendas_periodo; confirmada `comparacao_periodos`: esp=(Decimal('247835.77'), Decimal('433295.17')) obt=None |
| R16 | `comparacao_periodos` | ✅ | ✅ | ✅ | esp=(Decimal('681130.94'), Decimal('648875.81')) obt=(Decimal('681130.94'), Decimal('648875.81')) |
| R17 | `variacao_periodo` | ✅ | ✅ | ✅ | esp=9.81 obt=9.81 |
| R18 | `variacao_periodo` | ✅ | ✅ | ✅ | esp=4.97 obt=4.97 |
| R19 | `vendas_por_canal` | ✅ | ✅ | ✅ | esp=loja obt=loja |
| R20 | `vendas_por_canal` | ✅ | ✅ | ✅ | esp=loja obt=loja |
| R21 | `vendas_por_categoria` | ✅ | ✅ | ✅ | esp=Eletrônicos obt=Eletrônicos |
| R22 | `vendas_por_categoria` | ✅ | ✅ | ✅ | esp=Eletrônicos obt=Eletrônicos |
| R23 | `vendas_por_pagamento` | ✅ | ✅ | ✅ | esp=pix obt=pix |
| R24 | `vendas_por_pagamento` | ✅ | ✅ | ✅ | esp=pix obt=pix |
| R25 | `fora_de_escopo` | ✅ | ✅ | ✅ | recusou por baixa confiança |
| R26 | `fora_de_escopo` | ✅ | ✅ | ✅ | recusou por baixa confiança |
| R27 | `parametro_faltando` | ✅ | ✅ | ✅ | pediu parâmetro (422) |
| R28 | `parametro_faltando` | ✅ | ✅ | ✅ | pediu parâmetro (422) |
| R29 | `sem_resultado` | ✅ | ✅ | ✅ | 404 sem_resultado |
| R30 | `sem_resultado` | ✅ | ✅ | ✅ | 404 sem_resultado |

## Por intenção (respondíveis)

| Intenção | Acerto |
|---|---:|
| `comparacao_periodos` | 1/2 |
| `desempenho_vendedor` | 2/2 |
| `produtos_sem_saida` | 2/2 |
| `quantidade_vendas` | 2/2 |
| `ticket_medio` | 2/2 |
| `top_clientes` | 2/2 |
| `top_produtos` | 2/2 |
| `total_vendas_periodo` | 1/2 |
| `variacao_periodo` | 2/2 |
| `vendas_por_canal` | 2/2 |
| `vendas_por_categoria` | 2/2 |
| `vendas_por_pagamento` | 2/2 |

## Comportamento nas recusas

6/6 recusas corretas (fora de escopo → baixa confiança; parâmetro ausente → 422; fora do período dos dados → 404).

## Limite honesto (método)

- As perguntas foram redigidas pela equipe de desenvolvimento evitando os
  moldes de treino; para rigor máximo na defesa, **some perguntas coletadas
  de pessoas de fora** da equipe e reexecute — o avaliador aceita qualquer
  `perguntas_ineditas.jsonl`.
- O gabarito de valor é recomputado em Python puro (independente do SQL).
- As 100 perguntas seguem como **regressão** (`avaliar_100_perguntas.py`), não
  como prova de generalização.

## Reproduzir

```bash
DATABASE_URL=postgresql://... NLU_BACKEND=modelo \
EMPRESA_ID=00000000-0000-0000-0000-000000000001 \
    python scripts/avaliar_ineditas.py --modo app --saida docs/evidencias
python scripts/avaliar_ineditas.py --modo nlu   # só a intenção
```

