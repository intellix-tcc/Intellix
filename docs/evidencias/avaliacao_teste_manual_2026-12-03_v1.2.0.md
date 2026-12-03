# Avaliação dos modelos no conjunto de teste manual independente

- **Data:** 03/12/2026 00:11
- **Conjunto:** `ia training/teste_manual.jsonl` (120 frases escritas à mão, 10 por intenção). Confira se alguma também aparece no treino: o gerador tem semente fixa.
- **Sobreposição com o treino:** 6 frase(s) idêntica(s) por tokens e 9 igual(is) ignorando acento, maiúscula e pontuação, em `dataset_v1.2.0.jsonl`
- **Procedimento:** o mesmo do notebook de treino (tokens e tags do arquivo entram direto no modelo); intenção com scikit-learn, entidades por entidade completa com seqeval.
- **Script:** `ia training/avaliar_teste_real.py`

## Resumo

| Modelo | Acurácia de intenção | F1 de intenção (macro) | F1 de entidades (micro) | Precisão / revocação de entidades | Só frases conferidas: acurácia · F1 entidades |
|---|---:|---:|---:|---:|---:|
| 1.2.0 | **88,3%** | 0,887 | **0,831** | 0,762 / 0,914 | 89,7% · 0,889 (n=78) |

## Modelo 1.2.0

### Por intenção

| Intenção | Precisão | Revocação | F1 |
|---|---:|---:|---:|
| comparacao_periodos | 0,889 | 0,800 | 0,842 |
| desempenho_vendedor | 0,909 | 1,000 | 0,952 |
| produtos_sem_saida | 0,909 | 1,000 | 0,952 |
| quantidade_vendas | 0,909 | 1,000 | 0,952 |
| ticket_medio | 1,000 | 0,900 | 0,947 |
| top_clientes | 1,000 | 0,900 | 0,947 |
| top_produtos | 1,000 | 0,900 | 0,947 |
| total_vendas_periodo | 0,538 | 0,700 | 0,609 |
| variacao_periodo | 0,800 | 0,800 | 0,800 |
| vendas_por_canal | 0,900 | 0,900 | 0,900 |
| vendas_por_categoria | 0,889 | 0,800 | 0,842 |
| vendas_por_pagamento | 1,000 | 0,900 | 0,947 |

### Matriz de confusão (linhas = verdadeira, colunas = prevista)

| | comparacao | desempenho | produtos_s | quantidade | ticket_med | top_client | top_produt | total_vend | variacao_p | vendas_por | vendas_por | vendas_por |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| comparacao_periodos | 8 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 1 | 0 | 0 |
| desempenho_vendedor | 0 | 10 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| produtos_sem_saida | 0 | 0 | 10 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| quantidade_vendas | 0 | 0 | 0 | 10 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| ticket_medio | 0 | 0 | 0 | 1 | 9 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| top_clientes | 0 | 0 | 0 | 0 | 0 | 9 | 0 | 1 | 0 | 0 | 0 | 0 |
| top_produtos | 0 | 0 | 1 | 0 | 0 | 0 | 9 | 0 | 0 | 0 | 0 | 0 |
| total_vendas_periodo | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 7 | 2 | 0 | 0 | 0 |
| variacao_periodo | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 1 | 8 | 0 | 0 | 0 |
| vendas_por_canal | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 9 | 1 | 0 |
| vendas_por_categoria | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 2 | 0 | 0 | 8 | 0 |
| vendas_por_pagamento | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 9 |

### Frases com intenção errada (14)

| Frase | Verdadeira | Prevista |
|---|---|---|
| oi , quanto que eu vendi mês passado ? | total_vendas_periodo | comparacao_periodos |
| me diz aí o total que entrou em março | total_vendas_periodo | variacao_periodo |
| qual foi a grana que entrou ontem | total_vendas_periodo | variacao_periodo |
| quais produtos bombaram mês passado | top_produtos | produtos_sem_saida |
| media de gasto por cliente | ticket_medio | quantidade_vendas |
| onde vendi mais , na loja ou no site | comparacao_periodos | vendas_por_canal |
| qual trimestre foi melhor | comparacao_periodos | total_vendas_periodo |
| de onde vem mais venda | vendas_por_canal | vendas_por_categoria |
| quanto entrou de pix esse mês | vendas_por_pagamento | total_vendas_periodo |
| quanto a maria já gastou no total | top_clientes | total_vendas_periodo |
| qual seção puxa mais venda | vendas_por_categoria | total_vendas_periodo |
| me mostra o total por categoria | vendas_por_categoria | total_vendas_periodo |
| minhas vendas tão subindo ? | variacao_periodo | desempenho_vendedor |
| quanto cresci esse mês | variacao_periodo | total_vendas_periodo |

### Entidades (seqeval)

```
              precision    recall  f1-score   support

       CANAL      0.867     0.929     0.897        14
   CATEGORIA      0.833     1.000     0.909         5
     CLIENTE      0.667     1.000     0.800         2
        DATA      1.000     1.000     1.000         1
      NUMERO      0.750     1.000     0.857         3
   PAGAMENTO      1.000     0.833     0.909        12
     PERIODO      0.766     0.967     0.855        61
     PRODUTO      0.000     0.000     0.000         0
    VENDEDOR      0.429     0.429     0.429         7

   micro avg      0.762     0.914     0.831       105
   macro avg      0.701     0.795     0.740       105
weighted avg      0.787     0.914     0.841       105
```
