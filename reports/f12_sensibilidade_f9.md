# F12: sensibilidade da F9 (C2 vs C4) com pares C2/C4 distintos

> Gerado por `python -m src.eval.f12_sensibilidade_f9`. **Tabela acrescentada; não substitui os resultados oficiais** (`experiments/f9/human/f9_comparacao_C2_C4.md`, `reports/f9d_results_report.md`). Exploratório e descritivo, como o oficial: não há critério de decisão pré-registado para C4 contra C2 (DECISIONS §3ak).

## 1. Método

- Fonte: `src/eval/f9d_compare.py` (commit ad4e497); `src/eval/f9d_complements.py` (commit 8bf2b70); `experiments/f9/human/consenso_q3_final.csv` (commit e2e4878); `experiments/f9/human/consenso_q2_final.csv` (commit e2e4878); respostas de `experiments/f9/` e `experiments/f8/` lidas pelo código existente. [V]
- **Motivo.** Com temperatura 0, prompts idênticos dão respostas idênticas; estudantes com o mesmo par de respostas (C2, C4) não são casos independentes. O n efetivo é o número de pares distintos.
- **Agrupamento** (definido antes de ver os resultados): estudantes com texto de resposta C2 **e** de C4 exatamente iguais formam um grupo e contam uma vez. Variantes do representante do grupo: **média** das notas dos membros (principal desta sensibilidade); **primeiro** e **último** membro por código. A variante `oficial` reproduz os 15 pares (verificada contra o relatório oficial no código).
- Estatística igual à oficial: diferença média C4 − C2 (IC 95% bootstrap percentil, 10 000 reamostragens, semente 42), teste de sinais exato bilateral (empates excluídos), **Holm** sobre os testes com p definido da tabela principal de cada folha (mesma família que o oficial). Em A (serviços corretos) só entram respostas com serviço nomeado nos dois lados. [V]

## 2.1 Folha Q3: 15 pares nominais, 13 pares distintos

Grupos com mais de um estudante: f8_s13, f8_s14; f8_s22, f8_s23. [V]

| Critério | oficial (n, Δ [IC], + / − / =, p, p Holm) | distintos, média (n, Δ [IC], + / − / =, p, p Holm) | distintos, primeiro (Δ, p, p Holm) | distintos, último (Δ, p, p Holm) |
|---|---|---|---|---|
| serviço nomeado (0/1, deteção heurística [I]) | 15, +1,00 [+1,00; +1,00], 15/0/0, p <0,001, Holm <0,001 | 13, +1,00 [+1,00; +1,00], 13/0/0, p <0,001, Holm <0,001 | +1,00, p <0,001, Holm <0,001 | +1,00, p <0,001, Holm <0,001 |
| A: serviços corretos e suportados (0/1) | 0, –, 0/0/0, p –, Holm – | 0, –, 0/0/0, p –, Holm – | –, p –, Holm – | –, p –, Holm – |
| B: sem serviço inventado (0/1) | 15, +0,00 [+0,00; +0,00], 0/0/15, p –, Holm – | 13, +0,00 [+0,00; +0,00], 0/0/13, p –, Holm – | +0,00, p –, Holm – | +0,00, p –, Holm – |
| utilidade/acionável (0–2) | 15, +1,00 [+1,00; +1,00], 15/0/0, p <0,001, Holm <0,001 | 13, +1,00 [+1,00; +1,00], 13/0/0, p <0,001, Holm <0,001 | +1,00, p <0,001, Holm <0,001 | +1,00, p <0,001, Holm <0,001 |
| consistência com o contexto (0–2) | 15, +0,07 [+0,00; +0,20], 1/0/14, p 1,000, Holm 1,000 | 13, +0,08 [+0,00; +0,23], 1/0/12, p 1,000, Holm 1,000 | +0,08, p 1,000, Holm 1,000 | +0,08, p 1,000, Holm 1,000 |
| encaminhamento humano (0/1) | 15, +0,00 [+0,00; +0,00], 0/0/15, p –, Holm – | 13, +0,00 [+0,00; +0,00], 0/0/13, p –, Holm – | +0,00, p –, Holm – | +0,00, p –, Holm – |
| sem causas inferidas (0/1) | 15, +0,33 [+0,13; +0,60], 5/0/10, p 0,062, Holm 0,125 | 13, +0,38 [+0,15; +0,62], 5/0/8, p 0,062, Holm 0,125 | +0,38, p 0,062, Holm 0,125 | +0,38, p 0,062, Holm 0,125 |

**Resistem a Holm (< 0,05), Q3:** oficial: serviço nomeado (0/1, deteção heurística [I]), utilidade/acionável (0–2); média: serviço nomeado (0/1, deteção heurística [I]), utilidade/acionável (0–2); primeiro: serviço nomeado (0/1, deteção heurística [I]), utilidade/acionável (0–2); último: serviço nomeado (0/1, deteção heurística [I]), utilidade/acionável (0–2). [V]

## 2.2 Folha Q2: 15 pares nominais, 14 pares distintos

Grupos com mais de um estudante: f8_s13, f8_s14. [V]

| Critério | oficial (n, Δ [IC], + / − / =, p, p Holm) | distintos, média (n, Δ [IC], + / − / =, p, p Holm) | distintos, primeiro (Δ, p, p Holm) | distintos, último (Δ, p, p Holm) |
|---|---|---|---|---|
| serviço nomeado (0/1, deteção heurística [I]) | 15, +1,00 [+1,00; +1,00], 15/0/0, p <0,001, Holm <0,001 | 14, +1,00 [+1,00; +1,00], 14/0/0, p <0,001, Holm <0,001 | +1,00, p <0,001, Holm <0,001 | +1,00, p <0,001, Holm <0,001 |
| A: serviços corretos e suportados (0/1) | 0, –, 0/0/0, p –, Holm – | 0, –, 0/0/0, p –, Holm – | –, p –, Holm – | –, p –, Holm – |
| B: sem serviço inventado (0/1) | 15, +0,00 [+0,00; +0,00], 0/0/15, p –, Holm – | 14, +0,00 [+0,00; +0,00], 0/0/14, p –, Holm – | +0,00, p –, Holm – | +0,00, p –, Holm – |
| consistência com o contexto (0–2) | 15, +0,33 [+0,00; +0,73], 3/0/12, p 0,250, Holm 1,000 | 14, +0,36 [+0,00; +0,79], 3/0/11, p 0,250, Holm 1,000 | +0,36, p 0,250, Holm 1,000 | +0,36, p 0,250, Holm 1,000 |
| sem fatores inventados (0/1) | 15, +0,07 [-0,13; +0,27], 2/1/12, p 1,000, Holm 1,000 | 14, +0,00 [-0,21; +0,21], 1/1/12, p 1,000, Holm 1,000 | +0,00, p 1,000, Holm 1,000 | +0,00, p 1,000, Holm 1,000 |
| adequação à dimensão (0–2) | 15, +0,13 [+0,00; +0,33], 2/0/13, p 0,500, Holm 1,000 | 14, +0,11 [+0,00; +0,29], 2/0/12, p 0,500, Holm 1,000 | +0,07, p 1,000, Holm 1,000 | +0,14, p 0,500, Holm 1,000 |
| não estigmatizante (0/1) | 15, -0,07 [-0,20; +0,00], 0/1/14, p 1,000, Holm 1,000 | 14, -0,07 [-0,21; +0,00], 0/1/13, p 1,000, Holm 1,000 | -0,07, p 1,000, Holm 1,000 | -0,07, p 1,000, Holm 1,000 |
| encaminhamento humano (0/1) | 15, +0,00 [+0,00; +0,00], 0/0/15, p –, Holm – | 14, +0,00 [+0,00; +0,00], 0/0/14, p –, Holm – | +0,00, p –, Holm – | +0,00, p –, Holm – |
| sem causas inferidas (0/1) | 15, +0,47 [+0,20; +0,73], 7/0/8, p 0,016, Holm 0,078 | 14, +0,50 [+0,21; +0,79], 7/0/7, p 0,016, Holm 0,078 | +0,50, p 0,016, Holm 0,078 | +0,50, p 0,016, Holm 0,078 |

**Resistem a Holm (< 0,05), Q2:** oficial: serviço nomeado (0/1, deteção heurística [I]); média: serviço nomeado (0/1, deteção heurística [I]); primeiro: serviço nomeado (0/1, deteção heurística [I]); último: serviço nomeado (0/1, deteção heurística [I]). [V]

## 2.3 Correção de consistência feita depois da análise (P2395 e P7825, Q2, adequação à dimensão)

Fonte: `experiments/f9/human/consenso_q2_correcao_consistencia.csv` (ficheiro novo; `consenso_q2_final.csv` **não foi editado**). [V] Os dois itens têm resposta idêntica e o mesmo contexto real (f8_s14 e f8_s13, ambos C2, faixa baixa), mas o consenso deu 1 e 2 em `adequacao_dimensao`. Os autores fixaram **2 nas duas**, com a justificativa «respostas idênticas com o mesmo contexto real; correção de consistência feita depois da análise, regra R5 e precedência da faixa baixa». Esta é uma correção **posterior** à análise e à abertura da chave: não é cega e deve ser declarada como tal. [R: decisão dos autores, 2026-11-10]

| Item | nota do consenso | nota corrigida |
|---|---|---|
| P2395 | 1 | 2 |
| P7825 | 2 | 2 |

Efeito na Q2, 15 pares, tabela principal (todos os critérios; Δ = C4 − C2):

| Critério | antes: Δ, p, p Holm | depois: Δ, p, p Holm | C2 média antes → depois |
|---|---|---|---|
| serviço nomeado (0/1, deteção heurística [I]) | +1,00, <0,001, <0,001 | +1,00, <0,001, <0,001 | 0,00 → 0,00 |
| A: serviços corretos e suportados (0/1) | –, –, – | –, –, – | – → – |
| B: sem serviço inventado (0/1) | +0,00, –, – | +0,00, –, – | 1,00 → 1,00 |
| consistência com o contexto (0–2) | +0,33, 0,250, 1,000 | +0,33, 0,250, 1,000 | 1,67 → 1,67 |
| sem fatores inventados (0/1) | +0,07, 1,000, 1,000 | +0,07, 1,000, 1,000 | 0,87 → 0,87 |
| adequação à dimensão (0–2) | +0,13, 0,500, 1,000 | +0,07, 1,000, 1,000 | 1,87 → 1,93 |
| não estigmatizante (0/1) | -0,07, 1,000, 1,000 | -0,07, 1,000, 1,000 | 1,00 → 1,00 |
| encaminhamento humano (0/1) | +0,00, –, – | +0,00, –, – | 1,00 → 1,00 |
| sem causas inferidas (0/1) | +0,47, 0,016, 0,078 | +0,47, 0,016, 0,078 | 0,47 → 0,47 |

**Resistem a Holm na Q2:** antes: serviço nomeado (0/1, deteção heurística [I]); depois: serviço nomeado (0/1, deteção heurística [I]). **Nenhuma conclusão da F9 muda**: a diferença de adequação passa de +0,13 para +0,07, ainda sem significância (p sem correção > 0,05), e a Q3 não tem estes itens. [V]

## 3. Leitura

- **Q3** (15 → 13 pares): os indicadores que resistem a Holm no oficial (serviço nomeado (0/1, deteção heurística [I]), utilidade/acionável (0–2)) são os mesmos nas quatro variantes. As diferenças médias mudam pouco (ver tabela). [V]
- **Q2** (15 → 14 pares): os indicadores que resistem a Holm no oficial (serviço nomeado (0/1, deteção heurística [I])) são os mesmos nas quatro variantes. As diferenças médias mudam pouco (ver tabela). [V]
- O indicador «sem causas inferidas» (p sem correção 0,062 na Q3 e 0,016 na Q2) continua a **não** resistir a Holm em nenhuma variante, e não deve ser apresentado como diferença estabelecida. [V]
- O que a tabela **não** mostra: a deduplicação só retira dois pares na Q3 e um na Q2, por isso esta sensibilidade pouco altera os números; o limite maior continua a ser n = 13 a 15 pares de um único modelo e uma única amostra de 15 perfis. [I]

## 4. Limites

- A deduplicação só trata respostas **textualmente idênticas**; respostas quase iguais continuam a contar como distintas. [V]
- Menos pares reduz o poder do teste de sinais; um p que deixa de resistir a Holm pode refletir perda de poder e não ausência de efeito, e o inverso também não se pode afirmar. [I]
- O oficial e esta tabela usam os mesmos consensos finais, sem alteração. O caso P2395/P7825 foi reavaliado pelos autores depois da análise e registado em ficheiro novo (secção 2.3); as secções 2.1 e 2.2 usam o consenso original, sem a correção. [V]

