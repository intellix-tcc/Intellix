# Latência ponta a ponta em produção, limitador ligado — 01/12/2026 23:29 (UTC-0300)

- **Alvo:** `https://intellix-backend-3fu4.onrender.com` (versão publicada) · **login:** sim · **limitador:** ligado (configuração normal; nada foi alterado no servidor)
- **Medido de:** computador do avaliador, pela internet (rede, TLS, API, modelo e banco incluídos)
- **Sem uso antes da execução:** não informado

## 1. Partida a frio

- **1ª pergunta:** 1.44 s (`200`)
- **/health logo em seguida:** 311 ms (instância já acordada)

> Na camada gratuita, a instância é suspensa após cerca de 15 minutos sem uso;
> a 1ª pergunta inclui reativá-la, carregar o modelo e abrir as conexões.

## 2. Operação normal (3 perguntas, 1 a cada 2.2 s)

| Medida | Valor |
|---|---:|
| Mediana | 554 ms |
| Média | 628 ms |
| Percentil 95 | 928 ms |
| Máximo | 970 ms |
| Acima de 3 s | 0 de 3 |
| Bloqueadas pelo limitador (429) | 0 |

Respostas por estado: 200: 3.

## 3. Limitador (35 perguntas seguidas)

- **30** atendidas e **5** bloqueadas com 429 (limite de 30 perguntas por minuto por cliente).
- Respostas por estado: 200: 30, 429 limite_requisicoes: 5.

## Reproduzir

```bash
python scripts/latencia_producao.py --email <login> --minutos-parado <min> --saida docs/evidencias
```
