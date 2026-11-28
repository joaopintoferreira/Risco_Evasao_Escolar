# F2: avaliação final no hold-out (abertura única)

Registo de abertura: `data/processed/holdout_opened.json` (commit e3a1bd2, árvore de trabalho limpa). Modelo, limiares e faixas fixados antes, em `configs/config.yaml`. Nada foi reajustado.

Hold-out: n = 885, Dropout = 284 (32.1%). AUC = 0.881; PR-AUC = 0.800.

| Limiar | Valor | Precisão | Recall | F1 | Previstos positivos |
|---|---|---|---|---|---|
| F2 | 0.147 | 0.523 | 0.905 | 0.663 | 491 |
| F1 | 0.434 | 0.765 | 0.711 | 0.737 | 264 |

| Faixa | n | Dropout | Taxa hold-out (IC 95%) | Taxa OOF treino | OOF dentro do IC |
|---|---|---|---|---|---|
| baixa | 570 | 65 | 11.4% (9.0 a 14.3) | 11.5% | sim |
| média | 157 | 79 | 50.3% (42.6 a 58.0) | 47.0% | sim |
| alta | 158 | 140 | 88.6% (82.7 a 92.7) | 90.7% | sim |

Critério declarado antes: taxas crescentes = True; OOF dentro do IC nas três faixas = True; **faixas mantêm-se = True**.
