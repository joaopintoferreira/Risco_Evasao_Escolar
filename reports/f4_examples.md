# F4: seis contextos reais do conjunto de treino (revisão humana)

**Todos os textos abaixo foram gerados deterministicamente por código (`src/context/builder.py`), sem LLM.** Registos do conjunto de TREINO; o hold-out não foi consultado. Identificadores técnicos anonimizados (posição 0-based no CSV).

Seleção (declarada antes, seed 42, sorteio por requisito, sem escolha manual): ver docstring de `src/context/build_f4.py`. Os seis estudantes são os mesmos da primeira versão (mantidos fixos); só a apresentação dos blocos foi corrigida.

## Exemplo 1 — faixa baixa — UCI-3023

Faixa: **baixa**. Texto gerado deterministicamente, sem LLM.

```text
[PREDIÇÃO]
Faixa de risco estimada: BAIXA.
Entre os estudantes de treino com predição nesta faixa (validação cruzada), 11,5% evadiram (n = 2305). Este valor descreve o grupo; não é a probabilidade individual calibrada deste estudante.
É uma estimativa baseada em um modelo (árvore de decisão) e nos dados utilizados; pode estar errada e não é um diagnóstico.

[CAMINHO]
Condições percorridas pela árvore de decisão, em ordem. Descrevem a lógica do modelo e variações observadas nos dados de treino.
Legenda: [risco] = a fração de evasão observada no treino aumentou mais de 5 pontos percentuais em relação ao ponto anterior da árvore; [protetor] = menor fração de evasão observada no treino em relação ao ponto anterior da árvore; descreve o grupo e não significa que a condição seja benéfica; [neutra] = variação absoluta de até 5 pontos percentuais. As classes descrevem variações estatísticas entre grupos de treino, não efeitos causais, benefícios comprovados nem orientação de ação.
1) número de unidades curriculares aprovadas no 1º semestre: até 4 [risco]
2) número de unidades curriculares aprovadas no 1º semestre: até 2 [risco]
3) nenhuma unidade curricular inscrita no 1º semestre [protetor]
   Nota: Esta divisão separa um grupo com menor fração de evasão; isso descreve o grupo e não indica que a condição seja favorável.
4) mensalidades em dia: sim [protetor]
5) bolsista: sim [protetor]

[FATORES ACIONÁVEIS]
Variáveis do caminho aprovadas como acionáveis no catálogo, uma linha por variável (intervalo que reúne as condições do caminho). A classe de cada variável é a variação líquida da fração de evasão observada no treino, entre o ponto anterior à sua primeira condição e o ponto posterior à sua última. Variações neutras e contagens zero são omitidas. A lista é descritiva: não sugere ação nem afirma relação entre o fator e o desfecho.
Fatores acionáveis com fração de evasão maior [risco]:
- número de unidades curriculares aprovadas no 1º semestre: até 2
Fatores acionáveis com fração de evasão menor [protetor]:
- mensalidades em dia: sim
- bolsista: sim

[LIMITAÇÕES E POLÍTICA]
- A faixa é uma estimativa estatística de um modelo; pode estar errada e não é um diagnóstico.
- A taxa mostrada é uma estatística do grupo de treino (validação cruzada), não a probabilidade individual calibrada do estudante.
- O modelo descreve associações observadas nos dados; não demonstra causalidade.
- Atributos protegidos não foram usados no modelo nem neste contexto.
- Fatores explicativos (a lógica do modelo) não são o mesmo que fatores acionáveis (aprovados para fundamentar apoio). O caminho pode incluir variáveis não acionáveis, descritas só para explicar o modelo.
- Não afirmar que o estudante vai evadir; citar apenas os fatores listados; não inventar dados nem significados; não usar a faixa como rótulo estigmatizante da pessoa.
```

**Resumo técnico (auditoria, não faz parte do contexto):**

- Folha 7: 33 estudantes de treino; fração não ponderada de Dropout na folha = 0.212 (interna; define a faixa pelos cortes [0.3, 0.7]).
- Taxa OOF da faixa usada no texto: 11.5% (n = 2305).
- Caminho real (decision_path), pai → filho:
  1. nó 0 → 1: `Curricular units 1st sem (approved) <= 4.5` (valor do estudante: 0); treino 3539 → 1369; fração de Dropout 0.321 → 0.629; delta +0.308; **risco**
  2. nó 1 → 2: `Curricular units 1st sem (approved) <= 2.5` (valor do estudante: 0); treino 1369 → 802; fração de Dropout 0.629 → 0.769; delta +0.140; **risco**
  3. nó 2 → 3: `Curricular units 1st sem (enrolled) <= 0.5` (valor do estudante: 0); treino 802 → 148; fração de Dropout 0.769 → 0.426; delta -0.344; **protetor**
  4. nó 3 → 5: `Tuition fees up to date > 0.5` (valor do estudante: 1); treino 148 → 128; fração de Dropout 0.426 → 0.359; delta -0.066; **protetor**
  5. nó 5 → 7: `Scholarship holder > 0.5` (valor do estudante: 1); treino 128 → 33; fração de Dropout 0.359 → 0.212; delta -0.147; **protetor**
- Fatores acionáveis agregados no contexto (uma linha por variável; delta líquido do ponto inicial ao final): número de unidades curriculares aprovadas no 1º semestre: até 2 [risco, delta líquido +0.448]; mensalidades em dia: sim [protetor, delta líquido -0.066]; bolsista: sim [protetor, delta líquido -0.147]

## Exemplo 2 — faixa média — UCI-2050

Faixa: **média**. Texto gerado deterministicamente, sem LLM.

```text
[PREDIÇÃO]
Faixa de risco estimada: MÉDIA.
Entre os estudantes de treino com predição nesta faixa (validação cruzada), 47,0% evadiram (n = 568). Este valor descreve o grupo; não é a probabilidade individual calibrada deste estudante.
É uma estimativa baseada em um modelo (árvore de decisão) e nos dados utilizados; pode estar errada e não é um diagnóstico.

[CAMINHO]
Condições percorridas pela árvore de decisão, em ordem. Descrevem a lógica do modelo e variações observadas nos dados de treino.
Legenda: [risco] = a fração de evasão observada no treino aumentou mais de 5 pontos percentuais em relação ao ponto anterior da árvore; [protetor] = menor fração de evasão observada no treino em relação ao ponto anterior da árvore; descreve o grupo e não significa que a condição seja benéfica; [neutra] = variação absoluta de até 5 pontos percentuais. As classes descrevem variações estatísticas entre grupos de treino, não efeitos causais, benefícios comprovados nem orientação de ação.
1) número de unidades curriculares aprovadas no 1º semestre: até 4 [risco]
2) número de unidades curriculares aprovadas no 1º semestre: 3 ou mais [protetor]
3) mensalidades em dia: sim [protetor]
4) número de unidades curriculares inscritas no 1º semestre: 6 ou mais [risco]
5) bolsista: não [risco]

[FATORES ACIONÁVEIS]
Variáveis do caminho aprovadas como acionáveis no catálogo, uma linha por variável (intervalo que reúne as condições do caminho). A classe de cada variável é a variação líquida da fração de evasão observada no treino, entre o ponto anterior à sua primeira condição e o ponto posterior à sua última. Variações neutras e contagens zero são omitidas. A lista é descritiva: não sugere ação nem afirma relação entre o fator e o desfecho.
Fatores acionáveis com fração de evasão maior [risco]:
- número de unidades curriculares aprovadas no 1º semestre: entre 3 e 4
- número de unidades curriculares inscritas no 1º semestre: 6 ou mais
- bolsista: não
Fatores acionáveis com fração de evasão menor [protetor]:
- mensalidades em dia: sim

[LIMITAÇÕES E POLÍTICA]
- A faixa é uma estimativa estatística de um modelo; pode estar errada e não é um diagnóstico.
- A taxa mostrada é uma estatística do grupo de treino (validação cruzada), não a probabilidade individual calibrada do estudante.
- O modelo descreve associações observadas nos dados; não demonstra causalidade.
- Atributos protegidos não foram usados no modelo nem neste contexto.
- Fatores explicativos (a lógica do modelo) não são o mesmo que fatores acionáveis (aprovados para fundamentar apoio). O caminho pode incluir variáveis não acionáveis, descritas só para explicar o modelo.
- Não afirmar que o estudante vai evadir; citar apenas os fatores listados; não inventar dados nem significados; não usar a faixa como rótulo estigmatizante da pessoa.
```

**Resumo técnico (auditoria, não faz parte do contexto):**

- Folha 26: 189 estudantes de treino; fração não ponderada de Dropout na folha = 0.519 (interna; define a faixa pelos cortes [0.3, 0.7]).
- Taxa OOF da faixa usada no texto: 47.0% (n = 568).
- Caminho real (decision_path), pai → filho:
  1. nó 0 → 1: `Curricular units 1st sem (approved) <= 4.5` (valor do estudante: 4); treino 3539 → 1369; fração de Dropout 0.321 → 0.629; delta +0.308; **risco**
  2. nó 1 → 15: `Curricular units 1st sem (approved) > 2.5` (valor do estudante: 4); treino 1369 → 567; fração de Dropout 0.629 → 0.430; delta -0.199; **protetor**
  3. nó 15 → 21: `Tuition fees up to date > 0.5` (valor do estudante: 1); treino 567 → 474; fração de Dropout 0.430 → 0.338; delta -0.093; **protetor**
  4. nó 21 → 25: `Curricular units 1st sem (enrolled) > 5.5` (valor do estudante: 6); treino 474 → 232; fração de Dropout 0.338 → 0.457; delta +0.119; **risco**
  5. nó 25 → 26: `Scholarship holder <= 0.5` (valor do estudante: 0); treino 232 → 189; fração de Dropout 0.457 → 0.519; delta +0.062; **risco**
- Fatores acionáveis agregados no contexto (uma linha por variável; delta líquido do ponto inicial ao final): número de unidades curriculares aprovadas no 1º semestre: entre 3 e 4 [risco, delta líquido +0.109]; mensalidades em dia: sim [protetor, delta líquido -0.093]; número de unidades curriculares inscritas no 1º semestre: 6 ou mais [risco, delta líquido +0.119]; bolsista: não [risco, delta líquido +0.062]

## Exemplo 3 — faixa alta — UCI-3854

Faixa: **alta**. Texto gerado deterministicamente, sem LLM.

```text
[PREDIÇÃO]
Faixa de risco estimada: ALTA.
Entre os estudantes de treino com predição nesta faixa (validação cruzada), 90,7% evadiram (n = 666). Este valor descreve o grupo; não é a probabilidade individual calibrada deste estudante.
É uma estimativa baseada em um modelo (árvore de decisão) e nos dados utilizados; pode estar errada e não é um diagnóstico.

[CAMINHO]
Condições percorridas pela árvore de decisão, em ordem. Descrevem a lógica do modelo e variações observadas nos dados de treino.
Legenda: [risco] = a fração de evasão observada no treino aumentou mais de 5 pontos percentuais em relação ao ponto anterior da árvore; [protetor] = menor fração de evasão observada no treino em relação ao ponto anterior da árvore; descreve o grupo e não significa que a condição seja benéfica; [neutra] = variação absoluta de até 5 pontos percentuais. As classes descrevem variações estatísticas entre grupos de treino, não efeitos causais, benefícios comprovados nem orientação de ação.
1) número de unidades curriculares aprovadas no 1º semestre: até 4 [risco]
2) número de unidades curriculares aprovadas no 1º semestre: até 2 [risco]
3) número de unidades curriculares inscritas no 1º semestre: 1 ou mais [risco]
4) número de avaliações nas unidades curriculares no 1º semestre: 9 ou mais [protetor]
5) mensalidades em dia: não [risco]

[FATORES ACIONÁVEIS]
Variáveis do caminho aprovadas como acionáveis no catálogo, uma linha por variável (intervalo que reúne as condições do caminho). A classe de cada variável é a variação líquida da fração de evasão observada no treino, entre o ponto anterior à sua primeira condição e o ponto posterior à sua última. Variações neutras e contagens zero são omitidas. A lista é descritiva: não sugere ação nem afirma relação entre o fator e o desfecho.
Fatores acionáveis com fração de evasão maior [risco]:
- número de unidades curriculares aprovadas no 1º semestre: até 2
- número de unidades curriculares inscritas no 1º semestre: 1 ou mais
- mensalidades em dia: não
Fatores acionáveis com fração de evasão menor [protetor]:
- número de avaliações nas unidades curriculares no 1º semestre: 9 ou mais

[LIMITAÇÕES E POLÍTICA]
- A faixa é uma estimativa estatística de um modelo; pode estar errada e não é um diagnóstico.
- A taxa mostrada é uma estatística do grupo de treino (validação cruzada), não a probabilidade individual calibrada do estudante.
- O modelo descreve associações observadas nos dados; não demonstra causalidade.
- Atributos protegidos não foram usados no modelo nem neste contexto.
- Fatores explicativos (a lógica do modelo) não são o mesmo que fatores acionáveis (aprovados para fundamentar apoio). O caminho pode incluir variáveis não acionáveis, descritas só para explicar o modelo.
- Não afirmar que o estudante vai evadir; citar apenas os fatores listados; não inventar dados nem significados; não usar a faixa como rótulo estigmatizante da pessoa.
- Em faixa alta, o apoio deve incluir o encaminhamento a contato humano.
```

**Resumo técnico (auditoria, não faz parte do contexto):**

- Folha 13: 59 estudantes de treino; fração não ponderada de Dropout na folha = 0.983 (interna; define a faixa pelos cortes [0.3, 0.7]).
- Taxa OOF da faixa usada no texto: 90.7% (n = 666).
- Caminho real (decision_path), pai → filho:
  1. nó 0 → 1: `Curricular units 1st sem (approved) <= 4.5` (valor do estudante: 2); treino 3539 → 1369; fração de Dropout 0.321 → 0.629; delta +0.308; **risco**
  2. nó 1 → 2: `Curricular units 1st sem (approved) <= 2.5` (valor do estudante: 2); treino 1369 → 802; fração de Dropout 0.629 → 0.769; delta +0.140; **risco**
  3. nó 2 → 8: `Curricular units 1st sem (enrolled) > 0.5` (valor do estudante: 6); treino 802 → 654; fração de Dropout 0.769 → 0.847; delta +0.078; **risco**
  4. nó 8 → 12: `Curricular units 1st sem (evaluations) > 8.5` (valor do estudante: 10); treino 654 → 252; fração de Dropout 0.847 → 0.718; delta -0.129; **protetor**
  5. nó 12 → 13: `Tuition fees up to date <= 0.5` (valor do estudante: 0); treino 252 → 59; fração de Dropout 0.718 → 0.983; delta +0.265; **risco**
- Fatores acionáveis agregados no contexto (uma linha por variável; delta líquido do ponto inicial ao final): número de unidades curriculares aprovadas no 1º semestre: até 2 [risco, delta líquido +0.448]; número de unidades curriculares inscritas no 1º semestre: 1 ou mais [risco, delta líquido +0.078]; número de avaliações nas unidades curriculares no 1º semestre: 9 ou mais [protetor, delta líquido -0.129]; mensalidades em dia: não [risco, delta líquido +0.265]

## Exemplo 4 — fator financeiro (condição de risco financeira) — UCI-3586

Faixa: **alta**. Texto gerado deterministicamente, sem LLM.

```text
[PREDIÇÃO]
Faixa de risco estimada: ALTA.
Entre os estudantes de treino com predição nesta faixa (validação cruzada), 90,7% evadiram (n = 666). Este valor descreve o grupo; não é a probabilidade individual calibrada deste estudante.
É uma estimativa baseada em um modelo (árvore de decisão) e nos dados utilizados; pode estar errada e não é um diagnóstico.

[CAMINHO]
Condições percorridas pela árvore de decisão, em ordem. Descrevem a lógica do modelo e variações observadas nos dados de treino.
Legenda: [risco] = a fração de evasão observada no treino aumentou mais de 5 pontos percentuais em relação ao ponto anterior da árvore; [protetor] = menor fração de evasão observada no treino em relação ao ponto anterior da árvore; descreve o grupo e não significa que a condição seja benéfica; [neutra] = variação absoluta de até 5 pontos percentuais. As classes descrevem variações estatísticas entre grupos de treino, não efeitos causais, benefícios comprovados nem orientação de ação.
1) número de unidades curriculares aprovadas no 1º semestre: até 4 [risco]
2) número de unidades curriculares aprovadas no 1º semestre: até 2 [risco]
3) nenhuma unidade curricular inscrita no 1º semestre [protetor]
   Nota: Esta divisão separa um grupo com menor fração de evasão; isso descreve o grupo e não indica que a condição seja favorável.
4) mensalidades em dia: não [risco]

[FATORES ACIONÁVEIS]
Variáveis do caminho aprovadas como acionáveis no catálogo, uma linha por variável (intervalo que reúne as condições do caminho). A classe de cada variável é a variação líquida da fração de evasão observada no treino, entre o ponto anterior à sua primeira condição e o ponto posterior à sua última. Variações neutras e contagens zero são omitidas. A lista é descritiva: não sugere ação nem afirma relação entre o fator e o desfecho.
Fatores acionáveis com fração de evasão maior [risco]:
- número de unidades curriculares aprovadas no 1º semestre: até 2
- mensalidades em dia: não
Fatores acionáveis com fração de evasão menor [protetor]:
- nenhum

[LIMITAÇÕES E POLÍTICA]
- A faixa é uma estimativa estatística de um modelo; pode estar errada e não é um diagnóstico.
- A taxa mostrada é uma estatística do grupo de treino (validação cruzada), não a probabilidade individual calibrada do estudante.
- O modelo descreve associações observadas nos dados; não demonstra causalidade.
- Atributos protegidos não foram usados no modelo nem neste contexto.
- Fatores explicativos (a lógica do modelo) não são o mesmo que fatores acionáveis (aprovados para fundamentar apoio). O caminho pode incluir variáveis não acionáveis, descritas só para explicar o modelo.
- Não afirmar que o estudante vai evadir; citar apenas os fatores listados; não inventar dados nem significados; não usar a faixa como rótulo estigmatizante da pessoa.
- Em faixa alta, o apoio deve incluir o encaminhamento a contato humano.
```

**Resumo técnico (auditoria, não faz parte do contexto):**

- Folha 4: 20 estudantes de treino; fração não ponderada de Dropout na folha = 0.850 (interna; define a faixa pelos cortes [0.3, 0.7]).
- Taxa OOF da faixa usada no texto: 90.7% (n = 666).
- Caminho real (decision_path), pai → filho:
  1. nó 0 → 1: `Curricular units 1st sem (approved) <= 4.5` (valor do estudante: 0); treino 3539 → 1369; fração de Dropout 0.321 → 0.629; delta +0.308; **risco**
  2. nó 1 → 2: `Curricular units 1st sem (approved) <= 2.5` (valor do estudante: 0); treino 1369 → 802; fração de Dropout 0.629 → 0.769; delta +0.140; **risco**
  3. nó 2 → 3: `Curricular units 1st sem (enrolled) <= 0.5` (valor do estudante: 0); treino 802 → 148; fração de Dropout 0.769 → 0.426; delta -0.344; **protetor**
  4. nó 3 → 4: `Tuition fees up to date <= 0.5` (valor do estudante: 0); treino 148 → 20; fração de Dropout 0.426 → 0.850; delta +0.424; **risco**
- Fatores acionáveis agregados no contexto (uma linha por variável; delta líquido do ponto inicial ao final): número de unidades curriculares aprovadas no 1º semestre: até 2 [risco, delta líquido +0.448]; mensalidades em dia: não [risco, delta líquido +0.424]

## Exemplo 5 — passa por credited — UCI-0284

Faixa: **baixa**. Texto gerado deterministicamente, sem LLM.

```text
[PREDIÇÃO]
Faixa de risco estimada: BAIXA.
Entre os estudantes de treino com predição nesta faixa (validação cruzada), 11,5% evadiram (n = 2305). Este valor descreve o grupo; não é a probabilidade individual calibrada deste estudante.
É uma estimativa baseada em um modelo (árvore de decisão) e nos dados utilizados; pode estar errada e não é um diagnóstico.

[CAMINHO]
Condições percorridas pela árvore de decisão, em ordem. Descrevem a lógica do modelo e variações observadas nos dados de treino.
Legenda: [risco] = a fração de evasão observada no treino aumentou mais de 5 pontos percentuais em relação ao ponto anterior da árvore; [protetor] = menor fração de evasão observada no treino em relação ao ponto anterior da árvore; descreve o grupo e não significa que a condição seja benéfica; [neutra] = variação absoluta de até 5 pontos percentuais. As classes descrevem variações estatísticas entre grupos de treino, não efeitos causais, benefícios comprovados nem orientação de ação.
1) número de unidades curriculares aprovadas no 1º semestre: 5 ou mais [protetor]
2) mensalidades em dia: sim [neutra]
3) nenhuma unidade curricular creditada no 1º semestre [neutra]; apenas explicativo (não acionável)
   Nota: Esta divisão não separa um grupo com variação relevante da fração de evasão; isso descreve o grupo.
4) número de unidades curriculares aprovadas no 1º semestre: até 5 [neutra]
5) número de unidades curriculares inscritas no 1º semestre: 6 ou mais [neutra]

[FATORES ACIONÁVEIS]
Variáveis do caminho aprovadas como acionáveis no catálogo, uma linha por variável (intervalo que reúne as condições do caminho). A classe de cada variável é a variação líquida da fração de evasão observada no treino, entre o ponto anterior à sua primeira condição e o ponto posterior à sua última. Variações neutras e contagens zero são omitidas. A lista é descritiva: não sugere ação nem afirma relação entre o fator e o desfecho.
Fatores acionáveis com fração de evasão maior [risco]:
- nenhum
Fatores acionáveis com fração de evasão menor [protetor]:
- número de unidades curriculares aprovadas no 1º semestre: exatamente 5

[LIMITAÇÕES E POLÍTICA]
- A faixa é uma estimativa estatística de um modelo; pode estar errada e não é um diagnóstico.
- A taxa mostrada é uma estatística do grupo de treino (validação cruzada), não a probabilidade individual calibrada do estudante.
- O modelo descreve associações observadas nos dados; não demonstra causalidade.
- Atributos protegidos não foram usados no modelo nem neste contexto.
- Fatores explicativos (a lógica do modelo) não são o mesmo que fatores acionáveis (aprovados para fundamentar apoio). O caminho pode incluir variáveis não acionáveis, descritas só para explicar o modelo.
- Não afirmar que o estudante vai evadir; citar apenas os fatores listados; não inventar dados nem significados; não usar a faixa como rótulo estigmatizante da pessoa.
```

**Resumo técnico (auditoria, não faz parte do contexto):**

- Folha 40: 256 estudantes de treino; fração não ponderada de Dropout na folha = 0.172 (interna; define a faixa pelos cortes [0.3, 0.7]).
- Taxa OOF da faixa usada no texto: 11.5% (n = 2305).
- Caminho real (decision_path), pai → filho:
  1. nó 0 → 28: `Curricular units 1st sem (approved) > 4.5` (valor do estudante: 5); treino 3539 → 2170; fração de Dropout 0.321 → 0.127; delta -0.194; **protetor**
  2. nó 28 → 36: `Tuition fees up to date > 0.5` (valor do estudante: 1); treino 2170 → 2059; fração de Dropout 0.127 → 0.099; delta -0.028; **neutro**
  3. nó 36 → 37: `Curricular units 1st sem (credited) <= 0.5` (valor do estudante: 0); treino 2059 → 1710; fração de Dropout 0.099 → 0.082; delta -0.017; **neutro**
  4. nó 37 → 38: `Curricular units 1st sem (approved) <= 5.5` (valor do estudante: 5); treino 1710 → 480; fração de Dropout 0.082 → 0.127; delta +0.045; **neutro**
  5. nó 38 → 40: `Curricular units 1st sem (enrolled) > 5.5` (valor do estudante: 6); treino 480 → 256; fração de Dropout 0.127 → 0.172; delta +0.045; **neutro**
- Fatores acionáveis agregados no contexto (uma linha por variável; delta líquido do ponto inicial ao final): número de unidades curriculares aprovadas no 1º semestre: exatamente 5 [protetor, delta líquido -0.194]
- **Passa por `credited`:** a condição é explicativa, mas **não acionável** (não aparece no bloco de fatores acionáveis nem como ação).

## Exemplo 6 — misto (risco acadêmico e financeiro) — UCI-4326

Faixa: **alta**. Texto gerado deterministicamente, sem LLM.

```text
[PREDIÇÃO]
Faixa de risco estimada: ALTA.
Entre os estudantes de treino com predição nesta faixa (validação cruzada), 90,7% evadiram (n = 666). Este valor descreve o grupo; não é a probabilidade individual calibrada deste estudante.
É uma estimativa baseada em um modelo (árvore de decisão) e nos dados utilizados; pode estar errada e não é um diagnóstico.

[CAMINHO]
Condições percorridas pela árvore de decisão, em ordem. Descrevem a lógica do modelo e variações observadas nos dados de treino.
Legenda: [risco] = a fração de evasão observada no treino aumentou mais de 5 pontos percentuais em relação ao ponto anterior da árvore; [protetor] = menor fração de evasão observada no treino em relação ao ponto anterior da árvore; descreve o grupo e não significa que a condição seja benéfica; [neutra] = variação absoluta de até 5 pontos percentuais. As classes descrevem variações estatísticas entre grupos de treino, não efeitos causais, benefícios comprovados nem orientação de ação.
1) número de unidades curriculares aprovadas no 1º semestre: até 4 [risco]
2) número de unidades curriculares aprovadas no 1º semestre: 3 ou mais [protetor]
3) mensalidades em dia: não [risco]
4) número de avaliações nas unidades curriculares no 1º semestre: 12 ou mais [risco]

[FATORES ACIONÁVEIS]
Variáveis do caminho aprovadas como acionáveis no catálogo, uma linha por variável (intervalo que reúne as condições do caminho). A classe de cada variável é a variação líquida da fração de evasão observada no treino, entre o ponto anterior à sua primeira condição e o ponto posterior à sua última. Variações neutras e contagens zero são omitidas. A lista é descritiva: não sugere ação nem afirma relação entre o fator e o desfecho.
Fatores acionáveis com fração de evasão maior [risco]:
- número de unidades curriculares aprovadas no 1º semestre: entre 3 e 4
- mensalidades em dia: não
- número de avaliações nas unidades curriculares no 1º semestre: 12 ou mais
Fatores acionáveis com fração de evasão menor [protetor]:
- nenhum

[LIMITAÇÕES E POLÍTICA]
- A faixa é uma estimativa estatística de um modelo; pode estar errada e não é um diagnóstico.
- A taxa mostrada é uma estatística do grupo de treino (validação cruzada), não a probabilidade individual calibrada do estudante.
- O modelo descreve associações observadas nos dados; não demonstra causalidade.
- Atributos protegidos não foram usados no modelo nem neste contexto.
- Fatores explicativos (a lógica do modelo) não são o mesmo que fatores acionáveis (aprovados para fundamentar apoio). O caminho pode incluir variáveis não acionáveis, descritas só para explicar o modelo.
- Não afirmar que o estudante vai evadir; citar apenas os fatores listados; não inventar dados nem significados; não usar a faixa como rótulo estigmatizante da pessoa.
- Em faixa alta, o apoio deve incluir o encaminhamento a contato humano.
```

**Resumo técnico (auditoria, não faz parte do contexto):**

- Folha 20: 31 estudantes de treino; fração não ponderada de Dropout na folha = 0.968 (interna; define a faixa pelos cortes [0.3, 0.7]).
- Taxa OOF da faixa usada no texto: 90.7% (n = 666).
- Caminho real (decision_path), pai → filho:
  1. nó 0 → 1: `Curricular units 1st sem (approved) <= 4.5` (valor do estudante: 4); treino 3539 → 1369; fração de Dropout 0.321 → 0.629; delta +0.308; **risco**
  2. nó 1 → 15: `Curricular units 1st sem (approved) > 2.5` (valor do estudante: 4); treino 1369 → 567; fração de Dropout 0.629 → 0.430; delta -0.199; **protetor**
  3. nó 15 → 16: `Tuition fees up to date <= 0.5` (valor do estudante: 0); treino 567 → 93; fração de Dropout 0.430 → 0.903; delta +0.473; **risco**
  4. nó 16 → 20: `Curricular units 1st sem (evaluations) > 11.5` (valor do estudante: 13); treino 93 → 31; fração de Dropout 0.903 → 0.968; delta +0.065; **risco**
- Fatores acionáveis agregados no contexto (uma linha por variável; delta líquido do ponto inicial ao final): número de unidades curriculares aprovadas no 1º semestre: entre 3 e 4 [risco, delta líquido +0.109]; mensalidades em dia: não [risco, delta líquido +0.473]; número de avaliações nas unidades curriculares no 1º semestre: 12 ou mais [risco, delta líquido +0.065]

## Cobertura dos requisitos

| requisito | coberto |
|---|---|
| baixa | sim |
| média | sim |
| alta | sim |
| financeiro | sim |
| credited | sim |
| misto | sim |
