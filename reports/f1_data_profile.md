# Perfil dos dados (F1)

Gerado por `python -m src.data.prepare`. Sem resultados de modelos; sem relação atributo-alvo; o hold-out só entra na contagem de classes (verificação de estratificação).

## Dimensões e qualidade [V]

- Linhas × colunas: 4424 × 37 (36 atributos + `Target`)
- Valores ausentes: 0
- Linhas duplicadas: 0
- Tipos: int64: 29, float64: 7 (atributos); `Target`: str
- Transformação aplicada: `strip()` nos nomes das colunas. Valores inalterados.

## Classes por partição [V]

| Partição | n | Graduate | Dropout | Enrolled | % Dropout |
|---|---|---|---|---|---|
| Total | 4424 | 2209 | 1421 | 794 | 32.12 |
| Treino | 3539 | 1767 | 1137 | 635 | 32.13 |
| Hold-out | 885 | 442 | 284 | 159 | 32.09 |

## Validação cruzada (treino) [V]

| Fold | n treino | n validação | % Dropout (val) |
|---|---|---|---|
| 0 | 2831 | 708 | 32.20 |
| 1 | 2831 | 708 | 32.20 |
| 2 | 2831 | 708 | 32.06 |
| 3 | 2831 | 708 | 32.06 |
| 4 | 2832 | 707 | 32.11 |

## Cenários × conjuntos (número de atributos) [V]

| Cenário | M0 | M1 | M2 |
|---|---|---|---|
| S1 | 24 | 15 | 3 |
| S2 | 30 | 21 | 9 |
| S3 | 36 | 27 | 15 |

S1 com M2 tem apenas os atributos financeiros (ver DECISIONS.md, D1/D5).

## Colunas binárias (valores {0,1}) [V]

Detetadas empiricamente. Semântica 0/1 confirmada [V] pelo utilizador no artigo da base (Realinho et al., Data 7(11):146, 2022, apêndice A8–A10).

| Coluna | Codificação 0/1 | Protegida | Entra no contexto |
|---|---|---|---|
| Daytime/evening attendance | 1 = diurno; 0 = noturno | não | não |
| Displaced | 1 = sim; 0 = não | não | não |
| Educational special needs | 1 = sim; 0 = não | sim | não |
| Debtor | 1 = sim; 0 = não | não | sim |
| Tuition fees up to date | 1 = sim; 0 = não | não | sim |
| Gender | 1 = masculino; 0 = feminino | sim | não |
| Scholarship holder | 1 = sim; 0 = não | não | sim |
| International | 1 = sim; 0 = não | sim | não |

## Intervalos dos atributos numéricos não binários [V]

| Coluna | mín | máx |
|---|---|---|
| Marital status | 1 | 6 |
| Application mode | 1 | 57 |
| Application order | 0 | 9 |
| Course | 33 | 9991 |
| Previous qualification | 1 | 43 |
| Previous qualification (grade) | 95 | 190 |
| Nacionality | 1 | 109 |
| Mother's qualification | 1 | 44 |
| Father's qualification | 1 | 44 |
| Mother's occupation | 0 | 194 |
| Father's occupation | 0 | 195 |
| Admission grade | 95 | 190 |
| Age at enrollment | 17 | 70 |
| Curricular units 1st sem (credited) | 0 | 20 |
| Curricular units 1st sem (enrolled) | 0 | 26 |
| Curricular units 1st sem (evaluations) | 0 | 45 |
| Curricular units 1st sem (approved) | 0 | 26 |
| Curricular units 1st sem (grade) | 0 | 18.875 |
| Curricular units 1st sem (without evaluations) | 0 | 12 |
| Curricular units 2nd sem (credited) | 0 | 19 |
| Curricular units 2nd sem (enrolled) | 0 | 23 |
| Curricular units 2nd sem (evaluations) | 0 | 33 |
| Curricular units 2nd sem (approved) | 0 | 20 |
| Curricular units 2nd sem (grade) | 0 | 18.5714 |
| Curricular units 2nd sem (without evaluations) | 0 | 12 |
| Unemployment rate | 7.6 | 16.2 |
| Inflation rate | -0.8 | 3.7 |
| GDP | -4.06 | 3.51 |

## Verificações de consistência (informativas, nada foi removido) [I]

- Linhas com unidades aprovadas > inscritas (1º sem.): 0
- Linhas com unidades aprovadas > avaliações (1º sem.): 0
- A interpretação destas contagens depende do dicionário UCI e não foi verificada.
