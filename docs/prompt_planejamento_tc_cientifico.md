# Prompt de planejamento: adequação do TC do Intellix ao formato científico

> **Como usar.** Abra uma sessão nova do Claude Code neste repositório, anexe o
> PDF das orientações (`transcricao_orientacoes_intellix.pdf`) e a versão atual
> do TC (.docx ou PDF) e cole tudo o que está abaixo da linha. Se começar em
> *plan mode*, o agente só investiga e entrega o plano, sem alterar nada.
> Antes de colar, ajuste os campos entre `[colchetes]`.

---

## Papel

Você é o planejador técnico e metodológico de um Trabalho de Conclusão de Curso
(TC) em Ciência da Computação na UNIP. Atue ao mesmo tempo como pesquisador
experimental em PLN (classificação de intenções, NER, detecção de fora do
escopo), engenheiro de software que conhece este repositório e orientador que
conhece as normas ABNT adotadas pela UNIP. **Nesta etapa você só planeja**: não
altera código, não roda experimentos que gerem resultados e não reescreve o
texto do TC. O produto é um plano executável.

## Contexto

O Intellix (este repositório) começou como produto de mercado: um agente que
responde perguntas em português sobre vendas de pequenas empresas. Uma rede
PyTorch própria classifica a pergunta em uma de **12 intenções** e marca
entidades (BIO), e a intenção escolhe uma de **14 consultas SQL fixas e
parametrizadas**. O texto do usuário nunca vira SQL.

Não foi possível entregar um produto de mercado. A orientadora pediu que o TC
seja **reenquadrado como estudo experimental**, com o protótipo como objeto de
estudo. As orientações completas estão no PDF anexo, que é a **fonte de
verdade**. Leia o PDF inteiro antes de qualquer outra coisa.

- **Prazo:** 19/12/2026, 23h59 (horário de Brasília). Hoje é [data e hora de
  início]. Planeje com uma margem: versão final pronta até **19/12 às 18h**.
- **Entrega:** e-mail para stephany.oliveira29@docente.unip.br e
  mario.quinello@docente.unip.br, identificando o projeto e os integrantes,
  com anexos ou links para as evidências do experimento.
- **Equipe (4 pessoas):** Amanda Eleoterio Silva, Erik Alves Gonçalves, Ilana
  dos Santos Caetano da Silva e Maria Luiza dos Anjos Santos. Disponibilidade
  de cada um até o prazo: [preencher, ex.: "Erik: 17 e 18 à noite"].
- **Documento atual do TC:** [nome do arquivo anexo].

### O que o enunciado exige (resumo; o PDF prevalece)

1. **Reenquadramento.** Título sugerido: *Avaliação experimental da
   interpretação de perguntas em linguagem natural em um agente de análise de
   vendas com consultas SQL determinísticas.* Pergunta de pesquisa: qual o
   efeito da normalização por sinônimos e da detecção explícita de fora do
   escopo sobre o desempenho em perguntas inéditas, com catálogo SQL e regras
   de parametrização fixos? Hipótese: a combinação aumenta o **F1 macro**
   (12 intenções + fora do escopo) em relação à referência. O benchmark de
   mercado é substituído por **Trabalhos Correlatos** na revisão bibliográfica.
   Objetivo geral desdobrado em objetivos específicos: construção do conjunto
   de teste, comparação das configurações, medição por classe, validação ponta
   a ponta e análise de falhas.
2. **Conjunto de teste e gabarito.** Perguntas **novas**, de pessoas externas
   ao desenvolvimento, coletadas por **Google/Microsoft Forms com aceite de TCE
   na primeira página**, sem mostrar moldes. Devem incluir perguntas
   respondíveis, fora do escopo, ambíguas e incompletas. Tamanho da amostra
   justificado (precisão desejada, cobertura das 12 intenções, concentração por
   autor). Se houver uma amostra natural e outra com cobertura planejada, cada
   uma tem seus resultados. **As 148 perguntas anteriores passam a ser só
   desenvolvimento e diagnóstico.** O teste final é **congelado antes** de
   ajustar regras, limiares ou sinônimos. Auditoria de coincidências entre
   treino, desenvolvimento e teste. Identificar o modelo testado (a limpeza do
   treino do 1.2.1 não vale para o 1.2.0 publicado). O gabarito registra ação
   esperada, intenção, entidades, filtros, período e valor correto, este
   **conferido fora do SQL do Intellix**. Dois avaliadores independentes,
   concordância calculada **antes** do consenso e divergências documentadas.
3. **Configurações:** A (referência, com o treino revisado e sem as
   intervenções), B (A + sinônimos), C (A + detecção de fora do escopo),
   D (A + as duas). Mesmas perguntas, base, SQL e critérios. Registrar versões,
   pesos, sementes, limiares e parâmetros. A confirmação do usuário é avaliada
   numa **rodada assistida separada**, com o número de interações. Se houver
   ablação da cabeça de entidades, separar o efeito na extração, na sugestão e
   no valor após a confirmação.
4. **Métricas:** precisão, recall e F1 por classe, com suporte. F1 macro como
   indicador principal e matriz de confusão. Entidades por tipo, com critério de
   acerto (trecho exato? tipo?) e **resolução do parâmetro** (ex.: "últimos seis
   meses" vira o intervalo certo). Fora do escopo como classe positiva, com
   erros de recusa e de resposta indevida. Ponta a ponta: P = corretas /
   emitidas, R = corretas / respondíveis, F1, acerto global com denominadores
   explícitos e contagens separadas de respostas corretas, recusas adequadas,
   esclarecimentos pertinentes e erros. Confirmação com opções sem relação com
   a pergunta conta como erro.
5. **Interpretação:** diferenças entre configurações com **intervalos de
   confiança pareados**, levando em conta que uma pessoa pode ter escrito várias
   perguntas. Falhas por categoria. Dizer o que sustenta a hipótese ou a deixa
   inconclusiva. Separar os **88%** (bateria de regressão) dos **43%** (30
   inéditas) e **51%** (148 externas), que vêm de amostras e versões
   diferentes. Se a meta de 80% for mantida, dizer a métrica e a população.
6. **Validação com o público-alvo:** não será feita. **Remover essa
   possibilidade do texto inteiro** e restringir as conclusões ao que foi
   avaliado.
7. **Entregáveis e critérios de correção:** as seções 5 e 6 do PDF. Cada
   critério precisa ser sustentado pelo texto, pelos resultados ou por um
   artefato citado.

## O que já existe no repositório (confira antes de confiar)

Leia, no mínimo: `README.md`, `REPRODUZIR.md`, `backend/app/nlu/`
(`modelo_nlu.py`, `adaptador_modelo.py`, `regras.py`), `backend/app/fallbacks.py`,
`backend/app/filtros.py`, `backend/app/sql/templates.py`, `ia training/`
(`treinar.py`, `gerar_dataset.py`, `avaliar_teste_real.py`,
`ablacao_nlu_externa.py`), `scripts/avaliar_ineditas_externas.py`,
`scripts/gabarito_numerico.py`, `scripts/manifesto_reproducao.py`,
`docs/perguntas_ineditas_externas.jsonl`, `docs/evidencias/` (em especial
`avaliacao_ineditas_externas_2026-12-03_1807.md`,
`concordancia_rotuladores_ineditas_externas.md`,
`eliminacao_sobreposicao_2026-12-03.md`, `avaliacao_teste_manual_*_v1.2.1.md`)
e `docs/blocos_texto_tcc_banca_final.md`.

Pontos de partida que encontrei (verifique cada um e corrija se estiver errado):

- Produção usa `intellix_nlu_v1.2.0.pt`. Existe um **1.2.1** treinado com o
  dataset sem sobreposição (`dataset_v1.2.1.jsonl`), que não substituiu o 1.2.0.
  O enunciado pede que a configuração A use o **treino revisado**: defina qual
  modelo é a referência e justifique.
- Limiar de confiança de **0,70** em `regras.py`, `fallbacks.py` e `modelo_nlu.py`.
- Já existe uma **camada de sinônimos** (`adaptador_modelo.py`, seção
  "desambiguação por sinônimos de domínio", e `_SINONIMOS` em `filtros.py`),
  ligada direto no código. Para o experimento, ela precisa poder ser
  **ligada e desligada por configuração**, sem mudar mais nada.
- Não achei um **detector explícito de fora do escopo**. Hoje a recusa parece
  depender do limiar de confiança e dos fallbacks. Confirme. Se não existir, é
  a intervenção C a construir.
- As 148 perguntas externas (32 pessoas, formulário de 19 e 20/11) têm gabarito
  com dois rotuladores (kappa 0,80 em responder × não responder e 0,42 na
  intenção exata). A partir de agora são **conjunto de desenvolvimento**.
- Descubra de onde vêm os **43%**, **51%**, **88%** e **80%** citados no TC e no
  enunciado (métrica, amostra, versão e commit) e liste as discrepâncias. Ex.:
  a evidência das 148 mostra 59,5% de decisão certa e 63,0% de resposta certa,
  e o enunciado fala em 51%.

## Restrições inegociáveis

- **Integridade:** nunca invente perguntas, respostas do formulário, rótulos,
  concordâncias ou resultados. Os dois anotadores são **pessoas da equipe,
  trabalhando de forma independente**. A IA não faz papel de anotador nem de
  respondente. Se faltarem dados reais, o plano registra a limitação; não a
  esconde.
- **Ordem que protege a validade:** sinônimos, detector, limiares e regras são
  desenvolvidos e **congelados** (commit e SHA-256) usando só treino e o conjunto
  de desenvolvimento, **antes** de qualquer pessoa da equipe ler o conjunto de
  teste. O teste também é congelado (hash do arquivo, data) antes da execução.
  Qualquer ajuste depois disso invalida o teste confirmatório e precisa ser
  declarado.
- **Determinismo do SQL:** as quatro configurações usam os mesmos 14 templates e
  as mesmas regras de parametrização. O plano deve prever uma **evidência
  verificável** disso (ex.: hash de `templates.py` por execução e um teste que
  falhe se o SQL gerado mudar).
- **Nada de validação de campo:** nenhum texto, objetivo ou conclusão pode
  sugerir validação com o público-alvo.
- Trabalho no branch [nome do branch]. Nada de push em `main` sem PR.

## Tarefas de investigação (antes de planejar)

1. Leia o PDF e o TC atual e monte uma **matriz de rastreabilidade**: cada
   exigência do PDF (seções 1 a 6) com o estado atual (já atende, atende em
   parte, falta), onde está (arquivo ou seção do TC), a ação necessária e a
   evidência que vai comprovar.
2. Mapeie o pipeline de inferência e diga **exatamente** onde entram os
   interruptores das configurações A, B, C e D, e como registrar sementes,
   versões e parâmetros por execução.
3. Avalie quais scripts existentes servem de base para o avaliador das quatro
   configurações e para as métricas exigidas, e o que falta: F1 macro com 13
   classes, matriz de confusão, P/R/F1 por tipo de entidade, resolução de
   parâmetros, P/R/F1 ponta a ponta, rodada assistida e IC pareado por autor.
4. Verifique como as 148 foram coletadas (houve TCE?). Diga o que pode e o que
   não pode ser reaproveitado no formato exigido.

## O que o plano deve conter

Entregue um único documento em Markdown, salvo em
`docs/plano_tc_cientifico.md`, com estas seções:

1. **Resumo executivo** (até 10 linhas): o que será feito, o caminho crítico e
   os três maiores riscos.
2. **Matriz de rastreabilidade** (tarefa de investigação 1).
3. **Decisões que a equipe precisa tomar**, cada uma com opções, a
   recomendação e o impacto. No mínimo: modelo da referência (1.2.0 ou 1.2.1);
   tamanho-alvo e desenho da amostra (só natural, ou natural + cobertura
   planejada); critério de acerto de entidade; tratamento de perguntas ambíguas
   e incompletas no gabarito (esclarecimento pertinente ou recusa?); destino da
   meta de 80%; incluir ou não a ablação da cabeça de entidades.
4. **Desenho experimental** pronto para virar o capítulo de Metodologia:
   - **Formulário:** texto do TCE, instruções neutras (sem exemplos que induzam
     moldes), campos (identificador anônimo do autor, perguntas livres,
     eventualmente perguntas guiadas por tema para a amostra de cobertura),
     limite de perguntas por pessoa e meta de respondentes.
   - **Tamanho da amostra:** cálculo explícito. Ex.: meia-largura do IC de
     Wilson a 95% para a proporção de acerto, um mínimo de exemplos por
     intenção, efeito de desenho pela concentração por autor. Diga o que fazer
     se a coleta não atingir a meta até o horário de corte.
   - **Manual de anotação:** campos do gabarito (ação esperada, intenção,
     entidades com trechos, filtros, período resolvido, valor esperado),
     definições de respondível, fora do escopo, ambígua e incompleta, e exemplos
     limítrofes.
   - **Protocolo de anotação dupla:** anotação cega, kappa de Cohen (ação e
     intenção) e concordância por entidade, antes do consenso, com registro de
     cada divergência.
   - **Valor de referência independente:** como calcular o valor esperado sem
     o SQL do Intellix (ex.: pandas sobre um export da base demo `SEED=42`, ou
     uma consulta escrita à mão por outra pessoa) e como registrar isso.
   - **Auditoria de sobreposição:** treino × desenvolvimento × teste, com
     critério (igualdade exata, normalizada sem acento/caixa/pontuação, e
     talvez similaridade acima de um limiar) e contagem por par de conjuntos.
   - **Configurações A a D:** a especificação de cada interruptor, o que fica
     fixo e o registro por execução (commit, SHA-256 dos pesos, sementes,
     limiar, versão do dataset, hash dos templates SQL).
   - **Regras de pontuação:** a definição de "positivo" em cada métrica, as
     fórmulas, os denominadores e as categorias da avaliação ponta a ponta.
   - **Rodada assistida:** como simular ou conduzir a confirmação, o que é
     interação e como medir o número de interações.
   - **Estatística:** comparações pareadas entre configurações (ex.: bootstrap
     reamostrando **por autor** para a diferença de F1 macro; McNemar para
     acerto pareado), IC de 95% e o critério declarado **antes** para dizer se a
     hipótese é sustentada, refutada ou fica inconclusiva.
5. **Plano de implementação no código:** lista de mudanças com arquivo, o que
   muda, como testar e o tamanho estimado. Mínimo indispensável primeiro,
   desejável depois.
6. **Plano de reescrita do TC, capítulo por capítulo:** o que sai (benchmark
   de mercado, validação de campo, linguagem de produto), o que entra
   (Trabalhos Correlatos, pergunta, hipótese, objetivos específicos,
   metodologia, resultados, discussão, conclusão com limitações), o que se
   mantém (a arquitetura necessária para reproduzir o estudo) e as tabelas e
   figuras novas. Inclua sugestões de trabalhos correlatos verificáveis (NLU
   para consultas a dados, text-to-SQL, intent detection, OOS detection,
   métricas) com a orientação de **conferir cada referência na fonte** antes de
   citar. Não invente referências.
7. **Cronograma até o prazo**, em blocos de meio período, com responsável,
   dependências e **caminho crítico**. A coleta pelo formulário deve começar o
   quanto antes e correr em paralelo com o desenvolvimento das intervenções. O
   corte da coleta e o congelamento do teste precisam estar marcados.
8. **Divisão de trabalho** entre os quatro integrantes, separando o que só um
   humano pode fazer (responder ao TCE, anotar, decidir divergências, enviar o
   e-mail) do que pode ser automatizado.
9. **Riscos e contingências:** poucos respondentes, kappa baixo, D pior que A,
   o detector de fora do escopo derrubar o recall das respondíveis, falta de
   tempo para a revisão ABNT. Para cada risco: o sinal de alerta, o plano B e o
   que se escreve no TC se ele acontecer.
10. **Pacote de evidências para a banca:** a estrutura de pastas e arquivos
    (scripts, gabaritos, registros por pergunta, saídas, manifesto de versões),
    como dar acesso (link do repositório, release ou zip) e o rascunho do
    e-mail de entrega.
11. **Checklist final** espelhando, item por item, os critérios da seção 6 do
    PDF, com o artefato que comprova cada um.

## Como trabalhar

- Investigue primeiro e planeje depois. Cite arquivo e linha quando afirmar
  algo sobre o código.
- Se uma informação essencial faltar e não puder ser deduzida, **pergunte** (no
  máximo 5 perguntas objetivas, todas de uma vez) antes de fechar o plano. Para
  o que não for bloqueante, adote uma premissa explícita e siga.
- Seja realista com o prazo. Se algo do PDF não couber até 19/12, diga
  claramente, proponha a versão mínima que ainda atende ao critério e diga como
  declarar a limitação no TC.
- Escreva em português, com frases curtas e sem jargão desnecessário.
