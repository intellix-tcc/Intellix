# Orientações da professora: o que está feito e o que falta

Situação em 18/12/2026. A primeira conferência foi feita em 17/12, à noite. Em 18/12, os pontos que dependiam só de texto ou de arquivo foram corrigidos e conferidos de novo (ver “O que mudou em 18/12”). Cada ponto do PDF “Intellix — Adequação do TC científico” foi conferido contra:

- o Google Doc “TCC entrega final 19/12”, lido depois das edições de 18/12;
- o repositório `intellix-tcc/Intellix`, nas ramificações `main`, `experimento-abcd` e `experimento-analise-falhas`.

Legenda:

- ✅ atendido, com a seção do TC ou o arquivo que comprova;
- ⚠️ atendido em parte, ou atendido com um ponto que a banca pode questionar;
- ❌ falta;
- ⏳ etapa de entrega, que ainda não chegou.

## Placar

| Status | Pontos |
|---|---:|
| ✅ Atendido | 50 |
| ⚠️ Em parte | 2 |
| ❌ Falta | 1 |
| ⏳ Entrega | 3 |
| **Total** | **56** |

## O que falta, por ordem de prioridade

1. **⚠️ Fazer o merge dos dois pull requests, nesta ordem:**
   1. [#59](https://github.com/intellix-tcc/Intellix/pull/59), `experimento-analise-falhas` → `experimento-abcd`. Traz `analise_falhas.py`, a saída dos detectores e o `ruff.toml`.
   2. [#60](https://github.com/intellix-tcc/Intellix/pull/60), `experimento-abcd` → `main`. Leva a pasta `experimento/` e o detector para a ramificação padrão, sem mudar a produção: o detector fica desligado por padrão.
   - O Apêndice C já aponta para a ramificação `experimento-abcd`. Por isso o #59 é o que importa para a banca. Não apaguem essa ramificação.
2. **⚠️ Revisão humana da 5.10.6 e das frases novas.** A declaração de IA diz que o texto “foi revisado e ajustado pelos autores”. Isso precisa ser verdade antes do envio.
3. **❌ Formatação final, no Google Docs:**
   - atualizar o sumário (clicar no sumário e em “Atualizar”);
   - atualizar as páginas das listas de figuras, quadros e tabelas depois de gerar o PDF;
   - conferir “153 f.” na ficha catalográfica (a lista de quadros já põe o Quadro 16 na página 155);
   - preencher as duas datas `[PENDENTE]` da declaração de IA.
4. **⏳ Envio.** E-mail aos dois endereços da orientação, até 23h59 de 19/12, com:
   - o PDF;
   - o link `https://github.com/intellix-tcc/Intellix/tree/experimento-abcd`;
   - o link da pasta restrita, depois de o Erik trocar os integrantes para “Can view”;
   - os nomes dos integrantes.
5. **Decisão das avaliadoras (opcional).** Amanda e Ilana decidem se entra o parágrafo sobre os 9 rótulos (ver o fim deste arquivo).
6. **Opcional, sem risco:** a frase dos Agradecimentos (item 4a).

## O que mudou em 18/12

No Google Doc, cada mudança foi conferida em uma nova leitura e aparece uma única vez:

- **4.13.2:** tirado o “74”, que não sai do gabarito. O texto ficou “Nas perguntas a responder que não mencionavam período”.
- **4.13.3:** citado o arquivo `experimento/saida/comparacao_detectores.txt`.
- **4.13.5:** citação do bootstrap (Efron; Tibshirani, 1993).
- **5.9:** citação do intervalo de Wilson (Wilson, 1927) e uma frase que separa o que as ablações mediram do que não mediram.
- **Abertura da 5.10:** SHA-256 das consultas igual nas quatro configurações, e duas execuções idênticas, com o arquivo `resultados.md` como fonte.
- **5.10.5:** “A rodada admitiu uma única interação por pergunta.”
- **Capítulo 6:** novo parágrafo, depois da resposta à pergunta, com a situação da meta de 80% e a ausência de validação com usuários.
- **Referências:**
  - EFRON, B.; TIBSHIRANI, R. J. *An introduction to the bootstrap*. Chapman & Hall, 1993;
  - WILSON, E. B. *Journal of the American Statistical Association*, v. 22, n. 158, 1927;
  - as duas foram conferidas em catálogos de biblioteca e na editora, em ordem alfabética, no estilo das demais.
- **Apêndice C:** o link das evidências agora abre a ramificação `experimento-abcd`.
- **Tabelas 10 a 18:** cabeçalho repetido na quebra de página, como nas Tabelas 1 a 9 e 19.

No repositório, na ramificação `experimento-analise-falhas`:

- `experimento/saida/comparacao_detectores.txt`, gerado com `comparar_detectores.py`. Os números batem com a 4.13.3, e duas execuções dão o mesmo arquivo.
- Linha correspondente em `experimento/EVIDENCIAS.md`.
- `ruff.toml`: o lint da CI passa sem alterar o arquivo do detector usado no experimento.

---

## Prazo e envio

- ⏳ **Ea. Entrega até 23h59 de 19/12/2026.**
  - Por quê: ainda não foi enviada.
  - O que fazer: enviar com folga, depois dos itens 1 a 3 da lista de prioridades.
- ⏳ **Eb. Enviar aos dois e-mails da orientação.**
  - Por quê: ainda não foi enviado.
- ⏳ **Ec. Identificar o projeto e os integrantes no e-mail, com anexos ou links das evidências.**
  - Por quê: ainda não foi enviado.
  - Link do repositório: `https://github.com/intellix-tcc/Intellix/tree/experimento-abcd`, o mesmo do Apêndice C.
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
- ✅ **2.1j. Gabarito com ação, intenção, entidades, filtros, período e valor, este conferido fora do SQL do sistema.**
  - Onde: 4.13.2.
  - Arquivos: `experimento/dados/gabarito.jsonl` e `scripts/gabarito_numerico.py`, que recalcula os valores em Python, sem SQL, a partir da mesma base com semente 42.
  - Por que está atendido: todos os campos estão no gabarito, e o valor vem de um procedimento independente.
  - Corrigido em 18/12: a 4.13.2 dizia “Nas 74 perguntas a responder que não mencionavam período”, e esse número não sai do gabarito. Pelo gabarito, são 85 perguntas a responder sem trecho de período, e 78 delas com o ano corrente. O número foi retirado, e a regra continua descrita.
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
  - Atenção: hoje só na `experimento-abcd`, que é a ramificação citada no Apêndice C. Na `main`, depois do merge do #60.
- ✅ **2.2d. Rodada assistida separada, com o número de interações.**
  - Onde: último parágrafo da 5.10.5.
  - Por quê: A fez 12 pedidos de confirmação e D fez 9, com uma interação cada. Os resultados aparecem à parte das Tabelas 17 e 18.
  - Desde 18/12 o texto diz: “A rodada admitiu uma única interação por pergunta.”
- ✅ **2.2e. (Opcional) Ablação da cabeça de entidades: separar o efeito na extração, na sugestão de entidades e no valor depois da confirmação.**
  - Onde: 5.9.
  - Por quê: a 5.9 mede o efeito no valor (7 de 24 com e sem a cabeça) e no acerto conjunto. Desde 18/12, uma frase no fim da discussão separa o que foi medido (extração e valor sem interação, efeito nulo) do que não foi (sugestão de entidades e valor após confirmação, que vieram depois). A frase diz também que as ablações não fazem parte do experimento da 4.13.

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
  - Atenção: os autores precisam revisar o texto (item 2 das prioridades).
- ✅ **3.1c. Separar os 88% de regressão dos 43% e 51% e usar a comparação controlada para o efeito.**
  - Onde: Introdução, abertura do capítulo 5, 5.8 e 5.9.
  - Por quê: o texto diz que são amostras e versões diferentes, e o efeito vem só da 5.10.
- ✅ **3.1d. Se mantiverem a meta de 80%, dizer a métrica e a população.**
  - Onde: Quadro 12 (“A meta vale para esse repertório, e não para perguntas livres”) e 5.9.
  - Por quê: a meta ficou presa à bateria de regressão. Desde 18/12, a conclusão também diz a situação da meta (item 5d).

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
- ✅ **5d. Conclusão: resposta à pergunta, limites da generalização e situação da meta de desempenho e da validação em campo.**
  - Onde: capítulo 6.
  - O que está lá: a resposta à pergunta, os objetivos e os limites. Desde 18/12, há também um parágrafo sobre a meta e a validação em campo, logo antes do parágrafo das limitações:
    > Quanto à meta de desempenho, os 80% de acerto funcional foram definidos para o repertório de cem perguntas usado nas correções e foram atingidos nesse repertório (88%), mas esse valor não mede a generalização. Nas perguntas inéditas do experimento, a medida mais próxima, o acerto global das decisões, foi de 47,6% na configuração A e de 55,3% na D. O trabalho não incluiu validação com usuários, e as conclusões valem para a avaliação técnica aqui descrita.
  - Os números conferem com `resultados.md` (99/208 e 115/208) e com a Tabela 8.
- ⚠️ **5e. Apêndices e evidências suficientes para reproduzir os indicadores, com as condições de conferência se houver restrição.**
  - Onde: Apêndices C e E e a pasta `experimento/` do repositório.
  - O que está pronto:
    - o conteúdo existe: versões, scripts, registros por pergunta, gabarito, saídas e `EVIDENCIAS.md`;
    - a restrição (arquivo com e-mails) está documentada no Apêndice C, com pasta restrita para a banca.
  - Desde 18/12, o Apêndice C aponta para `https://github.com/intellix-tcc/Intellix/tree/experimento-abcd`, que tem a pasta `experimento/` e o detector. A saída da comparação dos detectores foi gerada.
  - Por que ainda está em parte: `analise_falhas.py` e `comparacao_detectores.txt` só chegam à `experimento-abcd` com o merge do [#59](https://github.com/intellix-tcc/Intellix/pull/59). Depois desse merge, o ponto fica ✅.

## 6. Avaliação final (critérios da banca)

- ✅ **6a. Enquadramento científico.**
  - Por quê: ver 1c a 1h.
- ✅ **6b. Base conceitual: classificação de intenções, entidades, fora do escopo e escolha das métricas.**
  - Onde: 3.4, 3.9 e 3.10.
  - Por que está atendido: os quatro temas estão fundamentados, com Jurafsky e Martin, Larson et al., Goo et al., Cohen, e Artstein e Poesio.
  - Desde 18/12, o bootstrap cita Efron e Tibshirani (1993), na 4.13.5, e o intervalo de Wilson cita Wilson (1927), na 5.9. As duas obras estão nas Referências.
- ✅ **6c. Amostra inédita.**
  - Por quê: ver 2.1a a 2.1e.
- ✅ **6d. Independência dos conjuntos.**
  - Por quê: ver 2.1f a 2.1i.
- ✅ **6e. Gabarito de referência.**
  - Por quê: ver 2.1j e 2.1k.
- ✅ **6f. Comparação experimental.**
  - Por quê: ver 2.2a e 2.2b.
- ⚠️ **6g. Reprodutibilidade, com acesso às evidências pela banca.**
  - Por quê: ver 5e. O endereço do TC já está certo. Falta o merge do #59.
- ✅ **6h. Precisão, revocação e F1.**
  - Por quê: ver 3a a 3d.
- ✅ **6i. Validação ponta a ponta.**
  - Por quê: ver 3e e 3f.
- ✅ **6j. Interação e determinismo: resposta inicial separada da resposta após confirmação, com evidência de que o SQL e as regras foram preservados.**
  - Por que está atendido: a rodada assistida é separada (2.2d). O SHA-256 do arquivo de consultas é o mesmo nas quatro configurações (`resultados.md`). O teste `backend/tests/test_experimento_abcd.py` confere que as configurações diferem só nas duas chaves, a dos sinônimos e a do detector.
  - Desde 18/12, a abertura da 5.10 diz o resultado: o SHA-256 do arquivo de consultas foi o mesmo nas quatro configurações, e as duas execuções de cada configuração foram idênticas.
- ✅ **6k. Análise dos resultados: intervalos, falhas por categoria e 88% separado do teste inédito.**
  - Por quê: ver 3.1a a 3.1c.
- ✅ **6l. Conclusão: pergunta, hipótese, meta de generalização, objetivos e limitações.**
  - Por quê: ver 5d.
- ❌ **6m. Apresentação acadêmica: ABNT, seções, paginação, citações, referências, tabelas, figuras e revisão.**
  - O que está pronto:
    - tabelas e figuras numeradas e com fonte;
    - numeração de página no cabeçalho;
    - referências em ABNT;
    - resumo dentro do limite;
    - desde 18/12, cabeçalho repetido em todas as tabelas.
  - O que falta. A API do Google Docs não atualiza sumário nem números de página, então isso fica com o grupo:
    - sumário e listas desatualizados;
    - “153 f.” na ficha;
    - duas datas `[PENDENTE]`;
    - leitura completa por quem não escreveu cada parte.

---

## Fora do PDF, mas ligado a ele

- **Rótulos para as avaliadoras conferirem.** Há 9 perguntas de intenção por dimensão com filtro na mesma dimensão (T011, T012, T017, T050, T054, T082, T089, T122 e T171), além de T010 e T058. O gabarito está congelado e não muda. O parágrafo opcional sobre isso só entra na 5.10.6 se Amanda e Ilana confirmarem. A IA não rotula.
- **Commits feitos pela ferramenta de IA no histórico da `experimento-abcd`.** A declaração de IA cobre o apoio ao código. Não é preciso reescrever o histórico.
