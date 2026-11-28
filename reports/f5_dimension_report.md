# F5: dimensão de risco por regra (definições A e B), conjunto de treino

Gerado por `python -m src.dimension.build_f5`. **Só os 3 539 estudantes de treino e o caminho real da F3. Hold-out não aberto, sem LLM.** **Nenhuma definição, N ou tratamento foi escolhido: o relatório compara.** Fórmulas: `docs/DECISIONS.md` §3n.

Células: estudantes (folhas distintas). Faixa pelos cortes 0,3/0,7 sobre a fração da folha. Em B, 'acadêmica' e 'financeira' significam dimensão dominante (ou única com contribuição positiva).

**Faixa:** atribuída pela fração não ponderada de Dropout da folha (F3), com os cortes 0,3 e 0,7. **Unidade de contagem:** cada folha corresponde a um único caminho real; todos os estudantes que a percorrem partilham a mesma classificação, por isso uma folha cai numa só célula (dimensão, faixa) e as folhas distintas de cada coluna e linha somam as 26 folhas. Os estudantes e as folhas de cada variante somam 3 539 e 26.

Classificação constante dentro de cada folha (verificada por cálculo por estudante, em todas as variantes): True. Folhas: 26; estudantes: 3539.

## Variante A_eps05

| dimensão | baixa | média | alta | total |
|---|---|---|---|---|
| academica | 363 (4) | 305 (3) | 402 (2) | 1070 (9) |
| financeira | 23 (1) | 0 (0) | 0 (0) | 23 (1) |
| mista | 0 (0) | 318 (3) | 226 (7) | 544 (10) |
| sem_fator | 1902 (6) | 0 (0) | 0 (0) | 1902 (6) |
| **total** | 2288 (11) | 623 (6) | 628 (9) | 3539 (26) |

## Variante A_eps02

| dimensão | baixa | média | alta | total |
|---|---|---|---|---|
| academica | 843 (6) | 305 (3) | 402 (2) | 1550 (11) |
| financeira | 172 (2) | 0 (0) | 0 (0) | 172 (2) |
| mista | 0 (0) | 318 (3) | 226 (7) | 544 (10) |
| sem_fator | 1273 (3) | 0 (0) | 0 (0) | 1273 (3) |
| **total** | 2288 (11) | 623 (6) | 628 (9) | 3539 (26) |

## Variante B1_eps05_N5

| dimensão | baixa | média | alta | total |
|---|---|---|---|---|
| academica | 363 (4) | 589 (5) | 461 (3) | 1413 (12) |
| financeira | 23 (1) | 34 (1) | 147 (5) | 204 (7) |
| mista | 0 (0) | 0 (0) | 20 (1) | 20 (1) |
| sem_fator | 1902 (6) | 0 (0) | 0 (0) | 1902 (6) |
| **total** | 2288 (11) | 623 (6) | 628 (9) | 3539 (26) |

## Variante B1_eps05_N10

| dimensão | baixa | média | alta | total |
|---|---|---|---|---|
| academica | 363 (4) | 589 (5) | 461 (3) | 1413 (12) |
| financeira | 23 (1) | 34 (1) | 121 (4) | 178 (6) |
| mista | 0 (0) | 0 (0) | 46 (2) | 46 (2) |
| sem_fator | 1902 (6) | 0 (0) | 0 (0) | 1902 (6) |
| **total** | 2288 (11) | 623 (6) | 628 (9) | 3539 (26) |

## Variante B1_eps02_N5

| dimensão | baixa | média | alta | total |
|---|---|---|---|---|
| academica | 843 (6) | 589 (5) | 461 (3) | 1893 (14) |
| financeira | 172 (2) | 34 (1) | 147 (5) | 353 (8) |
| mista | 0 (0) | 0 (0) | 20 (1) | 20 (1) |
| sem_fator | 1273 (3) | 0 (0) | 0 (0) | 1273 (3) |
| **total** | 2288 (11) | 623 (6) | 628 (9) | 3539 (26) |

## Variante B1_eps02_N10

| dimensão | baixa | média | alta | total |
|---|---|---|---|---|
| academica | 843 (6) | 589 (5) | 461 (3) | 1893 (14) |
| financeira | 172 (2) | 34 (1) | 121 (4) | 327 (7) |
| mista | 0 (0) | 0 (0) | 46 (2) | 46 (2) |
| sem_fator | 1273 (3) | 0 (0) | 0 (0) | 1273 (3) |
| **total** | 2288 (11) | 623 (6) | 628 (9) | 3539 (26) |

## Verificação prioritária: risco financeiro puro (referência: 23 estudantes numa única folha)

- A, eps 0,05, só treino: **23 estudantes em 1 folha(s)**. Referência 23 em 1: **coincide**.
- A, eps 0,02: 172 estudantes em 2 folha(s).
- Diagnóstico 'estilo F3' (conta também `credited` como acadêmico): 23 estudantes em 1 folha(s).

- Folha 34 (23 estudantes, faixa baixa): unidades curriculares aprovadas no 1º semestre: 5 ou mais [protetor] ; mensalidades em dia: não [risco] ; nota média do 1º semestre: acima de 12,25 [protetor] ; avaliações nas unidades curriculares no 1º semestre: até 7 [protetor]

### Cobertura financeira: A contra B1

| variante | financeira (estudantes) | folhas | diferença face a A (mesmo eps) |
|---|---|---|---|
| A_eps05 | 23 | 1 | 0 |
| B1_eps05_N5 | 204 | 7 | +181 (aumenta) |
| B1_eps05_N10 | 178 | 6 | +155 (aumenta) |
| A_eps02 | 172 | 2 | 0 |
| B1_eps02_N5 | 353 | 8 | +181 (aumenta) |
| B1_eps02_N10 | 327 | 7 | +155 (aumenta) |

Maior cobertura **não** é interpretada como melhor desempenho: não há métrica validada para isso.

## Faixa baixa com condições de risco elegíveis

| variante | estudantes (baixa, ≥1 fator) | folhas | acadêmica | financeira | mista |
|---|---|---|---|---|---|
| A_eps05 | 386 | 5 | 363 | 23 | 0 |
| A_eps02 | 1015 | 8 | 843 | 172 | 0 |
| B1_eps05_N5 | 386 | 5 | 363 | 23 | 0 |
| B1_eps05_N10 | 386 | 5 | 363 | 23 | 0 |
| B1_eps02_N5 | 1015 | 8 | 843 | 172 | 0 |
| B1_eps02_N10 | 1015 | 8 | 843 | 172 | 0 |
| B2_eps05_N5 | 386 | 5 | 363 | 23 | 0 |
| B3_N5 | 2038 | 9 | 1866 | 172 | 0 |

Folhas da faixa baixa com pelo menos uma condição de risco elegível (A, eps 0,05): 5 de 11 folhas baixas.

| folha | n treino | A | B1 eps05 N5 | B1 eps05 N10 | S_acad | S_fin | caminho (classes eps 0,05) |
|---|---|---|---|---|---|---|---|
| 24 | 176 | academica | academica | academica | 0.308 | 0.000 | unidades curriculares aprovadas no 1º semestre: até 4 [risco] ; unidades curriculares aprovadas no 1º semestre: 3 ou mais [protetor] ; mensalidades em dia: sim [protetor] ; unidades curriculares inscritas no 1º semestre: até 5 [protetor] ; nota média do 1º semestre: acima de 11,12 [neutro] |
| 47 | 111 | academica | academica | academica | 0.084 | 0.000 | unidades curriculares aprovadas no 1º semestre: 5 ou mais [protetor] ; mensalidades em dia: sim [neutro] ; unidades curriculares creditadas no 1º semestre: 1 ou mais [risco] ; nota média do 1º semestre: até 12,51 [risco] ; unidades curriculares aprovadas no 1º semestre: 7 ou mais [protetor] |
| 27 | 43 | academica | academica | academica | 0.427 | 0.000 | unidades curriculares aprovadas no 1º semestre: até 4 [risco] ; unidades curriculares aprovadas no 1º semestre: 3 ou mais [protetor] ; mensalidades em dia: sim [protetor] ; unidades curriculares inscritas no 1º semestre: 6 ou mais [risco] ; bolsista: sim [protetor] |
| 7 | 33 | academica | academica | academica | 0.448 | 0.000 | unidades curriculares aprovadas no 1º semestre: até 4 [risco] ; unidades curriculares aprovadas no 1º semestre: até 2 [risco] ; nenhuma unidade curricular inscrita no 1º semestre [protetor] ; mensalidades em dia: sim [protetor] ; bolsista: sim [protetor] |
| 34 | 23 | financeira | financeira | financeira | 0.000 | 0.521 | unidades curriculares aprovadas no 1º semestre: 5 ou mais [protetor] ; mensalidades em dia: não [risco] ; nota média do 1º semestre: acima de 12,25 [protetor] ; avaliações nas unidades curriculares no 1º semestre: até 7 [protetor] |

A folha 7 (exemplo 1 da F4: faixa baixa com `aprovadas até 4` e `até 2` classificadas como risco) é um caso deste tipo.

## Sensibilidade das interpretações de 'delta positivo acumulado' (B2, B3 contra B1)

| comparação | estudantes com classe diferente | folhas diferentes |
|---|---|---|
| B2 vs B1 (eps05, N=5) | 0 | 0 |
| B2 vs B1 (eps05, N=10) | 26 | 1 |
| B2 vs B1 (eps02, N=5) | 224 | 1 |
| B2 vs B1 (eps02, N=10) | 250 | 2 |
| B3 vs B1 (eps05, N=5) | 1652 | 4 |
| B3 vs B1 (eps02, N=5) | 1023 | 1 |
| B3 vs B1 (eps05, N=10) | 1652 | 4 |
| B3 vs B1 (eps02, N=10) | 1023 | 1 |

B3 não depende de eps; B2 e B3 são alternativas de sensibilidade, não propostas.

## Concordância A contra B1 (mesmo eps)

| comparação | estudantes com classe diferente | folhas diferentes |
|---|---|---|
| A vs B1 (eps05, N=5) | 524 | 9 |
| A vs B1 (eps05, N=10) | 498 | 8 |
| A vs B1 (eps02, N=5) | 524 | 9 |
| A vs B1 (eps02, N=10) | 498 | 8 |
