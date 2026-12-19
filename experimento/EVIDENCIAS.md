# Evidências do experimento

Roteiro de conferência para a banca. Cada linha liga um critério das orientações ao arquivo que o comprova.
A base de vendas é sintética, o repositório é público e os participantes são identificados só por código (P01, P02...).
O arquivo original das respostas contém os e-mails dos participantes e não está no repositório: ficou com os autores e foi disponibilizado à banca em pasta de acesso restrito, com o link no e-mail de entrega. O SHA-256 desse arquivo está em `saida/preparacao.md`, e `dados/codigos_participantes.csv` liga cada linha do arquivo original ao código do participante, sem os e-mails.

| Critério | Arquivo | O que conferir | Situação |
|---|---|---|---|
| Coleta e termo de consentimento | `criar_formulario_intellix.gs` | Texto do termo e das perguntas do formulário usado, com o registro das alterações feitas depois da criação | pronto (commit `fce6fd6`) |
| Arquivo original da coleta | `saida/preparacao.md`; `dados/codigos_participantes.csv`; arquivo original na pasta restrita da banca | SHA-256 do CSV exportado do Google Forms, envios recebidos, exclusões e contagens | pronto (commit `fce6fd6`) |
| Amostra inédita | `dados/perguntas.jsonl` | Código do autor, amostra (natural ou planejada), campo de origem e pergunta | pronto (commit `fce6fd6`) |
| Manual de anotação | `MANUAL_ROTULACAO.md` | Regras de decisão, classe, período, trechos e clareza | pronto |
| Rótulos independentes | `dados/rotulos_Amanda.xlsx` e `dados/rotulos_Ilana.xlsx` | Uma planilha por avaliadora; as duas rotularam todas as perguntas, cada uma sem ver o trabalho da outra. As planilhas em branco, com a ordem entregue a cada uma, estão no commit `fce6fd6` | pronto (commit `6063f02`) |
| Concordância | `saida/concordancia.md` | Kappa de Cohen antes do consenso | pronto (commit `6063f02`) |
| Divergências | `dados/consenso.xlsx` | Os dois rótulos e a decisão final | pronto (commit `30c0c24`) |
| Gabarito | `dados/gabarito.jsonl` | Ação, intenção, entidades, filtros e período | pronto (commit `30c0c24`) |
| Coincidências entre conjuntos | `saida/auditoria_coincidencias.md`; `dados/excluidas.jsonl` | Critério e quantidade: 1 coincidência com o treino e 4 com o desenvolvimento, com 4 perguntas excluídas; 20 repetições dentro do teste, 19 delas entre as 208 avaliadas (seção 14 de `saida/analise_falhas.md`) | pronto (commit `30c0c24`) |
| Teste congelado e nada ajustado depois | `dados/CONGELADO.json` e histórico do Git | Gabarito congelado em 17/12/2026, às 18h19 (SHA-256 `f883e12f…`, commit `30c0c24`), antes da execução, às 18h36. O detector foi gravado antes, em 16/12, só com dados de desenvolvimento; os sinônimos (desde 18/11/2026) e o limiar já existiam. Nenhum deles mudou depois do congelamento | pronto |
| Configurações A, B, C e D | `../backend/app/nlu/adaptador_modelo.py`, `../backend/tests/test_experimento_abcd.py` | Só as duas intervenções mudam | pronto |
| Detector de fora do escopo | `ajustar_detector.py`, `comparar_detectores.py`, `dados_dev.py`, `../backend/app/nlu/detector_escopo.json` | Dados e desenho usados no ajuste. Os pesos foram gravados em 16/12/2026 (commit `a991ccd`), antes do encerramento da coleta e da rotulação, e não mudaram depois: o SHA-256 `036511fd…` é o mesmo nesse commit e no cabeçalho de `saida/resultados.md`. O ajuste lê só os dados de `dados_dev.py`, e rodar `ajustar_detector.py` de novo reproduz os mesmos pesos | pronto |
| Comparação dos desenhos do detector (seção 4.13.3) | `comparar_detectores.py`, `saida/comparacao_detectores.txt` | Validação cruzada de dez partes, repetida dez vezes, só com os dados de desenvolvimento; resultados nas 148 externas: texto F1 0,849, rede 0,837, texto e rede 0,865, e recusa indevida de 0,202 com o texto. Gerado com Python 3.12, PyTorch 2.4.1 (CPU) e scikit-learn 1.5.2; duas execuções dão o mesmo arquivo | pronto |
| SQL e parametrização preservados | cabeçalho de `saida/resultados.md`; `git diff 5384345 30c0c24 -- backend/app/sql backend/app/filtros.py backend/app/refino.py` | SHA-256 das consultas, igual nas quatro configurações. A comparação entre a última versão anterior ao experimento (`5384345`, 03/12/2026) e o código executado (`30c0c24`) sai vazia; nesse intervalo, só mudaram `backend/app/nlu/adaptador_modelo.py` e os dois arquivos do detector | pronto |
| Valor correto fora do SQL | `../scripts/gabarito_numerico.py` | Recalcula os valores em Python | pronto |
| Critério de decisão da hipótese | `gerar_textos_tc.py` (função `veredito`) | IC95% de D − A no F1 macro: sustentada se ficar inteiramente acima de zero, refutada se ficar inteiramente abaixo e inconclusiva se incluir o zero. Gravado com o congelamento (commit `30c0c24`, 17/12/2026, às 18h34), antes da execução | pronto |
| Métricas, matrizes e intervalos | `saida/resultados.md`, `saida/comparacao.json`, `saida/*.png` | Precisão, revocação, F1, exemplos e IC95% | pronto (commit `563be5b`) |
| Registro por pergunta | `saida/registros_por_pergunta.csv` | Resposta de cada configuração a cada pergunta | pronto (commit `563be5b`) |
| Análise das falhas (seção 5.10.6) | `analise_falhas.py`, `saida/analise_falhas.md` | Levantamentos exploratórios feitos depois da execução, sem alterar o gabarito: mudanças de decisão entre A e D, sensibilidade à regra de pontuação e às 18 respostas de uma palavra, detector no teste, origem dos dados do detector, palavra “loja”, entidades. A seção 14 traz a parcela de reamostragens com ganho de D (4,9%), a análise prevista no plano de 16/12, a precisão macro quando uma classe não recebe previsão e as repetições dentro do teste | pronto |
| Desvios em relação ao plano de 16/12 | `../docs/plano_tc_cientifico.md` | Nota no início do arquivo, com as diferenças entre o plano e o que foi executado | pronto |
| Versões, pesos, sementes e limiares | cabeçalho de `saida/resultados.md` | Identificação da execução | pronto (commit `563be5b`) |
| Reprodução | `README.md`, `../REPRODUZIR.md` | Comandos, na ordem | pronto |
