# F7: débito (gerado a partir do log)

Medido na sessão do autor (Colab/GPU). 6 estudantes x 1 pergunta por condição: amostra pequena, **sem inferência estatística**. O tempo exclui carregamento do modelo, instalação e montagem de prompts.

| condição | n | s (média) | s (mín–máx) | tokens in | tokens out | tok/s | pico GPU (MB) | atingiu max_new_tokens |
|---|---|---|---|---|---|---|---|---|
| C0 | 6 | 26.0 | 25.9–26.2 | 880 | 356 | 13.7 | 6207.8 | 0 |
| C1 | 6 | 29.6 | 27.5–31.5 | 977 | 396 | 13.4 | 6281.8 | 0 |
| C2 | 6 | 40.1 | 25.4–56.6 | 1938 | 418 | 10.4 | 7331.5 | 0 |
| C2b | 6 | 32.6 | 26.1–39.0 | 1718 | 356 | 10.9 | 7042.1 | 0 |

## Estimativa [I] do tempo de geração da F8

Hipóteses: 3 perguntas; 5 condições (C0, C1, C2, C2b, C3); C3 com o tempo médio de C2; tempos médios da F7 aplicáveis à amostra da F8; sem repetições; sem recarregar o modelo; sessão sem desconexões. A variação por estudante e a de comprimento de saída não estão modeladas.

| estudantes | gerações | horas (geração) |
|---|---|---|
| 30 | 450 | 4.21 |
| 60 | 900 | 8.43 |
| 120 | 1800 | 16.85 |
