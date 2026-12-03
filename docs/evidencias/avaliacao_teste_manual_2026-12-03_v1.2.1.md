# Avaliação dos modelos no conjunto de teste manual independente

- **Data:** 03/12/2026 00:11
- **Conjunto:** `ia training/teste_manual.jsonl` (120 frases escritas à mão, 10 por intenção). Confira se alguma também aparece no treino: o gerador tem semente fixa.
- **Sobreposição com o treino:** 0 frase(s) idêntica(s) por tokens e 0 igual(is) ignorando acento, maiúscula e pontuação, em `dataset_v1.2.1.jsonl`
- **Procedimento:** o mesmo do notebook de treino (tokens e tags do arquivo entram direto no modelo); intenção com scikit-learn, entidades por entidade completa com seqeval.
- **Script:** `ia training/avaliar_teste_real.py`

## Resumo

| Modelo | Acurácia de intenção | F1 de intenção (macro) | F1 de entidades (micro) | Precisão / revocação de entidades | Só frases conferidas: acurácia · F1 entidades |
|---|---:|---:|---:|---:|---:|
| 1.2.1 | **90,0%** | 0,901 | **0,858** | 0,802 / 0,924 | 88,5% · 0,915 (n=78) |

## Modelo 1.2.1

### Por intenção

| Intenção | Precisão | Revocação | F1 |
|---|---:|---:|---:|
| comparacao_periodos | 0,818 | 0,900 | 0,857 |
| desempenho_vendedor | 1,000 | 1,000 | 1,000 |
| produtos_sem_saida | 0,909 | 1,000 | 0,952 |
| quantidade_vendas | 1,000 | 1,000 | 1,000 |
| ticket_medio | 1,000 | 0,800 | 0,889 |
| top_clientes | 0,900 | 0,900 | 0,900 |
| top_produtos | 1,000 | 0,900 | 0,947 |
| total_vendas_periodo | 0,700 | 0,700 | 0,700 |
| variacao_periodo | 1,000 | 0,900 | 0,947 |
| vendas_por_canal | 0,714 | 1,000 | 0,833 |
| vendas_por_categoria | 1,000 | 0,800 | 0,889 |
| vendas_por_pagamento | 0,900 | 0,900 | 0,900 |

### Matriz de confusão (linhas = verdadeira, colunas = prevista)

| | comparacao | desempenho | produtos_s | quantidade | ticket_med | top_client | top_produt | total_vend | variacao_p | vendas_por | vendas_por | vendas_por |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| comparacao_periodos | 9 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 0 |
| desempenho_vendedor | 0 | 10 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| produtos_sem_saida | 0 | 0 | 10 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| quantidade_vendas | 0 | 0 | 0 | 10 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| ticket_medio | 0 | 0 | 0 | 0 | 8 | 0 | 0 | 0 | 0 | 2 | 0 | 0 |
| top_clientes | 0 | 0 | 0 | 0 | 0 | 9 | 0 | 0 | 0 | 1 | 0 | 0 |
| top_produtos | 0 | 0 | 1 | 0 | 0 | 0 | 9 | 0 | 0 | 0 | 0 | 0 |
| total_vendas_periodo | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 7 | 0 | 0 | 0 | 1 |
| variacao_periodo | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 9 | 0 | 0 | 0 |
| vendas_por_canal | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 10 | 0 | 0 |
| vendas_por_categoria | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 1 | 0 | 0 | 8 | 0 |
| vendas_por_pagamento | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 9 |

### Frases com intenção errada (12)

| Frase | Verdadeira | Prevista |
|---|---|---|
| oi , quanto que eu vendi mês passado ? | total_vendas_periodo | comparacao_periodos |
| me diz aí o total que entrou em março | total_vendas_periodo | vendas_por_pagamento |
| qual foi a grana que entrou ontem | total_vendas_periodo | comparacao_periodos |
| quais produtos bombaram mês passado | top_produtos | produtos_sem_saida |
| quanto o pessoal gasta por compra em média | ticket_medio | vendas_por_canal |
| quanto vale uma compra em média em abril | ticket_medio | vendas_por_canal |
| onde vendi mais , na loja ou no site | comparacao_periodos | vendas_por_canal |
| quanto entrou de pix esse mês | vendas_por_pagamento | total_vendas_periodo |
| ranking dos meus fregueses | top_clientes | vendas_por_canal |
| quanto vendi de vestuário esse mês | vendas_por_categoria | total_vendas_periodo |
| me mostra o total por categoria | vendas_por_categoria | top_clientes |
| quanto cresci esse mês | variacao_periodo | total_vendas_periodo |

### Entidades (seqeval)

```
              precision    recall  f1-score   support

       CANAL      0.857     0.857     0.857        14
   CATEGORIA      0.625     1.000     0.769         5
     CLIENTE      1.000     1.000     1.000         2
        DATA      1.000     1.000     1.000         1
      NUMERO      0.750     1.000     0.857         3
   PAGAMENTO      0.923     1.000     0.960        12
     PERIODO      0.811     0.984     0.889        61
    VENDEDOR      0.400     0.286     0.333         7

   micro avg      0.802     0.924     0.858       105
   macro avg      0.796     0.891     0.833       105
weighted avg      0.797     0.924     0.852       105
```
