# F12: auditoria de equidade mínima (descritiva)

> Gerado por `python -m src.eval.f12_equity`. **Descritivo**: sem testes de hipótese e sem afirmações causais. Os grupos servem só para agrupar predições; os atributos protegidos **não entram** no modelo, no contexto do LLM nem na interface.

## 1. Método

- Fonte dos dados: `data/raw/student_dropout_academic_success.csv.csv` (hash verificado pelo loader) e `configs/config.yaml` (commit b1d35fc); `data/processed/split_indices.json` (commit e3a1bd2); `catalog/feature_catalog.yaml` (commit 3974266). [V]
- Unidade: os 3539 estudantes do conjunto de **treino** (n = 3 539); predições **out-of-fold** (CV estratificada de 5 folds, árvore de profundidade 5, S2/M2). **O hold-out não foi aberto.** [V]
- Score: fração não ponderada de Dropout na folha. Predito Dropout = score ≥ limiar. Limiares fixados antes da F2: **F2 = 0,147** e **F1 = 0,434** (`configs/config.yaml`). [V]
- Métricas por grupo, com IC 95% de Wilson entre colchetes e contagens entre parênteses: **taxa de sinalização** = previstos Dropout / n; **recall** = verdadeiros positivos / Dropout reais do grupo; **taxa de falsos positivos (FPR)** = previstos Dropout / não-Dropout reais do grupo. Dropout real inclui apenas `Target = Dropout`; Graduate e Enrolled são não-Dropout (D2). [V]
- Só se apresentam grupos com n ≥ 30. Códigos raros são agrupados em «restantes» quando a soma chega a 30; os demais ficam listados como omitidos. Rótulos de código marcados [R] vêm de Realinho et al. (2022), não reverificados aqui. A idade usa cortes de análise definidos só para esta auditoria (17–19, 20–24, 25–29, 30 ou mais). [V]
- Dimensão do risco: classificação por regra (B1, eps = 0,05, N = 10 pp) a partir do caminho na **árvore final treinada em todo o treino** (a árvore final vê estes estudantes no treino; a faixa vem do score OOF, a dimensão vem da folha da árvore final). [V]

## 2. Todos os estudantes de treino (referência)

| Limiar | Sinalização | Recall | FPR |
|---|---|---|---|
| F2 (0,147) | 52,4% [50,7; 54,0] (1853/3539) | 87,3% [85,3; 89,1] (993/1137) | 35,8% [33,9; 37,7] (860/2402) |
| F1 (0,434) | 31,4% [29,9; 32,9] (1110/3539) | 72,9% [70,3; 75,4] (829/1137) | 11,7% [10,5; 13,0] (281/2402) |
| prevalência de Dropout | 32,1% [30,6; 33,7] (1137/3539) | | |

## 3. Atributo protegido: `Marital status`

### 3.1 Sinalização, recall e FPR

| Grupo | n | Dropout real | Limiar | Sinalização | Recall | FPR |
|---|---|---|---|---|---|---|
| código 1 (solteiro) [R] | 3144 | 30,2% [28,6; 31,8] (948/3144) | F2 | 50,6% [48,8; 52,3] (1590/3144) | 86,4% [84,1; 88,4] (819/948) | 35,1% [33,1; 37,1] (771/2196) |
| código 1 (solteiro) [R] | 3144 | 30,2% [28,6; 31,8] (948/3144) | F1 | 29,8% [28,2; 31,4] (937/3144) | 71,2% [68,2; 74,0] (675/948) | 11,9% [10,6; 13,4] (262/2196) |
| código 2 (casado) [R] | 296 | 48,6% [43,0; 54,3] (144/296) | F2 | 64,9% [59,3; 70,1] (192/296) | 91,7% [86,0; 95,2] (132/144) | 39,5% [32,1; 47,4] (60/152) |
| código 2 (casado) [R] | 296 | 48,6% [43,0; 54,3] (144/296) | F1 | 42,6% [37,1; 48,3] (126/296) | 80,6% [73,3; 86,2] (116/144) | 6,6% [3,6; 11,7] (10/152) |
| código 4 (divorciado) [R] | 73 | 45,2% [34,3; 56,6] (33/73) | F2 | 76,7% [65,8; 84,9] (56/73) | 97,0% [84,7; 99,5] (32/33) | 60,0% [44,6; 73,7] (24/40) |
| código 4 (divorciado) [R] | 73 | 45,2% [34,3; 56,6] (33/73) | F1 | 47,9% [36,9; 59,2] (35/73) | 84,8% [69,1; 93,3] (28/33) | 17,5% [8,7; 32,0] (7/40) |

### 3.2 Distribuição por faixa e por dimensão (% do grupo, contagens entre parênteses)

| Grupo | n | baixa | média | alta | acadêmica | financeira | mista | sem fator |
|---|---|---|---|---|---|---|---|---|
| código 1 (solteiro) [R] | 3144 | 66,5% (2090) | 16,4% (517) | 17,1% (537) | 38,5% (1212) | 4,8% (152) | 1,2% (39) | 55,4% (1741) |
| código 2 (casado) [R] | 296 | 55,4% (164) | 12,2% (36) | 32,4% (96) | 50,0% (148) | 6,8% (20) | 2,0% (6) | 41,2% (122) |
| código 4 (divorciado) [R] | 73 | 50,7% (37) | 16,4% (12) | 32,9% (24) | 56,2% (41) | 6,8% (5) | 0,0% (0) | 37,0% (27) |

## 4. Atributo protegido: `Nacionality`

### 4.1 Sinalização, recall e FPR

| Grupo | n | Dropout real | Limiar | Sinalização | Recall | FPR |
|---|---|---|---|---|---|---|
| código 1 | 3453 | 32,3% [30,7; 33,8] (1114/3453) | F2 | 52,2% [50,6; 53,9] (1804/3453) | 87,2% [85,1; 89,0] (971/1114) | 35,6% [33,7; 37,6] (833/2339) |
| código 1 | 3453 | 32,3% [30,7; 33,8] (1114/3453) | F1 | 31,2% [29,6; 32,7] (1076/3453) | 72,6% [69,9; 75,2] (809/1114) | 11,4% [10,2; 12,8] (267/2339) |
| restantes códigos agrupados (41, 6, 26, 22, 11, 100, 24, 62, 103, 21, 101, 105, 13, 32, 2, 108, 14, 25) | 86 | 26,7% [18,5; 36,9] (23/86) | F2 | 57,0% [46,4; 66,9] (49/86) | 95,7% [79,0; 99,2] (22/23) | 42,9% [31,4; 55,1] (27/63) |
| restantes códigos agrupados (41, 6, 26, 22, 11, 100, 24, 62, 103, 21, 101, 105, 13, 32, 2, 108, 14, 25) | 86 | 26,7% [18,5; 36,9] (23/86) | F1 | 39,5% [29,9; 50,1] (34/86) | 87,0% [67,9; 95,5] (20/23) | 22,2% [13,7; 33,9] (14/63) |

### 4.2 Distribuição por faixa e por dimensão (% do grupo, contagens entre parênteses)

| Grupo | n | baixa | média | alta | acadêmica | financeira | mista | sem fator |
|---|---|---|---|---|---|---|---|---|
| código 1 | 3453 | 65,3% (2255) | 16,0% (553) | 18,7% (645) | 40,1% (1385) | 4,7% (163) | 1,3% (45) | 53,9% (1860) |
| restantes códigos agrupados (41, 6, 26, 22, 11, 100, 24, 62, 103, 21, 101, 105, 13, 32, 2, 108, 14, 25) | 86 | 58,1% (50) | 17,4% (15) | 24,4% (21) | 32,6% (28) | 17,4% (15) | 1,2% (1) | 48,8% (42) |

## 5. Atributo protegido: `Gender`

### 5.1 Sinalização, recall e FPR

| Grupo | n | Dropout real | Limiar | Sinalização | Recall | FPR |
|---|---|---|---|---|---|---|
| código 0 (feminino) [R] | 2298 | 25,3% [23,5; 27,1] (581/2298) | F2 | 45,6% [43,5; 47,6] (1047/2298) | 84,7% [81,5; 87,4] (492/581) | 32,3% [30,2; 34,6] (555/1717) |
| código 0 (feminino) [R] | 2298 | 25,3% [23,5; 27,1] (581/2298) | F1 | 25,3% [23,6; 27,1] (582/2298) | 70,7% [66,9; 74,3] (411/581) | 10,0% [8,6; 11,5] (171/1717) |
| código 1 (masculino) [R] | 1241 | 44,8% [42,1; 47,6] (556/1241) | F2 | 64,9% [62,3; 67,6] (806/1241) | 90,1% [87,3; 92,3] (501/556) | 44,5% [40,8; 48,3] (305/685) |
| código 1 (masculino) [R] | 1241 | 44,8% [42,1; 47,6] (556/1241) | F1 | 42,5% [39,8; 45,3] (528/1241) | 75,2% [71,4; 78,6] (418/556) | 16,1% [13,5; 19,0] (110/685) |

### 5.2 Distribuição por faixa e por dimensão (% do grupo, contagens entre parênteses)

| Grupo | n | baixa | média | alta | acadêmica | financeira | mista | sem fator |
|---|---|---|---|---|---|---|---|---|
| código 0 (feminino) [R] | 2298 | 71,7% (1647) | 13,8% (317) | 14,5% (334) | 32,3% (742) | 4,9% (112) | 1,0% (22) | 61,9% (1422) |
| código 1 (masculino) [R] | 1241 | 53,0% (658) | 20,2% (251) | 26,8% (332) | 54,1% (671) | 5,3% (66) | 1,9% (24) | 38,7% (480) |

## 6. Atributo protegido: `International`

### 6.1 Sinalização, recall e FPR

| Grupo | n | Dropout real | Limiar | Sinalização | Recall | FPR |
|---|---|---|---|---|---|---|
| código 0 (não) [R] | 3453 | 32,3% [30,7; 33,8] (1114/3453) | F2 | 52,2% [50,6; 53,9] (1804/3453) | 87,2% [85,1; 89,0] (971/1114) | 35,6% [33,7; 37,6] (833/2339) |
| código 0 (não) [R] | 3453 | 32,3% [30,7; 33,8] (1114/3453) | F1 | 31,2% [29,6; 32,7] (1076/3453) | 72,6% [69,9; 75,2] (809/1114) | 11,4% [10,2; 12,8] (267/2339) |
| código 1 (sim) [R] | 86 | 26,7% [18,5; 36,9] (23/86) | F2 | 57,0% [46,4; 66,9] (49/86) | 95,7% [79,0; 99,2] (22/23) | 42,9% [31,4; 55,1] (27/63) |
| código 1 (sim) [R] | 86 | 26,7% [18,5; 36,9] (23/86) | F1 | 39,5% [29,9; 50,1] (34/86) | 87,0% [67,9; 95,5] (20/23) | 22,2% [13,7; 33,9] (14/63) |

### 6.2 Distribuição por faixa e por dimensão (% do grupo, contagens entre parênteses)

| Grupo | n | baixa | média | alta | acadêmica | financeira | mista | sem fator |
|---|---|---|---|---|---|---|---|---|
| código 0 (não) [R] | 3453 | 65,3% (2255) | 16,0% (553) | 18,7% (645) | 40,1% (1385) | 4,7% (163) | 1,3% (45) | 53,9% (1860) |
| código 1 (sim) [R] | 86 | 58,1% (50) | 17,4% (15) | 24,4% (21) | 32,6% (28) | 17,4% (15) | 1,2% (1) | 48,8% (42) |

## 7. Atributo protegido: `Educational special needs`

### 7.1 Sinalização, recall e FPR

| Grupo | n | Dropout real | Limiar | Sinalização | Recall | FPR |
|---|---|---|---|---|---|---|
| código 0 (não) [R] | 3498 | 32,1% [30,6; 33,7] (1124/3498) | F2 | 52,3% [50,6; 53,9] (1829/3498) | 87,2% [85,1; 89,0] (980/1124) | 35,8% [33,9; 37,7] (849/2374) |
| código 0 (não) [R] | 3498 | 32,1% [30,6; 33,7] (1124/3498) | F1 | 31,4% [29,9; 32,9] (1098/3498) | 73,0% [70,4; 75,6] (821/1124) | 11,7% [10,4; 13,0] (277/2374) |
| código 1 (sim) [R] | 41 | 31,7% [19,6; 47,0] (13/41) | F2 | 58,5% [43,4; 72,2] (24/41) | 100,0% [77,2; 100,0] (13/13) | 39,3% [23,6; 57,6] (11/28) |
| código 1 (sim) [R] | 41 | 31,7% [19,6; 47,0] (13/41) | F1 | 29,3% [17,6; 44,5] (12/41) | 61,5% [35,5; 82,3] (8/13) | 14,3% [5,7; 31,5] (4/28) |

### 7.2 Distribuição por faixa e por dimensão (% do grupo, contagens entre parênteses)

| Grupo | n | baixa | média | alta | acadêmica | financeira | mista | sem fator |
|---|---|---|---|---|---|---|---|---|
| código 0 (não) [R] | 3498 | 65,2% (2281) | 15,9% (557) | 18,9% (660) | 39,9% (1394) | 5,0% (176) | 1,3% (45) | 53,8% (1883) |
| código 1 (sim) [R] | 41 | 58,5% (24) | 26,8% (11) | 14,6% (6) | 46,3% (19) | 4,9% (2) | 2,4% (1) | 46,3% (19) |

## 8. Atributo protegido: `Age at enrollment`

### 8.1 Sinalização, recall e FPR

| Grupo | n | Dropout real | Limiar | Sinalização | Recall | FPR |
|---|---|---|---|---|---|---|
| 17–19 anos | 1579 | 20,7% [18,8; 22,8] (327/1579) | F2 | 37,0% [34,7; 39,5] (585/1579) | 74,9% [70,0; 79,3] (245/327) | 27,2% [24,8; 29,7] (340/1252) |
| 17–19 anos | 1579 | 20,7% [18,8; 22,8] (327/1579) | F1 | 20,2% [18,3; 22,3] (319/1579) | 59,3% [53,9; 64,5] (194/327) | 10,0% [8,4; 11,8] (125/1252) |
| 20–24 anos | 1056 | 29,2% [26,5; 32,0] (308/1056) | F2 | 57,0% [54,0; 60,0] (602/1056) | 90,3% [86,4; 93,1] (278/308) | 43,3% [39,8; 46,9] (324/748) |
| 20–24 anos | 1056 | 29,2% [26,5; 32,0] (308/1056) | F1 | 30,8% [28,1; 33,6] (325/1056) | 71,8% [66,5; 76,5] (221/308) | 13,9% [11,6; 16,6] (104/748) |
| 25–29 anos | 332 | 57,8% [52,5; 63,0] (192/332) | F2 | 76,2% [71,3; 80,5] (253/332) | 96,4% [92,7; 98,2] (185/192) | 48,6% [40,4; 56,8] (68/140) |
| 25–29 anos | 332 | 57,8% [52,5; 63,0] (192/332) | F1 | 55,1% [49,7; 60,4] (183/332) | 84,4% [78,6; 88,8] (162/192) | 15,0% [10,0; 21,8] (21/140) |
| 30 ou mais anos | 572 | 54,2% [50,1; 58,2] (310/572) | F2 | 72,2% [68,4; 75,7] (413/572) | 91,9% [88,4; 94,5] (285/310) | 48,9% [42,9; 54,9] (128/262) |
| 30 ou mais anos | 572 | 54,2% [50,1; 58,2] (310/572) | F1 | 49,5% [45,4; 53,6] (283/572) | 81,3% [76,6; 85,2] (252/310) | 11,8% [8,5; 16,3] (31/262) |

### 8.2 Distribuição por faixa e por dimensão (% do grupo, contagens entre parênteses)

| Grupo | n | baixa | média | alta | acadêmica | financeira | mista | sem fator |
|---|---|---|---|---|---|---|---|---|
| 17–19 anos | 1579 | 76,2% (1203) | 14,1% (223) | 9,7% (153) | 27,0% (427) | 3,5% (55) | 1,4% (22) | 68,1% (1075) |
| 20–24 anos | 1056 | 65,8% (695) | 17,6% (186) | 16,6% (175) | 43,4% (458) | 5,2% (55) | 1,0% (11) | 50,4% (532) |
| 25–29 anos | 332 | 41,3% (137) | 19,0% (63) | 39,8% (132) | 61,7% (205) | 8,4% (28) | 2,4% (8) | 27,4% (91) |
| 30 ou mais anos | 572 | 47,2% (270) | 16,8% (96) | 36,0% (206) | 56,5% (323) | 7,0% (40) | 0,9% (5) | 35,7% (204) |

## Grupos omitidos por n < 30

- `Marital status`: códigos 3, 5, 6 (n = 26 no total, abaixo de 30).

## Como ler, e limites

- Os intervalos de Wilson de grupos pequenos são **largos** (por exemplo, com n próximo de 30 a amplitude passa de 30 pontos percentuais); diferenças entre grupos dentro dos intervalos **não** permitem concluir que haja diferença nem que não haja.
- Diferenças de sinalização entre grupos podem refletir diferenças na taxa real de Dropout do grupo; por isso o recall e o FPR aparecem à parte. Nada aqui explica **porquê** um grupo difere (sem análise causal).
- Em grupos pequenos, poucos estudantes definem as contagens; um único registo altera visivelmente a taxa.

## Limitações

1. **Proxies:** o modelo M2 usa só variáveis acadêmicas e financeiras, mas estas podem correlacionar com atributos protegidos (por exemplo, bolsa, mensalidade e desempenho). Excluir o atributo do modelo não garante equidade nem a mede. [I]
2. **Interseccionalidade não avaliada:** os grupos são analisados um atributo de cada vez; cruzamentos (por exemplo, sexo × idade) não foram feitos e teriam n muito menor. [V]
3. **Contexto específico:** dados de uma instituição portuguesa (Instituto Politécnico de Portalegre); os resultados não se transferem para outro contexto, nem para a UFSC. [R: CLAUDE.md §4]
4. **Só treino e OOF:** não há confirmação em dados fora do treino; o hold-out foi aberto uma vez para outro fim e não é reutilizado aqui. [V]
5. **Limiares e faixas não otimizados por grupo;** os limiares foram fixados antes, no conjunto agregado. [V]
6. **Dimensão** vem da árvore final treinada com estes estudantes (não é OOF), ao contrário da faixa. [V]
7. **Idade:** cortes definidos para esta auditoria, sem justificativa externa [P]. **Nacionalidade e estado civil:** códigos raros agrupados ou omitidos; os rótulos [R] não foram reverificados. [R]
8. **Enrolled** conta como não-Dropout (D2); seu desfecho final é desconhecido. [V]

