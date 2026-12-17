# Seção 5.10.6: texto para o TC e ajustes ligados a ela

Versão de 17/12/2026. Todos os números saem de `experimento/saida/analise_falhas.md`, que o programa `experimento/analise_falhas.py` gera a partir do gabarito congelado, dos registros por pergunta e dos pesos do detector. Com o scikit-learn 1.5.2 instalado, duas execuções dão o mesmo arquivo (SHA-256 `7118b397…a01937c75c`).

Como usar:

1. Cole a Parte 1 no lugar de `[PENDENTE: texto dos autores]` da seção 5.10.6.
2. O parágrafo marcado como opcional só entra se Amanda e Ilana confirmarem a leitura dos rótulos citados. A IA não rotula nem corrige o gabarito.
3. Faça os ajustes da Parte 2. Sem eles, o texto novo contradiz outras seções ou deixa a declaração de IA errada.

**Situação em 17/12/2026:** a Parte 1 (sem o parágrafo opcional) e os ajustes 2.0 a 2.6 (na 2.6, a opção mais simples) já foram aplicados no Google Doc “TCC entrega final 19/12”, com a redação final registrada neste arquivo. Ficam com a equipe: o parágrafo opcional, as duas datas `[PENDENTE]` da declaração de IA e o item 2.7.

A seção não traz tabelas novas. Assim, a numeração das tabelas (a Tabela 19 é a do Apêndice C) não muda.

---

## Parte 1. Texto da seção 5.10.6

**5.10.6 Análise das falhas e discussão**

Esta seção examina as falhas por categoria, com base nos registros por pergunta, para explicar os resultados das seções 5.10.2 a 5.10.5. Os levantamentos foram feitos depois da execução e têm caráter exploratório. Eles não alteram o gabarito, as configurações nem o resultado da hipótese. Os valores podem ser recalculados pelo programa experimento/analise_falhas.py, que grava o arquivo experimento/saida/analise_falhas.md no repositório do projeto.

Antes das falhas, é preciso registrar um problema da amostra. Das 52 perguntas classificadas como fora do escopo, 18 são respostas de uma palavra só (“Não”, “Sim” e “Certo”), escritas por 3 participantes em campos do formulário. Um deles escreveu apenas esse tipo de resposta. Esses textos não formam pergunta, mas não estavam vazios e foram mantidos. As avaliadoras os rotularam como pedidos a recusar, e as quatro configurações os recusaram. Eles não mudam a conclusão da comparação entre as configurações, mas elevam os valores absolutos da classe fora do escopo. Sem eles, restam 190 perguntas de 23 autores. Nesse caso, o F1 macro foi de 0,642 na configuração A e de 0,581 na D, uma diferença de −0,061 (IC95% de −0,141 a 0,020), e a hipótese continua inconclusiva. O acerto global das decisões foi de 42,6% em A (81 de 190) e de 51,1% em D (97 de 190), uma diferença de 8,4 pontos percentuais (IC95% de 2,0 a 14,9). A revocação da classe fora do escopo, porém, cai de 0,654 para 0,471 na configuração A e de 0,904 para 0,853 na D. Por isso, os valores dessa classe nas seções 5.10.2 e 5.10.3 devem ser lidos com essa ressalva, e os números sobre pedidos fora do escopo nesta seção se referem às 34 perguntas que formam pergunta.

A detecção explícita trocou um tipo de erro por outro. Entre as 208 perguntas, a configuração D decidiu corretamente 25 que a configuração A errou e errou 9 que a A acertou. Os ganhos vieram de 17 pedidos fora do escopo, 6 perguntas ambíguas ou incompletas e 2 perguntas respondíveis. As 9 perdas foram todas de perguntas respondíveis. O efeito não se concentrou em poucos participantes: a configuração D decidiu melhor que a A nas perguntas de 13 dos 24 autores, igual em 7 e pior em 4.

Parte desse ganho depende de uma regra de pontuação. Nas perguntas ambíguas ou incompletas, a mensagem de baixa confiança, que pede ao usuário que reformule a pergunta, foi contada como decisão adequada, pois o sistema não responde com uma interpretação errada. A regra está no programa de avaliação desde 16 de dezembro de 2026, antes do primeiro envio do formulário, e não foi alterada. Ela se aplicou a 9 perguntas na configuração A e a 16 na D. Se esses pedidos de reformulação contassem como erro, a diferença no acerto das decisões cairia de 7,7 para 4,3 pontos percentuais (IC95% de −2,4 a 10,4). Restrita às perguntas respondíveis e fora do escopo, a diferença seria de 5,6 pontos (IC95% de −1,2 a 12,1). O ganho tem direção consistente, mas o intervalo só fica inteiramente acima de zero com a regra adotada.

A perda de respostas corretas vem do detector. Das 133 perguntas de intenção conhecida, 47 ficaram sem intenção aceita na configuração D, contra 23 na A, e todas as 25 a mais foram vetadas pelo detector. Em 18 das 47, a configuração A havia aceitado a intenção certa, e em 8 delas a resposta estava inteiramente correta. O detector marcou como fora do escopo 28 das 133 perguntas de intenção conhecida (21,1%). Essa taxa é próxima dos cerca de 20% de recusas indevidas observados no desenvolvimento (seção 4.13.3); o custo, portanto, era previsível. O que ficou abaixo do esperado foi o benefício. Sozinho, o detector reconheceu 24 dos 34 pedidos fora do escopo, uma revocação de 0,706, contra 0,805 na validação cruzada do desenvolvimento. A precisão caiu de 0,898 para 0,381, e o F1, de 0,849 para 0,495. Grande parte da queda de precisão decorre da proporção de pedidos fora do escopo, que era de 69% nas 148 perguntas usadas no desenvolvimento e de 18% no teste. Com a revocação e a taxa de marcação indevida observadas no teste, a precisão esperada na proporção do desenvolvimento seria de 0,862. A estimativa do desenvolvimento era otimista, em parte porque foi medida em um conjunto com muito mais pedidos fora do escopo do que o teste; a outra parte é a queda da revocação.

As recusas indevidas e parte dos pedidos não reconhecidos têm uma causa provável nos dados de desenvolvimento. Dos 118 exemplos fora do escopo, 102 (86,4%) vieram das perguntas de autores externos coletadas em novembro. Dos 319 exemplos válidos, 273 (85,6%) foram escritos pela equipe. Nesse arranjo, a origem da pergunta se confunde com o rótulo, e o classificador pode aprender o modo de escrever de quem não conhece o sistema, em vez do conteúdo do pedido. Os pesos do detector são compatíveis com essa explicação. Entre os termos que mais o inclinam para fora do escopo estão palavras sem conteúdo próprio, como “para”, “da”, “qual” e “como”, ao lado de termos esperados, como “lucro” e “margem”. No desenvolvimento, a palavra “loja” apareceu em 16,1% dos exemplos fora do escopo e em 5,0% dos válidos; “clientes”, em 11,0% e 4,7%. No teste, escrito só por autores externos, a relação se inverteu: “loja” apareceu em 18,8% das perguntas de intenção conhecida e em 14,7% das fora do escopo; “clientes”, em 12,8% e 2,9%. O efeito aparece em top_clientes, cuja revocação caiu de 0,727 para 0,273 (Tabela 12). As 5 perguntas perdidas contêm a palavra “clientes”, como “Quais clientes compram com mais frequência?”. O mesmo viés aparece no sentido oposto. “quanto lucrei esse ano?” recebeu probabilidade de 0,11, porque “quanto” e “esse”, comuns nas perguntas válidas escritas pela equipe, estão entre os termos de maior peso a favor de pergunta válida. Outros pedidos não reconhecidos tratam de temas ausentes do desenvolvimento, como o gênero dos clientes e a cor dos produtos. A mediana da probabilidade atribuída pelo detector foi de 0,32 nas perguntas de intenção conhecida e de 0,59 nas fora do escopo, valores próximos do corte de 0,5 nos dois lados.

A palavra “loja” também afetou a conversão dos parâmetros, nas quatro configurações. Na base, “loja” é o nome do canal de vendas da loja física, e o formulário descrevia o negócio como uma loja fictícia (Apêndice F). A regra de parametrização aplica o filtro desse canal quando a palavra vem depois de preposições como “na”. Os 6 erros de recorte da configuração A ocorreram em perguntas com “na loja”, como “Qual método de pagamento é o mais usado na loja?”. Nelas, a pessoa se referia ao negócio inteiro, e o sistema filtrou o canal. No reconhecimento de entidades, 15 das 33 marcações de canal feitas pelo modelo foram a palavra “loja”, o que explica a precisão de 0,152 nesse tipo (Tabela 15). Essa falha não vem das intervenções. Ela vem do encontro entre o vocabulário do formulário e o da base, e mostra que o resultado depende também de como o cenário é apresentado a quem escreve as perguntas.

Sem o detector, os pedidos fora do escopo respondidos usavam o vocabulário do negócio. A configuração A atribuiu uma intenção a 18 dos 34 pedidos que formam pergunta, 14 deles com confiança acima de 0,80 e 8 acima de 0,90. Exemplos são “Os clientes são bem atendidos com esse número de vendedores?” e “qual vendedor mais trouxe lucro pra empresa?”. Esses pedidos passaram pelo filtro de palavras do domínio e pelo limiar de confiança, o que confirma o diagnóstico da seção 5.9. Nessas 34 perguntas, a revocação da classe fora do escopo foi de 0,471 na configuração A, abaixo da melhor revocação relatada por Larson et al. (2019), em torno de 66%, embora em outro conjunto e com outros classificadores. Com o detector, a configuração D chegou a 0,853 e deixou 5 pedidos atribuídos a uma intenção, sobre atendimento, perfil dos clientes, estoque, turno das vendas e despesas.

As perguntas ambíguas e incompletas foram a categoria com menos decisões adequadas. Das 30, o sistema pediu um esclarecimento pertinente em 4 na configuração A e em 3 na D. Na configuração A, respondeu diretamente a 13 delas, 8 ambíguas e 5 incompletas, escolhendo uma das leituras sem avisar o usuário. A configuração D reduziu essas respostas para 9, mas por recusar mais, e não por pedir confirmação. Essa categoria também tem o gabarito menos firme: o kappa entre as avaliadoras foi de 0,43 na clareza e de 0,44 na decisão esperada (Tabela 11). Como discutem Artstein e Poesio (2008), a concordância entre anotadores limita a confiança que se pode depositar no gabarito, e as conclusões sobre essas perguntas devem ser lidas com essa ressalva.

Outra parte das falhas está no próprio modelo e é igual nas quatro configurações, que usam os mesmos pesos. A intenção total_vendas_periodo, a mais frequente, teve revocação de 0,391. Das 23 perguntas, 14 ficaram sem a intenção certa na configuração A, e 8 delas ficaram abaixo do limiar de confiança com formulações simples, como “Qual meu faturamento em abril?”, com confiança de 0,48. Nenhuma das 3 perguntas de variacao_periodo foi reconhecida, entre elas “Quanto foi o aumento nas vendas este mês em relação ao mês passado?”, com confiança de 0,44. O modelo, treinado com frases geradas por moldes, acerta as formulações previstas e falha em variações comuns da escrita cotidiana. Essa é a mesma diferença entre o teste sintético e o teste manual observada na seção 5.5.4. Nenhuma das duas intervenções atua nesse ponto: os sinônimos só corrigem a intenção quando encontram um termo inequívoco do domínio, e o detector só pode recusar.

A normalização por sinônimos mudou a classe ou o resultado de apenas 9 das 208 perguntas. Em 2 delas, a resposta passou a ser correta, como em “qual meio de pagamento traz mais dinheiro pro caixa?”. Em outras 2, a decisão passou de certa a errada, como em “qual ticket medio de cada meio de pagamento?”, levada para vendas por forma de pagamento. O total de decisões certas ficou em 99 nas configurações A e B. A camada cobre só três intenções e atua apenas quando encontra uma expressão fixa; nas demais perguntas, vale a decisão do modelo. Por isso, seu efeito foi pequeno e de sinal misto.

O F1 baixo no reconhecimento de entidades (0,343) reúne falhas do modelo e diferenças de convenção de anotação. O modelo atribui uma única etiqueta a cada palavra, mas o gabarito marcou 21 anos ao mesmo tempo como PERIODO e como NUMERO. Essas 21 marcações de NUMERO não podiam ser acertadas, o que explica boa parte da revocação de 0,054 nesse tipo. Sem elas, a revocação total passaria de 0,311 para 0,378, e o F1, de 0,343 para 0,379. Em PERIODO, das 64 marcações, 27 coincidiram exatamente, 29 não foram marcadas e 8 diferiram só na fronteira do trecho, como “durante o ano” e “o ano”. O efeito sobre as respostas foi pequeno, porque o período é resolvido pelas regras do adaptador (seção 5.9). Nas respostas com a intenção certa, o período foi convertido corretamente em 69 de 76 perguntas na configuração A (Tabela 16).

> **[Parágrafo opcional. Só incluir se Amanda e Ilana confirmarem a leitura dos rótulos citados.]**
> A análise também encontrou rótulos que merecem nova conferência. Em 9 perguntas, o gabarito combina uma intenção que divide o total por uma dimensão com um filtro nessa mesma dimensão. Um exemplo é “Quanto faturei no pix?”, rotulada como vendas por forma de pagamento com filtro de pix, embora o manual classifique “quanto entrou no boleto” como total de vendas. O gabarito não foi alterado, porque foi congelado antes da execução. Nenhuma configuração decidiu corretamente essas 9 perguntas. Por isso, a revisão desses rótulos tenderia a mudar pouco a comparação entre elas, mas os valores absolutos podem estar ligeiramente subestimados.

Em conjunto, os resultados respondem à pergunta de pesquisa de forma qualificada. A combinação das intervenções não aumentou o F1 macro, porque o detector converteu acertos de intenção em recusas. A precisão macro subiu de 0,693 para 0,797, e a revocação macro caiu de 0,670 para 0,540. Esse indicador dá o mesmo peso a cada classe, e a classe fora do escopo é uma entre 13. Por isso, ele registra mais a perda de cobertura nas doze intenções do que o ganho na recusa. O acerto global das decisões, que dá o mesmo peso a cada pergunta, mostra o outro lado: o agente passou a responder menos ao que não devia. Os dois indicadores não se contradizem. Eles descrevem a troca entre segurança e cobertura. Em um sistema que calcula valores de vendas, uma resposta indevida pode ser mais grave do que uma recusa, porque o usuário recebe um número correto para outra pergunta. A escolha entre as configurações depende do custo atribuído a cada tipo de erro, que este trabalho não mediu.

A análise indica onde melhorar sem mudar a arquitetura. O detector pode ser treinado com exemplos válidos e fora do escopo escritos pelo mesmo tipo de autor, e seu corte pode ser ajustado em dados independentes. A regra que trata “na loja” como canal também precisa ser revista. A análise também delimita a validade do experimento. A amostra ficou abaixo do planejado, com 212 textos de 24 pessoas, 18 deles sem pergunta, contra 300 perguntas de 30 pessoas, e com 3 a 23 exemplos por intenção. O kappa na decisão esperada foi de 0,44, a base é sintética, e a descrição da loja no formulário influenciou o vocabulário das perguntas. As análises desta seção foram feitas depois de conhecidos os resultados. Elas servem para explicar os resultados e orientar trabalhos futuros, não para testar novas hipóteses.

---

## Parte 2. Ajustes em outras partes do TC

### 2.0 As 18 respostas de uma palavra (obrigatório)

O gabarito tem 18 textos que não são perguntas: “Não” (7), “Sim” (5), “Certo” (5) e “Nao” (1). Eles vêm de P07 (3), P11 (5) e P15 (10 de 10). Todos estão rotulados como fora do escopo, e as quatro configurações os recusam. Hoje o TC não menciona isso. Como `dados/perguntas.jsonl` é público, a banca pode ver “Certo” repetido cinco vezes como “pergunta”. O texto da Parte 1 já traz a análise sem esses 18 textos: as conclusões se mantêm, mas a revocação de fora do escopo da configuração A cai de 0,654 para 0,471. Faça os ajustes abaixo. O gabarito congelado não muda.

- **4.13.1.** Depois de “Campos vazios não foram considerados perguntas.”, acrescente:
  > Textos de uma palavra só, como “Sim”, “Não” e “Certo”, não estavam vazios e foram mantidos. Os 18 textos desse tipo, de 3 participantes, foram rotulados como pedidos a recusar. A seção 5.10.6 apresenta os resultados sem eles.
- **4.13.1.** Troque “Cada participante contribuiu com 4 a 10 perguntas.” por “Cada participante contribuiu com 4 a 10 textos.”
- **5.10.1.** Depois de “…sendo 133 de alguma das doze intenções e 52 fora do escopo.”, acrescente:
  > Entre as 52 fora do escopo, 18 são respostas de uma palavra, sem pergunta (seção 5.10.6).
- **5.10.2.** Troque “das 52 perguntas fora do escopo, 34 foram recusadas e 18 foram atribuídas a alguma intenção.” por:
  > das 52 perguntas fora do escopo, 34 foram recusadas, entre elas as 18 respostas de uma palavra, e 18 foram atribuídas a alguma intenção.
- **Capítulo 6, parágrafo das limitações.** Depois de “…e as conclusões valem para o domínio e as perguntas avaliadas.”, acrescente:
  > Além disso, 18 dos 208 textos avaliados são respostas de uma palavra, sem pergunta, que elevam os valores absolutos da classe fora do escopo, mas não mudam a conclusão da comparação entre as configurações (seção 5.10.6).

### 2.1 Seção 4.13.4: declarar a regra de pontuação (obrigatório)

O único resultado com intervalo inteiramente acima de zero depende dessa regra, e hoje ela não aparece no texto. No fim do segundo parágrafo da 4.13.4, depois de “Um pedido de confirmação com opções sem relação com a pergunta é registrado como erro.”, acrescente:

> Nas perguntas ambíguas ou incompletas, o pedido de reformulação também conta como decisão adequada, pois o sistema não responde com uma interpretação errada; responder diretamente conta como erro.

### 2.2 Declaração de uso de IA (obrigatório, se esta redação for usada)

Hoje o texto diz que a 5.10.6 “foi redigida pelos autores”. Se o texto da Parte 1 for usado, essa frase fica falsa.

Troque:

> A análise das falhas (seção 5.10.6) foi redigida pelos autores a partir de levantamentos sobre os dados do experimento feitos com apoio de IA [PENDENTE: confirmar quando a seção estiver pronta].

por:

> A análise das falhas (seção 5.10.6) foi redigida com apoio de IA a partir de levantamentos sobre os dados do experimento, também programados com apoio de IA (experimento/analise_falhas.py), e foi revisada e ajustada pelos autores.

No Quadro 16, linha “Capítulo 6 – Conclusão; seção 5.10.6 – Análise das falhas”, coluna “Finalidade específica”, troque o texto por:

> Redação inicial da conclusão, da resposta à pergunta de pesquisa e da análise das falhas; programação dos levantamentos que sustentam a análise.

Ainda na declaração, preencha os dois `[PENDENTE]` restantes: o período de uso do Claude (“de 07/10/2026 a [data da entrega]”) e a data no fim.

### 2.3 Resumo, abstract e conclusão (recomendado)

O ganho no acerto das decisões não veio só dos pedidos fora do escopo: 6 dos 25 ganhos foram perguntas ambíguas ou incompletas.

- **Resumo.** Troque “ao recusar mais pedidos fora do escopo” por “ao recusar mais pedidos fora do escopo e perguntas ambíguas ou incompletas”.
- **Abstract.** Troque “by refusing more out-of-scope requests” por “by refusing more out-of-scope requests and ambiguous or incomplete questions”.
- **Resumo**, por transparência, já que as avaliadoras são autoras. Troque “rotuladas, cada uma, por dois avaliadores independentes” por “rotuladas, cada uma, por duas integrantes da equipe, de forma independente”.
- **Abstract.** Troque “each labelled by two independent annotators” por “each labelled independently by two team members”.
- **Capítulo 6, 2º parágrafo.** Depois de “com intervalo inteiramente acima de zero,” acrescente: “resultado que depende de contar como adequado o pedido de reformulação em perguntas ambíguas ou incompletas (seção 5.10.6),”.

### 2.4 Seção 4.13.3 (recomendado)

**Data do detector.** Em “O detector de pedidos fora do escopo, os sinônimos e os limiares estavam fixados desde 16 de dezembro de 2026, antes do encerramento da coleta, e não foram alterados depois”, troque “antes do encerramento da coleta” por “antes do primeiro envio do formulário”. A frase fica mais forte e continua verdadeira: os pesos foram gravados no commit dffbe44, às 12h49 de 16/12, e o primeiro envio foi às 14h11. O SHA-256 do arquivo (036511fd…) é o mesmo no commit e na execução.

**Referência e produção.** Depois de “O limiar e o filtro já existiam antes das intervenções e, por isso, integram a referência.”, acrescente:

> A lógica da versão hoje em produção corresponde à configuração B, que já usa os sinônimos, embora com os pesos 1.2.0.

### 2.5 “H1” sem definição (recomendado)

A 5.10.3 fala em “a hipótese H1”, mas o termo “H1” não aparece antes no texto. Na Introdução, troque “A hipótese é que a combinação…” por “A hipótese deste trabalho (H1) é que a combinação…”.

### 2.6 Adjetivos do kappa na conclusão (recomendado)

“Substancial” e “moderada” vêm da escala de Landis e Koch (1977), que não está nas referências. Há duas opções.

- **Mais simples.** Troque “foi substancial na classe (kappa de 0,70) e moderada na decisão esperada (0,44)” por “foi maior na classe (kappa de 0,70) do que na decisão esperada (0,44)”.
- **Mantendo os adjetivos.** Cite “segundo a escala de Landis e Koch (1977)” e inclua a referência, depois de conferi-la na fonte: LANDIS, J. Richard; KOCH, Gary G. The measurement of observer agreement for categorical data. *Biometrics*, v. 33, n. 1, p. 159-174, 1977. DOI: https://doi.org/10.2307/2529310.

### 2.7 Depois de colar

- Atualize o sumário e as listas de tabelas e figuras.
- Confira se a folha de rosto e a ficha catalográfica (“153 f.”) batem com o número final de folhas.
