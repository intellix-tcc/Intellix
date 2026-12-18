# Riscos de reprovação: auditoria de 17/12/2026

Escopo: o Google Doc “TCC entrega final 19/12”, lido em 17/12, e o ramo `experimento-abcd` (commit 563be5b). Cada item diz onde está o problema, como foi conferido e o que fazer. Os textos de substituição estão em `docs/tc_5106_analise_falhas.md`, Parte 2.

**Situação em 18/12:**

- C1 a C4 e I2 a I7 foram aplicados no documento em 17/12.
- I1 e I9 foram resolvidos em 18/12.
- O que ainda depende do grupo está em `docs/checklist_orientacoes_17_12.md`, na lista de prioridades.

O que foi conferido e está correto:

- Todos os números das Tabelas 10 a 18 batem com `resultados.md` e `comparacao.json`.
- O bootstrap da Tabela 13 foi recalculado de forma independente e dá os mesmos intervalos.
- Os SHA-256 do gabarito, das perguntas, do detector e do SQL batem com os arquivos.
- SQL, filtros, refino, fallbacks e `main.py` não mudaram em relação à `main`.
- O detector foi gravado uma vez só (commit dffbe44, 16/12 12h49), antes do primeiro envio (14h11), e não mudou até a execução.
- O programa de avaliação também não mudou desde então.
- A margem de erro (6,7 e 7,9 pontos), as contagens da coleta (26 envios, 24 mantidos, 4 a 10 textos por pessoa, 6 a 8 por situação) e a auditoria de coincidências conferem.
- A conclusão (cap. 6) cita fatos que agora estão demonstrados na 5.10.6: “loja” e “clientes” com peso a favor de fora do escopo e a convenção de NUMERO.
- O resumo tem 265 palavras, e o abstract, 253, dentro do limite da ABNT.

---

## Críticos: resolver antes da entrega

| # | Onde | Problema | Como foi conferido | O que fazer |
|---|---|---|---|---|
| C1 | 5.10.6 | A seção está vazia (`[PENDENTE]`), mas a conclusão e o 5º objetivo específico (“Analisar as falhas por categoria…”) dependem dela. Uma conclusão sem a análise que a sustenta é o ponto mais fácil de a banca atacar. | Leitura do documento | Colar a Parte 1 de `tc_5106_analise_falhas.md`. |
| C2 | Gabarito; 4.13.1; 5.10.1; 5.10.2 | 18 dos 52 “pedidos fora do escopo” são respostas de uma palavra: “Não”, “Sim”, “Certo”. P15 escreveu só isso (10 de 10). O repositório é público. Esses textos inflam a classe fora do escopo: sem eles, a revocação de A cai de 0,654 para 0,471. | `analise_falhas.md`, seção 13 | Declarar e mostrar a análise sem eles (Parte 2, item 2.0). Sem eles, as conclusões se mantêm: H1 inconclusiva (−0,061; IC −0,141 a 0,020) e ganho de D nas decisões (+8,4 pontos; IC 2,0 a 14,9). Não mexer no gabarito congelado. |
| C3 | 4.13.4 | O único resultado com intervalo acima de zero (acerto das decisões, +7,7 pontos) depende de uma regra que o texto não declara. Pela regra, recusar uma pergunta ambígua ou incompleta conta como acerto. Contando como erro, a diferença cai para +4,3 pontos (IC −2,4 a 10,4). A regra está no código desde antes da coleta, então é legítima, mas precisa estar escrita. | `analise_falhas.md`, seção 2; `avaliar_abcd.py`, função `pontuar`, sem mudança desde dffbe44 | Itens 2.1 e 2.3 da Parte 2. |
| C4 | Declaração de IA | Ela diz que a 5.10.6 “foi redigida pelos autores”. Se o texto proposto for usado, a frase fica falsa. Ainda há três `[PENDENTE]`: a 5.10.6, o período de uso e a data. | Leitura do documento | Item 2.2 da Parte 2. Os commits dffbe44, 0294e36, f89955d e a991ccd têm a ferramenta de IA como autora no histórico público. A declaração já cobre a programação de scripts com IA, então não há contradição. Não reescrever o histórico. |

## Importantes: a banca pode perguntar

| # | Onde | Problema | O que fazer |
|---|---|---|---|
| I1 | 4.13.3 | Os F1 de 0,849, 0,837 e 0,865 da comparação dos detectores não têm arquivo de saída no repositório. O valor 0,849 (texto) foi reproduzido e está em `analise_falhas.md`, seção 12, com precisão de 0,898, revocação de 0,805 e recusa indevida de 0,202. Os outros dois precisam do PyTorch. | **Resolvido em 18/12.** A saída foi gerada (`experimento/saida/comparacao_detectores.txt`), com os três F1 iguais aos do texto. A 4.13.3 cita o arquivo. |
| I2 | `experimento/EVIDENCIAS.md` e `README.md` | O roteiro dizia “ajuste final depois do congelamento”, e o README fala em “ensaio” que o passo 6 grava de novo. Quem lê entende que o detector foi reajustado depois do congelamento. Na verdade, o arquivo nunca mudou. | Corrigido neste ramo: a linha do detector agora diz que os pesos são de 16/12, com o mesmo SHA-256 no commit e na execução. |
| I3 | 4.13.3 | A frase “fixados desde 16/12, antes do encerramento da coleta” é mais fraca do que os fatos. | Trocar por “antes do primeiro envio do formulário” (item 2.4). |
| I4 | 4.13.3 | A referência A não é a versão em produção: a produção usa os sinônimos, ou seja, corresponde a B. A banca pode perguntar por que a referência não é o sistema publicado. | Uma frase (item 2.4). |
| I5 | Resumo e abstract | O texto “rotuladas por dois avaliadores independentes” sugere avaliadores externos. As avaliadoras são autoras do TC. | Troca no item 2.3. |
| I6 | 5.10.3 | “H1” aparece sem ter sido definida. | Item 2.5. |
| I7 | Cap. 6 | “Substancial” e “moderada” para o kappa não têm fonte. | Item 2.6. |
| I8 | Gabarito (só para as avaliadoras) | Há rótulos em tensão com o próprio manual. São 9 casos de intenção por dimensão com filtro na mesma dimensão (T011, T012, T017, T050, T054, T082, T089, T122, T171), como “Quanto faturei no pix?” como vendas por pagamento, quando o manual diz “quanto entrou no boleto = total de vendas”. Também T010 e T058 (“quantidade de produtos vendidos”), que o manual classificaria como unidades vendidas. Nenhuma configuração acerta os 9 primeiros. | Não mudar o gabarito, que está congelado. Amanda e Ilana decidem se entra o parágrafo opcional da 5.10.6. A IA não rotula. |
| I9 | 4.13.2 | Não consegui reproduzir as “74 perguntas a responder que não mencionavam período”. Pelo gabarito, sem trecho PERIODO ou DATA, são 89, e 82 delas com o ano corrente. | **Resolvido em 18/12.** O número foi retirado da 4.13.2, e a regra continua descrita. |

## Menores: revisão final

| # | Onde | O que fazer |
|---|---|---|
| M1 | Sumário e listas | Atualizar no Google Docs. A API não faz isso. |
| M2 | Ficha catalográfica | Conferir “153 f.” com o número final de folhas. |
| M3 | E-mail de entrega | Conferir as permissões da pasta do OneDrive (pendência do Erik no status). |
| M4 | `experimento/saida/textos_tc.md` | Conferido em 18/12. O arquivo diz no topo que foi gerado por script, com blocos para colar. Não é preciso mudar. |

---

## Arquivos novos neste ramo (`experimento-analise-falhas`)

- `experimento/analise_falhas.py`: recalcula todos os números da 5.10.6 a partir dos arquivos versionados. Não usa banco de dados.
- `experimento/saida/analise_falhas.md`: a saída. Duas execuções dão o mesmo arquivo.
- `docs/tc_5106_analise_falhas.md`: o texto da 5.10.6 e os ajustes em outras seções.
- Este arquivo.

Os pull requests já estão abertos. Façam o merge nesta ordem:

1. [#61](https://github.com/intellix-tcc/Intellix/pull/61): este ramo → `experimento-abcd`.
2. [#60](https://github.com/intellix-tcc/Intellix/pull/60): `experimento-abcd` → `main`.

Nada foi enviado diretamente para a `main`.
