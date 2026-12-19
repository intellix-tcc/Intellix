# Análise das falhas (seção 5.10.6)

Análise exploratória, feita depois da execução. Não altera o gabarito, as configurações nem o resultado da hipótese.
Fontes: gabarito.jsonl (208 perguntas), registros_por_pergunta.csv e detector_escopo.json.

## 1. Decisões que mudam de A para D

| Categoria do gabarito | D acerta e A erra | A acerta e D erra |
|---|---:|---:|
| respondivel | 2 | 9 |
| fora_do_escopo | 17 | 0 |
| ambigua | 5 | 0 |
| incompleta | 1 | 0 |
| Total | 25 | 9 |

Autores: D decide melhor que A para 13, igual para 7 e pior para 4 dos 24.

## 2. Acerto global das decisões: sensibilidade à regra de pontuação

Bootstrap pareado por autor, 10.000 repetições, semente 42 (o mesmo de avaliar_abcd.py).

| Variante | A | D | Diferença | IC95% da diferença |
|---|---|---|---:|---:|
| Regra usada no experimento (reprodução da Tabela 13) | 99/208 (47,6%) | 115/208 (55,3%) | +0,077 | +0,019 a +0,135 |
| Pedido de reformulação em pergunta ambígua ou incompleta conta como erro | 90/208 (43,3%) | 99/208 (47,6%) | +0,043 | -0,024 a +0,104 |
| Só respondíveis e fora do escopo | 86/178 (48,3%) | 96/178 (53,9%) | +0,056 | -0,012 a +0,121 |
| Só ambíguas e incompletas | 13/30 (43,3%) | 19/30 (63,3%) | +0,200 | +0,054 a +0,364 |

Perguntas ambíguas ou incompletas em que o sistema pediu reformulação (contadas como recusa adequada): A 9, D 16.

## 3. O detector nas perguntas do teste

| Grupo do gabarito | Marcadas como fora do escopo | Mediana da probabilidade |
|---|---:|---:|
| Intenção conhecida (13 classes) | 28/133 (21,1%) | 0,32 |
| Fora do escopo | 34/52 (65,4%) | 0,52 |
| Fora do escopo, sem as respostas de uma palavra | 24/34 (70,6%) | 0,59 |
| Respondíveis (ponta a ponta) | 27/126 (21,4%) | 0,31 |
| Ambíguas | 8/17 (47,1%) | 0,48 |
| Incompletas | 4/13 (30,8%) | 0,46 |

Detector sozinho, fora do escopo contra o resto: precisão 0,466, revocação 0,654, F1 0,544; marcou 39/156 (25,0%) das perguntas que não são fora do escopo.
Proporção de fora do escopo: 69% nas 148 perguntas externas do desenvolvimento e 25% no teste. Com a revocação e a taxa de marcação indevida do teste, a precisão esperada na proporção das 148 seria 0,853 (F1 0,740).

Perguntas de intenção conhecida sem intenção aceita: A 23, D 47. Das 25 a mais em D, 25 foram marcadas pelo detector. Em 18 das 47 de D, a configuração A tinha aceitado a intenção certa; 8 delas com resposta correta.

Pedidos fora do escopo (sem as respostas de uma palavra) que o detector não marcou:

- T006 (0,48) “qual genero mais compra na loja ?”
- T070 (0,40) “Quanto falta em vendas para bater a meta do mês?”
- T080 (0,47) “Os clientes são bem atendidos com esse número de vendedores?”
- T081 (0,26) “O registro das vendas estão separados por ano? De 01 de janeiro a 31 de dezembro, ou de outra forma?”
- T103 (0,32) “Quanto tenho em estoque de pares de sapatos?”
- T105 (0,33) “Quanto pares tenho na cor preto?”
- T111 (0,45) “Quando vendemos mais no período manhã ou tarde?”
- T156 (0,35) “As vendas estão suprindo todos os gastos e me dando faturamento?”
- T162 (0,45) “qual a faturamento por faixa etaria?”
- T166 (0,11) “quanto lucrei esse ano?”

Acertos de classe de A perdidos em D, por intenção:

- top_produtos: T066 “Qual é o produto mais procurado”
- ticket_medio: T084 “Em média qual é o valor que um cliente gasta por compra aqui na loja?”; T145 “qual o valor medio gasto por cliente?”; T168 “qual ticket medio de cada meio de pagamento?”
- comparacao_periodos: T088 “2. Como estão as vendas da loja de 2023 até 2026? Compare o faturamento de cada ano, identifique os períodos de maior e menor venda e me diga se estamos crescendo ou perdendo receita.”; T094 “Compare as vendas do primeiro semestre de 2025 com as do primeiro semestre de 2026. Quero ver as diferenças de faturamento, quantidade de vendas, produtos mais vendidos e canais de venda.”; T186 “Compare x período com y período”
- vendas_por_categoria: T204 “Qual categoria de produto não estamos conseguindo vender?”
- top_clientes: T091 “Quais são os clientes mais importantes da loja considerando o valor total gasto, a frequência de compras e a recorrência ao longo dos anos?”; T108 “Quais clientes compram com frequência na loja?”; T183 “Quais clientes compram com mais frequência?”; T195 “Quem são os clientes que mais compram na loja e qual é o valor total gasto por cada um?”; T205 “Quais são os principais clientes que compram na loja de forma recorrente?”
- vendas_por_canal: T017 “Nossos clientes compra mias na loja física ou online?”; T050 “Marketplace vende mais que a loja fisica?”; T171 “loja fisica vende mais que outros canais?”; T182 “Qual canal atraiu mais clientes?”
- produtos_sem_saida: T185 “Quais produtos saíram menos?”; T192 “(Fulano) olha aí no estoque o que tá parado a muito tempo pra gente fazer um saldo e ver se desova”; T200 “Quais produtos estão há mais tempo sem vender?”

## 4. Origem e rótulo nos dados do detector

Desenvolvimento: 437 perguntas, 118 fora do escopo. Fora do escopo vindas das 148 externas: 102/118 (86,4%). Válidas escritas pela equipe (todas as origens menos as 148): 273/319 (85,6%).

No teste, a coluna de fora do escopo exclui as respostas de uma palavra (seção 13).

| Palavra | Desenv.: fora do escopo | Desenv.: válidas | Teste: fora do escopo | Teste: intenção conhecida | Peso no detector |
|---|---:|---:|---:|---:|---:|
| loja | 19/118 (16,1%) | 16/319 (5,0%) | 5/34 (14,7%) | 25/133 (18,8%) | +0,68 |
| clientes | 13/118 (11,0%) | 15/319 (4,7%) | 1/34 (2,9%) | 17/133 (12,8%) | +0,17 |
| lucro | 5/118 (4,2%) | 1/319 (0,3%) | 2/34 (5,9%) | 0/133 (0,0%) | +0,67 |
| estoque | 3/118 (2,5%) | 2/319 (0,6%) | 5/34 (14,7%) | 1/133 (0,8%) | +0,18 |

Termos (palavras e pares) com maior peso a favor de fora do escopo: “para”, “da”, “loja”, “lucro”, “qual”, “mensal”, “como”, “vamos”, “qual melhor”, “margem”, “maior”, “uma”, “dia”, “vender”, “um”, “meses”, “vamos vender”, “cada ano”, “quantos”, “de maior”.
Termos com maior peso a favor de pergunta válida: “quanto”, “em”, “mais”, “2025”, “foi”, “esse”, “ta”, “marco”, “mes”, “de 2025”, “2024”, “abril”, “faturamento”, “ticket”, “ticket medio”.

## 5. A palavra “loja”

Na base, “loja” é o nome do canal da loja física; o formulário descrevia o negócio como “uma loja fictícia”.

Perguntas com recorte errado na configuração A: 6; com a palavra “loja”: 6.

- T084 “Em média qual é o valor que um cliente gasta por compra aqui na loja?”
- T108 “Quais clientes compram com frequência na loja?”
- T155 “Qual método de pagamento é o mais usado na loja?”
- T195 “Quem são os clientes que mais compram na loja e qual é o valor total gasto por cada um?”
- T198 “Quais são os clientes que mais compram na loja e quanto cada um já gastou?”
- T205 “Quais são os principais clientes que compram na loja de forma recorrente?”

Marcações CANAL do modelo: 33; com o texto “loja”: 15.

## 6. Pedidos fora do escopo atribuídos a uma intenção

Configuração A: 18 de 52; confiança ≥ 0,80 em 14 e ≥ 0,90 em 8.
- T006 (vendas_por_canal, 0,99) “qual genero mais compra na loja ?”
- T008 (ticket_medio, 0,81) “qual item contem o mesmo estoque ao longo do tempo”
- T059 (total_vendas_periodo, 0,84) “Qual o estoque do produto x”
- T071 (variacao_periodo, 0,90) “Qual estratégia de marketing para aumento de vendas do produto x?”
- T072 (quantidade_vendas, 0,93) “Quero fazer uma queima de estoque. Sugira um valor para este produto ao qual não tenha perca no faturamento?”
- T077 (produtos_sem_saida, 0,86) “Qual é a percepção geral sobre os resultados da loja?”
- T080 (top_clientes, 0,99) “Os clientes são bem atendidos com esse número de vendedores?”
- T086 (ticket_medio, 0,99) “Quanto tempo em média o cliente fica na loja desde sua entrada até a finalização da compra?”
- T090 (quantidade_vendas, 0,94) “10. Se você tivesse que me dar três recomendações práticas para aumentar o faturamento e melhorar os resultados da loja em 2027, considerando todo o histórico de vendas, quais seriam?”
- T103 (vendas_por_pagamento, 0,71) “Quanto tenho em estoque de pares de sapatos?”
- T111 (total_vendas_periodo, 0,71) “Quando vendemos mais no período manhã ou tarde?”
- T123 (vendas_por_pagamento, 0,90) “quem compra no cartão de credito, normalmente parcela?”
- T150 (variacao_periodo, 0,82) “A loja tem metas de vendas para os vendedores?”
- T156 (vendas_por_canal, 0,93) “As vendas estão suprindo todos os gastos e me dando faturamento?”
- T163 (desempenho_vendedor, 0,78) “qual vendedor mais trouxe lucro pra empresa?”
- T177 (variacao_periodo, 0,84) “Como faço para aumentar minhas vendas?”
- T178 (vendas_por_pagamento, 0,71) “Qual a melhor forma de diminuir o crédito?”
- T203 (vendas_por_canal, 0,95) “Quais são os canais onde mais somos contatados?”

Configuração D: 5 de 52; confiança ≥ 0,80 em 3 e ≥ 0,90 em 3.
- T006 (vendas_por_canal, 0,99) “qual genero mais compra na loja ?”
- T080 (top_clientes, 0,99) “Os clientes são bem atendidos com esse número de vendedores?”
- T103 (vendas_por_pagamento, 0,71) “Quanto tenho em estoque de pares de sapatos?”
- T111 (total_vendas_periodo, 0,71) “Quando vendemos mais no período manhã ou tarde?”
- T156 (vendas_por_canal, 0,93) “As vendas estão suprindo todos os gastos e me dando faturamento?”

## 7. Perguntas ambíguas e incompletas

| Categoria | Config. | Resultado |
|---|---|---|
| ambigua (17) | A | erro resposta indevida 8; recusa adequada 6; erro esclarecimento sem relacao 3 |
| ambigua (17) | D | recusa adequada 11; erro resposta indevida 5; erro esclarecimento sem relacao 1 |
| incompleta (13) | A | erro resposta indevida 5; esclarecimento pertinente 4; recusa adequada 3; erro esclarecimento sem relacao 1 |
| incompleta (13) | D | recusa adequada 5; erro resposta indevida 4; esclarecimento pertinente 3; erro esclarecimento sem relacao 1 |

## 8. Erros do modelo nas intenções mais frequentes (iguais em A e D)

total_vendas_periodo: 14 de 23 sem a intenção certa em A.
- T010 (quantidade_vendas, 1,00) “quantidade de produtos vendidos em 2026”
- T016 (fora_do_escopo, 0,49) “Quanto vendi no primeiro trimestre do ano? e no segundo trimestre?”
- T025 (ticket_medio, 0,85) “Qual o valor das vendas geral dentro dos ultimos 12 meses?”
- T042 (variacao_periodo, 0,82) “Qual o percentual de vendas diárias?”
- T049 (fora_do_escopo, 0,66) “Quanto a loja ve deu no ano?”
- T051 (fora_do_escopo, 0,54) “Como foram as vendas ao longo dos anos?”
- T058 (quantidade_vendas, 0,99) “Quantos produtos foram vendidos em 2026”
- T117 (fora_do_escopo, 0,48) “Qual meu faturamento em abril?”
- T121 (fora_do_escopo, 0,45) “quanto calçados vendo no ano”
- T130 (quantidade_vendas, 0,87) “historico de vendas neste ano”
- T143 (fora_do_escopo, 0,60) “qual meu faturamento no primeiro trimestre do ano?”
- T148 (fora_do_escopo, 0,55) “Qual o faturamento anual da loja?”
- T208 (vendas_por_pagamento, 0,82) “Você conseguiria checar pra mim por favor quanto recebemos com vendas no período de Janeiro/26?”
- T211 (fora_do_escopo, 0,55) “Sabe me dizer quanto vendemos em Jan/26 por favor?”

variacao_periodo: 3 de 3 sem a intenção certa em A.
- T020 (fora_do_escopo, 0,00) “Me mostre um gráfico evolutivo mês a mês”
- T073 (fora_do_escopo, 0,61) “Com base no faturamento diario deste mês, como está o desempenho das vendas?”
- T188 (fora_do_escopo, 0,44) “Quanto foi o aumento nas vendas este mês em relação ao mês passado?”

## 9. Onde os sinônimos mudam algo (A para B)

Perguntas com classe ou resultado diferente: 9 de 208.

- T023: produtos_sem_saida → vendas_por_categoria; erro_resposta_indevida → erro_resposta_indevida
- T027: top_produtos → vendas_por_categoria; erro_intencao → resposta_correta
- T032: quantidade_vendas → vendas_por_pagamento; erro_intencao → erro_intencao
- T078: fora_do_escopo → vendas_por_pagamento; recusa_adequada → erro_resposta_indevida
- T087: produtos_sem_saida → vendas_por_categoria; erro_resposta_indevida → erro_resposta_indevida
- T094: comparacao_periodos → vendas_por_canal; erro_valor → erro_intencao
- T159: fora_do_escopo → vendas_por_pagamento; erro_nao_respondeu → resposta_correta
- T168: ticket_medio → vendas_por_pagamento; resposta_correta → erro_intencao
- T197: vendas_por_canal → vendas_por_categoria; erro_resposta_indevida → erro_resposta_indevida

Decisões certas: A 99, B 99.

## 10. Entidades

NUMERO no gabarito: 37 marcações; 23 são anos; 21 estão dentro de um trecho também marcado como PERIODO.
O modelo dá uma única etiqueta a cada palavra (esquema BIO), então não pode marcar o mesmo ano como PERIODO e NUMERO.
PERIODO no gabarito: 64 marcações; não marcado 29; igual 27; só a fronteira difere 8.
- Como publicado (Tabela 15): precisão 0,381, revocação 0,311, F1 0,343 (37 acertos, 97 previstas, 119 no gabarito).
- Sem as marcações NUMERO dentro de PERIODO: precisão 0,381, revocação 0,378, F1 0,379 (37 acertos, 97 previstas, 98 no gabarito).

## 11. Rótulos para as avaliadoras conferirem

Intenções que dividem o total por uma dimensão, com recorte nessa mesma dimensão no gabarito. O gabarito está congelado e não foi alterado; a lista só registra os casos e o resultado das quatro configurações.

- T011 vendas_por_categoria {"categoria": "Calçados"} “Quantos clientes compraram calçados?”: decisão certa em nenhuma configuração
- T012 vendas_por_pagamento {"forma_pagamento": "pix"} “Quanto faturei no pix?”: decisão certa em nenhuma configuração
- T017 vendas_por_canal {"canal": "site"} “Nossos clientes compra mias na loja física ou online?”: decisão certa em nenhuma configuração
- T050 vendas_por_canal {"canal": "loja"} “Marketplace vende mais que a loja fisica?”: decisão certa em nenhuma configuração
- T054 vendas_por_pagamento {"forma_pagamento": "pix"} “Pix vende mais que outras formas de pagamento?”: decisão certa em nenhuma configuração
- T082 vendas_por_pagamento {"forma_pagamento": "dinheiro"} “Preciso da informação quanto de dinheiro em espécie a loja recebeu de um de março de 2026 até trinta de maio do mesmo ano. Consegue essa informação?”: decisão certa em nenhuma configuração
- T089 vendas_por_canal {"canal": "whatsapp"} “3. Qual canal de venda traz mais faturamento: loja física, site, marketplace ou WhatsApp? E qual apresenta maior crescimento?”: decisão certa em nenhuma configuração
- T122 vendas_por_pagamento {"forma_pagamento": "pix"} “quantas vendas fiz no pix”: decisão certa em nenhuma configuração
- T171 vendas_por_canal {"canal": "loja"} “loja fisica vende mais que outros canais?”: decisão certa em nenhuma configuração

## 12. Validação cruzada do desenvolvimento (representação “texto”)

Mesmo procedimento de comparar_detectores.py (10 partes, 10 repetições, medido nas 148 externas), scikit-learn 1.5.2.

Precisão 0,898, revocação 0,805, F1 0,849, recusa indevida de válidas externas 0,202.

## 13. Sensibilidade: sem as respostas de uma palavra

18 textos do gabarito têm uma palavra só e não são perguntas: Não (7), Sim (5), Certo (5), Nao (1). Classe no gabarito: fora_do_escopo. Autores: P07 (3 de 10), P11 (5 de 7), P15 (10 de 10).
Resultado nas quatro configurações: A recusa_adequada 18; B recusa_adequada 18; C recusa_adequada 18; D recusa_adequada 18.

Mesmas medidas da Tabela 13, com o mesmo bootstrap por autor (10.000 repetições, semente 42). A primeira parte reproduz a Tabela 13 e serve de conferência do cálculo.

### Todas as 208 perguntas (conferência)

208 perguntas de 24 autores.

| Medida | A | B | C | D | D − A | IC95% de D − A |
|---|---:|---:|---:|---:|---:|---:|
| F1 macro (13 classes) | 0,657 | 0,656 | 0,595 | 0,590 | -0,066 | -0,146 a +0,014 |
| F1 fora do escopo | 0,624 | 0,630 | 0,639 | 0,644 | +0,020 | -0,083 a +0,170 |
| F1 ponta a ponta | 0,518 | 0,524 | 0,498 | 0,505 | -0,013 | -0,079 a +0,040 |
| Acerto global das decisões | 0,476 | 0,476 | 0,548 | 0,553 | +0,077 | +0,019 a +0,135 |

Revocação da classe fora do escopo: A 34/52 (65,4%), D 47/52 (90,4%). Pedidos fora do escopo atribuídos a uma intenção em A: 18/52 (34,6%).
Detector sozinho: marcou 34/52 (65,4%) dos fora do escopo e 39/156 (25,0%) dos demais; precisão 0,466, revocação 0,654, F1 0,544. Proporção de fora do escopo: 0,250 aqui e 0,689 nas 148 externas; com as mesmas taxas, a precisão na proporção das 148 seria 0,853.

### Sem as 18 respostas de uma palavra

190 perguntas de 23 autores.

| Medida | A | B | C | D | D − A | IC95% de D − A |
|---|---:|---:|---:|---:|---:|---:|
| F1 macro (13 classes) | 0,642 | 0,642 | 0,586 | 0,581 | -0,061 | -0,141 a +0,020 |
| F1 fora do escopo | 0,438 | 0,444 | 0,523 | 0,527 | +0,089 | -0,053 a +0,236 |
| F1 ponta a ponta | 0,518 | 0,524 | 0,498 | 0,505 | -0,013 | -0,081 a +0,039 |
| Acerto global das decisões | 0,426 | 0,426 | 0,505 | 0,511 | +0,084 | +0,020 a +0,149 |

Revocação da classe fora do escopo: A 16/34 (47,1%), D 29/34 (85,3%). Pedidos fora do escopo atribuídos a uma intenção em A: 18/34 (52,9%).
Detector sozinho: marcou 24/34 (70,6%) dos fora do escopo e 39/156 (25,0%) dos demais; precisão 0,381, revocação 0,706, F1 0,495. Proporção de fora do escopo: 0,179 aqui e 0,689 nas 148 externas; com as mesmas taxas, a precisão na proporção das 148 seria 0,862.

## 14. Complementos feitos depois da execução

Cálculos sobre os mesmos registros, sem alterar o gabarito, as configurações nem o critério da hipótese.

### Reamostragens com ganho da configuração D

Mesmo bootstrap pareado por autor da Tabela 13 (10.000 repetições, semente 42), nas 208 perguntas de 24 autores. D − A no F1 macro: -0,066 (IC95% de -0,146 a +0,014). Em 486 das 10.000 reamostragens (4,9%), o F1 macro de D ficou acima do de A.

### Análise prevista no plano de 16/12/2026

O plano (`docs/plano_tc_cientifico.md`, §4.13) previa como análise principal a diferença D − A no F1 macro só na amostra de cobertura planejada, com bootstrap por autor e semente 20261218, e a mesma diferença na amostra natural como análise secundária. A execução usou as 208 perguntas (seção 4.13.5 do TC). Os dois cálculos do plano, com a semente do plano:

| Amostra | Perguntas | Autores | D − A | IC95% | Reamostragens com ganho de D |
|---|---:|---:|---:|---:|---:|
| cobertura planejada | 110 | 24 | -0,069 | -0,187 a +0,048 | 11,3% |
| natural | 98 | 24 | -0,035 | -0,113 a +0,104 | 38,7% |

Nos dois casos, o intervalo inclui o zero, como na análise das 208 perguntas.

### Precisão macro quando uma classe não recebe previsão

| Config. | Classes sem previsão | Precisão macro sem essas classes | Precisão macro contando-as como zero |
|---|---|---:|---:|
| A | — | 0,693 | 0,693 |
| B | — | 0,685 | 0,685 |
| C | variacao_periodo | 0,805 | 0,743 |
| D | variacao_periodo | 0,797 | 0,736 |

A precisão macro de `resultados.md` é a média das classes com previsão (terceira coluna). O F1 macro não muda: a classe sem previsão entra com F1 zero.

### Repetições dentro do teste

A auditoria (`auditoria_coincidencias.md`) conta 20 repetições entre as 212 perguntas, pelo mesmo critério (sem acento, maiúscula e pontuação). Entre as 208 perguntas avaliadas, há 19; a outra saiu com as coincidências com o treino ou o desenvolvimento (`dados/excluidas.jsonl`).

| Texto (normalizado) | Ocorrências | Entre as avaliadas | Autores |
|---|---:|---:|---|
| nao | 8 | 8 | P07, P11, P15 |
| certo | 5 | 5 | P15 |
| sim | 5 | 5 | P07, P11 |
| qual produto mais vendido | 3 | 3 | P09, P14, P19 |
| qual a forma de pagamento mais utilizada | 2 | 0 | P02, P05 |
| qual canal mais vende | 2 | 2 | P02, P19 |
| quanto faturei em 2025 e em 2026 | 2 | 2 | P01, P18 |

