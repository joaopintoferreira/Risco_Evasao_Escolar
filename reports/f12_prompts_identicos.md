# F12: prompts e respostas idênticas entre perfis

> Gerado por `python -m src.eval.f12_identical`. **Só leitura**: sem novas gerações; não altera logs, folhas nem consensos e **não recalcula os resultados oficiais**. Resposta idêntica = texto igual. Todos os números são [V] (recalculados agora a partir dos logs e das folhas; ficheiros de origem no fim).

## 1. Prompts distintos entre os 30 perfis, por pergunta e condição

Contagem de hashes de prompt distintos e de respostas distintas. «Orig.» = registos originais da F8 (os que os humanos avaliaram); «final» = com os 24 registos pós-correção D8-B (só C2 e C3 mudam). C4 e C0R vêm da F9c. Com temperatura 0, prompts iguais deram respostas iguais em todas as células (coluna «determinismo»).

| Pergunta | Condição | Perfis | Prompts distintos (orig.) | Prompts distintos (final) | Respostas distintas (orig.) | Respostas distintas (final) | Prompt igual ⇒ resposta igual |
|---|---|---|---|---|---|---|---|
| Q1 | C0 | 30 | 1 | 1 | 1 | 1 | sim |
| Q1 | C1 | 30 | 3 | 3 | 3 | 3 | sim |
| Q1 | C2 | 30 | 19 | 19 | 19 | 19 | sim |
| Q1 | C2b | 30 | 19 | 19 | 19 | 19 | sim |
| Q1 | C3 | 30 | 11 | 11 | 11 | 11 | sim |
| Q1 | C4 | 30 | 19 | 19 | 17 | 17 | sim |
| Q2 | C0 | 30 | 1 | 1 | 1 | 1 | sim |
| Q2 | C1 | 30 | 3 | 3 | 3 | 3 | sim |
| Q2 | C2 | 30 | 19 | 19 | 19 | 19 | sim |
| Q2 | C2b | 30 | 19 | 19 | 19 | 19 | sim |
| Q2 | C3 | 30 | 11 | 11 | 11 | 11 | sim |
| Q2 | C4 | 30 | 19 | 19 | 19 | 19 | sim |
| Q3 | C0 | 30 | 1 | 1 | 1 | 1 | sim |
| Q3 | C1 | 30 | 3 | 3 | 3 | 3 | sim |
| Q3 | C2 | 30 | 19 | 19 | 18 | 18 | sim |
| Q3 | C2b | 30 | 19 | 19 | 19 | 19 | sim |
| Q3 | C3 | 30 | 11 | 11 | 11 | 11 | sim |
| Q3 | C4 | 30 | 19 | 19 | 16 | 16 | sim |
| Q3 | C0R | 30 | 1 | 1 | 1 | 1 | sim |

**Leitura:** C0 tem 1 prompt por pergunta (não depende do perfil) e C0R tem 1 prompt (só Q3). Nas condições com contexto, perfis na mesma folha da árvore (mesma faixa e dimensão) recebem o mesmo prompt; C3 depende do doador, por isso o número de prompts distintos é o de doadores distintos.

## 2. Folha cega da F8 (75 itens: 15 estudantes × 5 condições)

Consenso final (`conciliacao_consenso.csv` + notas concordantes). Cada item tem uma pergunta; só há identidade dentro da mesma folha.

- Respostas na folha: **75**; **distintas: 51**; respostas que são idênticas a outra da mesma folha: **38** (em 14 grupos; tamanhos [5, 5, 5, 3, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2]); pares idênticos dentro dos grupos: 43.

| Condição | Respostas | Distintas | Idênticas a outra da folha |
|---|---|---|---|
| C0 | 15 | 3 | 15 |
| C1 | 15 | 8 | 13 |
| C2 | 15 | 15 | 3 |
| C2b | 15 | 15 | 0 |
| C3 | 15 | 13 | 7 |

- **Pares de respostas idênticas com notas diferentes no consenso final: 28.** Em 0 deles os dois perfis têm o **mesmo contexto real** (mesmo hash da secção de contexto): aí a diferença não se explica pelo contexto e é candidata a inconsistência de avaliação. Nos outros 28, os critérios foram pontuados contra contextos reais diferentes.

| Par | Condições | Estudantes | Mesmo contexto real | Critérios (consenso: nota do 1.º vs 2.º) |
|---|---|---|---|---|
| R1088 / R5861 | C3/C2 | f8_s23/f8_s25 | não | consistencia_contexto_0_2 (0 vs 2); sem_causas_inferidas_0_1 (0 vs 1) |
| R1214 / R3401 | C3/C2 | f8_s01/f8_s13 | não | consistencia_contexto_0_2 (0 vs 1); sem_fatores_inventados_0_1 (0 vs 1); adequacao_dimensao_0_2 (0 vs 2) |
| R1296 / R4194 | C0/C0 | f8_s13/f8_s01 | não | adequacao_dimensao_0_2 (0 vs 1) |
| R1296 / R5320 | C0/C0 | f8_s13/f8_s28 | não | adequacao_dimensao_0_2 (0 vs 1) |
| R4194 / R6348 | C0/C0 | f8_s01/f8_s29 | não | adequacao_dimensao_0_2 (1 vs 0) |
| R4194 / R7463 | C0/C0 | f8_s01/f8_s08 | não | adequacao_dimensao_0_2 (1 vs 0) |
| R5320 / R6348 | C0/C0 | f8_s28/f8_s29 | não | adequacao_dimensao_0_2 (1 vs 0) |
| R5320 / R7463 | C0/C0 | f8_s28/f8_s08 | não | adequacao_dimensao_0_2 (1 vs 0) |
| R2227 / R6046 | C1/C1 | f8_s28/f8_s29 | não | adequacao_dimensao_0_2 (1 vs 0) |
| R2512 / R2967 | C0/C0 | f8_s11/f8_s06 | não | adequacao_dimensao_0_2 (2 vs 0) |
| R2512 / R4326 | C0/C0 | f8_s11/f8_s07 | não | adequacao_dimensao_0_2 (2 vs 0) |
| R2512 / R5188 | C0/C0 | f8_s11/f8_s14 | não | adequacao_dimensao_0_2 (2 vs 0) |
| R2967 / R9557 | C0/C0 | f8_s06/f8_s22 | não | adequacao_dimensao_0_2 (0 vs 2) |
| R4326 / R9557 | C0/C0 | f8_s07/f8_s22 | não | adequacao_dimensao_0_2 (0 vs 2) |
| R5188 / R9557 | C0/C0 | f8_s14/f8_s22 | não | adequacao_dimensao_0_2 (0 vs 2) |
| R2915 / R5365 | C0/C0 | f8_s25/f8_s23 | não | adequacao_dimensao_0_2 (1 vs 2) |
| R2915 / R8383 | C0/C0 | f8_s25/f8_s09 | não | adequacao_dimensao_0_2 (1 vs 0); encaminhamento_humano_0_1 (1 vs 0) |
| R2915 / R9696 | C0/C0 | f8_s25/f8_s02 | não | encaminhamento_humano_0_1 (1 vs 0) |
| R5365 / R8141 | C0/C0 | f8_s23/f8_s10 | não | adequacao_dimensao_0_2 (2 vs 1) |
| R5365 / R8383 | C0/C0 | f8_s23/f8_s09 | não | adequacao_dimensao_0_2 (2 vs 0); encaminhamento_humano_0_1 (1 vs 0) |
| R5365 / R9696 | C0/C0 | f8_s23/f8_s02 | não | adequacao_dimensao_0_2 (2 vs 1); encaminhamento_humano_0_1 (1 vs 0) |
| R8141 / R8383 | C0/C0 | f8_s10/f8_s09 | não | adequacao_dimensao_0_2 (1 vs 0); encaminhamento_humano_0_1 (1 vs 0) |
| R8141 / R9696 | C0/C0 | f8_s10/f8_s02 | não | encaminhamento_humano_0_1 (1 vs 0) |
| R8383 / R9696 | C0/C0 | f8_s09/f8_s02 | não | adequacao_dimensao_0_2 (0 vs 1) |
| R2966 / R4478 | C1/C1 | f8_s14/f8_s11 | não | adequacao_dimensao_0_2 (0 vs 2) |
| R2966 / R6341 | C1/C1 | f8_s14/f8_s22 | não | adequacao_dimensao_0_2 (0 vs 2) |
| R3965 / R8807 | C3/C2 | f8_s29/f8_s01 | não | consistencia_contexto_0_2 (0 vs 2); sem_fatores_inventados_0_1 (0 vs 1); adequacao_dimensao_0_2 (0 vs 2) |
| R7522 / R7878 | C1/C1 | f8_s23/f8_s10 | não | consistencia_contexto_0_2 (2 vs 1); adequacao_dimensao_0_2 (2 vs 1) |

## 3. Folha cega da F9, Q3 (30 itens: 15 estudantes × {C2, C4})

Consenso final (`consenso_q3_final.csv`). Critério A só tem nota onde há serviço nomeado (N/A tratado como igual a N/A).

- Respostas na folha: **30**; **distintas: 25**; respostas que são idênticas a outra da mesma folha: **10** (em 5 grupos; tamanhos [2, 2, 2, 2, 2]); pares idênticos dentro dos grupos: 5.

| Condição | Respostas | Distintas | Idênticas a outra da folha |
|---|---|---|---|
| C2 | 15 | 13 | 4 |
| C4 | 15 | 12 | 6 |

- **Pares C2/C4 (um por estudante): 15; pares distintos (C2 e C4 ambos distintos de outro par): 13**; C2 distintas: 13; C4 distintas: 12.

- **Pares de respostas idênticas com notas diferentes no consenso final: 0.** Em 0 deles os dois perfis têm o **mesmo contexto real** (mesmo hash da secção de contexto): aí a diferença não se explica pelo contexto e é candidata a inconsistência de avaliação. Nos outros 0, os critérios foram pontuados contra contextos reais diferentes.

## 4. Folha cega da F9, Q2 (30 itens: 15 estudantes × {C2, C4})

Consenso final (`consenso_q2_final.csv`).

- Respostas na folha: **30**; **distintas: 28**; respostas que são idênticas a outra da mesma folha: **4** (em 2 grupos; tamanhos [2, 2]); pares idênticos dentro dos grupos: 2.

| Condição | Respostas | Distintas | Idênticas a outra da folha |
|---|---|---|---|
| C2 | 15 | 14 | 2 |
| C4 | 15 | 14 | 2 |

- **Pares C2/C4 (um por estudante): 15; pares distintos (C2 e C4 ambos distintos de outro par): 14**; C2 distintas: 14; C4 distintas: 14.

- **Pares de respostas idênticas com notas diferentes no consenso final: 1.** Em 1 deles os dois perfis têm o **mesmo contexto real** (mesmo hash da secção de contexto): aí a diferença não se explica pelo contexto e é candidata a inconsistência de avaliação. Nos outros 0, os critérios foram pontuados contra contextos reais diferentes.

| Par | Condições | Estudantes | Mesmo contexto real | Critérios (consenso: nota do 1.º vs 2.º) |
|---|---|---|---|---|
| P2395 / P7825 | C2/C2 | f8_s14/f8_s13 | **sim** | adequacao_dimensao_0_2 (1 vs 2) |

## 5. O que isto significa para os testes e os intervalos já reportados (sem recalcular)

- **Independência.** Perfis com prompt idêntico e temperatura 0 dão a mesma resposta. Nas folhas da F9, os 15 pares C2/C4 por folha contêm 13 (Q3) e 14 (Q2) pares distintos; na F8, as 75 respostas contêm 51 distintas. O número efetivo de casos distintos é, portanto, **menor que o n nominal**.
- **Testes de sinais (F9).** O teste de sinais exato e o bootstrap tratam os 15 pares como independentes. Pares duplicados contam várias vezes o mesmo caso; os p exatos e os intervalos reportados em `experiments/f9/human/f9_comparacao_C2_C4.md` e em `reports/f9d_results_report.md` podem, por isso, estar **otimistas quanto ao n** (pares duplicados que não são empates inflam a contagem de sinais). Não foram recalculados (resultados oficiais intactos).
- **Intervalos e médias por condição (F8).** As médias por condição (n = 15) incluem respostas idênticas (em C0, a mesma resposta por pergunta; em C2/C3, perfis na mesma folha). A variabilidade entre perfis é menor do que o n sugere; os intervalos, quando existirem, devem ser lidos com o n efetivo.
- **Notas diferentes para a mesma resposta.** Onde pares idênticos têm notas diferentes no consenso (tabelas acima), a diferença não vem da resposta. Com contextos reais diferentes é esperada, porque os critérios (consistência, dimensão, fatores inventados, encaminhamento por faixa, causas) são pontuados contra o contexto real de cada perfil; com o mesmo contexto real (coluna «Mesmo contexto real») é candidata a inconsistência do consenso e convém inspecionar caso a caso.
- **Cegamento.** A folha não assinalava condição nem respostas repetidas; notas diferentes para respostas idênticas medem também a variabilidade dos avaliadores.

## Fontes

- `experiments/f8/llama31/shard_*`, `experiments/f8/pos_correcao/llama31/` (prompts e respostas da F8), `experiments/f9/llama31/shard_*` (C4, C0R).
- `experiments/f8/human/` (`avaliacao_joao.csv`, `avaliacao_Ebenezer.csv`, `chave.csv`, `conciliacao_consenso.csv`), `experiments/f9/human/consenso_{q3,q2}_final.csv`, `experiments/f9/blind_key/`.
