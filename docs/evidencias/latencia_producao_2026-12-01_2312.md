# Latência ponta a ponta em produção, limitador ligado — 01/12/2026 23:12 (UTC-0300)

- **Alvo:** `https://intellix-backend-3fu4.onrender.com` (versão publicada) · **login:** sim · **limitador:** ligado (configuração normal; nada foi alterado no servidor)
- **Medido de:** computador do avaliador, pela internet (rede, TLS, API, modelo e banco incluídos)
- **Sem uso antes da execução:** 25 min

## 1. Partida a frio

- **1ª pergunta:** 92.90 s (`200`)
- **/health logo em seguida:** 287 ms (instância já acordada)

> Na camada gratuita, a instância é suspensa após cerca de 15 minutos sem uso;
> a 1ª pergunta inclui reativá-la, carregar o modelo e abrir as conexões.

## 2. Operação normal (100 perguntas, 1 a cada 2.2 s)

| Medida | Valor |
|---|---:|
| Mediana | 441 ms |
| Média | 523 ms |
| Percentil 95 | 1008 ms |
| Máximo | 1655 ms |
| Acima de 3 s | 0 de 100 |
| Bloqueadas pelo limitador (429) | 0 |

## 3. Limitador (35 perguntas seguidas)

- **35** atendidas e **0** bloqueadas com 429 (limite de 30 perguntas por minuto por cliente).

## Reproduzir

```bash
python scripts/latencia_producao.py --email <login> --minutos-parado <min> --saida docs/evidencias
```
