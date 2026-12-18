# Evidências do experimento

Roteiro de conferência para a banca. Cada linha liga um critério das orientações ao arquivo que o comprova.
A base de vendas é sintética, o repositório é público e os participantes são identificados só por código (P01, P02...).
O arquivo original das respostas contém os e-mails dos participantes e não está no repositório: ficou com os autores e foi disponibilizado à banca em pasta de acesso restrito, com o link no e-mail de entrega. O SHA-256 desse arquivo está em `saida/preparacao.md`, e `dados/codigos_participantes.csv` liga cada linha do arquivo original ao código do participante, sem os e-mails.

| Critério | Arquivo | O que conferir | Situação |
|---|---|---|---|
| Coleta e termo de consentimento | `criar_formulario_intellix.gs` | Texto do termo e das perguntas do formulário usado, com o registro das alterações feitas depois da criação | pronto |
| Arquivo original da coleta | `saida/preparacao.md`; `dados/codigos_participantes.csv`; arquivo original na pasta restrita da banca | SHA-256 do CSV exportado do Google Forms, envios recebidos, exclusões e contagens | pronto (commit `fce6fd6`) |
| Amostra inédita | `dados/perguntas.jsonl` | Código do autor, amostra (natural ou planejada), campo de origem e pergunta | pronto (commit `fce6fd6`) |
| Manual de anotação | `MANUAL_ROTULACAO.md` | Regras de decisão, classe, período, trechos e clareza | pronto |
| Rótulos independentes | `dados/rotulos_Amanda.xlsx` e `dados/rotulos_Ilana.xlsx` | Uma planilha por avaliadora; as duas rotularam todas as perguntas, cada uma sem ver o trabalho da outra. As planilhas em branco, com a ordem entregue a cada uma, estão no commit `fce6fd6` | depois da rotulação |
| Concordância | `saida/concordancia.md` | Kappa de Cohen antes do consenso | depois da rotulação |
| Divergências | `dados/consenso.xlsx` | Os dois rótulos e a decisão final | depois da rotulação |
| Gabarito | `dados/gabarito.jsonl` | Ação, intenção, entidades, filtros e período | depois do consenso |
| Coincidências entre conjuntos | `saida/auditoria_coincidencias.md` | Critério e quantidade | antes do congelamento |
| Teste congelado antes dos ajustes | `dados/CONGELADO.json` e histórico do Git | SHA-256 e data do commit, anterior ao ajuste do detector | antes do ajuste |
| Configurações A, B, C e D | `../backend/app/nlu/adaptador_modelo.py`, `../backend/tests/test_experimento_abcd.py` | Só as duas intervenções mudam | pronto |
| Detector de fora do escopo | `ajustar_detector.py`, `comparar_detectores.py`, `dados_dev.py`, `../backend/app/nlu/detector_escopo.json` | Dados e desenho usados no ajuste. Os pesos foram gravados uma única vez, no commit `dffbe44` (16/12/2026, 12h49), antes do primeiro envio do formulário (14h11), e não mudaram depois: o SHA-256 `036511fd…` é o mesmo no commit e no cabeçalho de `saida/resultados.md` | pronto |
| Comparação dos desenhos do detector (seção 4.13.3) | `comparar_detectores.py`, `saida/comparacao_detectores.txt` | Validação cruzada de dez partes, repetida dez vezes, só com os dados de desenvolvimento; resultados nas 148 externas: texto F1 0,849, rede 0,837, texto e rede 0,865, e recusa indevida de 0,202 com o texto. Gerado com Python 3.12, PyTorch 2.4.1 (CPU) e scikit-learn 1.5.2; duas execuções dão o mesmo arquivo | pronto |
| SQL e parametrização preservados | cabeçalho de `saida/resultados.md`; `git diff main -- backend/app/sql backend/app/filtros.py backend/app/refino.py` | SHA-256 das consultas; a comparação deve sair vazia | conferência disponível |
| Valor correto fora do SQL | `../scripts/gabarito_numerico.py` | Recalcula os valores em Python | pronto |
| Métricas, matrizes e intervalos | `saida/resultados.md`, `saida/*.png` | Precisão, revocação, F1, exemplos e IC95% | depois da execução |
| Registro por pergunta | `saida/registros_por_pergunta.csv` | Resposta de cada configuração a cada pergunta | depois da execução |
| Análise das falhas (seção 5.10.6) | `analise_falhas.py`, `saida/analise_falhas.md` | Levantamentos exploratórios feitos depois da execução, sem alterar o gabarito: mudanças de decisão entre A e D, sensibilidade à regra de pontuação e às 18 respostas de uma palavra, detector no teste, origem dos dados do detector, palavra “loja”, entidades | pronto |
| Versões, pesos, sementes e limiares | cabeçalho de `saida/resultados.md` | Identificação da execução | depois da execução |
| Reprodução | `README.md`, `../REPRODUZIR.md` | Comandos, na ordem | pronto |
