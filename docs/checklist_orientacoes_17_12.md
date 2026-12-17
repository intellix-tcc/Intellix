# Orientações da professora: o que está feito e o que falta

Situação em 17/12/2026, à noite. Cada ponto do PDF “Intellix — Adequação do TC científico” foi conferido contra:

- o Google Doc “TCC entrega final 19/12”, lido depois das edições de hoje;
- o repositório `intellix-tcc/Intellix`, nas ramificações `main`, `experimento-abcd` e `experimento-analise-falhas`.

Legenda:

- ✅ atendido, com a seção do TC ou o arquivo que comprova;
- ⚠️ atendido em parte, ou atendido com um ponto que a banca pode questionar;
- ❌ falta;
- ⏳ etapa de entrega, que ainda não chegou.

## Placar

| Status | Pontos |
|---|---:|
| ✅ Atendido | 43 |
| ⚠️ Em parte | 7 |
| ❌ Falta | 3 |
| ⏳ Entrega | 3 |
| **Total** | **56** |

## O que falta, por ordem de prioridade

1. **❌ Evidências fora do endereço que a banca vai abrir.**
   - Os Apêndices C e E mandam a banca para `https://github.com/intellix-tcc/Intellix`. Esse link abre a `main`.
   - A `main` não tem a pasta `experimento/` nem o código do detector (`detector_escopo.py` e `detector_escopo.json`). Tudo isso está só na `experimento-abcd`.
   - O programa citado na 5.10.6 (`experimento/analise_falhas.py`) está só na `experimento-analise-falhas`.
   - O que fazer: levar a `experimento-analise-falhas` para a `experimento-abcd` e a `experimento-abcd` para a `main`, por pull request. Se não der tempo, citar no TC e no e-mail o link da ramificação: `https://github.com/intellix-tcc/Intellix/tree/experimento-abcd`.
2. **⚠️ Conclusão sem a situação da meta de 80% e da validação em campo.** O PDF pede as duas coisas na conclusão (item 5, “Conclusão”, e item 6, “Conclusão”). Texto sugerido no item 5d abaixo.
3. **⚠️ Revisão humana da 5.10.6.** O texto entrou hoje, redigido com apoio de IA. A declaração de IA afirma que ele “foi revisada e ajustada pelos autores”. Isso precisa ser verdade antes do envio.
4. **❌ Formatação final.**
   - Atualizar o sumário: ele ainda mostra a 5.10 na página 114 e o capítulo 6 na 116, mas a Tabela 18 já está na 123.
   - Atualizar as listas de figuras, quadros e tabelas.
   - Conferir “153 f.” na ficha catalográfica. A lista de quadros já põe o Quadro 16 na página 155.
   - Preencher as duas datas `[PENDENTE]` da declaração de IA.
5. **⚠️ Evidência dos detectores.** Os F1 de 0,837 e 0,865 citados na 4.13.3 não têm arquivo de saída no repositório. O Erik roda `comparar_detectores.py` e grava a saída em `experimento/saida/`.
6. **⚠️ “74 perguntas sem período” (4.13.2).** O número não sai do gabarito congelado. Pelo gabarito, as perguntas a responder sem trecho de período são 85, e 78 delas usam o ano corrente. Quem calculou o 74 confere o critério ou corrige o número.
7. **⏳ Envio.** E-mail aos dois endereços da orientação, com o PDF, o link do repositório (ver item 1), o link da pasta restrita e os nomes dos integrantes, até 23h59 de 19/12.
8. **⚠️ Ajustes opcionais, de uma frase cada:**
   - ablação da cabeça de entidades (2.2e);
   - resultado do SHA-256 do SQL nas quatro configurações (6j);
   - citação do método bootstrap (6b);
   - agradecimentos (4a).

---

## Prazo e envio

- ⏳ **Ea. Entrega até 23h59 de 19/12/2026.**
  - Por quê: ainda não foi enviada.
  - O que fazer: enviar com folga, depois dos itens 1 a 6 da lista de prioridades.
- ⏳ **Eb. Enviar aos dois e-mails da orientação.**
  - Por quê: ainda não foi enviado.
- ⏳ **Ec. Identificar o projeto e os integrantes no e-mail, com anexos ou links das evidências.**
  - Por quê: ainda não foi enviado.
  - Atenção: o link do repositório precisa abrir uma ramificação que tenha a pasta `experimento/` (item 1 das prioridades).
  - A pasta restrita do OneDrive também vai no e-mail. Antes disso, o Erik troca os integrantes de editor para “Can view”.
  - Para o corpo do e-mail, este arquivo pode virar o “quadro de atendimento às orientações” sugerido no status.

## 1. Reenquadramento do trabalho

- ✅ **1a. Usar o Intellix como objeto de um estudo experimental, com pergunta, protocolo reprodutível, execução, discussão e limitações.**
  - Onde: capítulo 1, seção 4.13, seção 5.10 e capítulo 6.
  - Por quê: o trabalho tem pergunta, protocolo, execução das quatro configurações, análise das falhas (5.10.6, colada hoje) e limitações no capítulo 6.
- ✅ **1b. Manter a descrição da arquitetura e das funcionalidades.**
  - Onde: seções 4.5 a 4.10 e 5.1 a 5.4.
  - Por quê: requisitos, modelagem, modelo de NLU, arquitetura, banco, segurança e telas continuam no texto.
- ✅ **1c. Título sugerido.**
  - Onde: capa, folha de rosto, ficha catalográfica e declaração de IA.
  - Por quê: o título é exatamente o sugerido.
- ✅ **1d. Pergunta de pesquisa.**
  - Onde: Introdução, 7º parágrafo.
  - Por quê: o texto é igual ao do PDF.
- ✅ **1e. Hipótese.**
  - Onde: Introdução (“A hipótese deste trabalho (H1)…”) e critério de decisão na 4.13.5.
  - Por quê: a hipótese é a do PDF. O critério (intervalo acima de zero) foi fixado antes da execução. O nome “H1” foi definido hoje, porque a 5.10.3 já o usava.
- ✅ **1f. Trabalhos Correlatos no lugar do benchmark.**
  - Onde: seção 3.10, com os Quadros 1 e 2.
  - Por quê: são oito estudos acadêmicos em três linhas. A palavra “benchmarks” só aparece uma vez, na 3.4, no sentido de conjuntos de avaliação da literatura.
- ✅ **1g. Objetivo geral.**
  - Onde: 2.1.
  - Por quê: o texto é o do PDF, com “em um agente de análise de vendas”.
- ✅ **1h. Objetivos específicos: conjunto de teste, comparação, medição por classe, ponta a ponta e análise das falhas.**
  - Onde: 2.2.
  - Por quê: são os cinco pedidos, na mesma ordem. O 5º agora tem a seção que o sustenta (5.10.6).

## 2.1 Conjunto de teste e gabarito

- ✅ **2.1a. Perguntas de pessoas externas, sem apresentar moldes de treinamento.**
  - Onde: 4.13.1 e Apêndice F.
  - Por quê: o formulário não mostrou exemplos nem moldes, só a descrição da loja. Os envios de quem marcou “faz parte da equipe” foram excluídos.
- ✅ **2.1b. Coleta por formulário, com aceite do termo na primeira página.**
  - Onde: 4.13.1 e Apêndice F.
  - Arquivos: `experimento/criar_formulario_intellix.gs` e SHA-256 do arquivo original em `preparacao.md`.
  - Por quê: Google Forms, com TCLE e declaração de 18 anos na primeira página. O formulário registrou data, hora e e-mail.
- ✅ **2.1c. Incluir respondíveis, fora do escopo, ambíguas e incompletas.**
  - Onde: Tabela 10 (126, 52, 17 e 13).
  - Por quê: as quatro categorias estão na amostra. Das 52 fora do escopo, 18 são respostas de uma palavra (“Sim”, “Não”, “Certo”). Isso foi declarado hoje na 4.13.1, 5.10.1, 5.10.2 e 5.10.6 e no capítulo 6, com os resultados sem elas.
- ✅ **2.1d. Justificar o tamanho da amostra pela precisão, pela cobertura das 12 intenções e pela concentração por autor.**
  - Onde: último parágrafo da 4.13.1.
  - Por quê: o texto dá a margem de erro (6,7 pontos, ou 7,9 com a correlação entre perguntas do mesmo autor), de 6 a 8 perguntas por situação e 8,8 perguntas por autor. A amostra ficou abaixo do planejado (212 de 300). Isso foi declarado na 4.13.1, na 5.10.6 e no capítulo 6.
- ✅ **2.1e. Resultados da amostra natural e da de cobertura planejada.**
  - Onde: Tabela 14 e 5.10.3.
  - Por quê: as quatro configurações aparecem separadas por amostra.
- ✅ **2.1f. Usar as 148 perguntas só para planejamento e diagnóstico e reservar outro conjunto para a confirmação.**
  - Onde: 4.13.2 e 4.13.3.
  - Por quê: as 148 foram usadas no desenvolvimento do detector. O teste é uma coleta nova, de 16/12.
- ✅ **2.1g. Congelar o teste antes de ajustar regras, limiares ou sinônimos.**
  - Onde: 4.13.2.
  - Arquivo: `experimento/dados/CONGELADO.json`.
  - Por quê: o gabarito foi congelado em 17/12, às 18h19, antes da execução das 18h36. Detector, sinônimos e limiares estavam fixos desde 16/12, antes do primeiro envio do formulário (14h11). Conferi no histórico: os pesos do detector foram gravados uma vez, às 12h49 de 16/12, e o programa de avaliação não mudou depois disso.
- ✅ **2.1h. Auditar coincidências entre treino, desenvolvimento e teste, com critério e quantidade.**
  - Onde: 4.13.2.
  - Arquivo: `experimento/saida/auditoria_coincidencias.md`.
  - Por quê: o critério compara sem acento, maiúscula e pontuação. Houve 1 coincidência com o treino e 4 com o desenvolvimento, e 4 perguntas foram excluídas.
- ✅ **2.1i. Identificar o modelo testado (o 1.2.1 limpo, e não o 1.2.0 publicado).**
  - Onde: 4.13.2, abertura da 5.10, 4.13.3 e 5.9.
  - Por quê:
    - o texto diz que o modelo avaliado é o 1.2.1;
    - a 4.13.3 agora diz que a produção corresponde à configuração B com os pesos 1.2.0;
    - a 5.9 documenta a sobreposição do 1.2.0 (9 frases) e a limpeza do 1.2.1.
- ⚠️ **2.1j. Gabarito com ação, intenção, entidades, filtros, período e valor, este conferido fora do SQL do sistema.**
  - Onde: 4.13.2.
  - Arquivos: `experimento/dados/gabarito.jsonl` e `scripts/gabarito_numerico.py`, que recalcula os valores em Python, sem SQL, a partir da mesma base com semente 42.
  - Por que está atendido: todos os campos estão no gabarito, e o valor vem de um procedimento independente.
  - Por que é só em parte: a 4.13.2 diz “Nas 74 perguntas a responder que não mencionavam período”, e esse número não sai do gabarito. Pelo gabarito, são 85 perguntas a responder sem trecho de período, e 78 delas com o ano corrente.
  - O que fazer: quem calculou o 74 confere o critério ou corrige o número.
- ✅ **2.1k. Dois avaliadores independentes, concordância antes do consenso e registro das divergências.**
  - Onde: 4.13.2, 5.10.1 e Tabela 11.
  - Arquivos: `rotulos_Amanda.xlsx`, `rotulos_Ilana.xlsx`, `consenso.xlsx` e `concordancia.md`.
  - Por quê: Amanda e Ilana rotularam sem ver o autor nem a situação. O kappa foi de 0,70 na classe e de 0,44 na decisão. As 211 perguntas com alguma divergência foram decididas no consenso.
  - Hoje o resumo e o abstract passaram a dizer que elas são da equipe.

## 2.2 Configurações a comparar

- ✅ **2.2a. Configurações A, B, C e D.**
  - Onde: 4.13.3.
  - Por quê: são as quatro, definidas como no PDF.
- ✅ **2.2b. Mesmas perguntas, base, SQL e critérios.**
  - Onde: 4.13.3 e 4.13.5.
  - Arquivo: `resultados.md` (SHA-256 das consultas `bf9a2011…`, igual nas quatro).
  - Por quê: só as intervenções variam.
- ✅ **2.2c. Registrar versões de código, pesos, sementes, limiares e parâmetros.**
  - Onde: 4.13.5.
  - Arquivo: `experimento/saida/resultados.md`, com pesos 1.2.1 e seu SHA-256, detector com SHA-256 e corte de 0,5, limiar de 0,70, semente 42, Python 3.12, PyTorch 2.4.1 e PostgreSQL 16.
  - Por quê: está tudo registrado.
  - Atenção: só na `experimento-abcd` (item 1 das prioridades).
- ✅ **2.2d. Rodada assistida separada, com o número de interações.**
  - Onde: último parágrafo da 5.10.5.
  - Por quê: A fez 12 pedidos de confirmação e D fez 9, com uma interação cada. Os resultados aparecem à parte das Tabelas 17 e 18.
  - Opcional: escrever “uma interação por pergunta” com todas as letras.
- ⚠️ **2.2e. (Opcional) Ablação da cabeça de entidades: separar o efeito na extração, na sugestão de entidades e no valor depois da confirmação.**
  - Onde: 5.9.
  - Por que é só em parte: a 5.9 mede o efeito no valor (7 de 24 com e sem a cabeça) e no acerto conjunto. Não separa a extração da sugestão. A sugestão de entidades nem existia na versão avaliada, e a ablação não faz parte do experimento A a D.
  - O que fazer, se quiserem fechar o ponto: uma frase na 5.9 dizendo que a ablação mediu só o valor devolvido, e que o efeito na sugestão não foi medido porque a sugestão veio depois.

## 3. Métricas obrigatórias e critérios de acerto

- ✅ **3a. Precisão, revocação e F1, com o que conta como positivo e o número de exemplos por classe.**
  - Onde: 4.13.4 e Tabela 12 (coluna “Exemplos”).
  - Por quê: as definições e o positivo de cada classe estão no texto.
- ✅ **3b. Intenções: por classe (12 mais fora do escopo), matriz de confusão e F1 macro como indicador principal.**
  - Onde: Tabela 12 e Figuras 25 e 26.
  - Por quê: as configurações A e D aparecem no texto. B e C ficam em `resultados.md`, o que o texto avisa.
- ✅ **3c. Entidades por tipo, com trecho exato e tipo correto, e conversão no parâmetro certo.**
  - Onde: 4.13.4, Tabela 15 e Tabela 16.
  - Por quê: a 5.10.6 explica o NUMERO baixo, com 21 anos marcados também como PERIODO.
- ✅ **3d. Fora do escopo como classe positiva, com F1 e erros de recusa e de resposta indevida.**
  - Onde: 4.13.4, 5.10.2, Tabelas 13 e 18 e 5.10.6.
  - Por quê: os dois tipos de erro estão contados.
- ✅ **3e. Ponta a ponta: precisão como corretas sobre emitidas, revocação como corretas sobre respondíveis, F1 e acerto global com denominadores.**
  - Onde: 4.13.4, Tabela 17, Tabela 13, Tabela 14 e o texto (“115 das 208”).
  - Por quê: os denominadores estão explícitos.
- ✅ **3f. Acerto pela intenção, filtros, período e valor. Contar à parte corretas, recusas adequadas, esclarecimentos pertinentes e erros. Confirmação sem relação conta como erro.**
  - Onde: 4.13.4 e Tabela 18.
  - Por quê: a regra de contar o pedido de reformulação em perguntas ambíguas como acerto agora está escrita na 4.13.4.

## 3.1 Interpretação dos resultados

- ✅ **3.1a. Diferenças com intervalo de confiança, pareamento preservado e várias perguntas por autor.**
  - Onde: 4.13.5, Tabela 13 e Figura 27.
  - Por quê: o bootstrap pareado sorteia autores, com 10.000 repetições.
- ✅ **3.1b. Análise das falhas por categoria e evidências que sustentam a hipótese ou a deixam inconclusiva.**
  - Onde: 5.10.6, colada hoje, e capítulo 6.
  - Por quê: a 5.10.6 trata das 18 respostas de uma palavra, da troca de erros entre A e D, da regra de pontuação, do custo do detector, da origem misturada com o rótulo, da palavra “loja”, dos pedidos fora do escopo, das ambíguas, das falhas do modelo, dos sinônimos e das entidades.
  - Atenção: os autores precisam revisar o texto (item 3 das prioridades).
- ✅ **3.1c. Separar os 88% de regressão dos 43% e 51% e usar a comparação controlada para o efeito.**
  - Onde: Introdução, abertura do capítulo 5, 5.8 e 5.9.
  - Por quê: o texto diz que são amostras e versões diferentes, e o efeito vem só da 5.10.
- ✅ **3.1d. Se mantiverem a meta de 80%, dizer a métrica e a população.**
  - Onde: Quadro 12 (“A meta vale para esse repertório, e não para perguntas livres”) e 5.9.
  - Por quê: a meta ficou presa à bateria de regressão.
  - Atenção: a conclusão ainda não diz a situação da meta (item 5d).

## 4. Validação com o público-alvo

- ✅ **4a. Tirar do trabalho a possibilidade de validação em campo e limitar as conclusões ao que foi avaliado.**
  - Onde: o documento inteiro.
  - Por quê:
    - não há “validação com gestores”, “estudo de campo” nem “teste com usuários” no texto;
    - os trabalhos futuros do capítulo 6 são só técnicos;
    - a delimitação, no fim da Introdução, restringe as conclusões às perguntas, à base e às versões avaliadas.
  - Opcional: os Agradecimentos citam “profissionais que discutiram conosco as necessidades de gestão de pequenos negócios, contribuindo para o desenho da solução”. Não é validação, mas pode ser lido como contato com o público-alvo. Se quiserem eliminar o risco, tirem essa frase.

## 5. Entregáveis da versão revisada

- ✅ **5a. Introdução e objetivos: pergunta, hipótese, objetivos e delimitação.**
  - Onde: capítulos 1 e 2.
  - Por quê: a delimitação é o último parágrafo da Introdução.
- ✅ **5b. Metodologia: amostra, critérios de inclusão, manual, gabarito, auditoria, configurações, ambiente, protocolo e regras de pontuação.**
  - Onde: 4.13.1 a 4.13.5 e Apêndice F.
  - Por quê:
    - inclusão: 18 anos, aceite do termo e quem não é da equipe;
    - exclusão: campos vazios e coincidências;
    - ambiente: Python, PyTorch e PostgreSQL com versões;
    - regras de pontuação completas desde hoje.
- ✅ **5c. Resultados e discussão: precisão, revocação, F1, suporte, matrizes, comparação, intervalos, ponta a ponta e análise de erros.**
  - Onde: 5.10.1 a 5.10.6.
  - Por quê: estão todos.
- ⚠️ **5d. Conclusão: resposta à pergunta, limites da generalização e situação da meta de desempenho e da validação em campo.**
  - Onde: capítulo 6.
  - O que está lá: a resposta à pergunta (2º parágrafo), os objetivos (4º) e os limites (5º).
  - O que falta: a meta de 80% e a validação em campo. O plano de 16/12 previa uma frase para cada uma.
  - Texto sugerido, para o fim do 5º parágrafo. Todos os números estão no TC:
    > A meta de 80% de acerto funcional, definida para o repertório de cem perguntas usado nas correções, foi atingida nesse repertório (88%), mas não mede a generalização. Nas perguntas inéditas do experimento, a medida mais próxima, o acerto global das decisões, foi de 47,6% na configuração A e de 55,3% na D. O trabalho não incluiu validação com usuários, e as conclusões valem para a avaliação técnica aqui descrita.
- ❌ **5e. Apêndices e evidências suficientes para reproduzir os indicadores, com as condições de conferência se houver restrição.**
  - Onde: Apêndices C e E e a pasta `experimento/` do repositório.
  - O que está pronto:
    - o conteúdo existe: versões, scripts, registros por pergunta, gabarito, saídas e `EVIDENCIAS.md`;
    - a restrição (arquivo com e-mails) está documentada no Apêndice C, com pasta restrita para a banca.
  - Por que está marcado como falta: o link do TC abre a `main`, que não tem nada disso. Ver o item 1 das prioridades. Também faltam a saída da comparação dos detectores (item 5 das prioridades) e o `analise_falhas.py` na ramificação que a banca vai ver.

## 6. Avaliação final (critérios da banca)

- ✅ **6a. Enquadramento científico.**
  - Por quê: ver 1c a 1h.
- ⚠️ **6b. Base conceitual: classificação de intenções, entidades, fora do escopo e escolha das métricas.**
  - Onde: 3.4, 3.9 e 3.10.
  - Por que está atendido: os quatro temas estão fundamentados, com Jurafsky e Martin, Larson et al., Goo et al., Cohen, e Artstein e Poesio.
  - Por que é só em parte: o bootstrap por autor, que sustenta toda a inferência, não tem citação. O intervalo de Wilson, usado na 5.9, também não.
  - O que fazer: citar uma fonte do bootstrap. Por exemplo, EFRON, Bradley; TIBSHIRANI, Robert J. *An introduction to the bootstrap*. New York: Chapman & Hall, 1993. Conferir na fonte antes de incluir.
- ✅ **6c. Amostra inédita.**
  - Por quê: ver 2.1a a 2.1e.
- ✅ **6d. Independência dos conjuntos.**
  - Por quê: ver 2.1f a 2.1i.
- ⚠️ **6e. Gabarito de referência.**
  - Por quê: ver 2.1j e 2.1k. O ponto em aberto é o número 74 da 4.13.2.
- ✅ **6f. Comparação experimental.**
  - Por quê: ver 2.2a e 2.2b.
- ❌ **6g. Reprodutibilidade, com acesso às evidências pela banca.**
  - Por quê: ver 5e. Tudo está registrado, mas não no endereço que o TC indica.
- ✅ **6h. Precisão, revocação e F1.**
  - Por quê: ver 3a a 3d.
- ✅ **6i. Validação ponta a ponta.**
  - Por quê: ver 3e e 3f.
- ⚠️ **6j. Interação e determinismo: resposta inicial separada da resposta após confirmação, com evidência de que o SQL e as regras foram preservados.**
  - Por que está atendido: a rodada assistida é separada (2.2d). O SHA-256 do arquivo de consultas é o mesmo nas quatro configurações (`resultados.md`). O teste `backend/tests/test_experimento_abcd.py` confere que as configurações diferem só nas duas chaves, a dos sinônimos e a do detector.
  - Por que é só em parte: a 4.13.5 diz que o SHA “é registrado”, mas a 5.10 não diz o resultado.
  - O que fazer: uma frase na abertura da 5.10: “O resumo SHA-256 do arquivo de consultas foi o mesmo nas quatro configurações.”
- ✅ **6k. Análise dos resultados: intervalos, falhas por categoria e 88% separado do teste inédito.**
  - Por quê: ver 3.1a a 3.1c.
- ⚠️ **6l. Conclusão: pergunta, hipótese, meta de generalização, objetivos e limitações.**
  - Por quê: falta a meta e a validação em campo. Ver 5d.
- ❌ **6m. Apresentação acadêmica: ABNT, seções, paginação, citações, referências, tabelas, figuras e revisão.**
  - O que está pronto: tabelas e figuras numeradas e com fonte, numeração de página no cabeçalho, referências em ABNT e resumo dentro do limite.
  - O que falta:
    - sumário e listas desatualizados;
    - “153 f.” na ficha;
    - duas datas `[PENDENTE]`;
    - cabeçalho da Tabela 13 na quebra de página e da Tabela 12 (“Exemplos”);
    - leitura completa por quem não escreveu cada parte.

---

## Fora do PDF, mas ligado a ele

- **Rótulos para as avaliadoras conferirem.** Há 9 perguntas de intenção por dimensão com filtro na mesma dimensão (T011, T012, T017, T050, T054, T082, T089, T122 e T171), além de T010 e T058. O gabarito está congelado e não muda. O parágrafo opcional sobre isso só entra na 5.10.6 se Amanda e Ilana confirmarem. A IA não rotula.
- **Commits feitos pela ferramenta de IA no histórico da `experimento-abcd`.** A declaração de IA cobre o apoio ao código. Não é preciso reescrever o histórico.
