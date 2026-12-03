# Eliminação das frases coincidentes entre o treino e o teste manual independente — 03/12/2026

Correção solicitada pela banca para a nota final: *"documentar a eliminação
completa das 7 frases coincidentes entre o conjunto de treino revisado e o
teste manual (§5.9, p. 107; Apêndice C, p. 125)"*.

- **Código:** commit `62028ba` (filtro estrito em `ia training/gerar_dataset.py`);
  relatórios gerados no commit `a9c734d`.
- **Teste manual independente:** `ia training/teste_manual.jsonl`, 120 frases escritas à mão,
  10 por intenção (antes chamado de "conjunto de teste real").

## 1. O problema

O gerador de dados filtrava só as 100 perguntas de validação, e só por tokens
idênticos. O teste manual independente não era filtrado. Frases curtas que os
moldes também produzem ("quais produtos tão parados") ficavam no treino.

Contagem no dataset do modelo 1.2.0, regenerado pelo gerador versionado (semente
fixa; o vocabulário de 455 palavras reproduz exatamente o gravado no `.pt`):

| Critério de comparação | Frases do teste manual no treino | Perguntas de validação no treino |
|---|---:|---:|
| Tokens idênticos | **6** | 0 |
| Ignorando acento, maiúscula e pontuação | **9** | **2** |

- As 6 idênticas: "quais produtos tão parados", "o que tá difícil de vender",
  "quem mais gastou aqui esse ano", "quem compra mais de mim", "qual categoria
  vende mais", "me mostra o total por categoria".
- As 3 que diferem só no acento: "qual o ticket medio de janeiro", "quem gastou
  mais em marco", "como tá a saída de eletronicos".
- As 2 de validação que diferem só no acento: "qual o ticket medio em marco"
  (validação: "Qual o ticket médio em março?") e "qual o ticket médio do mes
  passado" ("Qual o ticket médio do mês passado?"). A afirmação do §5.9 de que
  nenhum modelo desde 21/10 contém perguntas do repertório vale para frases
  idênticas; com o critério estrito, havia essas duas.

**Sobre o número 7:** o relatório de 06/11/2026
(`avaliacao_teste_real_2026-11-06_1309.md`) registrou 7 frases. Com o gerador e
os moldes versionados no commit do modelo 1.2.0 (`8f42d68`), a contagem
reproduzível é 6 (idênticas) ou 9 (critério estrito). O filtro novo remove todas,
por qualquer dos dois critérios, então a eliminação não depende de qual contagem
se adota.

## 2. A correção

`gerar_dataset.py` ganhou um **filtro estrito**: antes do balanceamento, sai do
conjunto toda frase cuja forma *minúsculas + sem acento + sem pontuação* coincide
com uma das 120 frases do teste manual ou das 100 de validação. O gerador lista o
que removeu. Foram **29 formas distintas**, porque o conjunto antes do
balanceamento é maior que o dataset final:

- teste manual (23): as vendas do site tão boas ? · caiu muito a venda em abril ? ·
  como tá a saída de eletronicos · como tá a saída de eletrônicos · eu cresci ou caí
  em relação ao mês passado · fiz quantas vendas hoje · me mostra o total por categoria ·
  melhorei em relação a janeiro ? · minhas vendas tão subindo ? · o instagram tá
  trazendo venda ? · o pix representa quanto das vendas · o que não tá saindo · o que
  tá difícil de vender · o zap tá dando resultado ? · quais produtos tão parados ·
  qual categoria vende mais · qual o ticket médio de janeiro · quem bateu a meta em
  março · quem compra mais de mim · quem gastou mais em marco · quem mais gastou aqui
  esse ano · recebo mais no crédito ou no débito · tem alguma coisa encalhada no estoque
- validação (6): quais produtos não venderam em marco · qual o ticket medio em marco ·
  qual o ticket medio em março · qual o ticket médio do mes passado · quanto faturei em
  marco · quanto vendi no mes passado

**Verificação:** o dataset novo continua com 4.800 exemplos (400 por intenção,
validado por `validar_dataset.py`), com **0** frases do teste manual e **0** de
validação, pelos dois critérios. O avaliador do teste manual passou a contar
isso sozinho (`--dataset`) e registra a contagem no relatório.

## 3. Efeito no modelo

O modelo **1.2.1** foi treinado com `treinar.py` (mesmos hiperparâmetros do 1.2.0)
sobre o dataset limpo. Como este ambiente usa outra versão do PyTorch, um
**controle** foi treinado aqui também, com o dataset antigo, para separar o efeito
da limpeza da variação natural entre treinos.

| Modelo | Sobreposição treino × teste manual | Teste manual: acurácia de intenção · F1 entidades | Regressão (100) | Inéditas adversarial | Inéditas representativo |
|---|---|---:|---:|---:|---:|
| 1.2.0 (produção, 05/11) | 6 idênticas / 9 estritas | 88,3% · 0,831 | 90/100 | 18/30 | 27/30 |
| 1.2.0 controle (dataset antigo, retreinado aqui) | 6 / 9 | 87,5% · 0,828 | 88/100 | 18/30 | 28/30 |
| **1.2.1 (dataset limpo)** | **0 / 0** | **90,0% · 0,858** | 87/100 | 18/30 | 28/30 |

Todos foram avaliados com o mesmo código (commit `a9c734d`), a mesma base de
demonstração e o mesmo limiar de 0,70. A regressão de 100 perguntas inclui o
modelo 1.2.0 com a camada de sinônimos do domínio, que não está na versão
publicada em 09/11 (88/100).

**Leitura.** Com 120 frases, cada frase vale 0,83 ponto, e o intervalo de
confiança de 95% de uma acurácia de 88% tem cerca de ±6 pontos. A diferença entre
o 1.2.0 e o controle, treinados sobre o mesmo dataset, é do mesmo tamanho da
diferença causada pela limpeza. Conclusão: as frases coincidentes **não inflaram**
a acurácia de 88,3% reportada para o 1.2.0. Sem nenhuma sobreposição, o modelo
mede 90,0% no teste manual independente, acima da meta de 85%.

O 1.2.1 **não substitui** o 1.2.0 em produção. Todos os números do TCC referem-se
ao 1.2.0, e o 1.2.1 não é melhor de forma consistente: ganha no teste manual e
perde 3 perguntas na regressão. Ele fica em `ia training/modelos/` como evidência.

## 4. Arquivos

| Evidência | Arquivo |
|---|---|
| Teste manual, modelo 1.2.0 (com contagem de sobreposição) | `avaliacao_teste_manual_2026-12-03_v1.2.0.md` |
| Teste manual, modelo 1.2.1 (sobreposição 0) | `avaliacao_teste_manual_2026-12-03_v1.2.1.md` |
| Regressão de 100 perguntas, 1.2.1 | `avaliacao_api_2026-12-03_0011_v1.2.1.md` e `.csv` |
| Inéditas, 1.2.1 | `avaliacao_ineditas_adversarial_2026-12-03_v1.2.1.md`, `avaliacao_ineditas_representativo_2026-12-03_v1.2.1.md` |
| Modelo 1.2.1 | `ia training/modelos/intellix_nlu_v1.2.1_2026-12-03_sem_sobreposicao.pt` (SHA-256 `f90f5e979818cd3c…`) |
| Controle | não versionado (SHA-256 `d6e46409d66b32b9…`); reproduzível com o comando abaixo sobre o dataset do commit `8f42d68` |

## Reproduzir

```bash
cd "ia training"
python gerar_dataset.py                 # lista as 29 frases removidas
python validar_dataset.py dados/dataset.jsonl
python treinar.py --saida modelos/v1.2.1.pt --versao 1.2.1
cd ..
python "ia training/avaliar_teste_real.py" \
    --modelos backend/app/nlu/intellix_nlu_v1.2.0.pt "ia training/modelos/v1.2.1.pt" \
    --dataset "ia training/dados/dataset.jsonl" --saida docs/evidencias
```
