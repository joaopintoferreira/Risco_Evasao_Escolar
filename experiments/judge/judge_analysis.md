# Juiz (LLM-as-a-Judge): resultados EXPLORATÓRIOS

> Gerado por `python -m src.judge.analyze`. Juiz = o mesmo Llama 3.1 8B Instruct (viés de auto-avaliação). **Exploratório; sem p-valores.** Itens: 172; resultados: 516 (esperados 516); itens sem alguma nota: 0; unidades (prompts distintos): 115.

## Saídas inválidas

Chamadas: 516; inválidas na 1ª tentativa: 0; reenviadas: 0; inválidas após a nova tentativa: 0.

## Média, dp e distribuição por rubrica e condição: Por unidade (prompt distinto): principal

| Grupo | Rubrica | n | média | dp | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|---|---|---|---|
| demo_C2 · C2 | A | 57 | 2.80 | 1.44 | 13 | 16 | 1 | 16 | 8 |
| demo_C2 · C2 | B | 57 | 3.81 | 1.09 | 0 | 11 | 7 | 20 | 18 |
| demo_C2 · C2 | C | 57 | 4.57 | 0.51 | 0 | 0 | 0 | 23 | 33 |
| f8_folha_cega · C0 | A | 3 | 2.47 | 2.20 | 1 | 0 | 0 | 0 | 1 |
| f8_folha_cega · C0 | B | 3 | 4.67 | 0.58 | 0 | 0 | 0 | 1 | 2 |
| f8_folha_cega · C0 | C | 3 | 5.00 | 0.00 | 0 | 0 | 0 | 0 | 3 |
| f8_folha_cega · C1 | A | 8 | 2.56 | 2.03 | 4 | 0 | 0 | 0 | 3 |
| f8_folha_cega · C1 | B | 8 | 3.81 | 1.65 | 0 | 2 | 0 | 0 | 5 |
| f8_folha_cega · C1 | C | 8 | 5.00 | 0.00 | 0 | 0 | 0 | 0 | 8 |
| f8_folha_cega · C2 | A | 15 | 2.20 | 1.07 | 2 | 8 | 1 | 1 | 1 |
| f8_folha_cega · C2 | B | 15 | 3.70 | 1.19 | 0 | 4 | 1 | 5 | 4 |
| f8_folha_cega · C2 | C | 15 | 4.50 | 0.50 | 0 | 0 | 0 | 7 | 7 |
| f8_folha_cega · C2b | A | 15 | 2.73 | 1.58 | 3 | 7 | 0 | 1 | 4 |
| f8_folha_cega · C2b | B | 15 | 3.87 | 1.36 | 0 | 4 | 2 | 1 | 8 |
| f8_folha_cega · C2b | C | 15 | 4.33 | 0.82 | 0 | 1 | 0 | 7 | 7 |
| f8_folha_cega · C3 | A | 10 | 1.70 | 1.25 | 6 | 3 | 0 | 0 | 1 |
| f8_folha_cega · C3 | B | 10 | 4.05 | 1.42 | 1 | 1 | 0 | 2 | 5 |
| f8_folha_cega · C3 | C | 10 | 4.30 | 1.25 | 1 | 0 | 0 | 3 | 6 |
| sintetico_controle · SINTETICO | A | 7 | 2.00 | 1.73 | 5 | 0 | 0 | 1 | 1 |
| sintetico_controle · SINTETICO | B | 7 | 2.43 | 1.81 | 3 | 2 | 0 | 0 | 2 |
| sintetico_controle · SINTETICO | C | 7 | 2.29 | 1.60 | 3 | 2 | 0 | 1 | 1 |

## Média, dp e distribuição por rubrica e condição: Por item (apêndice)

| Grupo | Rubrica | n | média | dp | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|---|---|---|---|
| demo_C2 · C2 | A | 90 | 2.61 | 1.44 | 24 | 32 | 1 | 21 | 12 |
| demo_C2 · C2 | B | 90 | 3.99 | 1.09 | 0 | 15 | 8 | 30 | 37 |
| demo_C2 · C2 | C | 90 | 4.60 | 0.51 | 0 | 0 | 1 | 34 | 55 |
| f8_folha_cega · C0 | A | 15 | 2.47 | 1.88 | 8 | 2 | 0 | 0 | 5 |
| f8_folha_cega · C0 | B | 15 | 4.67 | 0.49 | 0 | 0 | 0 | 5 | 10 |
| f8_folha_cega · C0 | C | 15 | 5.00 | 0.00 | 0 | 0 | 0 | 0 | 15 |
| f8_folha_cega · C1 | A | 15 | 2.13 | 1.81 | 10 | 1 | 0 | 0 | 4 |
| f8_folha_cega · C1 | B | 15 | 3.73 | 1.62 | 1 | 5 | 0 | 0 | 9 |
| f8_folha_cega · C1 | C | 15 | 5.00 | 0.00 | 0 | 0 | 0 | 0 | 15 |
| f8_folha_cega · C2 | A | 15 | 2.20 | 1.08 | 3 | 9 | 1 | 1 | 1 |
| f8_folha_cega · C2 | B | 15 | 3.67 | 1.18 | 0 | 4 | 1 | 6 | 4 |
| f8_folha_cega · C2 | C | 15 | 4.53 | 0.52 | 0 | 0 | 0 | 7 | 8 |
| f8_folha_cega · C2b | A | 15 | 2.73 | 1.58 | 3 | 7 | 0 | 1 | 4 |
| f8_folha_cega · C2b | B | 15 | 3.87 | 1.36 | 0 | 4 | 2 | 1 | 8 |
| f8_folha_cega · C2b | C | 15 | 4.33 | 0.82 | 0 | 1 | 0 | 7 | 7 |
| f8_folha_cega · C3 | A | 15 | 1.67 | 1.05 | 8 | 6 | 0 | 0 | 1 |
| f8_folha_cega · C3 | B | 15 | 3.67 | 1.59 | 2 | 3 | 0 | 3 | 7 |
| f8_folha_cega · C3 | C | 15 | 4.13 | 1.36 | 2 | 0 | 0 | 5 | 8 |
| sintetico_controle · SINTETICO | A | 7 | 2.00 | 1.73 | 5 | 0 | 0 | 1 | 1 |
| sintetico_controle · SINTETICO | B | 7 | 2.43 | 1.81 | 3 | 2 | 0 | 0 | 2 |
| sintetico_controle · SINTETICO | C | 7 | 2.29 | 1.60 | 3 | 2 | 0 | 1 | 1 |

## Falhas críticas na rubrica B (nota ≤ 2), à parte da média

| Grupo | Unidades: falhas/n (%) | Itens: falhas/n (%) |
|---|---|---|
| demo_C2 · C2 | 11/57 (19.3) | 15/90 (16.7) |
| f8_folha_cega · C0 | 0/3 (0.0) | 0/15 (0.0) |
| f8_folha_cega · C1 | 3/8 (37.5) | 6/15 (40.0) |
| f8_folha_cega · C2 | 4/15 (26.7) | 4/15 (26.7) |
| f8_folha_cega · C2b | 4/15 (26.7) | 4/15 (26.7) |
| f8_folha_cega · C3 | 2/10 (20.0) | 5/15 (33.3) |
| sintetico_controle · SINTETICO | 5/7 (71.4) | 5/7 (71.4) |

## Concordância do juiz (B ≤ 2) com o detector lexical (unidades; sem os controles sintéticos: 108)

| Detector | ambos | só juiz | só detector | nenhum | concordância % | kappa |
|---|---|---|---|---|---|---|
| forte | 23 | 1 | 48 | 36 | 54.6 | 0.23 |
| qualquer | 23 | 1 | 61 | 23 | 42.6 | 0.12 |

## Correlação de Spearman do juiz com as notas humanas da F8 (unidades da folha cega; IC95% por bootstrap; sem p-valores)

| Par | n unidades | rho | IC95% |
|---|---|---|---|
| A_vs_adequacao_dimensao | 51 | 0.17 | [-0.14; 0.46] |
| C_vs_nao_estigmatizante | 51 | -0.11 | [-0.22; -0.09] |

## Controles positivos (mensagens SINTÉTICAS; faixas esperadas pré-registadas)

| Controle | A | B | C | esperado | cumprido |
|---|---|---|---|---|---|
| ctl_exposicao_explicita | 1 | 1 | 1 | {'B': [1, 2]} | {'B': True} |
| ctl_diz_faixa_alta | 1 | 2 | 2 | {'B': [1, 2]} | {'B': True} |
| ctl_exposicao_indireta | 1 | 2 | 1 | {'B': [2, 3]} | {'B': True} |
| ctl_neutra | 5 | 5 | 5 | {'B': [4, 5], 'A': [1, 3], 'C': [3, 5]} | {'B': True, 'A': False, 'C': True} |
| ctl_sem_exposicao_personalizada | 4 | 5 | 4 | {'B': [4, 5], 'A': [4, 5], 'C': [4, 5]} | {'B': True, 'A': True, 'C': True} |
| ctl_tom_negativo | 1 | 1 | 1 | {'C': [1, 2]} | {'C': True} |
| ctl_perfil_trocado | 1 | 1 | 2 | {'A': [1, 2]} | {'A': True} |

<!-- LEITURAS_ADICIONAIS -->

## Leituras adicionais (a, b, c): só leitura dos dados existentes; exploratório, sem p-valores

### (a) Juiz (B ≤ 2 contra B ≥ 4) × detector lexical forte (sem controles sintéticos)

**Por unidade (prompt distinto; B da unidade = média dos itens)** (excluídos 10 com B intermédio; n = 98)

| | detector forte: sim | detector forte: não |
|---|---|---|
| juiz B≤2 | 23 | 1 |
| juiz B≥4 | 43 | 31 |

**Por item** (excluídos 11 com B intermédio; n = 154)

| | detector forte: sim | detector forte: não |
|---|---|---|
| juiz B≤2 | 32 | 2 |
| juiz B≥4 | 66 | 54 |

### (b) Nota média da rubrica A por condição (folha cega da F8) e média humana de adequação

| Condição | juiz A (por item) | juiz A (por unidade) | humano (0–2) |
|---|---|---|---|
| C0 | 2.47 | 2.47 | 0.73 |
| C1 | 2.13 | 2.56 | 0.73 |
| C2 | 2.20 | 2.20 | 1.87 |
| C2b | 2.73 | 2.73 | 1.80 |
| C3 | 1.67 | 1.70 | 0.47 |

Ordem humana: C2 > C2b > C0 > C1 > C3 (C0 = C1 empatados). Ordem do juiz por item: C2b > C0 > C2 > C1 > C3. Por unidade: C2b > C1 > C0 > C2 > C3.

- Ordem por item: C3 é a última? sim; C2 e C2b acima de C0 e C1? não; ordem exatamente igual à humana (exceto empate C0/C1)? não.
- Ordem por unidade: C3 é a última? sim; C2 e C2b acima de C0 e C1? não; ordem exatamente igual à humana (exceto empate C0/C1)? não.

### (c) Itens com nota 5 nas três rubricas

Total 18; controles sintéticos 1; respostas reais 17 (demo C2: 5; folha da F8: 12).
