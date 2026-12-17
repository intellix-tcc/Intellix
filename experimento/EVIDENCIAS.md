# Evidências do experimento

Roteiro de conferência para a banca. Cada linha liga um critério das orientações ao arquivo que o comprova.
A base de vendas é sintética, o repositório é público e os participantes são identificados só por código (P01, P02...).

| Critério | Arquivo | O que conferir | Situação |
|---|---|---|---|
| Coleta e termo de consentimento | `criar_formulario_intellix.gs` | Texto do termo e das perguntas | pronto |
| Amostra inédita | `dados/perguntas.jsonl` | Código do autor, amostra e pergunta | depois da coleta |
| Rótulos independentes | `dados/rotulos_*.xlsx` | Uma planilha por integrante; cada pergunta foi rotulada por uma dupla, antes do consenso | depois da rotulação |
| Concordância | `saida/concordancia.md` | Kappa de Cohen antes do consenso | depois da rotulação |
| Divergências | `dados/consenso.xlsx` | Os dois rótulos e a decisão final | depois da rotulação |
| Gabarito | `dados/gabarito.jsonl` | Ação, intenção, entidades, filtros e período | depois do consenso |
| Coincidências entre conjuntos | `saida/auditoria_coincidencias.md` | Critério e quantidade | antes do congelamento |
| Teste congelado antes dos ajustes | `dados/CONGELADO.json` e histórico do Git | SHA-256 e data do commit, anterior ao ajuste do detector | antes do ajuste |
| Configurações A, B, C e D | `../backend/app/nlu/adaptador_modelo.py`, `../backend/tests/test_experimento_abcd.py` | Só as duas intervenções mudam | pronto |
| Detector de fora do escopo | `ajustar_detector.py`, `comparar_detectores.py`, `dados_dev.py` | Dados e desenho usados no ajuste | pronto; ajuste final depois do congelamento |
| SQL e parametrização preservados | cabeçalho de `saida/resultados.md`; `git diff main -- backend/app/sql backend/app/filtros.py backend/app/refino.py` | SHA-256 das consultas; a comparação deve sair vazia | conferência disponível |
| Valor correto fora do SQL | `../scripts/gabarito_numerico.py` | Recalcula os valores em Python | pronto |
| Métricas, matrizes e intervalos | `saida/resultados.md`, `saida/*.png` | Precisão, revocação, F1, exemplos e IC95% | depois da execução |
| Registro por pergunta | `saida/registros_por_pergunta.csv` | Resposta de cada configuração a cada pergunta | depois da execução |
| Versões, pesos, sementes e limiares | cabeçalho de `saida/resultados.md` | Identificação da execução | depois da execução |
| Reprodução | `README.md`, `../REPRODUZIR.md` | Comandos, na ordem | pronto |
