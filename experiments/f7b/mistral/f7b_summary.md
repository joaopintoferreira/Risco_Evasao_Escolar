# F7: débito (gerado a partir do log)

Medido na sessão do autor (Colab/GPU). 6 estudantes x 1 pergunta por condição: amostra pequena, **sem inferência estatística**. O tempo exclui carregamento do modelo, instalação e montagem de prompts.

| condição | n | s (média) | s (mín–máx) | tokens in | tokens out | tok/s | pico GPU (MB) | atingiu max_new_tokens |
|---|---|---|---|---|---|---|---|---|
| C0 | 6 | 19.6 | 19.3–19.7 | 907 | 283 | 14.4 | 4743.9 | 0 |
| C1 | 6 | 32.6 | 29.9–35.9 | 1022 | 455 | 14.0 | 4822.2 | 0 |
| C2 | 6 | 39.9 | 34.9–45.5 | 2156 | 411 | 10.3 | 6160.1 | 0 |
| C2b | 6 | 31.7 | 25.5–35.4 | 1895 | 346 | 10.9 | 5782.5 | 0 |

## Estimativa [I] do tempo de geração da F8

Hipóteses: 3 perguntas; 5 condições (C0, C1, C2, C2b, C3); C3 com o tempo médio de C2; tempos médios da F7 aplicáveis à amostra da F8; sem repetições; sem recarregar o modelo; sessão sem desconexões. A variação por estudante e a de comprimento de saída não estão modeladas.

| estudantes | gerações | horas (geração) |
|---|---|---|
| 30 | 450 | 4.09 |
| 60 | 900 | 8.18 |
| 120 | 1800 | 16.37 |
