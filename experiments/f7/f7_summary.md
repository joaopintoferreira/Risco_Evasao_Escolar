# F7: débito (gerado a partir do log)

Medido na sessão do autor (Colab/GPU). 6 estudantes x 1 pergunta por condição: amostra pequena, **sem inferência estatística**. O tempo exclui carregamento do modelo, instalação e montagem de prompts.

| condição | n | s (média) | s (mín–máx) | tokens in | tokens out | tok/s | pico GPU (MB) | atingiu max_new_tokens |
|---|---|---|---|---|---|---|---|---|
| C0 | 6 | 30.1 | 29.9–30.3 | 695 | 452 | 15.0 | 4592.0 | 0 |
| C1 | 6 | 28.4 | 27.1–29.9 | 810 | 418 | 14.7 | 4665.9 | 0 |
| C2 | 6 | 34.4 | 25.9–46.6 | 1935 | 378 | 11.0 | 5845.5 | 1 |
| C2b | 6 | 34.2 | 27.3–43.1 | 1674 | 404 | 11.8 | 5498.7 | 1 |

## Estimativa [I] do tempo de geração da F8

Hipóteses: 3 perguntas; 5 condições (C0, C1, C2, C2b, C3); C3 com o tempo médio de C2; tempos médios da F7 aplicáveis à amostra da F8; sem repetições; sem recarregar o modelo; sessão sem desconexões. A variação por estudante e a de comprimento de saída não estão modeladas.

| estudantes | gerações | horas (geração) |
|---|---|---|
| 30 | 450 | 4.04 |
| 60 | 900 | 8.08 |
| 120 | 1800 | 16.16 |
