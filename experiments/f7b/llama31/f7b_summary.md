# F7: débito (gerado a partir do log)

Medido na sessão do autor (Colab/GPU). 6 estudantes x 1 pergunta por condição: amostra pequena, **sem inferência estatística**. O tempo exclui carregamento do modelo, instalação e montagem de prompts.

| condição | n | s (média) | s (mín–máx) | tokens in | tokens out | tok/s | pico GPU (MB) | atingiu max_new_tokens |
|---|---|---|---|---|---|---|---|---|
| C0 | 6 | 28.8 | 27.5–29.2 | 776 | 413 | 14.3 | 6137.9 | 0 |
| C1 | 6 | 28.3 | 25.6–29.5 | 873 | 396 | 14.0 | 6204.0 | 0 |
| C2 | 6 | 36.9 | 26.4–52.8 | 1834 | 398 | 10.8 | 7197.4 | 0 |
| C2b | 6 | 38.4 | 29.5–51.7 | 1614 | 437 | 11.4 | 6917.5 | 0 |

## Estimativa [I] do tempo de geração da F8

Hipóteses: 3 perguntas; 5 condições (C0, C1, C2, C2b, C3); C3 com o tempo médio de C2; tempos médios da F7 aplicáveis à amostra da F8; sem repetições; sem recarregar o modelo; sessão sem desconexões. A variação por estudante e a de comprimento de saída não estão modeladas.

| estudantes | gerações | horas (geração) |
|---|---|---|
| 30 | 450 | 4.23 |
| 60 | 900 | 8.46 |
| 120 | 1800 | 16.93 |
