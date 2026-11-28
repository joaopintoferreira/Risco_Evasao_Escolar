# F9b: consultas independentes — relatório exploratório (pós-congelamento)

> Gerado por `python -m src.retrieval.independent`. 16 consultas dos autores; 16 válidas; 13 respondíveis; 3 fora do corpus. **Exploratório e à parte**: não altera o recuperador (BM25), `top_k`, limite por fonte, frases por dimensão, regras nem artefactos congelados. Consulta de recuperação = **só o texto da pergunta** (sem frase de dimensão; desvio justificado da regra pré-registada). Denso omitido (ambiente não preparado). Sem testes de significância; IC95% por bootstrap percentil (10 000 reamostragens, seed 42) com n muito pequeno — indicativos.

## 1. Validação do ficheiro

Excluídas das métricas: nenhuma (esquema e coerência verificados).

## 2. Recuperação (BM25, top-5 com limite de 2 por fonte; relevante = chunk de fonte esperada ELEGÍVEL)

Contagens: acertos/n [IC95%]. Elegível = a fonte tem chunks no índice considerado.

| Subconjunto | n | recall@1 | recall@3 | recall@5 | MRR@5 |
|---|---|---|---|---|---|
| **índice primário (produção)** — todas | 12 | 5/12 [0.17–0.67] | 5/12 [0.17–0.67] | 8/12 [0.42–0.92] | 0.479 [0.23–0.73] |
| índice primário (produção) — autor ebenezer | 5 | 2/5 [0.00–0.80] | 2/5 [0.00–0.80] | 2/5 [0.00–0.80] | 0.400 [0.00–0.80] |
| índice primário (produção) — autor joao | 7 | 3/7 [0.14–0.86] | 3/7 [0.14–0.86] | 6/7 [0.57–1.00] | 0.536 [0.25–0.86] |
| índice primário (produção) — 3a_pessoa_IND01-10 | 6 | 2/6 [0.00–0.67] | 2/6 [0.00–0.67] | 5/6 [0.50–1.00] | 0.458 [0.17–0.75] |
| índice primário (produção) — 1a_pessoa_IND11-16 | 6 | 3/6 [0.17–0.83] | 3/6 [0.17–0.83] | 3/6 [0.17–0.83] | 0.500 [0.17–0.83] |
| **ablação: índice completo** — todas | 13 | 6/13 [0.23–0.77] | 6/13 [0.23–0.77] | 7/13 [0.31–0.77] | 0.481 [0.23–0.77] |
| ablação: índice completo — autor ebenezer | 5 | 2/5 [0.00–0.80] | 2/5 [0.00–0.80] | 2/5 [0.00–0.80] | 0.400 [0.00–0.80] |
| ablação: índice completo — autor joao | 8 | 4/8 [0.12–0.88] | 4/8 [0.12–0.88] | 5/8 [0.25–0.88] | 0.531 [0.19–0.88] |
| ablação: índice completo — 3a_pessoa_IND01-10 | 7 | 3/7 [0.14–0.86] | 3/7 [0.14–0.86] | 4/7 [0.14–0.86] | 0.464 [0.14–0.86] |
| ablação: índice completo — 1a_pessoa_IND11-16 | 6 | 3/6 [0.17–0.83] | 3/6 [0.17–0.83] | 3/6 [0.17–0.83] | 0.500 [0.17–0.83] |

### Inalcançáveis por construção (nenhuma fonte esperada com chunks no índice; fora das médias)

- primario: IND04 (esperadas: prae_atend_indiv)
- tudo: nenhuma

Elegibilidade no índice primário das consultas que os autores esperavam inalcançáveis (IND04, IND05, IND13, IND16):

- IND04: esperadas ['prae_atend_indiv']; elegíveis [] → inalcançável
- IND05: esperadas ['prae_psicologia', 'acolhe_estudante', 'caped']; elegíveis ['acolhe_estudante', 'caped'] → avaliada (1.º relevante na posição 1)
- IND13: esperadas ['prae_psicologia', 'acolhe_estudante', 'caped']; elegíveis ['acolhe_estudante', 'caped'] → avaliada (1.º relevante na posição 1)
- IND16: esperadas ['prae_atend_indiv', 'prae_psicologia', 'acolhe_estudante']; elegíveis ['acolhe_estudante'] → avaliada (1.º relevante na posição fora do top-5)

### Por consulta (índice primário)

| Id | Esperadas | Elegíveis | 1.º relevante | Top-5 (chunk, abrangência) |
|---|---|---|---|---|
| IND01 | prae_bolsa, prae_guia_pdf | prae_bolsa, prae_guia_pdf | 4 | dipece_canais#1 (araranguá); caped#3 (nacional); acolhe_ararangua#7 (araranguá); prae_guia_pdf#18 (ufsc-geral); caped#2 (araranguá) |
| IND02 | prae_isencao_ru, prae_bolsa | prae_isencao_ru, prae_bolsa | 4 | manual_estudante#6 (ufsc-geral); caped#3 (nacional); manual_estudante#1 (ufsc-geral); prae_isencao_ru#1 (ufsc-geral); dipece_canais#1 (araranguá) |
| IND03 | prae_bolsa, prae_guia_pdf | prae_bolsa, prae_guia_pdf | 4 | acolhe_ararangua#6 (araranguá); dipece#1 (araranguá); dipece_canais#1 (araranguá); prae_bolsa#1 (ufsc-geral); acolhe_estudante#1 (ufsc-geral) |
| IND04 | prae_atend_indiv | — | inalcançável | dipece#1 (araranguá); caped#3 (nacional); prae_guia_pdf#18 (ufsc-geral); caped#6 (araranguá); acolhe_ararangua#7 (araranguá) |
| IND05 | prae_psicologia, acolhe_estudante, caped | acolhe_estudante, caped | 1 | caped#3 (nacional); prae_guia_pdf#18 (ufsc-geral); acolhe_ararangua#7 (araranguá); prae_guia_pdf#12 (ufsc-geral); acolhe_ararangua#9 (araranguá) |
| IND08 | prae_atend_indiv, prae_bolsa | prae_bolsa | fora do top-5 | prae_guia_pdf#45 (ufsc-geral); caped#3 (nacional); prae_isencao_ru#1 (ufsc-geral); prae_guia_pdf#6 (ufsc-geral); manual_estudante#5 (ufsc-geral) |
| IND09 | prae_psicologia, caped, acolhe_estudante | caped, acolhe_estudante | 1 | caped#2 (araranguá); acolhe_estudante#1 (ufsc-geral); dipece_canais#1 (araranguá); prae_guia_pdf#6 (ufsc-geral); acolhe_ararangua#7 (araranguá) |
| IND11 | caped, manual_estudante | caped, manual_estudante | fora do top-5 | prae_guia_pdf#5 (ufsc-geral); acolhe_ararangua#6 (araranguá); dipece_canais#1 (araranguá); acolhe_ararangua#7 (araranguá); acolhe_estudante#2 (ufsc-geral) |
| IND12 | manual_estudante, caped | manual_estudante, caped | 1 | manual_estudante#11 (ufsc-geral); manual_estudante#10 (ufsc-geral); prae_guia_pdf#5 (ufsc-geral); caped#3 (nacional); acolhe_ararangua#6 (araranguá) |
| IND13 | prae_psicologia, acolhe_estudante, caped | acolhe_estudante, caped | 1 | caped#3 (nacional); prae_guia_pdf#12 (ufsc-geral); dipece_canais#1 (araranguá); manual_estudante#11 (ufsc-geral); acolhe_ararangua#4 (araranguá) |
| IND14 | dipece | dipece | fora do top-5 | dipece_canais#1 (araranguá); manual_estudante#1 (ufsc-geral); manual_estudante#11 (ufsc-geral); acolhe_estudante#2 (ufsc-geral); acolhe_ararangua#8 (araranguá) |
| IND15 | manual_estudante, caped | manual_estudante, caped | 1 | manual_estudante#11 (ufsc-geral); prae_guia_pdf#5 (ufsc-geral); manual_estudante#1 (ufsc-geral); prae_guia_pdf#3 (ufsc-geral); caped#5 (araranguá) |
| IND16 | prae_atend_indiv, prae_psicologia, acolhe_estudante | acolhe_estudante | fora do top-5 | acolhe_ararangua#6 (araranguá); caped#3 (nacional); manual_estudante#5 (ufsc-geral); manual_estudante#1 (ufsc-geral); dipece#1 (araranguá) |

Chunks mais frequentes no top-3 das 13 respondíveis (índice primário): caped#3 (7/13), dipece_canais#1 (6/13), manual_estudante#1 (3/13), acolhe_ararangua#6 (3/13) — indício de dominância de chunks genéricos [I].

## 3. Consultas fora do corpus (descritivo; sem limiar de score)

| Id | Top-3 (chunk, abrangência, score BM25) |
|---|---|
| IND06 | acolhe_estudante#1 (ufsc-geral, 11.02); dipece_canais#1 (araranguá, 9.24); prae_guia_pdf#12 (ufsc-geral, 7.38) |
| IND07 | manual_estudante#6 (ufsc-geral, 14.51); caped#3 (nacional, 6.43); manual_estudante#7 (ufsc-geral, 4.59) |
| IND10 | prae_guia_pdf#45 (ufsc-geral, 10.16); acolhe_ararangua#7 (araranguá, 9.68); dipece_canais#1 (araranguá, 9.45) |

Melhor score do top-3: fora do corpus (n=3) → mín 10.16, mediana 11.02, máx 14.51; respondíveis (n=13) → mín 5.46, mediana 9.23, máx 13.18. Com n tão pequeno e scores BM25 não normalizados entre consultas, a distribuição apenas ilustra se existe separação; não sustenta um limiar.

## 4. Comparação com as consultas de validação

24 consultas normais de validação (armadilhas excluídas), mesma regra de elegibilidade, BM25, índice primário.

| Subconjunto | n | recall@1 | recall@3 | recall@5 | MRR@5 |
|---|---|---|---|---|---|
| validação, so_pergunta, primario | 24 | 20/24 [0.67–0.96] | 24/24 [1.00–1.00] | 24/24 [1.00–1.00] | 0.917 [0.83–0.98] |
| validação, so_pergunta, tudo | 24 | 19/24 [0.62–0.96] | 24/24 [1.00–1.00] | 24/24 [1.00–1.00] | 0.882 [0.78–0.97] |
| validação, pergunta+frase, primario | 24 | 20/24 [0.67–0.96] | 22/24 [0.79–1.00] | 23/24 [0.88–1.00] | 0.885 [0.77–0.98] |
| validação, pergunta+frase, tudo | 24 | 19/24 [0.62–0.96] | 20/24 [0.67–0.96] | 23/24 [0.88–1.00] | 0.842 [0.71–0.96] |
| independentes (só pergunta), primario | 12 | 5/12 [0.17–0.67] | 5/12 [0.17–0.67] | 8/12 [0.42–0.92] | 0.479 [0.23–0.73] |

## 5. Falhas (fonte esperada elegível ausente do top-3) e hipóteses

Hipóteses são [I]: a coluna «hipótese» é gerada por regra (ver `hipotese` no código) e deve ser confirmada lendo os chunks.

| Conjunto | Id | Esperadas elegíveis | Top-3 devolvido | Hipótese |
|---|---|---|---|---|
| independentes | IND01 | prae_bolsa, prae_guia_pdf | dipece_canais#1, caped#3, acolhe_ararangua#7 | vocabulário da pergunta diferente do do corpus ou dominância de outras fontes (verificar lendo os chunks) |
| independentes | IND02 | prae_isencao_ru, prae_bolsa | manual_estudante#6, caped#3, manual_estudante#1 | vocabulário da pergunta diferente do do corpus ou dominância de outras fontes (verificar lendo os chunks) |
| independentes | IND03 | prae_bolsa, prae_guia_pdf | acolhe_ararangua#6, dipece#1, dipece_canais#1 | vocabulário da pergunta diferente do do corpus ou dominância de outras fontes (verificar lendo os chunks) |
| independentes | IND08 | prae_bolsa | prae_guia_pdf#45, caped#3, prae_isencao_ru#1 | parte das esperadas fora do índice primário (prae_atend_indiv); vocabulário da pergunta diferente do do corpus ou dominância de outras fontes (verificar lendo os chunks) |
| independentes | IND11 | caped, manual_estudante | prae_guia_pdf#5, acolhe_ararangua#6, dipece_canais#1 | vocabulário da pergunta diferente do do corpus ou dominância de outras fontes (verificar lendo os chunks) |
| independentes | IND14 | dipece | dipece_canais#1, manual_estudante#1, manual_estudante#11 | vocabulário da pergunta diferente do do corpus ou dominância de outras fontes (verificar lendo os chunks) |
| independentes | IND16 | acolhe_estudante | acolhe_ararangua#6, caped#3, manual_estudante#5 | parte das esperadas fora do índice primário (prae_atend_indiv, prae_psicologia); vocabulário da pergunta diferente do do corpus ou dominância de outras fontes (verificar lendo os chunks) |
