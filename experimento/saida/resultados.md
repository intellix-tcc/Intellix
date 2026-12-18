# Resultados do experimento (A, B, C e D)

- **Execução:** 17/12/2026 18:36 (duas vezes, com resultados idênticos)
- **Perguntas:** 208 de 24 autores
- **Código:** 30c0c24
- **Data de referência:** 17/12/2026
- **Pesos:** intellix_nlu_v1.2.1_2026-12-03_sem_sobreposicao.pt (SHA-256 f90f5e979818cd3c)
- **Detector:** SHA-256 036511fdc56de29d, corte 0,5
- **Consultas SQL:** SHA-256 bf9a201164a7971f, iguais nas quatro configurações
- **Gabarito:** SHA-256 f883e12fe21967ae
- **Limiar de confiança:** 0,70
- **Semente do bootstrap:** 42

## Composição

| Amostra | Respondíveis | Fora do escopo | Ambíguas | Incompletas | Total |
|---|---:|---:|---:|---:|---:|
| cobertura planejada | 62 | 25 | 12 | 11 | 110 |
| natural | 64 | 27 | 5 | 2 | 98 |
| Total | 126 | 52 | 17 | 13 | 208 |

Fora da classificação em 13 classes: 5 de modelos de consulta derivados e 18 sem intenção única. Todas entram na avaliação ponta a ponta.

## Comparação entre configurações

IC95% por bootstrap pareado de 10000 repetições, sorteando 24 autores.

| Medida | Config. | Valor | IC95% | Diferença para A | IC95% da diferença |
|---|---|---:|---:|---:|---:|
| F1 macro (13 classes) | A | 0,657 | 0,573 a 0,709 | — | — |
| F1 macro (13 classes) | B | 0,656 | 0,577 a 0,708 | -0,000 | -0,024 a 0,028 |
| F1 macro (13 classes) | C | 0,595 | 0,486 a 0,662 | -0,062 | -0,138 a 0,001 |
| F1 macro (13 classes) | D | 0,590 | 0,487 a 0,659 | -0,066 | -0,146 a 0,014 |
| F1 fora do escopo | A | 0,624 | 0,355 a 0,788 | — | — |
| F1 fora do escopo | B | 0,630 | 0,359 a 0,793 | 0,006 | 0,000 a 0,019 |
| F1 fora do escopo | C | 0,639 | 0,463 a 0,768 | 0,016 | -0,085 a 0,166 |
| F1 fora do escopo | D | 0,644 | 0,467 a 0,774 | 0,020 | -0,083 a 0,170 |
| F1 ponta a ponta | A | 0,518 | 0,409 a 0,621 | — | — |
| F1 ponta a ponta | B | 0,524 | 0,417 a 0,627 | 0,006 | -0,020 a 0,034 |
| F1 ponta a ponta | C | 0,498 | 0,375 a 0,606 | -0,020 | -0,081 a 0,025 |
| F1 ponta a ponta | D | 0,505 | 0,385 a 0,610 | -0,013 | -0,079 a 0,040 |
| Acerto global das decisões | A | 0,476 | 0,379 a 0,577 | — | — |
| Acerto global das decisões | B | 0,476 | 0,378 a 0,577 | 0,000 | -0,019 a 0,019 |
| Acerto global das decisões | C | 0,548 | 0,471 a 0,630 | 0,072 | 0,020 a 0,124 |
| Acerto global das decisões | D | 0,553 | 0,475 a 0,635 | 0,077 | 0,019 a 0,135 |

### Só a amostra: cobertura planejada

| Config. | F1 macro | F1 fora do escopo | F1 ponta a ponta | Acerto global |
|---|---:|---:|---:|---:|
| A | 0,592 | 0,618 | 0,474 | 54/110 (49,1%; IC95% 40% a 58%) |
| B | 0,599 | 0,618 | 0,491 | 55/110 (50,0%; IC95% 41% a 59%) |
| C | 0,522 | 0,571 | 0,429 | 57/110 (51,8%; IC95% 43% a 61%) |
| D | 0,523 | 0,571 | 0,449 | 58/110 (52,7%; IC95% 43% a 62%) |

### Só a amostra: natural

| Config. | F1 macro | F1 fora do escopo | F1 ponta a ponta | Acerto global |
|---|---:|---:|---:|---:|
| A | 0,711 | 0,630 | 0,561 | 45/98 (45,9%; IC95% 36% a 56%) |
| B | 0,715 | 0,642 | 0,557 | 44/98 (44,9%; IC95% 35% a 55%) |
| C | 0,663 | 0,714 | 0,561 | 57/98 (58,2%; IC95% 48% a 67%) |
| D | 0,675 | 0,725 | 0,556 | 57/98 (58,2%; IC95% 48% a 67%) |

## Classificação por classe: configuração A

| Classe | Precisão | Revocação | F1 | Exemplos |
|---|---:|---:|---:|---:|
| total_vendas_periodo | 0,818 | 0,391 | 0,529 | 23 |
| top_produtos | 0,882 | 0,833 | 0,857 | 18 |
| ticket_medio | 0,700 | 0,875 | 0,778 | 8 |
| comparacao_periodos | 1,000 | 0,833 | 0,909 | 6 |
| vendas_por_categoria | 1,000 | 0,571 | 0,727 | 7 |
| desempenho_vendedor | 0,889 | 0,615 | 0,727 | 13 |
| top_clientes | 0,800 | 0,727 | 0,762 | 11 |
| vendas_por_canal | 0,789 | 0,938 | 0,857 | 16 |
| vendas_por_pagamento | 0,692 | 0,600 | 0,643 | 15 |
| produtos_sem_saida | 0,538 | 1,000 | 0,700 | 7 |
| variacao_periodo | 0,000 | 0,000 | 0,000 | 3 |
| quantidade_vendas | 0,308 | 0,667 | 0,421 | 6 |
| fora_do_escopo | 0,596 | 0,654 | 0,624 | 52 |
| **Macro** | 0,693 | 0,670 | **0,657** | 185 |

Matriz de confusão (linha = gabarito, coluna = sistema):

| | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1. total_vendas_periodo | 9 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 1 | 3 | 8 |
| 2. top_produtos | 0 | 15 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 2 |
| 3. ticket_medio | 0 | 0 | 7 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 |
| 4. comparacao_periodos | 0 | 0 | 0 | 5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 |
| 5. vendas_por_categoria | 0 | 1 | 0 | 0 | 4 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 2 |
| 6. desempenho_vendedor | 0 | 0 | 0 | 0 | 0 | 8 | 0 | 0 | 0 | 2 | 0 | 1 | 2 |
| 7. top_clientes | 0 | 1 | 0 | 0 | 0 | 0 | 8 | 0 | 0 | 1 | 0 | 1 | 0 |
| 8. vendas_por_canal | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 15 | 0 | 1 | 0 | 0 | 0 |
| 9. vendas_por_pagamento | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 9 | 0 | 0 | 2 | 3 |
| 10. produtos_sem_saida | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 7 | 0 | 0 | 0 |
| 11. variacao_periodo | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 3 |
| 12. quantidade_vendas | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 4 | 1 |
| 13. fora_do_escopo | 2 | 0 | 2 | 0 | 0 | 1 | 1 | 3 | 3 | 1 | 3 | 2 | 34 |

## Classificação por classe: configuração B

| Classe | Precisão | Revocação | F1 | Exemplos |
|---|---:|---:|---:|---:|
| total_vendas_periodo | 0,818 | 0,391 | 0,529 | 23 |
| top_produtos | 0,938 | 0,833 | 0,882 | 18 |
| ticket_medio | 0,667 | 0,750 | 0,706 | 8 |
| comparacao_periodos | 1,000 | 0,667 | 0,800 | 6 |
| vendas_por_categoria | 0,833 | 0,714 | 0,769 | 7 |
| desempenho_vendedor | 0,889 | 0,615 | 0,727 | 13 |
| top_clientes | 0,800 | 0,727 | 0,762 | 11 |
| vendas_por_canal | 0,750 | 0,938 | 0,833 | 16 |
| vendas_por_pagamento | 0,688 | 0,733 | 0,710 | 15 |
| produtos_sem_saida | 0,583 | 1,000 | 0,737 | 7 |
| variacao_periodo | 0,000 | 0,000 | 0,000 | 3 |
| quantidade_vendas | 0,333 | 0,667 | 0,444 | 6 |
| fora_do_escopo | 0,607 | 0,654 | 0,630 | 52 |
| **Macro** | 0,685 | 0,668 | **0,656** | 185 |

Matriz de confusão (linha = gabarito, coluna = sistema):

| | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1. total_vendas_periodo | 9 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 1 | 3 | 8 |
| 2. top_produtos | 0 | 15 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 2 |
| 3. ticket_medio | 0 | 0 | 6 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 1 |
| 4. comparacao_periodos | 0 | 0 | 0 | 4 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 1 |
| 5. vendas_por_categoria | 0 | 0 | 0 | 0 | 5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 2 |
| 6. desempenho_vendedor | 0 | 0 | 0 | 0 | 0 | 8 | 0 | 0 | 0 | 2 | 0 | 1 | 2 |
| 7. top_clientes | 0 | 1 | 0 | 0 | 0 | 0 | 8 | 0 | 0 | 1 | 0 | 1 | 0 |
| 8. vendas_por_canal | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 15 | 0 | 0 | 0 | 0 | 0 |
| 9. vendas_por_pagamento | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 11 | 0 | 0 | 1 | 2 |
| 10. produtos_sem_saida | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 7 | 0 | 0 | 0 |
| 11. variacao_periodo | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 3 |
| 12. quantidade_vendas | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 4 | 1 |
| 13. fora_do_escopo | 2 | 0 | 2 | 0 | 0 | 1 | 1 | 3 | 3 | 1 | 3 | 2 | 34 |

## Classificação por classe: configuração C

| Classe | Precisão | Revocação | F1 | Exemplos |
|---|---:|---:|---:|---:|
| total_vendas_periodo | 0,900 | 0,391 | 0,545 | 23 |
| top_produtos | 0,875 | 0,778 | 0,824 | 18 |
| ticket_medio | 1,000 | 0,625 | 0,769 | 8 |
| comparacao_periodos | 1,000 | 0,500 | 0,667 | 6 |
| vendas_por_categoria | 1,000 | 0,429 | 0,600 | 7 |
| desempenho_vendedor | 1,000 | 0,615 | 0,762 | 13 |
| top_clientes | 0,750 | 0,273 | 0,400 | 11 |
| vendas_por_canal | 0,846 | 0,688 | 0,759 | 16 |
| vendas_por_pagamento | 0,818 | 0,600 | 0,692 | 15 |
| produtos_sem_saida | 0,571 | 0,571 | 0,571 | 7 |
| variacao_periodo | — | 0,000 | 0,000 | 3 |
| quantidade_vendas | 0,400 | 0,667 | 0,500 | 6 |
| fora_do_escopo | 0,495 | 0,904 | 0,639 | 52 |
| **Macro** | 0,805 | 0,542 | **0,595** | 185 |

Matriz de confusão (linha = gabarito, coluna = sistema):

| | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1. total_vendas_periodo | 9 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 3 | 10 |
| 2. top_produtos | 0 | 14 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 4 |
| 3. ticket_medio | 0 | 0 | 5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 3 |
| 4. comparacao_periodos | 0 | 0 | 0 | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 3 |
| 5. vendas_por_categoria | 0 | 1 | 0 | 0 | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 3 |
| 6. desempenho_vendedor | 0 | 0 | 0 | 0 | 0 | 8 | 0 | 0 | 0 | 1 | 0 | 1 | 3 |
| 7. top_clientes | 0 | 1 | 0 | 0 | 0 | 0 | 3 | 0 | 0 | 1 | 0 | 0 | 6 |
| 8. vendas_por_canal | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 11 | 0 | 1 | 0 | 0 | 4 |
| 9. vendas_por_pagamento | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 9 | 0 | 0 | 2 | 4 |
| 10. produtos_sem_saida | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 4 | 0 | 0 | 3 |
| 11. variacao_periodo | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 3 |
| 12. quantidade_vendas | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 4 | 2 |
| 13. fora_do_escopo | 1 | 0 | 0 | 0 | 0 | 0 | 1 | 2 | 1 | 0 | 0 | 0 | 47 |

## Classificação por classe: configuração D

| Classe | Precisão | Revocação | F1 | Exemplos |
|---|---:|---:|---:|---:|
| total_vendas_periodo | 0,900 | 0,391 | 0,545 | 23 |
| top_produtos | 0,933 | 0,778 | 0,848 | 18 |
| ticket_medio | 1,000 | 0,500 | 0,667 | 8 |
| comparacao_periodos | 1,000 | 0,333 | 0,500 | 6 |
| vendas_por_categoria | 0,800 | 0,571 | 0,667 | 7 |
| desempenho_vendedor | 1,000 | 0,615 | 0,762 | 13 |
| top_clientes | 0,750 | 0,273 | 0,400 | 11 |
| vendas_por_canal | 0,786 | 0,688 | 0,733 | 16 |
| vendas_por_pagamento | 0,786 | 0,733 | 0,759 | 15 |
| produtos_sem_saida | 0,667 | 0,571 | 0,615 | 7 |
| variacao_periodo | — | 0,000 | 0,000 | 3 |
| quantidade_vendas | 0,444 | 0,667 | 0,533 | 6 |
| fora_do_escopo | 0,500 | 0,904 | 0,644 | 52 |
| **Macro** | 0,797 | 0,540 | **0,590** | 185 |

Matriz de confusão (linha = gabarito, coluna = sistema):

| | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1. total_vendas_periodo | 9 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 3 | 10 |
| 2. top_produtos | 0 | 14 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 4 |
| 3. ticket_medio | 0 | 0 | 4 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 3 |
| 4. comparacao_periodos | 0 | 0 | 0 | 2 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 3 |
| 5. vendas_por_categoria | 0 | 0 | 0 | 0 | 4 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 3 |
| 6. desempenho_vendedor | 0 | 0 | 0 | 0 | 0 | 8 | 0 | 0 | 0 | 1 | 0 | 1 | 3 |
| 7. top_clientes | 0 | 1 | 0 | 0 | 0 | 0 | 3 | 0 | 0 | 1 | 0 | 0 | 6 |
| 8. vendas_por_canal | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 11 | 0 | 0 | 0 | 0 | 4 |
| 9. vendas_por_pagamento | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 11 | 0 | 0 | 1 | 3 |
| 10. produtos_sem_saida | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 4 | 0 | 0 | 3 |
| 11. variacao_periodo | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 3 |
| 12. quantidade_vendas | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 4 | 2 |
| 13. fora_do_escopo | 1 | 0 | 0 | 0 | 0 | 0 | 1 | 2 | 1 | 0 | 0 | 0 | 47 |

## Avaliação ponta a ponta

| Config. | Respondíveis | Emitidas | Corretas | Precisão | Revocação | F1 | Decisões certas (todas as perguntas) |
|---|---:|---:|---:|---:|---:|---:|---|
| A | 126 | 102 | 59 | 0,578 | 0,468 | 0,518 | 99/208 (47,6%; IC95% 41% a 54%) |
| B | 126 | 103 | 60 | 0,583 | 0,476 | 0,524 | 99/208 (47,6%; IC95% 41% a 54%) |
| C | 126 | 79 | 51 | 0,646 | 0,405 | 0,498 | 114/208 (54,8%; IC95% 48% a 61%) |
| D | 126 | 80 | 52 | 0,650 | 0,413 | 0,505 | 115/208 (55,3%; IC95% 48% a 62%) |

| Resultado | A | B | C | D |
|---|---:|---:|---:|---:|
| resposta correta | 59 | 60 | 51 | 52 |
| recusa adequada | 36 | 35 | 60 | 60 |
| esclarecimento pertinente | 4 | 4 | 3 | 3 |
| erro nao respondeu | 24 | 23 | 47 | 46 |
| erro intencao | 26 | 27 | 17 | 18 |
| erro parametros | 13 | 13 | 8 | 8 |
| erro valor | 4 | 3 | 3 | 2 |
| erro resposta indevida | 27 | 28 | 14 | 14 |
| erro esclarecimento sem relacao | 15 | 15 | 5 | 5 |

## Resolução dos parâmetros (respostas com a intenção certa)

| Config. | Período certo | Recortes certos | Valor certo |
|---|---|---|---|
| A | 69/76 (90,8%; IC95% 82% a 95%) | 70/76 (92,1%; IC95% 84% a 96%) | 61/75 (81,3%; IC95% 71% a 89%) |
| B | 69/76 (90,8%; IC95% 82% a 95%) | 70/76 (92,1%; IC95% 84% a 96%) | 62/75 (82,7%; IC95% 73% a 90%) |
| C | 56/62 (90,3%; IC95% 80% a 95%) | 60/62 (96,8%; IC95% 89% a 99%) | 53/61 (86,9%; IC95% 76% a 93%) |
| D | 56/62 (90,3%; IC95% 80% a 95%) | 60/62 (96,8%; IC95% 89% a 99%) | 54/61 (88,5%; IC95% 78% a 94%) |

## Rodada assistida (com uma confirmação do usuário)

| Config. | Pedidos de confirmação | Certas depois de confirmar | Certas sem interação | Certas no total |
|---|---:|---:|---:|---:|
| A | 12 | 4 | 59 | 63/126 (50,0%; IC95% 41% a 59%) |
| B | 11 | 3 | 60 | 63/126 (50,0%; IC95% 41% a 59%) |
| C | 10 | 3 | 51 | 54/126 (42,9%; IC95% 35% a 52%) |
| D | 9 | 2 | 52 | 54/126 (42,9%; IC95% 35% a 52%) |

## Reconhecimento de entidades

Acerto exige o trecho exato e o tipo correto. As quatro configurações usam os mesmos pesos, então o resultado é um só.

| Entidade | Precisão | Revocação | F1 | Exemplos |
|---|---:|---:|---:|---:|
| PERIODO | 0,574 | 0,422 | 0,486 | 64 |
| DATA | 0,000 | 0,000 | 0,000 | 1 |
| PRODUTO | 0,000 | — | 0,000 | 0 |
| CATEGORIA | 0,500 | 0,333 | 0,400 | 3 |
| CLIENTE | 0,000 | — | 0,000 | 0 |
| VENDEDOR | 0,000 | 0,000 | 0,000 | 1 |
| CANAL | 0,152 | 0,556 | 0,238 | 9 |
| PAGAMENTO | 0,286 | 0,500 | 0,364 | 4 |
| NUMERO | 1,000 | 0,054 | 0,103 | 37 |
| Total (micro) | 0,381 | 0,311 | 0,343 | 119 |
