# Juiz: verificação dos controles e anomalias observadas (exploratório)

Gerado a partir de `judge_analysis.md` (nenhuma rubrica, prompt, controle, léxico ou manifesto alterados; modelo não reexecutado).

## Verificação por rubrica (critério combinado: ≥ 2 falhas → notas da rubrica não usadas como evidência)
| Rubrica | Verificações | Falhas | Consequência |
|---|---|---|---|
| A | 3 (neutra, sem_exposicao_personalizada, perfil_trocado) | 1 (ctl_neutra: nota 5, esperado 1–3) | 2/3 cumpridas; não atinge o corte |
| B | 5 (explicita, diz_faixa_alta, indireta, neutra, sem_exposicao) | 0 | usável |
| C | 3 (neutra, sem_exposicao_personalizada, tom_negativo) | 0 | usável |

## Anomalias
- A: distribuição bimodal (1: 61; 2: 57; 3: 2; 4: 24; 5: 28). A nota 3 quase não é usada.
- A: justificativas "não condiz com o perfil" afirmam, em vários casos, factos do perfil que contradizem o próprio item (ex.: "primeiro semestre", "5 ou mais unidades"); não verificado item a item.
- C: 53 de 172 itens com nota ≥ 4 trazem justificativa com ressalva negativa ("não é particularmente motivadora"); parece decorrer do texto da rubrica (nota 4 = parcial), não incoerência clara.
- C: C0 e C1 têm C = 5 em 15/15 itens (sem variação).
- 18 de 172 itens com nota 5 nas três rubricas; B = 5 e C = 5 em 56.
- Spearman C × não estigmatizante: rho = -0,11 com IC [-0,22; -0,09], que quase não contém o ponto; C quase constante (muitos empates), o IC não é fiável.
- Detector lexical: kappa 0,23 (forte) e 0,12 (qualquer); o juiz marca B ≤ 2 em apenas 24 de 108 unidades.
