# Experimento A, B, C e D

| Configuração | Sinônimos | Detector de fora do escopo |
|---|---|---|
| A, referência | não | não |
| B | sim | não |
| C | não | sim |
| D | sim | sim |

São iguais nas quatro: pesos 1.2.1, limiar de 0,70, filtro de palavras do domínio, base (`SEED=42`), consultas SQL e regras de parametrização.

## Ordem de execução

Antes: banco local conforme `REPRODUZIR.md`, `pip install scikit-learn==1.5.2 openpyxl matplotlib` e `DATABASE_URL` definida.

```bash
cd experimento
python rotulacao.py planilhas respostas.csv   # 1. respostas do formulário -> uma planilha por rotulador
python rotulacao.py concordancia              # 2. kappa antes do consenso e planilha de divergências
python rotulacao.py gabarito                  # 3. depois do consenso
python rotulacao.py auditar excluir           # 4. tira do gabarito as coincidências com treino e desenvolvimento
python rotulacao.py congelar                  # 5. SHA-256 do teste; fazer commit antes de continuar
python ajustar_detector.py                    # 6. refaz o detector só com dados de desenvolvimento (no experimento, gravado em 16/12, antes do passo 1)
python avaliar_abcd.py --gabarito dados/gabarito.jsonl --saida saida   # 7. resultados
python figuras.py --saida saida               # 8. matrizes de confusão e gráfico das diferenças
```

## Arquivos

- `dados_dev.py`: conjunto de desenvolvimento, com 437 perguntas anteriores à coleta.
- `comparar_detectores.py`: validação cruzada usada para escolher o desenho do detector.
- `analise_falhas.py`: levantamentos da seção 5.10.6 do TC, feitos depois da execução; grava `saida/analise_falhas.md`. Não precisa de banco de dados.
- `dados/ensaio_148.jsonl`: as 148 perguntas de novembro no formato do avaliador. Serve só para diagnóstico: o detector foi ajustado com elas, então os resultados de C e D nesse conjunto são otimistas.

Os pesos de `detector_escopo.json` foram gravados em 16/12/2026 (commit `a991ccd`), antes do encerramento da coleta, da preparação das respostas e da rotulação, e não mudaram até a execução: o SHA-256 `036511fd…` é o mesmo nesse commit e no cabeçalho de `saida/resultados.md`. O ajuste lê só os dados de `dados_dev.py`. O passo 6 refaz o arquivo a partir desses dados e reproduz os mesmos pesos, o que permite conferir que nenhuma pergunta do teste entrou no ajuste. Em outro ambiente, só o último dígito do viés pode mudar: com scikit-learn 1.5.2 e Python 3.13, a diferença foi de 1e-16, com os mesmos pesos arredondados e nenhuma decisão diferente nas 208 perguntas.
