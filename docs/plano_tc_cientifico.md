# Plano do TC científico: Intellix como objeto de estudo experimental

> **Nota de 19/12/2026: registro de desvios.** Este plano foi escrito em 16/12/2026, a partir das 11h, como proposta de trabalho, e não foi atualizado depois. O formulário já tinha sido publicado em 15/12, com outro desenho (`experimento/criar_formulario_intellix.gs`), e o protocolo executado é o da seção 4.13 do TC, implementado na pasta `experimento/`. O `docs/experimento/preregistro.md` e as tags previstas aqui não foram criados: a análise e o critério de decisão ficaram gravados no próprio código, antes da execução.
>
> | Ponto | Plano | Executado | Onde conferir |
> |---|---|---|---|
> | Formulário | Sem e-mail, até 4 perguntas livres e termo de respostas anônimas | E-mail obrigatório, para agrupar as perguntas por autor; até 5 perguntas livres e 3 blocos de situações, até 10 textos por pessoa; TCLE do Apêndice F do TC | `experimento/criar_formulario_intellix.gs` |
> | Amostra | 40 respondentes, com piso de 25 | 24 participantes e 212 textos. O TC (seção 4.13.1) registra o planejamento de 30 participantes e 300 perguntas e o encerramento da coleta em 16/12, pelo prazo | `experimento/saida/preparacao.md` |
> | Exclusões | Excluir textos que não são pergunta (ex.: "ok") e duplicatas do mesmo autor; manter as coincidências com treino e desenvolvimento para uma análise de sensibilidade | Mantidas as 18 respostas de uma palavra e as repetições; excluídas as 4 perguntas que coincidiam com o treino ou o desenvolvimento | `experimento/dados/excluidas.jsonl`; `experimento/saida/auditoria_coincidencias.md` |
> | Filtro de palavras do domínio | Na configuração C (decisão D7) | Igual nas quatro configurações, como parte da referência | `experimento/README.md`; seção 4.13.3 do TC |
> | Análise principal | D − A no F1 macro só na amostra de cobertura, com semente 20261218 | D − A no F1 macro nas 208 perguntas, com semente 42, já gravado em `experimento/avaliar_abcd.py` em 16/12 (commit `a991ccd`), antes da rotulação | `experimento/saida/resultados.md` |
> | Critério de decisão | Sustentada, refutada ou inconclusiva | Os mesmos três desfechos, gravados com o congelamento do teste (commit `30c0c24`, 17/12, 18h34), antes da execução (18h36) | `experimento/gerar_textos_tc.py`, função `veredito` |
> | Análises secundárias | McNemar com correção de Holm, correlação entre perguntas do mesmo autor e sensibilidades sem as situações marcadas e só com as perguntas de concordância antes do consenso | Não foram feitas. As análises feitas depois da execução estão em `experimento/saida/analise_falhas.md` | — |
> | Rodada assistida | Usuário simulado e conferência humana de 10 casos na interface | Só o usuário simulado | `experimento/saida/resultados.md` |
> | Valor de referência | Programa em Python e conferência manual de 20% das perguntas em planilha | Só o programa em Python, sem SQL; o período foi resolvido pelas avaliadoras no gabarito | `scripts/gabarito_numerico.py` |
> | Meta de 80% (decisão D5) | Redefinida para o acerto global na amostra natural | Mantida só para a bateria de regressão (Quadro 12 do TC) | — |
>
> A análise principal prevista aqui foi refeita depois da execução, com a semente do plano: na amostra de cobertura, D − A no F1 macro é de −0,069 (IC95% de −0,187 a 0,048), e o intervalo também inclui o zero. O cálculo está na seção 14 de `experimento/saida/analise_falhas.md`.

- **Elaborado em:** 16/12/2026, 11h (Brasília), no branch `experimento-analise-falhas`.
- **Fonte de verdade:** *Transcrição integral: orientações para adequação do TC científico (Intellix)*, PDF de 6 páginas. Quando este plano diz "PDF §x", refere-se à seção desse documento.
- **Natureza:** só planejamento. Nada de código, experimento ou texto do TC foi alterado.
- **Como foi feito:** leitura do PDF, do código e das evidências do repositório, com assistência de IA. Todas as afirmações sobre código citam `arquivo:linha`. Nenhum número de resultado foi produzido nesta etapa. Os números citados vêm de evidências já versionadas.

## 0. Premissas adotadas

Os campos entre colchetes do pedido não foram preenchidos. Adotei estas premissas. A equipe confirma ou corrige na reunião de decisões (bloco B1 do cronograma).

| Campo | Premissa |
|---|---|
| Início | 16/12/2026, 11h. Restam cerca de 3,3 dias até a meta interna (19/12, 18h). |
| Disponibilidade | Não informada. A divisão de trabalho da seção 8 é uma proposta e pressupõe as quatro pessoas disponíveis em boa parte de 17 e 18/12. |
| Documento do TC | Não veio anexado. Usei `docs/blocos_texto_tcc_banca_final.md`, `docs/mapeamento_correcoes_nota_final.md`, `docs/mapeamento_parecer_banca_final.md` e `docs/tcc_pendencias.md`, que citam seções do TC (§2.2, §5.9, Quadro 11, Tabela 1 etc.). Toda referência a seção do TC está marcada **[CONFERIR]**. |
| Branch | `experimento-analise-falhas`. Nada vai para `main` sem PR. |
| Máquina do experimento | Python 3.12, `torch==2.4.1` (CPU) e PostgreSQL 16, como em `REPRODUZIR.md`. O container desta sessão tem Python 3.13 e não tem `torch`, então não serve como está. |
| Repositório | Público (`gh api repos/intellix-tcc/intellix` → `"private": false`). Isso afeta o TCE: as perguntas coletadas ficarão públicas, sem identificação. |

---

## 1. Resumo executivo

O TC passa a responder a uma pergunta: **os sinônimos de domínio (B) e a detecção explícita de fora do escopo (C), sozinhos e juntos (D), aumentam o F1 macro de 13 classes em perguntas inéditas, em relação à referência (A)?** O SQL fica fixo nas quatro configurações. O experimento usa o modelo **1.2.1** (treino revisado), um teste **novo**, coletado por Google Forms com TCE, e anotado por duas pessoas da equipe de forma independente. As 148 perguntas antigas viram conjunto de desenvolvimento.

**Caminho crítico:**
1. Formulário no ar **hoje, até 16h**.
2. Interruptores A–D e detector C congelados em **17/12, 22h**.
3. Corte da coleta em **18/12, 9h**.
4. Anotação dupla, kappa e consenso até **18/12, 17h30**, quando o teste é congelado.
5. Execução das quatro configurações em **18/12 à noite**.
6. Texto final e envio até **19/12, 18h**.

**Três maiores riscos:**
1. Poucos respondentes em 41 horas de coleta.
2. Pouco tempo para a anotação dupla, que fica inteira em 18/12.
3. O detector C derrubar o recall das perguntas respondíveis.

A seção 9 traz o plano B de cada um.

---

## 2. Matriz de rastreabilidade e achados da investigação

### 2.1 Matriz (PDF §1 a §6)

Estado: ✅ atende · 🟡 atende em parte · ⬜ falta.

| # | Exigência (PDF) | Estado | Onde está hoje | Ação | Evidência que vai comprovar |
|---|---|:-:|---|---|---|
| 1.1 | Estudo experimental: pergunta, protocolo reprodutível, execução, discussão (§1) | ⬜ | O TC é de produto (README, blocos de texto) | Reenquadrar o TC inteiro (seção 6) | TC capítulos 1, 4, 5 e 6; `docs/experimento/` |
| 1.2 | Manter arquitetura e funcionalidades necessárias para reproduzir (§1) | 🟡 | TC [CONFERIR caps. de arquitetura]; `README.md` | Condensar no capítulo "Objeto de estudo" e cortar o que não serve ao estudo | Cap. 3 do TC novo |
| 1.3 | Título sugerido (§1) | ⬜ | — | Adotar o título do PDF | Capa e folha de rosto |
| 1.4 | Pergunta de pesquisa (§1) | ⬜ | — | Texto do PDF, com as configurações nomeadas | §1.2 do TC novo |
| 1.5 | Hipótese: F1 macro com fora do escopo (§1) | ⬜ | — | Hipótese mais critério de decisão pré-registrado (§4.13) | §1.3 do TC e `preregistro.md` |
| 1.6 | Trabalhos Correlatos no lugar do benchmark (§1) | ⬜ | TC tem benchmark de mercado [CONFERIR] | Escrever a seção a partir da lista da §6.3 | §2.x do TC |
| 1.7 | Objetivo geral (§1) | ⬜ | §2.2 do TC atual, com objetivos de produto [CONFERIR] | Texto do PDF | §1.4 do TC |
| 1.8 | Objetivos específicos: teste, comparação, por classe, ponta a ponta, falhas (§1) | ⬜ | Objetivo (j) do §2.2 [CONFERIR] | Cinco objetivos, cada um com sua evidência | §1.4 do TC e tabela de objetivos da conclusão |
| 2.1 | Perguntas de pessoas externas, por Forms, com TCE na 1ª página (§2.1) | 🟡 | As 148: Forms anônimo de 19 a 20/11, sem registro de TCE no repositório | Novo formulário com TCE (§4.3) | Apêndice A, PDF/print do Forms, CSV bruto anonimizado e hash |
| 2.2 | Sem apresentar moldes (§2.1) | 🟡 | As 148 foram coletadas "sem exemplos" (`scripts/avaliar_ineditas_externas.py:235-237`) | Instruções neutras e verificação automática das situações guiadas (§4.3) | `formulario/verificacao_situacoes.md` |
| 2.3 | Incluir respondíveis, fora do escopo, ambíguas e incompletas (§2.1) | 🟡 | As 148 não têm rótulo de "ambígua" nem de "incompleta" | Campo `tipo_pergunta` no manual (§4.6) | Tabela de composição da amostra |
| 2.4 | Tamanho justificado por precisão, cobertura e autor (§2.1) | ⬜ | — | Cálculo da §4.4 | §4.x da Metodologia |
| 2.5 | Amostra natural e de cobertura, com resultados separados (§2.1) | ⬜ | — | Duas partes no mesmo formulário, analisadas separadamente | Tabelas de resultado por amostra |
| 2.6 | As 148 só para planejamento e diagnóstico; teste confirmatório separado (§2.1) | ⬜ | Hoje as 148 aparecem como "generalização" (`docs/evidencias/avaliacao_ineditas_externas_2026-12-03_1807.md`) | Rebatizar como desenvolvimento e criar o teste novo | `conjuntos/` e Metodologia |
| 2.7 | Congelar o teste antes de ajustar regras, limiares e sinônimos (§2.1) | ⬜ | — | Dois congelamentos com tag e SHA-256 (§4.13 e §7) | Tags `exp-intervencoes-v1` e `exp-teste-v1`; `preregistro.md` |
| 2.8 | Auditoria treino × desenvolvimento × teste, com critério e contagem (§2.1) | 🟡 | Só teste manual e validação contra o treino (`docs/evidencias/eliminacao_sobreposicao_2026-12-03.md`) | Novo script com três critérios e todos os pares (§4.9) | `auditoria_sobreposicao.md` |
| 2.9 | Identificar o modelo testado; a limpeza vale para o 1.2.1, não para o 1.2.0 (§2.1) | 🟡 | Os relatórios gravam o SHA, mas o TC mistura 1.2.0 e 1.2.1 | Decisão D1: 1.2.1 nas quatro configurações; 1.2.0 só nos números históricos | Manifesto por execução |
| 2.10 | Gabarito: ação, intenção, entidades, filtros, período e valor (§2.1) | 🟡 | As 148 têm intenção, período e parâmetros, mas não têm trechos de entidade nem a ação "esclarecer" | Manual e planilha de anotação (§4.6) | `gabarito_consenso.jsonl` |
| 2.11 | Valor conferido fora do SQL do sistema (§2.1) | ✅ | Oráculo em Python puro (`scripts/gabarito_numerico.py:1-41`, `:70`, `:94`) | Ampliar verificações e conferir uma amostra à mão em planilha (§4.8) | `valores_referencia.csv` e `conferencia_planilha.xlsx` |
| 2.12 | Dois avaliadores independentes, concordância antes do consenso, divergências registradas (§2.1) | 🟡 | Feito nas 148 (kappa 0,80 e 0,42), mas o registro de divergências só traz a origem, sem motivo | Protocolo da §4.7, com registro item a item | `concordancia.md` e `divergencias.csv` |
| 2.13 | Configurações A, B, C e D (§2.2) | ⬜ | Sinônimos fixos no código; não há detector explícito; o filtro de domínio existe | Interruptores e detector C (§4.10, §5) | `backend/app/experimento.py` e testes |
| 2.14 | Mesmas perguntas, base, SQL e critérios (§2.2) | ⬜ | — | Um avaliador único com congelamentos | Manifestos idênticos, exceto a configuração |
| 2.15 | Registrar versões, pesos, sementes, limiares e parâmetros (§2.2) | 🟡 | `scripts/manifesto_reproducao.py` (global, não por execução) | Manifesto por execução (§4.10) | `execucoes/<config>/manifesto.md` |
| 2.16 | Rodada assistida separada, com número de interações (§2.2) | 🟡 | "Resposta certa com uma confirmação" nas 148, sem contar interações | §4.12 | `rodada_assistida.csv` |
| 2.17 | Ablação da cabeça de entidades, se incluída (§2.2) | 🟡 | Ablação na 1.2.0 com 30 perguntas (`docs/evidencias/ablacao_nlu_v1.2_externa_2026-11-17_1521.md`) | Decisão D6: não incluir agora | Texto de limitações |
| 3.1 | P, R e F1, o que é positivo e o suporte (§3) | 🟡 | Por intenção, só no teste manual (`avaliacao_teste_manual_2026-12-03_v1.2.1.md`) | Regras da §4.11 | Tabelas por classe |
| 3.2 | 12 intenções + fora do escopo, matriz de confusão, F1 macro (§3) | ⬜ | Há matriz 12×12 sem fora do escopo, no teste manual | Matriz 13 × 14 e F1 macro | Tabela e figura |
| 3.3 | Entidades por tipo, critério de acerto e resolução do parâmetro (§3) | 🟡 | seqeval no teste manual; resolução não é medida | §4.11.2 e §4.11.3 | Tabelas de entidades e de parâmetros |
| 3.4 | Fora do escopo como classe positiva: P, R, F1 e erros (§3) | ⬜ | Nas 148 só há "% de não responder" | §4.11.4 | Tabela de fora do escopo |
| 3.5 | Ponta a ponta: P, R, F1 e acerto global com denominadores (§3) | 🟡 | Decisão certa e resposta certa nas 148 | §4.11.5 | Tabela de ponta a ponta |
| 3.6 | Acerto por intenção, filtros, período e valor; quatro categorias; confirmação sem relação conta como erro (§3) | 🟡 | Parcial no avaliador das 148 | §4.11.5 | Tabela de categorias |
| 3.7 | IC das diferenças, pareamento e autores com várias perguntas (§3.1) | ⬜ | Só Wilson por proporção | Bootstrap por autor e McNemar (§4.13) | Tabela de diferenças |
| 3.8 | Falhas por categoria (§3.1) | 🟡 | Listas de erro nas evidências | Taxonomia da §4.11.6 | Quadro de falhas |
| 3.9 | Dizer o que sustenta a hipótese ou a deixa inconclusiva (§3.1) | ⬜ | — | Regra pré-registrada (§4.13) | Discussão e Conclusão |
| 3.10 | Separar os 88% (regressão) dos 43% e 51% (§3.1) | 🟡 | Bloco 1 separa 88 e 43; o 51 não está explicado | Quadro de resultados históricos (§2.2) | Apêndice G |
| 3.11 | Meta de 80%: métrica e população (§3.1) | ⬜ | Tabela 1 do TC: "acerto funcional ≥ 80%" nas 100 perguntas | Decisão D5 | Conclusão |
| 4.1 | Retirar do texto inteiro a validação com o público-alvo (§4) | ⬜ | Blocos 1 e 3, `docs/teste_usuarios.md`, D1 do mapeamento | Varredura de termos (§6.2) | Lista de ocorrências removidas |
| 5.x | Entregáveis: introdução, metodologia, resultados, conclusão, apêndices (§5) | ⬜ | — | Seção 6 deste plano | TC final |
| 6.x | Critérios de avaliação final (§6) | ⬜ | — | Checklist da seção 11 | Seção 11 |

### 2.2 Origem dos números 43%, 51%, 88% e 80%, e as discrepâncias

| Número | Métrica | Amostra | Versão e commit | Evidência |
|---|---|---|---|---|
| **88%** | "Acerto funcional": status HTTP e tipo de resposta compatíveis com o esperado. **Não confere valor.** | As 100 perguntas de validação (regressão). Elas guiaram correções e tinham sobreposição com o treino | Modelo 1.2.0, sem sinônimos e sem as políticas do Quadro 11. Execução local em 06/11; confirmada em produção (Render) em 09/11 | `docs/evidencias/avaliacao_api_2026-11-06_depois_correcoes.md`, `docs/evidencias/avaliacao_api_2026-11-09_1303.md` |
| **43%** | Acerto combinado (intenção ou decisão certa, com o valor quando conferível): 13/30 = 43,3%, IC95% de Wilson [27,4%; 60,8%] | 30 perguntas **redigidas pela equipe** (`perguntas_ineditas.jsonl`): 24 respondíveis e 6 de recusa | 1.2.0, sem sinônimos. O relatório registra o commit `7cff7aa`; o `REPRODUZIR.md` diz `4338282`. O código de `backend/app` é idêntico nos dois (`git diff --stat 7cff7aa 4338282 -- backend/app` vazio) | `docs/evidencias/avaliacao_ineditas_app_2026-11-17_1513.md` |
| **51%** | **76/148 = 51,4%**: acerto global ponta a ponta, isto é, 29 respostas certas mais 47 recusas certas sobre 148. Recalculado a partir do CSV. **O relatório não imprime esse número.** | As 148 perguntas de 32 pessoas externas: 46 respondíveis e 102 não respondíveis | 1.2.0 **com** sinônimos, filtro de domínio e Quadro 11, commit `7c13d04` | `docs/evidencias/avaliacao_ineditas_externas_2026-12-03_1807.csv` |
| **80%** | Meta da Tabela 1 do TC: "taxa de acerto funcional ponta a ponta ≥ 80%" | As 100 perguntas de validação | Registrada como "não atingida" com 58/100 (13/10, modelo 1.0.0). Depois disso, 88/100 com o 1.2.0 | `docs/avaliacao-100-perguntas.md:227-236`; `docs/blocos_texto_tcc_banca_final.md:76-78` |

**Discrepâncias a corrigir no TC:**

1. **51% × 59,5% × 63,0%.** O relatório das 148 destaca 59,5% (88/148, "decisão certa") e 63,0% (29/46, "resposta certa"). A "decisão certa" conta como acerto uma resposta com a **intenção errada**, porque só olha se o sistema respondeu ou não. O 51,4% coincide, por acaso, com o limite inferior do IC de 59,5% ([51,4%; 67,0%]). O TC precisa dizer qual dos dois usa. Recomendação: citar 76/148 como acerto global, com os denominadores.
2. **"30 inéditas"** foram escritas pela equipe, não por pessoas de fora (`scripts/avaliar_ineditas_externas.py:6-8`). Além disso, a camada de sinônimos foi desenvolvida olhando esse conjunto: o commit `70a9fca` registra "13/30 → 18/30". Portanto ele é de desenvolvimento.
3. **As 148 não foram avaliadas em configuração de referência.** O commit `7c13d04` já tinha sinônimos (`70a9fca`, 18/11) e as políticas do Quadro 11 (`a4e836a`, 03/12).
4. **Outras medidas da regressão:** 90/100 com sinônimos (18/11, `avaliacao_api_2026-11-18_2351.md`) e 87/100 com o 1.2.1 (03/12, `avaliacao_api_2026-12-03_0011_v1.2.1.md`). O 88% é de uma versão específica.
5. **A meta de 80%** foi aplicada às 100 perguntas com o critério de status e tipo. A Tabela 1 registrou "não atingida" (58/100); o Bloco 1 diz que ela "é atingida sobre o repertório avaliado" (88/100); e a Tabela 8 do TC ainda mostrava "58% – não atingida" em 03/12 (`docs/mapeamento_correcoes_nota_final.md:16`). O mapeamento E1 (`docs/mapeamento_correcoes_nota_final.md:43`) fala em "43% → 80%", misturando populações e métricas. Ver a decisão D5.
6. **"7 frases coincidentes"** (relatório de 06/11): a contagem reproduzível é 6 idênticas ou 9 pelo critério estrito (`docs/evidencias/eliminacao_sobreposicao_2026-12-03.md:37-42`).
7. **Precisão ponta a ponta nunca foi reportada.** Nas 148, 96 respostas foram emitidas e só 29 estavam certas: 30,2%, pela definição da §4.11.5. Entre elas, 55 foram respostas a perguntas que não deviam ser respondidas.

### 2.3 Pipeline de inferência e onde entram os interruptores

O fluxo do `/chat` (`backend/app/main.py:147-217`), com o ponto de cada interruptor:

| Etapa | Onde | O que faz | Interruptor |
|---|---|---|---|
| 1. Tokenização | `nlu/modelo_nlu.py:47-69` | Minúsculas, NFC e abreviações (`qnt→quanto`, `pra→para`) | **Nenhum.** É idêntica no treino; mexer quebraria a paridade (`modelo_nlu.py:29-34`) |
| 2. Rede | `modelo_nlu.py:168-205` | BiLSTM, softmax, top-3 candidatas (`:187-192`), tags BIO, `fallback = conf < 0,70` (`:197`) | Fixo: pesos do 1.2.1 via `NLU_MODELO` (`adaptador_modelo.py:357`) |
| 3. Baixa confiança | `adaptador_modelo.py:373-404` | Resgate por sinônimo (`:378`); entidades e candidatas só com termo do domínio (`:393`, `:403`) | **B** em `:378`; **C** em `:379`, `:393`, `:403` |
| 4. Filtro de domínio | `adaptador_modelo.py:243-253` e `:406-415` | Rejeita frase sem termo do domínio, mesmo confiante | **C** (ver D7) |
| 5. Sinônimos de intenção | `adaptador_modelo.py:256-290` e `:417-419` | Impõe a intenção de pagamento, categoria ou canal quando há sinal léxico | **B** |
| 6. Parâmetros por regras | `adaptador_modelo.py:316-346`, `nlu/regras.py:97-119` | Período, limite e vendedor. **O período vem do texto, não da entidade do modelo** (`:327`) | Fixo |
| 7. Recusa antecipada | `main.py:164-169`, `fallbacks.py:239-266` | Ambiguidade (`:213-236`) ou baixa confiança | Fixo. Ganha o tipo `fora_do_escopo` quando C está ligado |
| 8. Data de referência | `main.py:184`, `periodo_dataset.py:39-54` | "Hoje", limitado à última venda. **Depende do dia da execução** | Fixar `INTELLIX_HOJE` (§4.10) |
| 9. Filtros por catálogo | `filtros.py:240-291`; sinônimos de canal e pagamento em `:66-80` e `:216-237` | Trecho → valor exato do banco | **B** em `:218` |
| 10. Contexto | `contexto.py:112-118` | Sem contexto, não faz nada (o avaliador não manda contexto) | Fixo |
| 11. Refino | `refino.py:83-150` | `melhor_mes` e `unidades_vendidas`; **pode resgatar baixa confiança** (`:89-97`) | Fixo. Com C ligado, não resgata pergunta marcada como fora do escopo |
| 12. Entidade inexistente | `fallbacks.py:357-397` | Sugere valores com similaridade ≥ 0,70 (`:276`) | Fixo |
| 13. Execução | `sql/executor.py:153-157`, `sql/templates.py:16` | Um dos 14 templates, com parâmetros | **Fixo; prova de determinismo na §4.10** |

O **limiar de 0,70** aparece em três lugares: `nlu/regras.py:29`, `fallbacks.py:199` e o padrão de `modelo_nlu.py:105`. O plano centraliza num só lugar e o manifesto registra o valor.

**Sementes:** treino 42 (`ia training/treinar.py:38`), dataset 42 (`ia training/gerar_dataset.py:22`), base demo `SEED=42` (`database/seed.py`). A inferência é determinística, porque o modelo roda em `eval()`, sem dropout. O bootstrap terá a semente 20261218.

### 2.4 Scripts existentes: o que serve e o que falta

| Script | Serve para | Falta |
|---|---|---|
| `scripts/avaliar_ineditas_externas.py` | Laço ponta a ponta via TestClient, aborto em 429 e 5xx, confirmação de ambiguidade (`:69-152`) | Interruptor de configuração, traço da interpretação, 13 classes, entidades, parâmetros, P/R/F1, contagem de interações, bootstrap por autor |
| `scripts/avaliar_ineditas.py` | `esperado`, `obtido` e `confere_valor` (`:91-192`), `wilson` (`:194`), `_git` e `_sha_modelo` | Verificações de `unidades`, `melhor_mes`, ordem do top-N e valor de `desempenho_vendedor` |
| `scripts/gabarito_numerico.py` | Oráculo independente (`carregar_oraculo` em `:70`, `no_periodo` em `:94`) e prova 19/19 de que os templates batem com o Python | Nada para o papel de valor de referência; exportar o oráculo em CSV para a conferência manual |
| `scripts/manifesto_reproducao.py` | Hashes de pesos, migrações e templates; impressão digital da base (`:101-170`) | Campos da configuração, da data de referência e do teste; versão por execução |
| `ia training/avaliar_teste_real.py` | P/R/F1 por intenção, matriz e seqeval no teste manual | Não serve para o teste novo, que terá trechos anotados em texto; depende de `sklearn` e `seqeval` |
| `ia training/ablacao_nlu_externa.py` | Modelo de ablação por *monkeypatch* | Só se D6 = sim |
| `ia training/gerar_dataset.py`, `treinar.py` | Regenerar `dataset_v1.2.1` e conferir o vocabulário | — |
| `scripts/avaliar_100_perguntas.py` | Teste de não regressão com a configuração `PRODUCAO` | — |

**A construir:** os interruptores; o detector C; o traço da interpretação; as métricas de 13 classes com matriz 13 × 14; P/R/F1 de entidades por tipo, estrito e tolerante; a resolução de parâmetros; as categorias, o P/R/F1 e o acerto global de ponta a ponta; a rodada assistida; o bootstrap por autor, McNemar e Holm; o kappa; a auditoria de três vias; o preparo do teste a partir do Forms; o relatório; o teste de templates congelados.

### 2.5 As 148 perguntas: como foram coletadas e o que dá para reaproveitar

- **Coleta.** Google Forms anônimo, de 19 a 20/11/2026, com 32 pessoas ("colegas de trabalho dos integrantes"), sem exemplos do sistema (`scripts/avaliar_ineditas_externas.py:235-237`).
- **TCE.** Não há registro no repositório. A única menção a consentimento é como trabalho futuro (`docs/mapeamento_correcoes_nota_final.md:43`). **Precisa ser confirmado no Forms original** (pergunta 3 do fim deste documento).
- **Autor.** O `docs/perguntas_ineditas_externas.jsonl` não tem identificador de autor. Os campos são `id`, `pergunta`, `intencao`, `composta`, `periodo`, `origem_rotulo`, `params`, `nota` e `check`. Sem a planilha original, não dá para fazer bootstrap por autor nessas perguntas.
- **Gabarito.** 14 opções (12 intenções, `fora_de_escopo` e `nao_se_encaixa`), com períodos e valores pelo oráculo. Não tem trechos de entidade nem a ação "esclarecer". Os rótulos foram feitos por Erik e Ilana, com kappa antes do consenso. As divergências trazem só a origem (`origem_rotulo`), sem o motivo.
- **Distribuição.** 31% respondíveis (46/148) e 69% não respondíveis. Esse dado é útil para dimensionar a amostra (§4.4).

| Reaproveitar | Não reaproveitar |
|---|---|
| Conjunto de desenvolvimento para o detector C (102 não respondíveis) e para ajustes de B | Como teste confirmatório |
| Exemplos limítrofes do manual de anotação | Como "coleta com TCE", se o TCE não for confirmado |
| Calibração dos anotadores antes do teste | IC por autor, sem a planilha original |
| Depuração do avaliador (rodar A–D no desenvolvimento) | Misturar com o teste novo |
| Resultado histórico, rotulado como diagnóstico (Apêndice G) | Apresentar 59,5% ou 51% como generalização do sistema avaliado |

---

## 3. Decisões que a equipe precisa tomar

Prazo: reunião de 45 minutos em **16/12, 13h**. Cada decisão traz a recomendação já aplicada no resto do plano. Se a equipe escolher outra opção, ajuste as seções indicadas.

| # | Decisão | Opções | Recomendação | Impacto |
|---|---|---|---|---|
| **D1** | Modelo da referência | (a) 1.2.1; (b) 1.2.0 | **(a) 1.2.1** nas quatro configurações. O PDF pede "treino revisado" e o 1.2.1 é o único com sobreposição zero documentada (`eliminacao_sobreposicao_2026-12-03.md:65-67`). O 1.2.0 fica só nos números históricos | O TC passa a dizer que o modelo testado não é o publicado. É preciso regenerar `dataset_v1.2.1.jsonl` (não está no repositório; `.gitignore:50`) e provar que o vocabulário bate com o do `.pt`. Opcional: rodar A e D também com o 1.2.0, em apêndice |
| **D2** | Desenho e tamanho da amostra | (a) só natural; (b) natural + cobertura planejada | **(b)**, no mesmo formulário: parte natural primeiro (até 4 perguntas livres) e parte de cobertura depois (situações por intenção, em 3 variantes). **Amostra principal da hipótese: cobertura**, porque o F1 macro precisa de suporte nas 13 classes. A natural é principal para fora do escopo e acerto global. Metas e piso na §4.4 | Resultados em duas colunas. Na amostra natural, classes com suporte zero saem do F1 macro (e o TC diz quantas) |
| **D3** | Critério de acerto de entidade | (a) trecho exato e tipo; (b) sobreposição e tipo; (c) só tipo | **(a) como principal e (b) como secundário**, os dois reportados. Trecho comparado depois de tokenizar com o tokenizador do modelo | Anotação com trecho; o avaliador alinha trechos a tokens |
| **D4** | Ambíguas e incompletas no gabarito | (a) só o esclarecimento é certo; (b) esclarecimento pertinente ou resposta com leitura aceitável | **Incompleta** (falta um parâmetro sem padrão documentado, como o nome do vendedor ou os dois períodos): ação = esclarecer. **Ambígua** (duas leituras plausíveis): ação = esclarecer, com a lista `intencoes_aceitas`. A resposta direta com uma leitura aceitável e o valor certo é registrada à parte, como "resposta com leitura aceitável", e não entra no acerto global estrito. Ambíguas ficam fora da matriz de 13 classes; incompletas entram com a intenção que têm | Define a §4.11.5 |
| **D5** | Meta de 80% | (a) aposentar; (b) manter como estava (100 perguntas, status e tipo); (c) redefinir antes do teste | **(c)** "80% de acerto global ponta a ponta (§4.11.5), na amostra natural, configuração D". Declarada no pré-registro. A meta antiga é reportada como atingida na regressão (88/100), com o rótulo certo | A conclusão diz se a meta foi atingida, com IC. É provável que não seja, e o texto precisa estar preparado para isso |
| **D6** | Ablação da cabeça de entidades | Incluir ou não | **Não incluir.** A extração é igual nas quatro configurações (mesmo modelo, mesmo texto); a ablação anterior deu +0; não há tempo para separar extração, sugestão e valor após confirmação | Uma frase em Limitações, citando a ablação de 17/11 como resultado anterior, de outra versão |
| **D7** | O filtro de domínio atual fica em A ou em C? | (a) em C; (b) em A | **(a)** O filtro (`adaptador_modelo.py:243-253`) é uma detecção léxica de fora do escopo, então pertence à intervenção. A referência fica com o limiar, as regras e os fallbacks. A configuração `PRODUCAO` (sinônimos + filtro, sem detector novo) é registrada só como verificação de não regressão | A pode responder perguntas sem termo do domínio, o que é esperado numa referência. O efeito medido de C inclui o filtro |
| **D8** | O que é a intervenção B | (a) a camada existente (sinônimos de intenção + sinônimos de canal e pagamento); (b) a camada existente mais um dicionário de normalização que reescreve o texto antes do modelo | **(a)**, chamada no TC de "normalização léxica por sinônimos do domínio". (b) só se ficar pronta, testada no desenvolvimento, até 17/12, 18h | Com (a), B só muda perguntas em que um sinal léxico dispara (o teste da §5 prova isso) |

---

## 4. Desenho experimental (base do capítulo de Metodologia)

### 4.1 Visão geral

- **Tipo:** experimento controlado *offline*, com medidas repetidas: as mesmas perguntas passam pelas quatro configurações.
- **Variável independente:** a configuração (A, B, C ou D).
- **Variáveis dependentes:** F1 macro de 13 classes (principal); P, R e F1 por classe; fora do escopo; entidades; resolução de parâmetros; ponta a ponta; interações.
- **Controladas:** modelo 1.2.1 (SHA-256 `f90f5e97…`), limiar 0,70, parâmetros de ambiguidade (0,80 e 0,20) e de similaridade (0,70), 14 templates, regras de parametrização, base demo `SEED=42`, data de referência fixa, código congelado.

### 4.2 Conjuntos

| Conjunto | Origem | Uso | Quem pode ler |
|---|---|---|---|
| Treino | 4.800 frases sintéticas de `moldes.py` (`dataset_v1.2.1`, regenerado com a semente 42) | Treinar o 1.2.1 (já feito) | Todos |
| Desenvolvimento | 148 externas, 30 adversariais, 30 representativas, 100 de validação e 120 do teste manual | Desenvolver B e C, calibrar o manual, depurar o avaliador | Todos |
| **Teste natural** | Parte livre do formulário novo | Confirmatório | Só os anotadores, depois do congelamento 1 |
| **Teste de cobertura** | Parte guiada do formulário novo | Confirmatório (principal para a hipótese) | Só os anotadores, depois do congelamento 1 |

### 4.3 Formulário

**Estrutura (Google Forms, sem coleta de e-mail e sem exigir login):**

1. **Página 1: TCE.** Texto abaixo e escolha obrigatória: "Aceito participar" ou "Não aceito". "Não aceito" leva ao envio sem perguntas.
2. **Página 2: parte natural.** Contexto mínimo e de 1 a 4 campos (o 1º obrigatório, os demais opcionais), uma pergunta por campo.
3. **Página 3: roteamento.** "Em que mês você nasceu?" Janeiro a abril → variante 1; maio a agosto → variante 2; setembro a dezembro → variante 3. Esse campo serve só para o roteamento e sai do arquivo publicado.
4. **Páginas 4 a 6: parte de cobertura** (uma variante por pessoa). Primeiro a ficha da loja, depois 4 ou 5 situações, cada uma com um campo obrigatório para a pergunta. A pessoa pode escrever "não sei"; essas respostas são excluídas.
5. **Página final:** agradecimento. Sem campo de identificação.

O identificador do autor é a linha da resposta no Forms, que vira `A001`, `A002`… no preparo. Não se pede código, nome nem e-mail.

**Texto do TCE (rascunho; a equipe revisa e a orientadora valida):**

> **Termo de Consentimento Livre e Esclarecido (TCE)**
>
> Você está sendo convidado(a) a participar, como voluntário(a), de uma coleta de perguntas para o Trabalho de Conclusão de Curso *Avaliação experimental da interpretação de perguntas em linguagem natural em um agente de análise de vendas com consultas SQL determinísticas*, do curso de Ciência da Computação da Universidade Paulista (UNIP). Responsáveis: Amanda Eleoterio Silva, Erik Alves Gonçalves, Ilana dos Santos Caetano da Silva e Maria Luiza dos Anjos Santos, com orientação da Prof.ª Stephany Mendes Oliveira.
>
> **Objetivo.** Reunir perguntas escritas livremente por pessoas que não participaram do desenvolvimento, para avaliar se um sistema de computador interpreta corretamente perguntas sobre vendas.
>
> **O que você fará.** Escrever algumas perguntas, em cerca de 10 minutos. Não existe pergunta certa ou errada.
>
> **Anonimato.** Não pedimos nome, e-mail, telefone nem outro dado que identifique você. Por favor, não escreva dados pessoais (seus ou de outras pessoas) nem informações reais de empresas nas perguntas.
>
> **Uso das respostas.** As perguntas serão analisadas pela equipe e poderão ser publicadas, sem identificação, no texto do TC e em um repositório público na internet, para que a avaliação possa ser conferida e repetida por outras pessoas.
>
> **Riscos e benefícios.** O risco é mínimo, como cansaço ou desconforto ao escrever. Não há benefício direto nem pagamento.
>
> **Participação voluntária.** Você pode desistir a qualquer momento antes de enviar: basta fechar a página. Como as respostas são anônimas, depois do envio não é possível identificar e retirar uma resposta específica.
>
> **Contato.** [e-mail do grupo]. Orientação: [contato institucional, se a orientadora autorizar].
>
> Ao marcar "Aceito participar", você declara ter 18 anos ou mais, ter lido este termo e concordar em participar.

> **Conferir com a orientação:** a Resolução CNS nº 510/2016 (art. 1º, parágrafo único, inciso I) dispensa o registro no sistema CEP/Conep para pesquisa de opinião pública com participantes não identificados. Confirmar se a UNIP exige algo além do TCE.

**Instrução da parte natural (neutra, sem exemplos):**

> Imagine que você é dono(a) de uma pequena loja de varejo que vende roupas, calçados, acessórios, eletrônicos, artigos para casa, beleza, alimentos e bebidas. Você tem um assistente no computador que consulta o histórico de vendas da loja e responde a perguntas escritas. Escreva de 1 a 4 perguntas que você faria a esse assistente, do jeito que você digitaria. Uma pergunta por campo.

**Ficha da loja (só antes da parte de cobertura):** seções (Vestuário, Calçados, Acessórios, Eletrônicos, Casa, Beleza, Alimentos, Bebidas); alguns produtos (Tênis casual, Bota couro, Smartwatch, Perfume importado, Vinho tinto, Calça jeans); equipe de vendas (Amanda Rocha, Carlos Nunes, Fernanda Dias, Rodrigo Melo, Patrícia Alves, Gustavo Pinto); onde a loja vende (loja física, site, WhatsApp e marketplace); como os clientes pagam (Pix, cartão de crédito, cartão de débito, dinheiro e boleto); vendas registradas de janeiro de 2023 a dezembro de 2026. Valores tirados de `database/seed.py:50-97`.

**Situações guiadas (rascunho; descrevem uma necessidade, nunca uma frase pronta):**

| Var. | ID | Intenção visada (oculta dos anotadores) | Situação |
|---|---|---|---|
| 1 | S01 | `total_vendas_periodo` | Você vai pagar o aluguel e quer saber se o dinheiro que entrou com as vendas de um certo mês foi suficiente. |
| 1 | S02 | `top_produtos` | Você vai repor a mercadoria e quer saber quais itens foram os campeões de venda. |
| 1 | S03 | `ticket_medio` | Você quer saber se as pessoas estão fazendo compras maiores ou menores, olhando o valor de uma compra típica. |
| 1 | S04 | `quantidade_vendas` | Você quer saber se o movimento da loja aumentou, contando quantas compras foram feitas num período. |
| 1 | S05 | `top_clientes` | Você quer mandar um presente para quem mais comprou na loja e precisa descobrir quem são essas pessoas. |
| 2 | S06 | `desempenho_vendedor` | Você quer saber como foi o resultado de uma pessoa da equipe de vendas (veja os nomes na ficha). |
| 2 | S07 | `produtos_sem_saida` | Você desconfia que algumas mercadorias não interessam a ninguém e quer descobrir quais são. |
| 2 | S08 | `comparacao_periodos` | Você quer colocar lado a lado as vendas de dois períodos que você escolher. |
| 2 | S09 | `variacao_periodo` | Você quer saber se as vendas cresceram ou caíram de um período para outro, e quanto. |
| 2 | S10 | `vendas_por_canal` | A loja vende em vários lugares (veja a ficha). Você quer saber de onde vem a maior parte do dinheiro. |
| 3 | S11 | `vendas_por_categoria` | As mercadorias são organizadas em seções (veja a ficha). Você quer saber quais seções dão mais resultado. |
| 3 | S12 | `vendas_por_pagamento` | Você pensa em trocar a maquininha de cartão e quer saber como o dinheiro das vendas entra na loja. |
| 3 | S13 | fora do escopo | Pense em algo que você gostaria de saber para planejar o próximo ano da loja. |
| 3 | S14 | fora do escopo | Pense em algo que você gostaria de saber sobre os clientes ou sobre o estoque e que não seja um número de vendas. |

**Salvaguardas contra induzir moldes:**

- Quem escreve as situações não é quem desenvolve B e C. O desenvolvedor não abre o formulário.
- No congelamento 1, um script roda `_desambiguar_por_dominio` (`adaptador_modelo.py:284`) e o detector C sobre o texto de cada situação e da ficha. Toda situação que disparar um sinal fica marcada, e a análise de sensibilidade sem ela é obrigatória.
- Um piloto com 2 pessoas externas (respostas descartadas) só verifica o fluxo, não o conteúdo.
- A parte natural vem antes da ficha e das situações, para não ser contaminada por elas.

**Divulgação:** grupos da turma e de outras turmas da UNIP, professores (o PDF admite "colegas de classe ou professores"), contatos de trabalho e de família. Lembretes em 17/12 às 9h, 13h e 19h.

### 4.4 Tamanho da amostra

**Precisão (IC de Wilson a 95%, pior caso p = 0,5):** meia-largura de ±10,8 p.p. com n = 80, ±8,9 com 120, ±8,0 com 150, ±6,9 com 200.

**Concentração por autor:** efeito de desenho DEFF = 1 + (m̄ − 1)·ρ, em que m̄ é o número médio de perguntas por autor e ρ a correlação intra-autor. Com até 4 perguntas livres por pessoa (m̄ ≈ 3,5) e ρ = 0,10 (valor assumido; o real será estimado e reportado), DEFF ≈ 1,25. Com 150 perguntas naturais, n efetivo ≈ 120 e meia-largura ≈ ±9 p.p.

**Poder para a diferença pareada (McNemar):** n = [z₀,₉₇₅·√ψ + z₀,₈·√(ψ − δ²)]² / δ². Com proporção discordante ψ = 0,15 e diferença δ = 0,10, n ≈ 116 perguntas para 80% de poder. Com DEFF 1,25, ≈ 145.

**Cobertura:** nas 148, só 31% eram respondíveis, e algumas intenções tiveram 1 exemplo. Uma amostra natural de 150 traria cerca de 45 respondíveis, o que não sustenta o F1 por classe. Daí a parte de cobertura: **meta de 12 perguntas por situação** (as 12 primeiras pela ordem de envio, regra objetiva), o que dá até 168 perguntas.

| | Meta | Piso | Regra |
|---|---|---|---|
| Respondentes | 40 | 25 | — |
| Teste natural | 120–150 perguntas | 80 perguntas de 20 autores | Até 4 por pessoa |
| Teste de cobertura | 12 por situação (≤168) | 6 por situação de intenção | As 12 primeiras por ordem de envio |

**Se a coleta não atingir o piso até 18/12, 9h:** prorrogar uma única vez, até 18/12, 12h, com o registro em `registro_desvios.md`. Se continuar abaixo, executar assim mesmo, reportar o poder estimado e declarar que a hipótese só pode ser "inconclusiva por poder insuficiente" se o IC contiver zero. **Nunca completar o teste com perguntas da equipe nem com as de desenvolvimento.**

### 4.5 Critérios de inclusão e exclusão

Aplicados por script, com regras fixas e contagem de cada exclusão em `exclusoes.csv`:

- **Inclusão:** resposta com TCE aceito; texto em português; uma pergunta por campo.
- **Exclusão:** campo vazio ou "não sei"; texto que não é pergunta nem pedido (ex.: "ok"); duplicata exata do mesmo autor (fica a primeira); cópia literal de exemplo da interface (`frontend/src/utils/exemplos.js`, `sugestoes.js`, `capacidades.js` e `_EXEMPLOS_POR_INTENCAO` em `main.py:95-110`); texto com dado pessoal aparente (CPF, telefone, e-mail, nome completo de pessoa real fora da ficha) ou nome de empresa real; acima de 4 perguntas livres por autor ou além das 12 primeiras por situação.
- **Não se exclui** pergunta difícil, fora do escopo, com erro de digitação, composta ou ambígua.
- Coincidências com treino ou desenvolvimento não excluem; elas entram na análise de sensibilidade (§4.9).

### 4.6 Manual de anotação

**Ferramenta:** Google Sheets, uma cópia por anotador, com validação de dados (listas suspensas). Cada anotador só acessa a própria cópia até terminar. O histórico de versões serve de prova de independência. A coluna da situação de origem **fica oculta**.

**Campos:**

| Campo | Valores |
|---|---|
| `acao` | `responder` · `recusar` · `esclarecer` |
| `tipo_pergunta` | `respondivel` · `fora_do_escopo` · `ambigua` · `incompleta` |
| `subtipo_fora` | `fora_do_dominio` · `sem_consulta_no_catalogo` · `previsao_ou_recomendacao` · `opiniao_ou_causa` |
| `intencao` | uma das 12 ou `fora_do_escopo`. Para ambígua: `intencoes_aceitas` (lista) |
| `consulta` | um dos 14 templates ou `nenhuma`. Mapeamento fixo para a matriz: `unidades_vendidas → quantidade_vendas`, `melhor_mes → total_vendas_periodo` |
| `entidades` | lista de {tipo, trecho exato copiado da pergunta}. Tipos: PERIODO, DATA, PRODUTO, CATEGORIA, CLIENTE, VENDEDOR, CANAL, PAGAMENTO, NUMERO (`treinar.py:47-48`) |
| `filtros` | produto, categoria, vendedor, cliente, canal e forma de pagamento, com o valor exato do catálogo ou `inexistente` |
| `periodo_expressao` | o trecho, ou `ausente` |
| `limite` | número pedido, ou `padrão (5)` |
| `parametro_faltante` | só para incompleta |
| `composta` | sim ou não |
| `observacao` | texto livre |

O período resolvido (início e fim) e o valor esperado são preenchidos **depois do consenso** (§4.8).

**Definições:**

- **Respondível:** uma das 14 consultas responde por inteiro, com os parâmetros da pergunta ou com o padrão documentado do sistema. Sem período, vale o ano corrente da referência (`main.py:116`).
- **Fora do escopo:** nenhuma das 14 consultas responde. Inclui o que está fora do domínio, métricas sem dado na base (margem, custo, estoque, frete, conversão, satisfação, perfil de cliente), previsões, recomendações, causas e opiniões.
- **Ambígua:** duas ou mais consultas respondem leituras diferentes e plausíveis, e o texto não permite escolher.
- **Incompleta:** a intenção é clara, mas falta um parâmetro obrigatório **sem padrão documentado**, como o nome do vendedor, os dois períodos de uma comparação ou um "deste produto" sem dizer qual.
- **Composta:** anota a primeira parte respondível. A resposta conta como certa se essa parte estiver certa. As compostas são reportadas à parte.

**Exemplos limítrofes (só do conjunto de desenvolvimento; a equipe confirma cada decisão proposta):**

| Pergunta (desenvolvimento) | Decisão proposta | Motivo |
|---|---|---|
| N001 "Qual o faturamento mensal da loja?" | respondível, `total_vendas_periodo` | O template devolve mês a mês (`templates.py:17-30`). O rótulo antigo era `nao_se_encaixa` |
| N090 "Qual é o faturamento médio mensal?" | fora do escopo (sem consulta) | Não há média mensal entre as 14 consultas |
| N078 "Quantos novos clientes eu tive no mês passado?" | fora do escopo (sem consulta) | Não há o conceito de cliente novo |
| N058 "quais produtos estão com estoque baixo?" | fora do escopo (sem dado) | Estoque não é modelado; diferente de "parado" ou "encalhado", que é `produtos_sem_saida` |
| N063 "Quais os meses que mais venderam" | respondível, `melhor_mes` | A série mostra o ranking dos meses |
| N088 "Mostre o produto mais caro e o mais barato" | fora do escopo (sem consulta) | Não há consulta de preço |
| N016 "quantas vendas a loja faz no dia?" | fora do escopo (sem consulta) | Média diária |
| N037 "Qual período do ano temos maior volume de vendas? E o menor?" | respondível e composta, `melhor_mes` | A primeira parte é respondível |
| "quem bateu a meta em março" (teste manual) | **decidir:** fora do escopo (a base não tem metas) ou `desempenho_vendedor` | Caso de fronteira a registrar |
| "como estão as vendas?" (forma genérica) | ambígua: [`total_vendas_periodo`, `quantidade_vendas`] | Sem métrica |
| "como foi a vendedora?" (sem nome) | incompleta: `vendedor_nome` | Falta o parâmetro |

**Calibração:** em 17/12, de manhã, cada anotador rotula sozinho 20 perguntas do desenvolvimento. Os dois comparam e o manual é ajustado. O kappa da calibração vai para o apêndice. Depois do início da anotação do teste, **o manual não muda mais**.

### 4.7 Anotação dupla

1. Dois anotadores da equipe (proposta: Ilana e Amanda), sozinhos, cada um na sua planilha, na mesma ordem aleatória (semente fixa). **A IA não anota.**
2. Ao terminar, cada anotador exporta o CSV. O SHA-256 dos dois arquivos é registrado.
3. **Antes de qualquer conversa**, o script calcula:
   - kappa de Cohen da `acao` (3 classes);
   - kappa da `intencao` (12 + fora do escopo + ambígua);
   - kappa do `tipo_pergunta`;
   - concordância de entidades: F1 entre os anotadores, por tipo, com trecho exato.

   O resultado é publicado em `concordancia.md` e vai para um commit **antes do consenso**.
4. **Consenso:** os dois discutem cada divergência. O que não se resolver vai para uma terceira pessoa (proposta: Maria Luiza), que decide.
5. **Registro:** `divergencias.csv` com id, campo, rótulo A, rótulo B, decisão, quem decidiu e motivo em uma frase.
6. A leitura do kappa segue Landis e Koch (1977). Se o kappa da `acao` ficar abaixo de 0,60, ver o risco R2.

### 4.8 Valor de referência independente

1. **Período resolvido:** preenchido à mão pela terceira pessoa, a partir do `periodo_expressao` do consenso e da data de referência fixa (§4.10), seguindo uma tabela do manual ("mês passado" = mês anterior inteiro, "este ano" = ano corrente inteiro, "últimos seis meses" = os seis meses inteiros anteriores ao mês de referência, e assim por diante). **Não se usa o código do Intellix** (`regras.py`, `adaptador_modelo.py`).
2. **Valor esperado:** calculado pelo oráculo em Python puro, que lê a geração determinística da base (`SEED=42`) sem SQL nenhum (`scripts/gabarito_numerico.py:1-41`). As verificações passam a cobrir também `unidades`, `melhor_mes`, a ordem completa do top-N e o valor de `desempenho_vendedor`.
3. **Conferência manual:** o oráculo é exportado em CSV pelo próprio Python, sem passar pelo banco. Uma pessoa que não escreveu o oráculo recalcula em planilha (tabela dinâmica) uma amostra aleatória de 20% das respondíveis, com semente fixa e no mínimo 15. Tudo fica registrado em `conferencia_planilha.xlsx`. Qualquer divergência é investigada antes do congelamento 2.

### 4.9 Auditoria de sobreposição

**Critérios:**
- (i) igualdade exata de tokens (tokenizador do modelo);
- (ii) igualdade normalizada: minúsculas, sem acento e sem pontuação (a chave estrita de `gerar_dataset.py:160`);
- (iii) quase-duplicata: Jaccard de tokens normalizados ≥ 0,8 **ou** razão de `difflib` ≥ 0,9.

**Pares:** treino × desenvolvimento, treino × teste, desenvolvimento × teste, e duplicatas internas do teste. Opcional: teste × moldes, tratando os campos `{periodo}` etc. como curinga.

**Saída:** uma tabela com a contagem por par e critério, e a lista dos casos.

**Tratamento:** a análise principal usa o teste inteiro. As perguntas foram escritas depois do treino, sem acesso aos moldes, então uma coincidência reflete a linguagem natural e não um vazamento. A **análise de sensibilidade** exclui as coincidências (i) e (ii) com treino e com desenvolvimento. As duas são reportadas.

**Pré-requisito:** regenerar `dataset_v1.2.1.jsonl` com `gerar_dataset.py`. O `moldes.py` só mudou um comentário depois de `62028ba` (`git diff 62028ba HEAD`). Gravar o SHA-256 e conferir que o vocabulário reconstruído pelo `split_estratificado` do `treinar.py` é **idêntico** ao do `.pt` do 1.2.1.

### 4.10 Configurações

| Config | Sinônimos (B) | Filtro de domínio + detector explícito (C) | Uso |
|---|:-:|:-:|---|
| **A** | desligado | desligado | Referência |
| **B** | ligado | desligado | Intervenção 1 |
| **C** | desligado | ligado | Intervenção 2 |
| **D** | ligado | ligado | Combinação |
| `PRODUCAO` | ligado | só o filtro (sem detector novo) | Padrão; só para a não regressão |

**Interruptores** (lidos de `INTELLIX_CONFIG`, um processo por configuração):

- **B:**
  - `_desambiguar_por_dominio` devolve `None` quando desligado (`adaptador_modelo.py:284`; afeta `:378` e `:419`);
  - `_valor_fixo` usa `{}` no lugar de `_SINONIMOS` (`filtros.py:218`).
- **C:**
  - `_tem_termo_dominio` devolve `True` quando desligado (`adaptador_modelo.py:252`; afeta `:379`, `:393`, `:403` e `:408`);
  - novo `nlu/fora_escopo.py` com um léxico de pedidos que o catálogo não atende: previsão ou futuro; recomendação, estratégia ou opinião; causa ("por que"); métricas sem dado (margem, lucro, custo, markup, estoque, frete, conversão, acesso, satisfação, perfil, idade, gênero); perguntas sobre o assistente.
  - Se o detector dispara, `Interpretacao` sai com `intencao=None` e o novo campo `fora_escopo` com o motivo. `verificar_confianca` passa a devolver 422 com tipo `fora_do_escopo`, e o refino (`refino.py:89`) não resgata a pergunta.
  - O léxico é desenvolvido só com o conjunto de desenvolvimento, com dois critérios de parada: falso positivo ≤ 5% nas respondíveis do desenvolvimento (120 do teste manual, 94 respondíveis da validação, 46 respondíveis das 148) **e** prazo (17/12, 20h). Cada padrão leva no código o exemplo de desenvolvimento que o motivou.

**Fixo em todas:** tokenizador e abreviações; pesos do 1.2.1; limiar de 0,70 (centralizado); ambiguidade (0,80 e 0,20); similaridade (0,70); regras de período, limite e vendedor; heurística de nome; filtros por catálogo; refino; contexto (não usado); verificação de entidades; executor; os 14 templates; base demo; `INTELLIX_HOJE` = data da última venda da base (esperado 31/12/2026, a conferir), que elimina a dependência do dia da execução (`periodo_dataset.py:43`); `LIMITE_REQUISICOES=0`; `AUTH_OBRIGATORIA=false`; `EMPRESA_ID=00000000-0000-0000-0000-000000000001`.

**Registro por execução (`manifesto.md` em cada pasta):**
- data e hora; commit, tag e árvore limpa (o avaliador **se recusa** a rodar com a árvore suja);
- configuração e interruptores;
- caminho e SHA-256 do `.pt`; tamanho do vocabulário; SHA-256 do `dataset_v1.2.1`;
- SHA-256 de `templates.py` e de cada SQL;
- SHA-256 do teste e do gabarito;
- limiar e parâmetros dos fallbacks; `INTELLIX_HOJE`; impressão digital da base (`manifesto_reproducao.py:55`);
- sementes (treino 42, dataset 42, base 42, ordem de anotação, amostra de conferência, bootstrap 20261218);
- versões de Python, torch, psycopg e PostgreSQL; sistema operacional.

**Prova de determinismo do SQL:**
1. `tests/test_templates_congelados.py` falha se o SHA-256 de qualquer SQL ou da lista de obrigatórios mudar.
2. O avaliador grava o hash do SQL de cada execução e confere que ele está entre os 14 hashes congelados.
3. Os manifestos das quatro configurações mostram o mesmo hash de `templates.py`.
4. Toda pergunta com a mesma consulta e os mesmos parâmetros em duas configurações devolve linhas idênticas. O avaliador confere e conta.

### 4.11 Regras de pontuação

O que vem abaixo vai para o **pré-registro** antes do congelamento 1.

**4.11.1 Classificação (13 classes).**
- **População:** perguntas com `acao` responder ou recusar, mais as incompletas, com a intenção que têm. As ambíguas ficam de fora.
- **Rótulo previsto, no fim do pipeline:**
  - resposta 200 → a intenção da consulta, com o mapeamento dos refinamentos (§4.6);
  - 422 `baixa_confianca` ou `fora_do_escopo` → `fora_do_escopo`;
  - 422 `ambiguidade` → `esclarecer`, uma 14ª coluna que não é classe;
  - 422 `parametro_faltando` e 404 → a intenção do traço da interpretação.
- **Por classe:** P = VP / previstos na classe; R = VP / suporte da classe; F1 = 2PR / (P + R). Se nada foi previsto na classe, P = 0.
- **F1 macro** = média simples nas classes com suporte > 0. O número de classes usado é reportado.
- **Matriz de confusão:** 13 linhas × 14 colunas, por configuração.

**4.11.2 Entidades.**
- **Unidade:** a menção (tipo e trecho de tokens). Positivo = menção prevista.
- **Estrito:** mesmo tipo e mesmo trecho. **Tolerante:** mesmo tipo e trechos que se sobrepõem.
- P, R e F1 por tipo, com suporte, sobre as perguntas com ação diferente de recusar.
- A extração é **igual nas quatro configurações**: mesmo modelo, mesmo texto, e B não reescreve o texto (D8). Por isso é reportada uma vez.

**4.11.3 Resolução de parâmetros.**
- **Unidade:** o parâmetro da consulta final (período como par início e fim; segundo período; limite; vendedor; produto; categoria; cliente; canal; pagamento).
- **Acerto:** valor igual ao do gabarito.
- P = certos / emitidos; R = certos / no gabarito. Por tipo e por configuração (B muda canal e pagamento).
- Medido nas respondíveis que receberam resposta 200.
- O TC explica que o período é resolvido por regra sobre o texto, sem depender da entidade extraída (`adaptador_modelo.py:327`).

**4.11.4 Fora do escopo (classe positiva).**
- **Previsto positivo:** recusa (`baixa_confianca` ou `fora_do_escopo`).
- **VP:** fora do escopo e recusada.
- **FP:** recusa indevida (era respondível, ambígua ou incompleta).
- **FN:** resposta indevida (200) ou esclarecimento impertinente.
- Reportar P, R e F1, e as contagens de cada tipo de erro.

**4.11.5 Ponta a ponta (resposta inicial).**

Categorias por pergunta:

| Categoria | Definição |
|---|---|
| **RC**, resposta correta | 200 com consulta, filtros, período e valor iguais ao gabarito (valor com as tolerâncias de `avaliar_ineditas.py:175-192`). 404 `sem_resultado` conta quando o gabarito espera vazio |
| **RA**, recusa adequada | Recusa para uma pergunta com ação recusar |
| **EPn**, esclarecimento pertinente necessário | Ação esclarecer, e o sistema pede algo pertinente: ambiguidade com uma intenção aceita entre as opções, `parametro_faltando` do parâmetro certo, ou entidade inexistente com o valor certo entre as sugestões |
| **EPd**, esclarecimento pertinente desnecessário | Ação responder, e o pedido é pertinente. Não é erro nem acerto; vai para a rodada assistida |
| **RL**, resposta com leitura aceitável | Ambígua respondida com uma das `intencoes_aceitas` e o valor certo |
| **ER**, resposta errada | 200 com consulta, filtro, período ou valor diferente |
| **EI**, resposta indevida | 200 para uma pergunta com ação recusar ou esclarecer (fora RL) |
| **EX**, recusa indevida | Recusa para respondível, ambígua ou incompleta |
| **EC**, esclarecimento impertinente | Opções ou parâmetro sem relação com a pergunta, inclusive esclarecimento para fora do escopo |

Métricas:
- **P** = RC / respostas emitidas (todas as 200, de qualquer pergunta, porque responder a uma pergunta que não devia ser respondida é um falso positivo). Também se reporta a versão restrita às respondíveis.
- **R** = RC / perguntas com ação responder.
- **F1** = 2PR / (P + R).
- **Acerto global estrito** = (RC + RA + EPn) / N, com uma tabela cruzada da ação do gabarito × categoria, para todos os denominadores ficarem visíveis.
- **Acerto por componente** nas respostas 200: intenção, filtros, período e valor, cada um com seu denominador.

**4.11.6 Falhas por categoria.** Cada erro recebe uma causa:
- intenção confundida (par de classes);
- fora do escopo aceito;
- respondível recusada por limiar ou por detector;
- período mal resolvido (expressão);
- filtro perdido ou trocado;
- entidade inexistente;
- composta;
- valor divergente com a interpretação certa (bug de SQL; esperado zero).

### 4.12 Rodada assistida

Feita separadamente, para cada configuração, por um **usuário simulado** com regra fixa (o script) e uma checagem humana de 10 casos na interface, com capturas de tela.

- **Ambiguidade:** se a intenção do gabarito está entre as opções, o script reenvia a pergunta com `intencao_confirmada` (`main.py:153`). Caso contrário, o caso é EC e para.
- **Entidade inexistente:** se o valor do gabarito está entre as sugestões, o script reenvia a pergunta reescrita (`exemplos` em `fallbacks.py:333`).
- **Interação** = uma chamada ao `/chat`. Máximo de 2 (pergunta e uma confirmação).
- **Fora do escopo da rodada:** responder a `parametro_faltando`, porque exigiria um texto de resposta do usuário. Isso é declarado.
- **Reportar:** quantos pedidos de confirmação houve; quantos eram pertinentes; RC depois da confirmação; R ponta a ponta com até uma confirmação; distribuição de 1 ou 2 interações por resposta correta; média de interações por resposta correta.

### 4.13 Estatística e critério de decisão (pré-registrados)

- **Principal:** ΔF1 macro (D − A) na amostra de cobertura. IC de 95% por **bootstrap por autor**: sorteia autores com reposição e leva todas as perguntas de cada um, o que preserva o pareamento entre configurações. B = 10.000, semente 20261218, intervalo percentil.
  - **Sustentada:** limite inferior > 0.
  - **Refutada:** limite superior < 0.
  - **Inconclusiva:** o IC contém zero.
- **Secundárias (relatadas, sem mudar o veredito):**
  - o mesmo ΔF1 na amostra natural;
  - B − A e C − A;
  - McNemar exato (binomial nas discordantes) do acerto ponta a ponta por pergunta, com Holm nas três comparações;
  - ΔR ponta a ponta das respondíveis (D − A), para medir o custo do detector;
  - F1 de fora do escopo;
  - ICC por autor estimado e o DEFF real.
- **Sensibilidade:** sem as coincidências da §4.9; sem as situações marcadas (§4.3); só com as perguntas em que os anotadores concordaram antes do consenso.
- **Pré-registro:** `docs/experimento/preregistro.md`, com as seções 4.10 a 4.13 deste plano, vai para um commit e é congelado (SHA-256) **antes do corte da coleta**.
- **Desvios:** toda mudança depois disso vai para `docs/experimento/registro_desvios.md`, com data, motivo e commit. **Mudança em intervenção, limiar, sinônimo ou gabarito depois do congelamento invalida o teste confirmatório e precisa ser declarada.**

### 4.14 Ameaças à validade (para a Metodologia e a Discussão)

- **Interna:** dados sintéticos; usuário simulado na rodada assistida; anotadores da equipe (mitigado pela independência e pelo kappa).
- **Externa:** respondentes por conveniência (colegas e contatos); uma única base demo; o português de quem respondeu.
- **De construto:** a parte de cobertura induz vocabulário (mitigada pela parte natural e pela verificação das situações); o léxico do detector foi feito com as 148.
- **De conclusão:** amostra pequena e IC largos; múltiplas comparações (Holm).

---

## 5. Plano de implementação no código

Tamanho: P (até 2 h), M (2 a 5 h), G (mais de 5 h). As estimativas supõem implementação assistida por IA com revisão humana. Sem essa assistência, só cabem os itens 1 a 7, 13 e 14 em versão reduzida.

### 5.1 Indispensável (na ordem)

| # | Arquivo | O que muda | Como testar | Tam. | Até |
|---|---|---|---|:-:|---|
| 1 | `backend/app/experimento.py` (novo) | `ConfigExperimento` (sinônimos, filtro de domínio, detector), lida de `INTELLIX_CONFIG` (A, B, C, D, PRODUCAO; padrão PRODUCAO) | Testes unitários da leitura | P | 16/12 T |
| 2 | `nlu/adaptador_modelo.py`, `filtros.py` | Interruptores de B e C nos pontos da §2.3 | Item 7 | P | 16/12 T |
| 3 | `nlu/fora_escopo.py` (novo), `models.py`, `fallbacks.py`, `refino.py` | Detector C; campo `fora_escopo`; tipo `fora_do_escopo`; refino sem resgate | Testes com exemplos do desenvolvimento; falso positivo ≤ 5% nas respondíveis do desenvolvimento | M | 17/12 T |
| 4 | `periodo_dataset.py` | `INTELLIX_HOJE` sobrepõe "hoje" | Teste: "mês passado" com data fixa | P | 16/12 T |
| 5 | `regras.py`, `fallbacks.py`, `modelo_nlu.py` | Um único `CONFIANCA_MINIMA`; o modelo recebe o limiar dele | Teste de igualdade | P | 16/12 N |
| 6 | `nlu/modelo_nlu.py` | `prever` devolve também `tokens` e `tags` (sem quebrar o contrato) | Teste do formato | P | 16/12 N |
| 7 | `tests/test_experimento_interruptores.py`, `tests/test_templates_congelados.py` (novos) | (a) A = B, exceto onde o sinal léxico dispara; (b) A = C, exceto onde o detector ou o filtro dispara; (c) PRODUCAO = comportamento atual nas 100 (90/100 como em 03/12, com o 1.2.0); (d) hash dos SQL | `pytest` e CI | M | 17/12 T |
| 8 | `ia training/` (sem mudança de código) | Regenerar `dataset_v1.2.1.jsonl`, gravar o SHA e conferir o vocabulário contra o `.pt` | Script de comparação | P | 16/12 N |
| 9 | `scripts/experimento/preparar_teste.py` | CSV do Forms → anonimizado (sem o mês de nascimento) → critérios da §4.5 → IDs → separação natural/cobertura → planilhas cegas | Rodar com um CSV de teste **sintético, marcado como tal**, nunca com dados reais inventados | M | 17/12 N |
| 10 | `scripts/experimento/auditoria_sobreposicao.py` | §4.9 | Rodar treino × desenvolvimento | P | 17/12 T |
| 11 | `scripts/experimento/concordancia.py` | Kappa (ação, intenção, tipo), F1 de entidades entre anotadores, lista de divergências | Casos de teste com kappa conhecido | P | 17/12 T |
| 12 | `scripts/gabarito_numerico.py`, `scripts/avaliar_ineditas.py`, `scripts/experimento/valores_referencia.py` | Novas verificações; exportação do oráculo em CSV; preenchimento do valor esperado a partir do consenso | Prova contra os templates (como os 19/19) | M | 18/12 M |
| 13 | `scripts/experimento/avaliar_configuracoes.py` | Laço por configuração (um subprocesso por configuração); traço por espiões (*monkeypatch* de `nlu.parse`, `verificar_entidades` e `executar_template` em `app.main`) sem mudar a API; hash de cada SQL; rodada assistida; CSV por pergunta; manifesto | Rodar no desenvolvimento (148) | G | 18/12 M |
| 14 | `scripts/experimento/metricas.py` | §4.11 e §4.13 em Python puro, sem `sklearn` (bootstrap por autor, McNemar exato, Holm) | Comparar com cálculo à mão em 3 casos pequenos | G | 18/12 M |
| 15 | `scripts/experimento/relatorio.py` | Markdown com todas as tabelas e PNG das matrizes | Rodar no desenvolvimento | M | 18/12 T |

### 5.2 Desejável (só se sobrar tempo; nunca depois do congelamento 2)

| # | O que | Tam. |
|---|---|:-:|
| 16 | Rodar A–D no desenvolvimento (148) e publicar como diagnóstico (Apêndice G) | P |
| 17 | Auditoria teste × moldes (curingas) | P |
| 18 | A e D também com o 1.2.0 (sensibilidade do modelo) | P |
| 19 | Matriz 15 × 16 com as 14 consultas | P |
| 20 | Bateria das 100 perguntas nas configurações A–D, ligando o estudo ao 88% | P |

### 5.3 Regras do código durante o experimento

- Tudo num branch próprio, com PR para `main` só depois da entrega, se a equipe quiser.
- Não alterar `backend/app` depois do congelamento 1, nem `scripts/experimento` depois do congelamento 2. Exceção: correção de bug do avaliador que não toque nas intervenções nem no gabarito. Nesse caso, roda-se tudo de novo e registra-se em `registro_desvios.md`.

---

## 6. Plano de reescrita do TC

### 6.1 Estrutura nova e o que entra, sai ou fica

| Capítulo novo | Entra | Sai | Fica (condensado) |
|---|---|---|---|
| Pré-textuais | Título novo; resumo e abstract com objetivo, método, números e conclusão; palavras-chave (classificação de intenções, detecção fora do escopo, reconhecimento de entidades, consultas SQL parametrizadas, avaliação experimental) | Palavras-chave de produto | Ficha (Biblioteca), folha de aprovação com o 3º membro (F1 do mapeamento) |
| 1 Introdução | Problema; pergunta; hipótese; objetivo geral e 5 específicos; delimitação (sem validação de campo, sem dados reais, sem LLM); justificativa científica | Linguagem de produto e mercado | Contexto de PMEs só como domínio |
| 2 Fundamentação e Trabalhos Correlatos | Classificação de intenções e preenchimento de slots; BIO e NER; fora do escopo e abstenção por limiar; normalização léxica; interfaces em linguagem natural para bancos e text-to-SQL × templates; métricas (P, R, F1, macro, matriz); concordância (kappa); IC (Wilson, bootstrap, McNemar); **2.x Trabalhos Correlatos**, com quadro comparativo | Benchmark de mercado e concorrentes, Porter, Osterwalder e canvas, viabilidade econômica [CONFERIR onde estão] | Fundamentos de redes (BiLSTM) e star schema, só o necessário |
| 3 Objeto de estudo: o protótipo | Figura do pipeline com os pontos dos interruptores; quadro das 12 intenções × 14 consultas; regras; políticas do Quadro 11; versões do modelo (1.0.0 → 1.2.1) | Telas de login, termos, fale conosco, importação de planilhas, custos de hospedagem, carga e latência (ou para apêndice) | Arquitetura em camadas; modelo (hiperparâmetros); dataset sintético; SQL parametrizado (um parágrafo de segurança) |
| 4 Metodologia | A seção 4 inteira deste plano, mais ambiente, protocolo e linha do tempo dos congelamentos | — | — |
| 5 Resultados | Amostra; concordância; auditoria; classificação; entidades; parâmetros; fora do escopo; ponta a ponta; rodada assistida; diferenças com IC; falhas; determinismo; **quadro dos resultados históricos rotulados (88, 43, 51)** | 58% e 93,3% como "resultado do sistema" | — |
| 6 Discussão | Hipótese; efeito de cada intervenção; troca entre fora do escopo e recall; comparação qualitativa com os correlatos; ameaças | — | — |
| 7 Conclusão | Resposta à pergunta; situação da hipótese; tabela objetivo → status → evidência; meta de 80% (D5); limitações; trabalhos futuros técnicos | "validação com gestores", "benefícios gerenciais a avaliar", "viabilidade" | — |
| Referências | Só o que for citado e conferido | Referências de mercado sem uso | — |
| Apêndices | A formulário e TCE; B manual; C concordância e divergências; D auditoria; E manifestos; F tabelas completas; G resultados históricos e desenvolvimento; H reprodução; I declaração de uso de IA atualizada | `teste_usuarios.md` (não citar) | — |

### 6.2 Varredura da validação de campo e da linguagem de produto

Buscar no documento e reescrever ou remover: "validação com gestores", "usuários reais", "teste com usuários", "público-alvo", "estudo de campo", "benefícios gerenciais", "hipóteses a avaliar", "viabilidade", "mercado", "concorrente", "benchmark", "cliente final", "solução", "teste real".

A validação de campo aparece **uma vez** na Delimitação ("não faz parte deste estudo") e **uma vez** na Conclusão ("não realizada; as conclusões valem para a avaliação técnica descrita"). Não aparece em trabalhos futuros (PDF §4).

Origem conhecida no texto atual: bloco 1 de `docs/blocos_texto_tcc_banca_final.md:71-78` (não colar), bloco 3 inteiro (viabilidade) e o item D1 do mapeamento.

### 6.3 Trabalhos correlatos: sugestões verificáveis

**Regra:** abrir cada trabalho na fonte (DOI, ACL Anthology, arXiv ou site da editora) antes de citar. Registrar a URL e a data de acesso. Não citar nada que a equipe não tenha lido. A lista abaixo é um ponto de partida, sem páginas nem DOIs, que precisam ser conferidos.

| Tema | Trabalho (autor, título, veículo, ano) | Por que serve |
|---|---|---|
| Intenção e fora do escopo | LARSON, S. et al. *An Evaluation Dataset for Intent Classification and Out-of-Scope Prediction.* EMNLP-IJCNLP, 2019 | Correlato central: avalia o fora do escopo como classe, incluindo a recusa por limiar |
| Fora de distribuição | HENDRYCKS, D.; GIMPEL, K. *A Baseline for Detecting Misclassified and Out-of-Distribution Examples in Neural Networks.* ICLR, 2017 | Base teórica do limiar de 0,70 (probabilidade máxima do softmax) |
| Intenção desconhecida | LIN, T.-E.; XU, H. *Deep Unknown Intent Detection with Margin Loss.* ACL, 2019 | Alternativa aprendida ao léxico de C |
| Abstenção | GEIFMAN, Y.; EL-YANIV, R. *Selective Classification for Deep Neural Networks.* NeurIPS, 2017 | Troca entre cobertura e risco |
| Intenção e slots juntos | LIU, B.; LANE, I. *Attention-Based Recurrent Neural Network Models for Joint Intent Detection and Slot Filling.* Interspeech, 2016 | Arquitetura parecida (RNN com duas cabeças) |
| Revisão | WELD, H. et al. *A Survey of Joint Intent Detection and Slot-Filling Models in Natural Language Understanding.* ACM Computing Surveys, 2022 | Panorama |
| Conjuntos de NLU | HEMPHILL, C.; GODFREY, J.; DODDINGTON, G. *The ATIS Spoken Language Systems Pilot Corpus.* DARPA Workshop, 1990; COUCKE, A. et al. *Snips Voice Platform…* arXiv, 2018; CASANUEVA, I. et al. *Efficient Intent Detection with Dual Sentence Encoders.* NLP4ConvAI, 2020 | Protocolos de avaliação de intenção |
| Serviços de NLU | BRAUN, D. et al. *Evaluating Natural Language Understanding Services for Conversational Question Answering Systems.* SIGDIAL, 2017 | Avaliação com P, R e F1 por intenção |
| NER e BIO | RAMSHAW, L.; MARCUS, M. *Text Chunking using Transformation-Based Learning.* 1995; TJONG KIM SANG, E.; DE MEULDER, F. *Introduction to the CoNLL-2003 Shared Task.* 2003; LAMPLE, G. et al. *Neural Architectures for Named Entity Recognition.* NAACL, 2016 | Esquema BIO e critério de trecho exato |
| NER em português | SANTOS, D.; CARDOSO, N. (org.). *Reconhecimento de entidades mencionadas em português: documentação e actas do HAREM.* 2007 | Correlato em português |
| Interfaces para bancos | ANDROUTSOPOULOS, I.; RITCHIE, G.; THANISCH, P. *Natural Language Interfaces to Databases – An Introduction.* Natural Language Engineering, 1995; AFFOLTER, K. et al. *A Comparative Survey of Recent Natural Language Interfaces for Databases.* VLDB Journal, 2019 | Posiciona os templates frente ao text-to-SQL |
| Text-to-SQL | ZHONG, V.; XIONG, C.; SOCHER, R. *Seq2SQL.* arXiv, 2017; YU, T. et al. *Spider.* EMNLP, 2018; KIM, H. et al. *Natural Language to SQL: Where Are We Today?* VLDB, 2020; LI, J. et al. *BIRD.* NeurIPS, 2023 | "Zhong" e "Yu" já estão na lista de referências pendentes (`docs/tcc_pendencias.md`); conferir se são essas obras |
| Text-to-SQL em português | JOSÉ, M. A.; COZMAN, F. G. *mRAT-SQL+GAP: A Portuguese Text-to-SQL Transformer.* BRACIS, 2021 | Correlato em português (conferir os dados) |
| Linguagem natural e análise de dados | GAO, T. et al. *DataTone: Managing Ambiguity in Natural Language Interfaces for Data Visualization.* UIST, 2015; SETLUR, V. et al. *Eviza.* UIST, 2016; NARECHANIA, A. et al. *NL4DV.* IEEE TVCG, 2021; QUAMAR, A. et al. *Natural Language Interfaces to Data.* Foundations and Trends in Databases, 2022 | Ambiguidade e confirmação (DataTone) parecidas com o Quadro 11 |
| Perguntas de esclarecimento | RAO, S.; DAUMÉ III, H. *Learning to Ask Good Clarification Questions.* ACL, 2018; ALIANNEJADI, M. et al. *Asking Clarifying Questions in Open-Domain Information-Seeking Conversations.* SIGIR, 2019 | Base para "esclarecimento pertinente" |
| Sinônimos e paráfrase | WEI, J.; ZOU, K. *EDA: Easy Data Augmentation Techniques…* EMNLP-IJCNLP, 2019; DE PAIVA, V.; RADEMAKER, A.; DE MELO, G. *OpenWordNet-PT.* COLING (demo), 2012 | Normalização por sinônimos |
| Português | SOUZA, F.; NOGUEIRA, R.; LOTUFO, R. *BERTimbau.* BRACIS, 2020 | Alternativa de trabalho futuro |
| Sobreposição e vazamento | LEWIS, P.; STENETORP, P.; RIEDEL, S. *Question and Answer Test-Train Overlap in Open-Domain Question Answering Datasets.* EACL, 2021; ELANGOVAN, A.; HE, J.; VERSPOOR, K. *Memorization vs. Generalization.* EACL, 2021; GORMAN, K.; BEDRICK, S. *We Need to Talk about Standard Splits.* ACL, 2019 | Justifica a auditoria da §4.9 |
| Métricas | SOKOLOVA, M.; LAPALME, G. *A Systematic Analysis of Performance Measures for Classification Tasks.* Information Processing & Management, 2009; MANNING, C.; RAGHAVAN, P.; SCHÜTZE, H. *Introduction to Information Retrieval.* 2008 | P, R, F1 e macro |
| Concordância | COHEN, J. 1960 (*Educational and Psychological Measurement*); LANDIS, J.; KOCH, G. 1977 (*Biometrics*); ARTSTEIN, R.; POESIO, M. 2008 (*Computational Linguistics*) | Cohen e Artstein já estão nas pendências |
| Testes estatísticos | MCNEMAR, Q. 1947 (*Psychometrika*); DIETTERICH, T. 1998 (*Neural Computation*); EFRON, B.; TIBSHIRANI, R. *An Introduction to the Bootstrap.* 1993; KOEHN, P. EMNLP, 2004; BERG-KIRKPATRICK, T. et al. EMNLP-CoNLL, 2012; DROR, R. et al. ACL, 2018; WILSON, E. 1927 (*JASA*); FIELD, C.; WELSH, A. *Bootstrapping Clustered Data.* JRSS-B, 2007; KISH, L. *Survey Sampling.* 1965 | IC pareado, bootstrap por grupo, efeito de desenho |
| Reprodutibilidade | DODGE, J. et al. *Show Your Work.* EMNLP, 2019; PINEAU, J. et al. *Improving Reproducibility in Machine Learning Research.* JMLR, 2021 | Manifesto e pré-registro |
| Testes de comportamento | RIBEIRO, M. et al. *Beyond Accuracy: Behavioral Testing of NLP Models with CheckList.* ACL, 2020 | Situações guiadas como teste por capacidade |

**Formato do quadro comparativo (Trabalhos Correlatos):** trabalho · tarefa · idioma · abordagem · trata fora do escopo? · gera SQL livre ou por template? · métricas · como este TC se diferencia.

### 6.4 Tabelas e figuras novas

1. Quadro: configurações A–D.
2. Figura: pipeline com os interruptores.
3. Figura: linha do tempo (coleta, congelamentos, execução).
4. Tabela: composição da amostra (autores, perguntas por autor, tipo, intenção).
5. Tabela: concordância.
6. Tabela: auditoria de sobreposição.
7. Tabela: P, R, F1 e suporte por classe × configuração (uma por amostra).
8. Figura: matrizes de A e D.
9. Tabela: entidades por tipo.
10. Tabela: resolução de parâmetros.
11. Tabela: fora do escopo.
12. Tabela: ponta a ponta (categorias e P/R/F1).
13. Tabela: diferenças com IC.
14. Tabela: rodada assistida.
15. Quadro: falhas por categoria.
16. Quadro: resultados históricos rotulados.
17. Tabela: objetivos × status × evidência.

Seguir o padrão do `docs/tcc_pendencias.md:23-28`: legenda acima, fonte abaixo, citação antes da figura.

### 6.5 ABNT (padrão UNIP)

Conferir com a orientação e a biblioteca a versão adotada de: NBR 14724 (trabalhos acadêmicos), NBR 6023:2018 (referências), NBR 10520 (citações; há versão de 2023), NBR 6024 (numeração), NBR 6027 (sumário) e NBR 6028 (resumo).

Checklist mínimo:
- hierarquia das seções;
- paginação;
- legendas e fontes de tabelas e figuras;
- citações com autor e data, e página nas diretas;
- referências completas, com data de acesso;
- siglas;
- sumário atualizado;
- Declaração de uso de IA atualizada, incluindo esta fase. Ela deve dizer que a IA ajudou no planejamento e no código e que **não** anotou nem respondeu ao formulário.

---

## 7. Cronograma até o prazo

Blocos: M (manhã, 8h a 12h), T (tarde, 13h a 18h), N (noite, 19h a 23h). Responsáveis conforme a seção 8: **MLS** (Maria Luiza), **EAG** (Erik), **ISCS** (Ilana), **AES** (Amanda).

| Bloco | Quando | Entregas | Resp. | Depende de | Crítico |
|---|---|---|---|---|:-:|
| B0 | 16/12 M | Ler este plano; marcar a reunião | Todos | — | |
| B1 | 16/12 T | 13h: decisões D1–D8 (45 min). 14h: formulário montado (TCE, partes, ficha, situações). 14h30: piloto com 2 externos. **16h: formulário publicado** e divulgado. Dev: itens 1, 2 e 4 | MLS (formulário), AES (situações), EAG (código) | — | ✔ |
| B2 | 16/12 N | Dev: itens 5, 6 e 8. Rascunho do pré-registro e do manual v1. Busca dos correlatos. TC: capítulo 1 | EAG; MLS; ISCS e AES | B1 | |
| B3 | 17/12 M | Dev: detector C v0, item 7. Calibração dos anotadores (20 perguntas do desenvolvimento) e manual v2. 9h: lembrete de divulgação | EAG; ISCS e AES | B2 | |
| B4 | 17/12 T | Dev: C finalizado no desenvolvimento (critério de parada às 20h); itens 9, 10 e 11. TC: Fundamentação, Correlatos, Objeto de estudo. 13h: lembrete | EAG; ISCS e AES; MLS | B3 | ✔ |
| B5 | 17/12 N | **22h: congelamento 1** (tag `exp-intervencoes-v1`, SHA-256 de `backend/app`, pré-registro no commit). Verificação das situações (§4.3). TC: Metodologia. 19h: lembrete | EAG (tag); MLS (pré-registro) | B4 | ✔ |
| B6 | 18/12 M | **9h: corte da coleta** (ou 12h, se prorrogado) → exportação, hash, `preparar_teste.py` → **10h: início da anotação dupla**. Dev, em paralelo e só com o desenvolvimento: itens 12 a 14 | MLS (exportação); ISCS e AES (anotação); EAG | B5 | ✔ |
| B7 | 18/12 T | 14h: fim da anotação → **kappa no commit antes do consenso** → 14h15 a 16h: consenso e desempate → 16h a 17h: períodos à mão, oráculo, conferência em planilha, auditoria → **17h30: congelamento 2** (tag `exp-teste-v1`: gabarito e avaliador) | ISCS, AES, MLS; EAG (scripts) | B6 | ✔ |
| B8 | 18/12 N | 18h: execução A–D e rodada assistida → 19h: relatório → checagem de sanidade (hashes, determinismo) → redação dos Resultados | EAG; todos | B7 | ✔ |
| B9 | 19/12 M | Discussão, Conclusão, resumo e abstract; varredura da §6.2; ABNT das partes novas; pacote de evidências (release e zip) | MLS (texto); ISCS e AES (revisão); EAG (pacote) | B8 | ✔ |
| B10 | 19/12 T | 13h a 16h: revisão final e PDF; checklist da seção 11; **envio até 18h**. Das 18h às 23h59, reserva | MLS (envio); todos | B9 | ✔ |

**Caminho crítico:** B1 (formulário no ar) → coleta → B6 (corte, anotação) → B7 (kappa, consenso, congelamento 2) → B8 (execução) → B9 (texto) → B10 (envio). O código (B1 a B5) corre em paralelo, mas **precisa** estar congelado antes de B6. Folga em 18/12: praticamente nenhuma. A reserva real são as 6 horas finais de 19/12.

**Marcos fixos:** formulário publicado em 16/12, 16h · congelamento 1 em 17/12, 22h · corte da coleta em 18/12, 9h · congelamento 2 em 18/12, 17h30 · envio em 19/12, 18h.

**O que não cabe e como declarar:**
- **Ablação da cabeça de entidades:** fica fora; uma frase em Limitações.
- **Rodada assistida com pessoas:** é por usuário simulado, com 10 checagens humanas; declarar.
- **Revisão ABNT completa:** se faltar tempo, priorizar as partes novas e os elementos da §6.5.
- **Classe fora do escopo treinada na rede:** trabalho futuro.

---

## 8. Divisão de trabalho

Proposta, a confirmar quando a disponibilidade for informada. A regra que não muda: **quem desenvolve B e C não anota o teste nem lê as respostas antes do congelamento 1, e os anotadores não conversam sobre o teste antes do kappa.**

| Pessoa | Papel principal | Também |
|---|---|---|
| **Erik (EAG)** | Código e execução: itens 1 a 15, manifestos, pacote de evidências | Capítulo 3 (Objeto de estudo); apêndices E e H |
| **Ilana (ISCS)** | Anotadora 1 (já rotulou as 148) | Fundamentação: intenção, NER e métricas; metade dos correlatos |
| **Amanda (AES)** | Anotadora 2; redação das situações guiadas | Outra metade dos correlatos; conferência de valores em planilha; tabelas e figuras |
| **Maria Luiza (MLS)** | Coordenação, formulário e divulgação, pré-registro, desempate das divergências, períodos resolvidos à mão | Capítulos 1, 4, 6 e 7; ABNT; e-mail de entrega |

| Só um humano pode fazer | Pode ser automatizado (com revisão humana) |
|---|---|
| Aceitar o TCE e responder ao formulário (respondentes externos) | Processar o CSV, aplicar os critérios e gerar as planilhas cegas |
| Divulgar o formulário | Auditoria de sobreposição |
| Decidir D1 a D8 | Kappa e lista de divergências |
| Anotar (dois anotadores) e desempatar | Valores pelo oráculo |
| Resolver os períodos à mão; conferir valores em planilha | Executar A–D, rodada assistida, métricas, bootstrap, relatório e manifestos |
| Checar 10 casos da rodada assistida na interface | Rascunho da Metodologia a partir deste plano |
| Ler e conferir cada referência | Varredura de termos no texto (busca) |
| Escrever e revisar Discussão e Conclusão; assinar a declaração de uso de IA | Montar o zip e o release |
| Enviar o e-mail | |

---

## 9. Riscos e contingências

| # | Risco | Sinal de alerta | Plano B | O que se escreve no TC |
|---|---|---|---|---|
| R1 | Poucos respondentes | Menos de 15 até 17/12, 18h; menos de 25 até 18/12, 8h | Reforçar a divulgação (professores, outras turmas); prorrogar uma vez, até 18/12, 12h; se ainda abaixo do piso, rodar assim mesmo | "A amostra ficou abaixo do planejado (n = …); o poder estimado foi …; a hipótese é inconclusiva se o IC contém zero" |
| R2 | Kappa baixo | Kappa da ação < 0,60 ou da intenção < 0,40, às 14h de 18/12 | Seguir o consenso e o desempate; análise de sensibilidade só com as perguntas em que houve acordo inicial; **não** mudar o manual depois do início | Kappa e leitura; "o gabarito tem incerteza X; os resultados com acordo inicial foram …" |
| R3 | D pior que A | ΔF1 com IC abaixo de zero | Nenhum ajuste depois do teste. Analisar B − A e C − A e as falhas | "Hipótese refutada; o efeito negativo vem de …" |
| R4 | O detector C derruba o recall das respondíveis | No desenvolvimento, falso positivo > 5% nas respondíveis (17/12, T) | **Antes do congelamento:** estreitar o léxico. **Depois:** reportar a troca (F1 de fora do escopo × R ponta a ponta) | Discussão da troca entre recusar e responder, com os números |
| R5 | Falta de tempo para a ABNT | Em 19/12, às 12h, o texto não está completo | Priorizar as seções exigidas pelo PDF §5; checklist mínimo (§6.5); cortar capítulos de produto em vez de revisá-los | — |
| R6 | Bug no avaliador depois de rodar o teste | Números incoerentes ou hashes que não batem | Corrigir só se não tocar nas intervenções nem no gabarito; rodar tudo de novo | "Desvio de protocolo: …", com o commit |
| R7 | As situações induzem vocabulário | A verificação de 17/12 aponta um sinal disparado | Análise de sensibilidade sem a situação | Limitação de construto |
| R8 | Dado pessoal nas respostas | Visto no preparo | Excluir pela regra (§4.5) | Contagem de exclusões |
| R9 | Ambiente sem Python 3.12 e torch | Falha na instalação em 16/12 | Instalar o Python 3.12 com `uv`; ou rodar num *runner* do GitHub Actions, como o CI já faz | — |
| R10 | Anotação não termina até 14h | Menos de 60% às 12h | Limitar a cobertura às 8 primeiras por situação (regra objetiva, registrada) | Registro do desvio |
| R11 | A orientação exige CEP ou outro termo | Resposta da orientadora | Perguntar hoje; se exigido, declarar a limitação e conversar com a orientadora sobre o prazo | Conforme a orientação |

---

## 10. Pacote de evidências

### 10.1 Estrutura

```
docs/experimento/
  README.md                    índice e reprodução, comando a comando
  preregistro.md               congelado antes do corte (SHA-256 no README)
  registro_desvios.md
  formulario/                  texto do TCE e do formulário, PDF ou print do Forms, datas de abertura e fechamento,
                               verificacao_situacoes.md
  coleta/                      respostas_anonimizadas.csv (sem o mês de nascimento) e o SHA-256 do CSV bruto,
                               criterios_inclusao.md, exclusoes.csv
  conjuntos/                   desenvolvimento.jsonl, teste_natural.jsonl, teste_cobertura.jsonl,
                               dataset_v1.2.1.jsonl, sha256.txt
  auditoria_sobreposicao.md e .csv
  anotacao/                    manual_anotacao.md, calibracao.md, anotador_1.csv, anotador_2.csv,
                               concordancia.md, divergencias.csv, gabarito_consenso.jsonl,
                               periodos_resolvidos.csv, valores_referencia.csv, conferencia_planilha.xlsx
  execucoes/A|B|C|D/           por_pergunta.csv, metricas.json, manifesto.md
  execucoes/rodada_assistida.csv
  resultados/                  relatorio_experimento.md, tabelas/*.csv, figuras/*.png
  historico/                   quadro dos 88, 43 e 51, com as evidências originais
scripts/experimento/           os scripts da seção 5
```

### 10.2 Acesso para a banca

- O repositório é **público**. Criar a tag `exp-entrega-2026-12-19` e um *release* no GitHub com o zip de `docs/experimento/`. Apontar o link do release e o caminho do `README.md`.
- Anexar o zip ao e-mail se couber; se não couber, enviar um link do Google Drive com "qualquer pessoa com o link".
- O parecer anterior registrou que a banca não conseguiu acessar o repositório (`docs/mapeamento_parecer_banca_final.md:49-50`). Por isso, mandar os dois caminhos.
- Restrição de acesso: não há. Os dados são anônimos e a base é sintética. Dizer isso no Apêndice H.

### 10.3 Rascunho do e-mail

> **Para:** stephany.oliveira29@docente.unip.br; mario.quinello@docente.unip.br
> **Assunto:** [TC – Ciência da Computação – UNIP] Intellix: versão revisada (estudo experimental)
>
> Prezada Prof.ª Stephany e prezado Prof. Mario,
>
> Encaminhamos a versão revisada do Trabalho de Conclusão de Curso **"Avaliação experimental da interpretação de perguntas em linguagem natural em um agente de análise de vendas com consultas SQL determinísticas"** (projeto Intellix), reenquadrado como estudo experimental conforme as orientações recebidas.
>
> **Integrantes:** Amanda Eleoterio Silva (RA N9514H5), Erik Alves Gonçalves (RA N2246A3), Ilana dos Santos Caetano da Silva (RA N0810C0) e Maria Luiza dos Anjos Santos (RA F353478).
>
> **Anexos e links:**
> 1. TC revisado (PDF): [anexo]
> 2. Evidências do experimento (formulário e TCE, gabaritos, concordância, auditoria, registros por pergunta, saídas das quatro configurações e manifestos de versão): release [link] e cópia em [link do Drive]
> 3. Índice e instruções de reprodução: `docs/experimento/README.md` no repositório [link]
>
> **Identificação do experimento:** modelo 1.2.1 (SHA-256 [8 primeiros caracteres]); intervenções congeladas no commit [hash] em 17/12/2026; teste congelado no commit [hash] em 18/12/2026; [n] perguntas de [n] respondentes externos, coletadas por Google Forms com TCE.
>
> Ficamos à disposição.
>
> Atenciosamente,
> Amanda, Erik, Ilana e Maria Luiza

---

## 11. Checklist final (PDF §6)

| Critério (PDF §6) | O que precisa estar no TC | Artefato que comprova | ☐ |
|---|---|---|:-:|
| Enquadramento científico | Título, problema, pergunta, hipótese e objetivos coerentes | Capítulo 1; `preregistro.md` | ☐ |
| Base conceitual | Intenção, NER, fora do escopo e escolha das métricas | Capítulo 2 e referências conferidas | ☐ |
| Amostra inédita | Origem (Forms e TCE), justificativa do tamanho, cobertura das intenções, respondíveis, fora do escopo, ambíguas e incompletas | §4.3 a §4.5; `formulario/`, `coleta/`; tabela de composição | ☐ |
| Independência dos conjuntos | Treino, desenvolvimento e teste separados; teste congelado antes; auditoria; modelo identificado (1.2.1) | Tags `exp-intervencoes-v1` e `exp-teste-v1`; `auditoria_sobreposicao.md`; manifestos | ☐ |
| Gabarito de referência | Manual, rótulos independentes, concordância antes do consenso, divergências, valores fora do SQL | `anotacao/` (commit do kappa anterior ao do consenso); `valores_referencia.csv`; `conferencia_planilha.xlsx` | ☐ |
| Comparação experimental | A, B, C e D nas mesmas condições | `execucoes/A..D/manifesto.md` idênticos, exceto a configuração | ☐ |
| Reprodutibilidade | Versões, pesos, sementes, limiares, base, scripts, registros por pergunta, acesso | `execucoes/*/por_pergunta.csv`, manifestos, `README.md`, release | ☐ |
| Precisão, recall e F1 | Por intenção e fora do escopo, F1 macro, suporte, matriz; entidades por tipo, critério de correspondência e resolução | Tabelas 7 a 11; `metricas.json` | ☐ |
| Validação ponta a ponta | Intenção, filtros, período e valor; contagens de RC, RA, EP e erros | Tabela 12; `por_pergunta.csv` | ☐ |
| Interação e determinismo | Resposta inicial × após confirmação; prova de que o SQL não muda | Tabela 14; `rodada_assistida.csv`; `test_templates_congelados.py`; hashes por execução | ☐ |
| Análise dos resultados | Diferenças com IC, falhas por categoria, 88% (regressão) × teste inédito | Tabela 13; Quadro 15; Quadro 16 e Apêndice G | ☐ |
| Conclusão | Resposta, hipótese, meta (D5), objetivos, limitações | Capítulo 7; tabela de objetivos | ☐ |
| Apresentação acadêmica | ABNT e UNIP: seções, paginação, citações, referências, tabelas e figuras, redação | Checklist da §6.5 | ☐ |
| Validação com o público-alvo removida (PDF §4) | Só a delimitação e o status na conclusão | Varredura da §6.2 sem ocorrências restantes | ☐ |
| E-mail enviado | Projeto, integrantes, anexos e links | E-mail com cópia para o grupo | ☐ |

---

## Perguntas para a equipe

Nenhuma delas impede começar. As premissas da seção 0 valem até a resposta.

1. **Disponibilidade:** quem pode o quê em 16, 17, 18 e 19/12? Isso confirma ou muda a seção 8, principalmente os dois anotadores em 18/12, das 10h às 14h.
2. **TC atual:** qual é o link do documento no Google Docs (ou o arquivo)? Com ele, a seção 6 passa a apontar seções e páginas exatas no lugar dos [CONFERIR].
3. **As 148:** o formulário de 19 a 20/11 tinha TCE? A planilha original de respostas, com uma linha por respondente, ainda existe? Ela devolveria o identificador de autor.
4. **Decisões D1 a D8:** a equipe aceita as recomendações? D2 (amostra principal = cobertura) e D7 (filtro de domínio em C) são as que mais mudam o desenho.
5. **Formulário:** qual conta Google publica o formulário hoje, e qual e-mail de contato entra no TCE?
