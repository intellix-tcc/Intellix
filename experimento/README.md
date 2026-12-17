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
python ajustar_detector.py                    # 6. ajuste do detector, só com dados de desenvolvimento
python avaliar_abcd.py --gabarito dados/gabarito.jsonl --saida saida   # 7. resultados
python figuras.py --saida saida               # 8. matrizes de confusão e gráfico das diferenças
```

## Arquivos

- `dados_dev.py`: conjunto de desenvolvimento, com 437 perguntas anteriores à coleta.
- `comparar_detectores.py`: validação cruzada usada para escolher o desenho do detector.
- `dados/ensaio_148.jsonl`: as 148 perguntas de novembro no formato do avaliador. Serve só para diagnóstico: o detector foi ajustado com elas, então os resultados de C e D nesse conjunto são otimistas.

A versão de `detector_escopo.json` anterior ao congelamento é um ensaio. O passo 6 a grava de novo; com os mesmos dados de desenvolvimento, o arquivo sai idêntico.
