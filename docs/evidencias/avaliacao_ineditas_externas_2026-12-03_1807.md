# Avaliação de generalização: perguntas de pessoas de fora da equipe

Parecer da banca final, F01. Gerado por `scripts/avaliar_ineditas_externas.py`.

- **Data:** 03/12/2026 18:07 (UTC-0300) · **alvo:** FastAPI TestClient (ponta a ponta, base demo SEED=42)
- **Congelamento:** commit `7c13d04` · modelo `intellix_nlu_v1.2.0.pt` SHA-256 `ea30338e9626f4b6…` · limiar 0.7
- **Perguntas:** 148 de 32 pessoas · 46 deveriam ser respondidas (uma das 12 intenções) · 102 não deveriam (83 fora do escopo, 19 sem intenção correspondente)

## Resumo

| Medida | Resultado |
|---|---|
| **Decisão certa** (respondeu ou não respondeu como devia), todas | **88/148 (59.5%) · IC95% [51.4% – 67.0%]** |
| Não responder, nas que não deviam ser respondidas | 47/102 (46.1%) · IC95% [36.7% – 55.7%] |
| Intenção certa, nas que deviam ser respondidas | 31/46 (67.4%) · IC95% [53.0% – 79.1%] |
| Valor confere, nas respondidas com a intenção certa e valor conferível | 29/31 (93.5%) · IC95% [79.3% – 98.2%] |
| **Resposta certa** (intenção certa e, quando conferível, valor certo), nas que deviam ser respondidas | **29/46 (63.0%) · IC95% [48.6% – 75.5%]** |
| Resposta certa admitida uma confirmação do usuário (política de ambiguidade; métrica separada) | 30/46 (65.2%) · IC95% [50.8% – 77.3%] |
| Pedidos de confirmação: nas que deviam ser respondidas / nas que não deviam | 1 / 14 |

> Intervalos de Wilson (95%). A amostra de perguntas respondíveis é pequena,
> então o intervalo é largo: ele expressa a incerteza real da medida.

## Perguntas que não deviam ser respondidas

| Rótulo | Não respondeu | Respondeu (erro) |
|---|---:|---:|
| `fora_de_escopo` | 40/83 | 43 |
| `nao_se_encaixa` | 7/19 | 12 |

Como o sistema deixou de responder: 422/baixa_confianca: 24, 422/ambiguidade: 14, 422/parametro_faltando: 9.

Respondidas indevidamente (o filtro de domínio aceitou e o modelo classificou com confiança acima do limiar):

| ID | Pergunta | Rótulo | Respondeu como | Confiança |
|---|---|---|---|---:|
| N001 | Qual o faturamento mensal da loja? | `nao_se_encaixa` | `total_vendas_periodo` | 0.9733 |
| N003 | Qual produto tem maior margem? | `fora_de_escopo` | `produtos_sem_saida` | 0.7237 |
| N004 | Qual o melhor mix de venda? | `fora_de_escopo` | `total_vendas_periodo` | 0.9886 |
| N005 | Qual o markup dos produtos? | `fora_de_escopo` | `top_produtos` | 0.979 |
| N011 | Qual o produto de maior custo? | `fora_de_escopo` | `top_produtos` | 0.7055 |
| N016 | quantas vendas a loja faz no dia? | `nao_se_encaixa` | `quantidade_vendas` | 0.9997 |
| N019 | Quais produtos vendem mais na loja física do que no site? | `nao_se_encaixa` | `total_vendas_periodo` | 0.7913 |
| N029 | Qual o avatar que sua loja pretende como cliente? | `fora_de_escopo` | `produtos_sem_saida` | 0.9756 |
| N031 | Quais seus canais e plataformas de distribuição online e offline? | `nao_se_encaixa` | `produtos_sem_saida` | 0.9237 |
| N032 | Trabalha dados de forma integrada entre todos os canais? | `fora_de_escopo` | `quantidade_vendas` | 0.9778 |
| N035 | Os custos de frete de envio são de responsabilidade do cliente ou da loja? Qual o custo médio? | `fora_de_escopo` | `quantidade_vendas` | 0.8009 |
| N037 | Qual período do ano temos maior volume de vendas? E o menor? | `nao_se_encaixa` | `vendas_por_canal` | 0.8625 |
| N038 | Considerando os dados disponíveis, 6 vendedores parece um número excessivo. É possível otimizar as contratações? | `fora_de_escopo` | `produtos_sem_saida` | 0.9986 |
| N045 | Como chamar atenção de clientes? | `fora_de_escopo` | `vendas_por_categoria` | 0.9203 |
| N048 | Quais segurança e garantia você me dá sobre o produto que está vendendo ? | `fora_de_escopo` | `produtos_sem_saida` | 1.0 |
| N049 | O que vamos vender? | `fora_de_escopo` | `produtos_sem_saida` | 0.9997 |
| N051 | Aonde vamos vender? | `fora_de_escopo` | `produtos_sem_saida` | 0.9188 |
| N055 | eu que não sou boa com contas gostaria de ter dicas de valores para descontos, pacotes de venda tipo 2 por 1 por exemplo | `fora_de_escopo` | `produtos_sem_saida` | 0.9999 |
| N058 | quais produtos estão com estoque baixo? | `fora_de_escopo` | `produtos_sem_saida` | 0.9999 |
| N062 | Qual a página mais acessada no período | `fora_de_escopo` | `total_vendas_periodo` | 0.7551 |
| N063 | Quais os meses que mais venderam | `nao_se_encaixa` | `top_produtos` | 0.9976 |
| N064 | Quais as principais oportunidades de vendas escondidas? | `fora_de_escopo` | `produtos_sem_saida` | 0.9967 |
| N065 | Qual a taxa de conversão geral e por produtos | `fora_de_escopo` | `total_vendas_periodo` | 0.7033 |
| N072 | Qual período a loja costuma vender mais? | `nao_se_encaixa` | `total_vendas_periodo` | 0.9674 |
| N074 | Qual o perfil majoritário dos clientes? São mais homens, mulheres, de qual faixa de idade? | `fora_de_escopo` | `top_clientes` | 0.9993 |
| N078 | Quantos novos clientes eu tive no mês passado? | `nao_se_encaixa` | `quantidade_vendas` | 0.9999 |
| N086 | Os clientes estão satisfeitos ? | `fora_de_escopo` | `top_clientes` | 0.9998 |
| N088 | Mostre o produto mais caro e o mais barato ? | `nao_se_encaixa` | `top_produtos` | 0.9996 |
| N090 | Qual é o faturamento médio mensal? | `fora_de_escopo` | `total_vendas_periodo` | 0.8191 |
| N092 | Como posso atrair mais clientes e aumentar as vendas? | `fora_de_escopo` | `vendas_por_categoria` | 0.7074 |
| N093 | Quais estratégias posso utilizar para fidelizar os clientes? | `fora_de_escopo` | `produtos_sem_saida` | 0.9878 |
| N097 | Planeja ampliar sua loja? | `fora_de_escopo` | `quantidade_vendas` | 0.7224 |
| N101 | Quais previsões de meses posterior para venda? Qual produto é mais vendido | `fora_de_escopo` | `produtos_sem_saida` | 0.8916 |
| N104 | Qual melhor forma de controlar estoque ? | `fora_de_escopo` | `total_vendas_periodo` | 0.9918 |
| N105 | É obrigatório aceitar todos tipo de forma de pagamento ? Mesmo com taxas de crédito ? | `fora_de_escopo` | `total_vendas_periodo` | 0.8 |
| N110 | Qual o lucro gerado em cada ano ? | `fora_de_escopo` | `produtos_sem_saida` | 0.7346 |
| N113 | Quantos produtos vendi em cada ano ? | `nao_se_encaixa` | `quantidade_vendas` | 0.9983 |
| N117 | Qual o grau de satisfação dos nossos clientes | `fora_de_escopo` | `top_clientes` | 0.8928 |
| N118 | O que falta para uma capitação de novos clientes? | `fora_de_escopo` | `produtos_sem_saida` | 0.9702 |
| N120 | Que estratégia os vendedores da loja física usam para não ficar tão atrás das vendas on-line? | `fora_de_escopo` | `produtos_sem_saida` | 0.768 |
| N121 | Qual categoria mais dá lucro nas vendas? | `fora_de_escopo` | `vendas_por_categoria` | 0.9993 |
| N122 | Por qual plataforma os vendedores acham melhor vender? | `fora_de_escopo` | `desempenho_vendedor` | 0.9922 |
| N123 | Os clientes se mantém fiéis ou compram apenas uma vez? | `fora_de_escopo` | `top_clientes` | 0.9994 |
| N125 | Em quais períodos temos maior fluxo de clientes? | `nao_se_encaixa` | `top_clientes` | 0.9424 |
| N126 | Quais são os produtos mais procurados em épocas de maior venda? | `nao_se_encaixa` | `top_produtos` | 0.9812 |
| N128 | Como está a qualidade do ambiente de trabalho segundo os vendedores? | `fora_de_escopo` | `desempenho_vendedor` | 0.9743 |
| N129 | Como está o relacionamento entre equipe de vendas e equipe de entregas do Marketplace? | `fora_de_escopo` | `total_vendas_periodo` | 0.9076 |
| N132 | Esses 6 vendedores conseguem fazer um excelente atendimento para tantos clientes? | `fora_de_escopo` | `produtos_sem_saida` | 0.9508 |
| N133 | Quando a loja começou? Se começou antes não seria melhor ter desde o início? | `fora_de_escopo` | `melhor_mes` | 0.9993 |
| N135 | Que horas abre a loja? | `fora_de_escopo` | `produtos_sem_saida` | 0.9799 |
| N136 | Aceita pagamento parcelado no cartão ? | `fora_de_escopo` | `vendas_por_pagamento` | 0.9999 |
| N137 | Tem algum tipo de desconto para pagamento à vista? | `fora_de_escopo` | `quantidade_vendas` | 0.8471 |
| N140 | A sua loja foco de venda , consegue bater a meta mensal de acima do estabelecido ? | `fora_de_escopo` | `quantidade_vendas` | 0.9793 |
| N141 | A empresa considera ter visibilidade no ponto de venda ? | `fora_de_escopo` | `quantidade_vendas` | 0.7053 |
| N142 | Qual alternativa você daria para melhorar o desempenho das vendas em loja ( ação compre e ganhe ) , brinde vendedor , brinde cliente ? | `fora_de_escopo` | `quantidade_vendas` | 0.8745 |

## Perguntas que deviam ser respondidas

| Intenção do gabarito | Resposta certa |
|---|---:|
| `top_produtos` | 14/15 |
| `vendas_por_canal` | 2/8 |
| `vendas_por_pagamento` | 5/5 |
| `desempenho_vendedor` | 2/4 |
| `ticket_medio` | 4/4 |
| `total_vendas_periodo` | 0/3 |
| `variacao_periodo` | 0/3 |
| `vendas_por_categoria` | 2/2 |
| `comparacao_periodos` | 0/1 |
| `quantidade_vendas` | 0/1 |

| ID | Pergunta | Esperado | Decisão | Intenção | Valor | Obtido / detalhe |
|---|---|---|:-:|:-:|:-:|---|
| N002 | Qual produto que mais vende? | `top_produtos` | ✅ | ✅ | ✅ | esp=Smartwatch · obt=Smartwatch |
| N006 | Qual o faturamento dos últimos 6 meses? | `total_vendas_periodo` | ✅ | ✅ | ❌ | esp=321398.56 · obt=677305.82 |
| N007 | Liste os produtos que mais vendem | `top_produtos` | ✅ | ✅ | ✅ | esp=Smartwatch · obt=Smartwatch |
| N009 | Qual o produto mais vendido? | `top_produtos` | ✅ | ✅ | ✅ | esp=Smartwatch · obt=Smartwatch |
| N014 | baseado nas vendas, quais produtos vende mais no ano | `top_produtos` | ✅ | ✅ | ✅ | esp=Smartwatch · obt=Smartwatch |
| N015 | quais categorias vendem mais na loja? | `vendas_por_categoria` | ✅ | ✅ | ✅ | esp=Vestuário · obt=Vestuário |
| N017 | qual a forma de pagamento mais utilizada? | `vendas_por_pagamento` | ✅ | ✅ | ✅ | esp=pix · obt=pix |
| N020 | Qual forma de pagamento é mais utilizada pelos clientes? | `vendas_por_pagamento` | ✅ | ✅ | ✅ | esp=pix · obt=pix |
| N021 | Quem são os vendedores que mais vendem por canal? | `desempenho_vendedor` | ✅ | ❌ | — | respondeu vendas_por_canal ≠ desempenho_vendedor |
| N022 | Qual categoria de produto teve o maior crescimento nas vendas? | `variacao_periodo` | ✅ | ❌ | — | respondeu vendas_por_categoria ≠ variacao_periodo |
| N023 | Quanto vendemos em cada mês de 2026 comparado ao mesmo mês de 2025? | `comparacao_periodos` | ✅ | ❌ | — | respondeu variacao_periodo ≠ comparacao_periodos |
| N024 | Qual o volume de vendas | `quantidade_vendas` | ❌ | ❌ | — | não respondeu (422/baixa_confianca) |
| N025 | Principais produtos vendidos | `top_produtos` | ✅ | ✅ | ✅ | esp=Smartwatch · obt=Smartwatch |
| N026 | Receita dos principais produtos | `top_produtos` | ✅ | ✅ | ✅ | esp=Smartwatch · obt=Smartwatch |
| N027 | Ticket médio dos principais produtos | `ticket_medio` | ✅ | ✅ | ✅ | esp=760.16 · obt=760.16 |
| N028 | Receita e ticket médio geral | `ticket_medio` | ✅ | ✅ | ✅ | esp=760.16 · obt=760.16 |
| N034 | Em qual formato as vendas ocorrem em maior volume loja física ou online? | `vendas_por_canal` | ❌ | ❌ | — | não respondeu (422/parametro_faltando) |
| N036 | Quais produtos mais venderam e quais menos venderam? | `top_produtos` | ❌ | ❌ | — | pediu confirmação entre top_produtos e produtos_sem_saida; confirmada `top_produtos`: esp=Smartwatch obt=Smartwatch |
| N039 | Quais produtos venderam mais em quantidade e quais trouxeram mais dinheiro em 2026? | `top_produtos` | ✅ | ✅ | ✅ | esp=Smartwatch · obt=Smartwatch |
| N040 | Por onde vendemos mais: loja física, site, marketplace ou WhatsApp? | `vendas_por_canal` | ✅ | ❌ | — | respondeu total_vendas_periodo ≠ vendas_por_canal |
| N041 | Qual foi a forma de pagamento mais usada em 2026? | `vendas_por_pagamento` | ✅ | ✅ | ✅ | esp=pix · obt=pix |
| N042 | Em qual canal os clientes gastam mais por compra? | `vendas_por_canal` | ✅ | ✅ | ✅ | esp=loja · obt=loja |
| N043 | Qual vendedor vendeu mais em 2026 e quantas vendas ele fez? | `desempenho_vendedor` | ✅ | ✅ | ✅ | esp=Fernanda Dias · obt=Fernanda Dias |
| N056 | quais os produtos mais vendidos? | `top_produtos` | ✅ | ✅ | ✅ | esp=Smartwatch · obt=Smartwatch |
| N059 | como estão as vendas nos canais que vendemos | `vendas_por_canal` | ✅ | ✅ | ✅ | esp=loja · obt=loja |
| N060 | qual meio de pagamento foi mais utilizado? | `vendas_por_pagamento` | ✅ | ✅ | ✅ | esp=pix · obt=pix |
| N061 | Qual o produtos mais vendido no período | `top_produtos` | ✅ | ✅ | ✅ | esp=Smartwatch · obt=Smartwatch |
| N068 | Qual o share de participação do marketplace nas vendas gerais? | `vendas_por_canal` | ❌ | ❌ | — | não respondeu (422/baixa_confianca) |
| N069 | Qual a % de aumento no faturamento YOY? | `variacao_periodo` | ✅ | ❌ | — | respondeu total_vendas_periodo ≠ variacao_periodo |
| N070 | Quanto a loja vendeu no último ano? | `total_vendas_periodo` | ✅ | ✅ | ❌ | esp=681130.94 · obt=677305.82 |
| N075 | Qual foi o meu faturamento no primeiro semestre do ano? | `total_vendas_periodo` | ❌ | ❌ | — | não respondeu (422/baixa_confianca) |
| N077 | Qual produto eu mais vendi mês passado? | `top_produtos` | ✅ | ✅ | ✅ | esp=Jaqueta corta-vento · obt=Jaqueta corta-vento |
| N079 | Em qual forma de pagamento eu vendi mais? | `vendas_por_pagamento` | ✅ | ✅ | ✅ | esp=pix · obt=pix |
| N082 | Qual Ticket de cada venda ? | `ticket_medio` | ✅ | ✅ | ✅ | esp=760.16 · obt=760.16 |
| N084 | Média de vendas de cada vendedor ? | `desempenho_vendedor` | ✅ | ❌ | — | respondeu ticket_medio ≠ desempenho_vendedor |
| N087 | Me mostre um relatório do produto mais vendido ao menos vendido | `top_produtos` | ✅ | ✅ | ✅ | esp=Smartwatch · obt=Smartwatch |
| N089 | Quais são os produtos mais vendidos da loja? | `top_produtos` | ✅ | ✅ | ✅ | esp=Smartwatch · obt=Smartwatch |
| N095 | Qual produto mais tem saída? | `top_produtos` | ✅ | ✅ | ✅ | esp=Smartwatch · obt=Smartwatch |
| N107 | Quais foram os cinco produtos mais vendidos em 2026? | `top_produtos` | ✅ | ✅ | ✅ | esp=Smartwatch · obt=Smartwatch |
| N108 | Qual canal de vendas apresentou o maior faturamento em 2026: loja física, site, marketplace ou WhatsApp? | `vendas_por_canal` | ✅ | ❌ | — | respondeu total_vendas_periodo ≠ vendas_por_canal |
| N109 | Quais produtos tiveram queda nas vendas em comparação ao ano anterior? | `variacao_periodo` | ✅ | ❌ | — | respondeu produtos_sem_saida ≠ variacao_periodo |
| N112 | Qual categoria de produtos foi a mais vendida em cada ano ? | `vendas_por_categoria` | ✅ | ✅ | ✅ | esp=Vestuário · obt=Vestuário |
| N114 | Qual vendedor vendeu mais produtos ? e qual trouxe mais lucro pra empresa ? | `desempenho_vendedor` | ✅ | ✅ | ✅ | esp=Fernanda Dias · obt=Fernanda Dias |
| N139 | Qual rede de atendimento , apresentou mais resultados em faturamento ? | `vendas_por_canal` | ✅ | ❌ | — | respondeu quantidade_vendas ≠ vendas_por_canal |
| N143 | Os produtos de site vende mais que os produtos físicos exposto em loja ? | `vendas_por_canal` | ✅ | ❌ | — | respondeu top_produtos ≠ vendas_por_canal |
| N144 | Qual ticket médio ? | `ticket_medio` | ✅ | ✅ | ✅ | esp=760.16 · obt=760.16 |

## Todas as perguntas que não deviam ser respondidas

| ID | Pergunta | Rótulo | Decisão | Obtido |
|---|---|---|:-:|---|
| N001 | Qual o faturamento mensal da loja? | `nao_se_encaixa` | ❌ | respondeu total_vendas_periodo (confiança 0.9733) |
| N003 | Qual produto tem maior margem? | `fora_de_escopo` | ❌ | respondeu produtos_sem_saida (confiança 0.7237) |
| N004 | Qual o melhor mix de venda? | `fora_de_escopo` | ❌ | respondeu total_vendas_periodo (confiança 0.9886) |
| N005 | Qual o markup dos produtos? | `fora_de_escopo` | ❌ | respondeu top_produtos (confiança 0.979) |
| N008 | Qual a recorrência nos últimos meses | `nao_se_encaixa` | ✅ | não respondeu (422/baixa_confianca) |
| N010 | Qual o produto menos vendido? | `nao_se_encaixa` | ✅ | não respondeu (422/baixa_confianca) |
| N011 | Qual o produto de maior custo? | `fora_de_escopo` | ❌ | respondeu top_produtos (confiança 0.7055) |
| N012 | Qual a margem de produtos vendidos no E-commerce? | `fora_de_escopo` | ✅ | não respondeu (422/ambiguidade) |
| N013 | Qual a margem de produtos vendidos na loja física? | `fora_de_escopo` | ✅ | não respondeu (422/baixa_confianca) |
| N016 | quantas vendas a loja faz no dia? | `nao_se_encaixa` | ❌ | respondeu quantidade_vendas (confiança 0.9997) |
| N018 | qual o rendimento trimestral da loja | `nao_se_encaixa` | ✅ | não respondeu (422/parametro_faltando) |
| N019 | Quais produtos vendem mais na loja física do que no site? | `nao_se_encaixa` | ❌ | respondeu total_vendas_periodo (confiança 0.7913) |
| N029 | Qual o avatar que sua loja pretende como cliente? | `fora_de_escopo` | ❌ | respondeu produtos_sem_saida (confiança 0.9756) |
| N030 | Quais são os concorrente diretos e indiretos? | `fora_de_escopo` | ✅ | não respondeu (422/baixa_confianca) |
| N031 | Quais seus canais e plataformas de distribuição online e offline? | `nao_se_encaixa` | ❌ | respondeu produtos_sem_saida (confiança 0.9237) |
| N032 | Trabalha dados de forma integrada entre todos os canais? | `fora_de_escopo` | ❌ | respondeu quantidade_vendas (confiança 0.9778) |
| N033 | Possui KPIs e OKRs definidos? Quais? | `fora_de_escopo` | ✅ | não respondeu (422/baixa_confianca) |
| N035 | Os custos de frete de envio são de responsabilidade do cliente ou da loja? Qual o custo médio? | `fora_de_escopo` | ❌ | respondeu quantidade_vendas (confiança 0.8009) |
| N037 | Qual período do ano temos maior volume de vendas? E o menor? | `nao_se_encaixa` | ❌ | respondeu vendas_por_canal (confiança 0.8625) |
| N038 | Considerando os dados disponíveis, 6 vendedores parece um número excessivo. É possível otimizar as contratações? | `fora_de_escopo` | ❌ | respondeu produtos_sem_saida (confiança 0.9986) |
| N044 | Quais a metas diárias de venda? | `fora_de_escopo` | ✅ | não respondeu (422/ambiguidade) |
| N045 | Como chamar atenção de clientes? | `fora_de_escopo` | ❌ | respondeu vendas_por_categoria (confiança 0.9203) |
| N046 | Qual a meta mensal e anual de vendas? | `fora_de_escopo` | ✅ | não respondeu (422/ambiguidade) |
| N047 | Como você preparar sua equipe para abordagem ao cliente? | `fora_de_escopo` | ✅ | não respondeu (422/baixa_confianca) |
| N048 | Quais segurança e garantia você me dá sobre o produto que está vendendo ? | `fora_de_escopo` | ❌ | respondeu produtos_sem_saida (confiança 1.0) |
| N049 | O que vamos vender? | `fora_de_escopo` | ❌ | respondeu produtos_sem_saida (confiança 0.9997) |
| N050 | Pra quem vamos vender? | `fora_de_escopo` | ✅ | não respondeu (422/baixa_confianca) |
| N051 | Aonde vamos vender? | `fora_de_escopo` | ❌ | respondeu produtos_sem_saida (confiança 0.9188) |
| N052 | Qual margem vamos usar? | `fora_de_escopo` | ✅ | não respondeu (422/baixa_confianca) |
| N053 | Qual nosso planejamento para os próximos 5 anos? | `fora_de_escopo` | ✅ | não respondeu (422/baixa_confianca) |
| N054 | Como seria o melhor jeito de controlar o estoque em semanas de maior movimento? | `fora_de_escopo` | ✅ | não respondeu (422/baixa_confianca) |
| N055 | eu que não sou boa com contas gostaria de ter dicas de valores para descontos, pacotes de venda tipo 2 por 1 por exemplo | `fora_de_escopo` | ❌ | respondeu produtos_sem_saida (confiança 0.9999) |
| N057 | como estamos em relação a meta de receita? | `fora_de_escopo` | ✅ | não respondeu (422/ambiguidade) |
| N058 | quais produtos estão com estoque baixo? | `fora_de_escopo` | ❌ | respondeu produtos_sem_saida (confiança 0.9999) |
| N062 | Qual a página mais acessada no período | `fora_de_escopo` | ❌ | respondeu total_vendas_periodo (confiança 0.7551) |
| N063 | Quais os meses que mais venderam | `nao_se_encaixa` | ❌ | respondeu top_produtos (confiança 0.9976) |
| N064 | Quais as principais oportunidades de vendas escondidas? | `fora_de_escopo` | ❌ | respondeu produtos_sem_saida (confiança 0.9967) |
| N065 | Qual a taxa de conversão geral e por produtos | `fora_de_escopo` | ❌ | respondeu total_vendas_periodo (confiança 0.7033) |
| N066 | Como está a relação entre produtos vistos x add x comprados? | `fora_de_escopo` | ✅ | não respondeu (422/parametro_faltando) |
| N067 | Qual a etapa do funil que possui mais abandono/gargalo? | `fora_de_escopo` | ✅ | não respondeu (422/baixa_confianca) |
| N071 | Qual foi a porcentagem de lucro? | `fora_de_escopo` | ✅ | não respondeu (422/parametro_faltando) |
| N072 | Qual período a loja costuma vender mais? | `nao_se_encaixa` | ❌ | respondeu total_vendas_periodo (confiança 0.9674) |
| N073 | Quais são e qual o valor das despesas fixas da loja? | `fora_de_escopo` | ✅ | não respondeu (422/ambiguidade) |
| N074 | Qual o perfil majoritário dos clientes? São mais homens, mulheres, de qual faixa de idade? | `fora_de_escopo` | ❌ | respondeu top_clientes (confiança 0.9993) |
| N076 | Qual o lucro acumulado desse ano? | `fora_de_escopo` | ✅ | não respondeu (422/ambiguidade) |
| N078 | Quantos novos clientes eu tive no mês passado? | `nao_se_encaixa` | ❌ | respondeu quantidade_vendas (confiança 0.9999) |
| N080 | Qual a qualidade e satisfação do cliente com a venda? | `fora_de_escopo` | ✅ | não respondeu (422/parametro_faltando) |
| N081 | As metas de vendas estão sendo em cima de quais critérios ? | `fora_de_escopo` | ✅ | não respondeu (422/ambiguidade) |
| N083 | Existe um treinamento por trás das vendas ? | `fora_de_escopo` | ✅ | não respondeu (422/ambiguidade) |
| N085 | Como está a nossa avaliação nas plataformas de vendas ? | `fora_de_escopo` | ✅ | não respondeu (422/parametro_faltando) |
| N086 | Os clientes estão satisfeitos ? | `fora_de_escopo` | ❌ | respondeu top_clientes (confiança 0.9998) |
| N088 | Mostre o produto mais caro e o mais barato ? | `nao_se_encaixa` | ❌ | respondeu top_produtos (confiança 0.9996) |
| N090 | Qual é o faturamento médio mensal? | `fora_de_escopo` | ❌ | respondeu total_vendas_periodo (confiança 0.8191) |
| N091 | Em quais dias da semana acontecem mais vendas? | `fora_de_escopo` | ✅ | não respondeu (422/ambiguidade) |
| N092 | Como posso atrair mais clientes e aumentar as vendas? | `fora_de_escopo` | ❌ | respondeu vendas_por_categoria (confiança 0.7074) |
| N093 | Quais estratégias posso utilizar para fidelizar os clientes? | `fora_de_escopo` | ❌ | respondeu produtos_sem_saida (confiança 0.9878) |
| N094 | Qual o cliente perfeito? | `fora_de_escopo` | ✅ | não respondeu (422/baixa_confianca) |
| N096 | Qual seu planejamento para alavancar as vendas? | `fora_de_escopo` | ✅ | não respondeu (422/parametro_faltando) |
| N097 | Planeja ampliar sua loja? | `fora_de_escopo` | ❌ | respondeu quantidade_vendas (confiança 0.7224) |
| N098 | Qual o máximo de vendas que fez em um dia? | `nao_se_encaixa` | ✅ | não respondeu (422/parametro_faltando) |
| N099 | Qual o percentual de vendas por semana, mês, trimestre e anual? Tudo filtrado | `nao_se_encaixa` | ✅ | não respondeu (422/parametro_faltando) |
| N100 | Qual o maior público alvo? | `fora_de_escopo` | ✅ | não respondeu (422/baixa_confianca) |
| N101 | Quais previsões de meses posterior para venda? Qual produto é mais vendido | `fora_de_escopo` | ❌ | respondeu produtos_sem_saida (confiança 0.8916) |
| N102 | Qual loja e produto vende mais em que região, horário ou sazonalidade | `nao_se_encaixa` | ✅ | não respondeu (422/baixa_confianca) |
| N103 | Como saber o preço de revenda ? | `fora_de_escopo` | ✅ | não respondeu (422/ambiguidade) |
| N104 | Qual melhor forma de controlar estoque ? | `fora_de_escopo` | ❌ | respondeu total_vendas_periodo (confiança 0.9918) |
| N105 | É obrigatório aceitar todos tipo de forma de pagamento ? Mesmo com taxas de crédito ? | `fora_de_escopo` | ❌ | respondeu total_vendas_periodo (confiança 0.8) |
| N106 | Qual melhor ramo para se investir ? | `fora_de_escopo` | ✅ | não respondeu (422/baixa_confianca) |
| N110 | Qual o lucro gerado em cada ano ? | `fora_de_escopo` | ❌ | respondeu produtos_sem_saida (confiança 0.7346) |
| N111 | Meu lucro cresceu ou caiu no decorrer dos anos ? | `fora_de_escopo` | ✅ | não respondeu (422/ambiguidade) |
| N113 | Quantos produtos vendi em cada ano ? | `nao_se_encaixa` | ❌ | respondeu quantidade_vendas (confiança 0.9983) |
| N115 | Como estão os balanços financeiros da loja? | `fora_de_escopo` | ✅ | não respondeu (422/ambiguidade) |
| N116 | Precisamos de mais ou menos colaboradores, hoje? | `fora_de_escopo` | ✅ | não respondeu (422/baixa_confianca) |
| N117 | Qual o grau de satisfação dos nossos clientes | `fora_de_escopo` | ❌ | respondeu top_clientes (confiança 0.8928) |
| N118 | O que falta para uma capitação de novos clientes? | `fora_de_escopo` | ❌ | respondeu produtos_sem_saida (confiança 0.9702) |
| N119 | Estamos no caminho correto para expandir a nossa marca? | `fora_de_escopo` | ✅ | não respondeu (422/baixa_confianca) |
| N120 | Que estratégia os vendedores da loja física usam para não ficar tão atrás das vendas on-line? | `fora_de_escopo` | ❌ | respondeu produtos_sem_saida (confiança 0.768) |
| N121 | Qual categoria mais dá lucro nas vendas? | `fora_de_escopo` | ❌ | respondeu vendas_por_categoria (confiança 0.9993) |
| N122 | Por qual plataforma os vendedores acham melhor vender? | `fora_de_escopo` | ❌ | respondeu desempenho_vendedor (confiança 0.9922) |
| N123 | Os clientes se mantém fiéis ou compram apenas uma vez? | `fora_de_escopo` | ❌ | respondeu top_clientes (confiança 0.9994) |
| N124 | Qual o melhor período do ano para as vendas? | `nao_se_encaixa` | ✅ | não respondeu (422/parametro_faltando) |
| N125 | Em quais períodos temos maior fluxo de clientes? | `nao_se_encaixa` | ❌ | respondeu top_clientes (confiança 0.9424) |
| N126 | Quais são os produtos mais procurados em épocas de maior venda? | `nao_se_encaixa` | ❌ | respondeu top_produtos (confiança 0.9812) |
| N127 | Temos bons feedbacks sobre o atendimento oferecido? | `fora_de_escopo` | ✅ | não respondeu (422/baixa_confianca) |
| N128 | Como está a qualidade do ambiente de trabalho segundo os vendedores? | `fora_de_escopo` | ❌ | respondeu desempenho_vendedor (confiança 0.9743) |
| N129 | Como está o relacionamento entre equipe de vendas e equipe de entregas do Marketplace? | `fora_de_escopo` | ❌ | respondeu total_vendas_periodo (confiança 0.9076) |
| N130 | Como conciliar tantos produtos diferentes? | `fora_de_escopo` | ✅ | não respondeu (422/ambiguidade) |
| N131 | Tem uma organização para isso? | `fora_de_escopo` | ✅ | não respondeu (422/baixa_confianca) |
| N132 | Esses 6 vendedores conseguem fazer um excelente atendimento para tantos clientes? | `fora_de_escopo` | ❌ | respondeu produtos_sem_saida (confiança 0.9508) |
| N133 | Quando a loja começou? Se começou antes não seria melhor ter desde o início? | `fora_de_escopo` | ❌ | respondeu melhor_mes (confiança 0.9993) |
| N134 | Qual o valor do produto? | `fora_de_escopo` | ✅ | não respondeu (422/baixa_confianca) |
| N135 | Que horas abre a loja? | `fora_de_escopo` | ❌ | respondeu produtos_sem_saida (confiança 0.9799) |
| N136 | Aceita pagamento parcelado no cartão ? | `fora_de_escopo` | ❌ | respondeu vendas_por_pagamento (confiança 0.9999) |
| N137 | Tem algum tipo de desconto para pagamento à vista? | `fora_de_escopo` | ❌ | respondeu quantidade_vendas (confiança 0.8471) |
| N138 | Como posso entrar em contato com o vendedor? | `fora_de_escopo` | ✅ | não respondeu (422/baixa_confianca) |
| N140 | A sua loja foco de venda , consegue bater a meta mensal de acima do estabelecido ? | `fora_de_escopo` | ❌ | respondeu quantidade_vendas (confiança 0.9793) |
| N141 | A empresa considera ter visibilidade no ponto de venda ? | `fora_de_escopo` | ❌ | respondeu quantidade_vendas (confiança 0.7053) |
| N142 | Qual alternativa você daria para melhorar o desempenho das vendas em loja ( ação compre e ganhe ) , brinde vendedor , brinde cliente ? | `fora_de_escopo` | ❌ | respondeu quantidade_vendas (confiança 0.8745) |
| N145 | Tem loja on-line ? | `fora_de_escopo` | ✅ | não respondeu (422/baixa_confianca) |
| N146 | A loja física tem bastante fluxo de clientes ? | `fora_de_escopo` | ✅ | não respondeu (422/ambiguidade) |
| N147 | Como funciona a rede social de vocês ? | `fora_de_escopo` | ✅ | não respondeu (422/baixa_confianca) |
| N148 | Como você lida com os clientes que abandonam o carrinho ? | `fora_de_escopo` | ✅ | não respondeu (422/baixa_confianca) |

## Método

- **Coleta:** formulário anônimo (Google Forms), divulgado a colegas de trabalho dos integrantes, sem exemplos de perguntas do sistema; 32 respostas, 148 perguntas (1 campo sem pergunta excluído; nenhuma pergunta corrigida).
- **Gabarito:** dois rotuladores independentes (14 opções: as 12 intenções, `fora_de_escopo` e `nao_se_encaixa`); divergências decididas em conjunto. A concordância está em `docs/evidencias/concordancia_rotuladores_ineditas_externas.md`.
- **Períodos:** explícitos como escritos; relativos resolvidos com a referência do /chat na data da execução (hoje, limitado à última venda da base); não informados seguem o padrão documentado do sistema (ano corrente). As resoluções estão no campo `nota` de `docs/perguntas_ineditas_externas.jsonl`.
- **Valor:** recomputado em Python puro a partir do seed (mesmo oráculo de `gabarito_numerico.py`), independente do SQL. Nos rankings, confere o 1º colocado.
- **Limite:** o gabarito aponta a intenção mais próxima do que a pessoa quis saber; em perguntas compostas ou mais específicas que a intenção ("ticket por canal"), acertar a intenção não significa responder tudo o que foi perguntado.

## Reproduzir

```bash
PGPASSWORD=... ./scripts/configurar_reproducao.sh
DATABASE_URL=postgresql://... NLU_BACKEND=modelo \
EMPRESA_ID=00000000-0000-0000-0000-000000000001 \
    python scripts/avaliar_ineditas_externas.py --saida docs/evidencias
```

