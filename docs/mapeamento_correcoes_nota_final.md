# Correções solicitadas pela banca para a nota final → status

Quarta rodada de retorno (correções para a disponibilização da nota final),
depois do parecer da banca final (`mapeamento_parecer_banca_final.md`). O painel
separa o que é **repositório** (código e evidências), o que é **texto do TCC**
(Google Docs "TCC entrega final") e o que depende de **campo ou da equipe**.

Legenda: ✅ feito · 🟡 parcial · ⬜ pendente

Situação conferida em 03/12/2026, no repositório e no documento.

## A. Discussão dos objetivos

| # | Pedido | Tipo | Status | Situação |
|---|---|---|---|---|
| A1 | Explicitar que o objetivo (j), validação ponta a ponta, atingiu a meta (88%) em regressão, mas ficou limitado na generalização para perguntas inéditas (43%) | texto | 🟡 | O conteúdo está na Conclusão e no fim do §5.9, mas não está ligado ao objetivo (j) do §2.2. A Tabela 8 ainda mostra "58% – Não atingida" para o acerto ponta a ponta. |

## B. Rigor dos dados de avaliação

| # | Pedido | Tipo | Status | Situação |
|---|---|---|---|---|
| B1 | Documentar a eliminação completa das 7 frases coincidentes entre o treino revisado e o teste manual (§5.9, p. 107; Apêndice C, p. 125) | repo + texto | ✅ repo · ⬜ texto | Filtro estrito no gerador; 0 coincidências; modelo 1.2.1 retreinado e avaliado. Ver `evidencias/eliminacao_sobreposicao_2026-12-03.md`. **Falta** levar ao §5.9 e ao Apêndice C. Atenção ao número: a contagem reproduzível é 6 idênticas / 9 estritas, não 7. Havia também 2 perguntas de validação que só diferem no acento. |
| B2 | Ampliar a amostra de perguntas inéditas (n=30; IC 27–61%) | equipe | ⬜ | Precisa de perguntas novas, de preferência de pessoas de fora, não usadas no desenvolvimento. O avaliador aceita qualquer arquivo (`--arquivo`). |

## C. Implementação

| # | Pedido | Tipo | Status | Situação |
|---|---|---|---|---|
| C1 | Concluir as duas políticas de fallback do Quadro 11 (ambiguidade entre intenções; sugestão de entidades por similaridade) | repo + texto | ✅ repo · ⬜ texto | Implementadas no backend e no frontend, com testes. Ver `evidencias/fallbacks_quadro11_2026-12-03.md`. **Falta** mudar no Quadro 11 de "Prevista" para "Implementada", trocar o parágrafo seguinte e citar o resultado (inéditas: 18/30 sozinho, 21/30 com uma confirmação). |
| C2 | Avaliar simplificar ou evoluir a cabeça de reconhecimento de entidades (ganho nulo na ablação, §5.9, p. 110) | texto | 🟡 | A ablação já mostra +0. A política 6 passa a usar as marcações da cabeça (produto/categoria/cliente) para sugerir valores: é um uso operacional novo, que pode entrar na justificativa de mantê-la. Falta a decisão registrada no §5.9. |

## D. Validação externa e operacional

| # | Pedido | Tipo | Status | Situação |
|---|---|---|---|---|
| D1 | Validação funcional e de usabilidade com gestores reais e bases comerciais reais (§6) | campo | ⬜ | Trabalho futuro ou de campo. |
| D2 | Latência ponta a ponta em produção, com limitador ativo e cold start | repo + texto | 🟡 | O texto (Conclusão e Apêndice C) traz a medição de 01/12: cold start de 92,9 s e mediana de 441 ms. **Os arquivos citados (`scripts/latencia_producao.py`, `docs/evidencias/latencia_producao_2026-12-01_*`) não estão no GitHub.** |

## E. Conclusão e trabalhos futuros

| # | Pedido | Tipo | Status | Situação |
|---|---|---|---|---|
| E1 | Caminhos concretos para elevar a generalização em linguagem livre (43% → 80%) sem perder determinismo | texto | ⬜ | Caminhos já demonstrados no repositório, que podem ser citados: camada léxica de sinônimos do domínio (inéditas 13 → 18/30); pergunta de ambiguidade com confirmação (18 → 21/30); filtro estrito de vazamento. Caminhos futuros: ampliar moldes a partir de perguntas reais, coletadas com consentimento, e revisá-los com o filtro estrito. |
| E2 | Complementar as evidências com um conjunto inédito maior e testes de campo com PMEs | texto | 🟡 | A Conclusão cita autores externos e gestores, mas não fala em conjunto maior nem em dados reais. |

## F. Formatação

| # | Pedido | Tipo | Status | Situação |
|---|---|---|---|---|
| F1 | Preencher o terceiro membro da banca na folha de aprovação (p. 4) | texto | ⬜ | Ainda está "Prof. ou Prof.ª". |
| F2 | Ajustar a largura das colunas e a quebra de palavras no cabeçalho da Tabela 9 (p. 104) | texto | ⬜ | Colunas fixas de 48 a 59 pt com fonte 10. |
| F3 | Trocar "teste real" por "teste manual independente" nos rótulos de tabelas | repo + texto | ✅ repo · ⬜ texto | Repositório atualizado. Os nomes de arquivo citados no Apêndice C foram mantidos. No documento ainda há 13 ocorrências: Figura 24 e lista de figuras, §4.8.4, título e cabeçalho da Tabela 4 no §5.5.4, §5.7, Tabela 8 (2), Tabela 10 (4) e Conclusão. |
