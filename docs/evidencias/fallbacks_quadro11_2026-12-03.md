# Políticas de fallback do Quadro 11: ambiguidade e entidade inexistente — 03/12/2026

Correção solicitada pela banca para a nota final: *"concluir a implementação das
duas políticas de fallback previstas no Quadro 11 (ambiguidade entre intenções e
sugestão de entidades por similaridade)"*.

- **Código:** commit `a4e836a` (`backend/app/fallbacks.py`, `main.py`, `models.py`,
  `nlu/adaptador_modelo.py`, `nlu/modelo_nlu.py` e o frontend do chat). Medições no
  commit `a9c734d`, modelo 1.2.0 (SHA-256 `ea30338e9626f4b6…`), limiar 0,70.
- **Testes automatizados:** 15 novos (12 de unidade em `test_fallbacks.py` e 3 de
  integração em `test_chat_integration.py`). Suíte completa: 215 aprovados e 4 de
  RLS executados à parte.

## Situação no Quadro 11 depois da correção

| Situação | Resposta do sistema | Situação na versão atual |
|---|---|---|
| Confiança abaixo do limiar | Recusa, pede reformulação e mostra exemplos (422 `baixa_confianca`) | Implementada |
| Parâmetro obrigatório ausente | Pergunta o que faltou (422 `parametro_faltando`) | Implementada |
| Banco indisponível | Indisponibilidade temporária (503 `banco_indisponivel`) | Implementada |
| Consulta sem resultados | Ausência de registros (404 `sem_resultado`) | Implementada |
| **Ambiguidade entre duas intenções** | Apresenta as duas interpretações e pede confirmação (422 `ambiguidade`); a confirmação reenvia a pergunta com `intencao_confirmada` | **Implementada** |
| **Entidade inexistente na base** | Informa e sugere valores próximos por similaridade textual (404 `sem_resultado`, `motivo: entidade_inexistente`, `sugestoes`) | **Implementada** |

## Política 5: ambiguidade entre intenções

**Como funciona.** O contrato `Interpretacao` passou a levar `candidatas`, as três
intenções mais prováveis da rede. Essa informação já existia na saída do modelo,
mas só a primeira era repassada. A pergunta é tratada como ambígua quando:

- a primeira intenção fica **abaixo do limiar** (< 0,70);
- a segunda tem **pelo menos 0,20**;
- as duas juntas somam **pelo menos 0,80**.

Os três valores foram fixados antes das medições, sem ajuste a nenhum conjunto de
teste. Com a primeira intenção acima do limiar, a segunda fica no máximo em 0,30
e a resposta segue como antes. A política, portanto, **não altera nenhuma
resposta aceita**: ela só troca uma recusa genérica por uma pergunta com duas
opções.

Quando a pergunta é ambígua, o sistema não escolhe. O usuário confirma uma das
opções e a mesma pergunta é reenviada com a intenção fixada. Os parâmetros
(período, limite, vendedor) continuam resolvidos pelas regras determinísticas,
e a consulta é um dos modelos de SQL validados. O determinismo se mantém: a
mesma pergunta, com a mesma confirmação, gera sempre a mesma consulta.

**Medição.** O acerto combinado continua medindo o sistema sozinho. O "acerto
após uma confirmação" é métrica separada.

| Conjunto | Acerto do sistema sozinho | Perguntas com ambiguidade | Certa entre as opções | Acerto após uma confirmação |
|---|---:|---:|---:|---:|
| Inéditas adversarial (30) | 18/30 (60,0%) | 4: três respondíveis (I09, I13, I16) e I29, cuja resposta esperada era 404 (antes também errava, com recusa) | 3 de 3 respondíveis | **21/30 (70,0%)**, IC95% 52,1–83,3% |
| Inéditas representativo (30) | 27/30 (90,0%) | 0 | — | 27/30 |
| Regressão (100) | 90/100 | 2 (nº 25 e 67) | 0 de 2 | 90/100 |

Nas três perguntas inéditas ambíguas, a intenção certa estava entre as duas
opções, e o valor, depois de confirmado, conferiu com o gabarito numérico. Nas
duas da bateria de 100, nenhuma das opções era a certa, e elas continuam
contando como erro, assim como antes, quando eram recusas.

## Política 6: entidade inexistente, com sugestão por similaridade

**Como funciona** (`verificar_entidades`, chamada depois dos filtros e antes de
executar o SQL):

- **Vendedor de `desempenho_vendedor`**: se o nome não existe no catálogo da
  empresa (mesma regra do template, `nome_norm ILIKE '%nome%'`), a resposta diz
  que não encontrou e sugere os nomes parecidos. Antes, a resposta era um
  "sem resultado" que não explicava o motivo.
- **Produto, categoria e cliente** marcados pelo modelo sem correspondência no
  catálogo: a política só dispara quando há um valor parecido a sugerir. A
  marcação da rede é ruidosa (F1 0,83), e uma palavra solta não deve bloquear
  sozinha a resposta.
- **Similaridade**: razão de Ratcliff/Obershelp (`difflib`) sobre o texto sem
  acento, contra o nome inteiro e cada palavra do valor, com corte de **0,70**.
  O corte aceita erros de digitação ("Fernada" → Fernanda Dias, "smartwach" →
  Smartwatch) e não aproxima nomes diferentes ("João" não vira Rodrigo, que fica
  em 0,36; "Roberto" não vira Rodrigo, que fica em 0,57).
- A resposta mantém `tipo: "sem_resultado"`, para não quebrar quem já trata esse
  caso, e acrescenta `motivo`, `sugestoes` e `exemplos`: a pergunta reescrita com
  cada sugestão, pronta para clicar. O nome sugerido **nunca é usado sem o usuário
  escolher**.

## Varredura de efeitos colaterais (280 frases)

As 100 perguntas de validação, as 60 inéditas e as 120 do teste manual
independente foram enviadas ao `/chat` antes (commit `d56686d`) e depois da
mudança. Mudaram só 13 respostas:

| Antes | Depois | Qtd | Exemplos |
|---|---|---:|---|
| 422 `baixa_confianca` | 422 `ambiguidade` | 11 | "Quem foram os cinco maiores compradores de 2025?" → Desempenho do vendedor / Clientes que mais compraram |
| 200 (respondia sem o recorte pedido) | 404 `entidade_inexistente` com sugestões | 2 | "quanto o joão comprou esse mês": antes vinha o ranking de clientes; agora "Não encontrei o(a) cliente “joão”. Você quis dizer “João Costa”, “João Santos” ou “João Souza”?" · "quanto a maria já gastou no total": antes vinha o faturamento da loja inteira |

Nenhuma resposta que estava correta passou a ser bloqueada. As duas que deixaram
de ser 200 eram respostas que ignoravam o nome citado na pergunta.

## Arquivos

| Evidência | Arquivo |
|---|---|
| Regressão de 100 perguntas | `avaliacao_api_2026-12-03_0010.md` e `.csv` |
| Inéditas, com o acerto após confirmação | `avaliacao_ineditas_adversarial_2026-12-03.md`, `avaliacao_ineditas_representativo_2026-12-03.md` |
| Contrato | `docs/contratos.md` (seção `POST /chat`), `docs/openapi.json` |
| Testes | `backend/tests/test_fallbacks.py`, `backend/tests/test_chat_integration.py` |
