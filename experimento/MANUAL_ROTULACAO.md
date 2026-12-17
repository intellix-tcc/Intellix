# Manual de rotulação

O grupo todo rotula. Cada pergunta vai para uma dupla, e as duas pessoas rotulam sem ver o trabalho uma da outra.

## Como trabalhar

1. Leia o manual inteiro antes de abrir a planilha.
2. Rotule sozinho, sem conversar com o grupo sobre as perguntas e sem usar IA.
3. Não teste as perguntas no Intellix. O rótulo é o que o sistema deveria fazer, não o que ele faz.
4. Preencha só as colunas amarelas. Decisão, Classe e Clareza são obrigatórias em todas as linhas.
5. Na dúvida, escolha a opção mais próxima e explique em Observação.
6. As divergências são discutidas só depois de todos entregarem e de a concordância ser calculada.

## Decisão

| Decisão | Quando usar | Exemplo |
|---|---|---|
| Responder | Uma das consultas do sistema responde exatamente ao pedido | Quanto a loja faturou em julho de 2025? |
| Recusar | O dado não existe no registro de vendas, ou nenhuma consulta responde | Qual é a minha margem de lucro? |
| Pedir esclarecimento | Há duas leituras possíveis, ou falta algo indispensável | Compare as vendas. |

- Sem período, o sistema usa o ano corrente: marque Responder. A exceção é comparar dois períodos sem dizer quais.
- "Como foi o desempenho do vendedor?", sem nome, pede esclarecimento. "Quem vendeu mais?" é Responder.
- Dois pedidos que exigem consultas diferentes na mesma frase: Pedir esclarecimento, com a classe `sem_intencao_unica`.

## Classe

| Classe | A pessoa quer saber |
|---|---|
| `total_vendas_periodo` | Quanto dinheiro entrou, no total ou de um recorte (produto, canal, pagamento) |
| `top_produtos` | Quais produtos venderam mais |
| `ticket_medio` | Quanto se gasta, em média, por compra |
| `quantidade_vendas` | Quantas vendas ou pedidos houve |
| `top_clientes` | Quem comprou mais |
| `desempenho_vendedor` | Quanto um vendedor vendeu, ou qual vendeu mais |
| `produtos_sem_saida` | Quais produtos não tiveram nenhuma venda |
| `comparacao_periodos` | Os valores de dois períodos, lado a lado |
| `variacao_periodo` | Quanto cresceu ou caiu entre dois períodos, em porcentagem |
| `vendas_por_canal` | A divisão entre loja, site, WhatsApp e marketplace |
| `vendas_por_categoria` | A divisão entre categorias |
| `vendas_por_pagamento` | A divisão entre formas de pagamento |
| `unidades_vendidas` | Quantas peças saíram |
| `melhor_mes` | Qual mês vendeu mais ou menos |
| `fora_do_escopo` | Algo que nenhuma das anteriores responde. Sempre com Recusar |
| `sem_intencao_unica` | Não dá para escolher uma. Só com Pedir esclarecimento |

- "Quanto vendi" é `total_vendas_periodo`; "quantas vendas fiz" é `quantidade_vendas`; "quantos bonés vendi" é `unidades_vendidas`.
- "Quanto entrou no boleto" é `total_vendas_periodo`; "qual pagamento é mais usado" é `vendas_por_pagamento`.
- "Maio foi melhor que junho?" é `comparacao_periodos`; "quanto cresci de maio para junho?" é `variacao_periodo`.
- "O que não vendeu nada" é `produtos_sem_saida`; "qual vendeu menos" é `fora_do_escopo`.
- É fora do escopo: lucro, margem, custo, estoque, metas, previsão, conselho, opinião, preço de tabela, devolução, frete, concorrência, marketing, satisfação, horário, dia da semana, cidade e perfil do cliente.

## Período

Considere que hoje é 17/12/2026. Preencha as datas sempre que a decisão for Responder.

| Expressão | Início | Fim |
|---|---|---|
| Sem período, "este ano" | 01/01/2026 | 31/12/2026 |
| "ano passado", "último ano" | 01/01/2025 | 31/12/2025 |
| "este mês" | 01/12/2026 | 31/12/2026 |
| "mês passado" | 01/11/2026 | 30/11/2026 |
| "últimos 6 meses" (meses completos) | 01/06/2026 | 30/11/2026 |
| Mês sem ano, como "março" | 01/03/2026 | 31/03/2026 |

Em comparação e variação, use Início 2 e Fim 2 para o segundo período. Se a pergunta cita só um, o segundo é o imediatamente anterior.

## Trechos

Copie como a pessoa escreveu, com os erros, sem artigo ou preposição no começo. Marque mesmo quando a decisão for Recusar. Dois do mesmo tipo: separe com ponto e vírgula. "Loja" só é CANAL quando significa a loja física.

## Clareza

- **Clara:** uma única leitura razoável.
- **Ambígua:** duas leituras. Escreva a segunda em "Outra classe possível".
- **Incompleta:** falta uma informação indispensável.
