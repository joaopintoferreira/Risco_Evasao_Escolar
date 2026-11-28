# F9b: consultas independentes — relatório exploratório (pós-congelamento)

> Gerado por `python -m src.retrieval.independent`. 16 consultas dos autores; 16 válidas; 13 respondíveis; 3 fora do corpus. **Exploratório e à parte**: não altera o recuperador (BM25), `top_k`, limite por fonte, frases por dimensão, regras nem artefactos congelados. Consulta de recuperação = **só o texto da pergunta** (sem frase de dimensão; desvio justificado da regra pré-registada). Denso omitido (ambiente não preparado). Sem testes de significância; IC95% por bootstrap percentil (10 000 reamostragens, seed 42) com n muito pequeno — indicativos.

## 1. Validação do ficheiro

Excluídas das métricas: nenhuma (esquema e coerência verificados).

## 2. Recuperação (BM25, top-5 com limite de 2 por fonte; relevante = chunk de fonte esperada ELEGÍVEL)

Contagens: acertos/n [IC95%]. Elegível = a fonte tem chunks no índice considerado.

| Subconjunto | n | recall@1 | recall@3 | recall@5 | MRR@5 |
|---|---|---|---|---|---|
| **índice primário (produção)** — todas | 12 | 5/12 [0.17–0.67] | 6/12 [0.25–0.75] | 8/12 [0.42–0.92] | 0.496 [0.25–0.75] |
| índice primário (produção) — autor ebenezer | 5 | 2/5 [0.00–0.80] | 2/5 [0.00–0.80] | 2/5 [0.00–0.80] | 0.400 [0.00–0.80] |
| índice primário (produção) — autor joao | 7 | 3/7 [0.14–0.86] | 4/7 [0.14–0.86] | 6/7 [0.57–1.00] | 0.564 [0.27–0.86] |
| índice primário (produção) — 3a_pessoa_IND01-10 | 6 | 2/6 [0.00–0.67] | 3/6 [0.17–0.83] | 5/6 [0.50–1.00] | 0.492 [0.19–0.83] |
| índice primário (produção) — 1a_pessoa_IND11-16 | 6 | 3/6 [0.17–0.83] | 3/6 [0.17–0.83] | 3/6 [0.17–0.83] | 0.500 [0.17–0.83] |
| **ablação: índice completo** — todas | 13 | 6/13 [0.23–0.77] | 7/13 [0.31–0.77] | 8/13 [0.38–0.85] | 0.503 [0.25–0.77] |
| ablação: índice completo — autor ebenezer | 5 | 2/5 [0.00–0.80] | 2/5 [0.00–0.80] | 2/5 [0.00–0.80] | 0.400 [0.00–0.80] |
| ablação: índice completo — autor joao | 8 | 4/8 [0.12–0.88] | 5/8 [0.25–0.88] | 6/8 [0.50–1.00] | 0.567 [0.26–0.88] |
| ablação: índice completo — 3a_pessoa_IND01-10 | 7 | 3/7 [0.14–0.86] | 4/7 [0.14–0.86] | 4/7 [0.14–0.86] | 0.476 [0.14–0.86] |
| ablação: índice completo — 1a_pessoa_IND11-16 | 6 | 3/6 [0.17–0.83] | 3/6 [0.17–0.83] | 4/6 [0.33–1.00] | 0.533 [0.17–0.87] |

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
| IND01 | prae_bolsa, prae_guia_pdf | prae_bolsa, prae_guia_pdf | 5 | dipece_canais#1 (araranguá); caped#3 (nacional); acolhe_ararangua#17 (araranguá); acolhe_ararangua#16 (araranguá); prae_guia_pdf#18 (ufsc-geral) |
| IND02 | prae_isencao_ru, prae_bolsa | prae_isencao_ru, prae_bolsa | 2 | manual_estudante#6 (ufsc-geral); prae_isencao_ru#1 (ufsc-geral); manual_estudante#1 (ufsc-geral); caped#3 (nacional); dipece_canais#1 (araranguá) |
| IND03 | prae_bolsa, prae_guia_pdf | prae_bolsa, prae_guia_pdf | 4 | acolhe_ararangua#16 (araranguá); dipece#1 (araranguá); dipece_canais#1 (araranguá); prae_bolsa#1 (ufsc-geral); acolhe_estudante#1 (ufsc-geral) |
| IND04 | prae_atend_indiv | — | inalcançável | dipece#1 (araranguá); caped#3 (nacional); acolhe_ararangua#17 (araranguá); caped#6 (araranguá); prae_guia_pdf#18 (ufsc-geral) |
| IND05 | prae_psicologia, acolhe_estudante, caped | acolhe_estudante, caped | 1 | caped#3 (nacional); prae_guia_pdf#18 (ufsc-geral); acolhe_ararangua#21 (araranguá); prae_guia_pdf#12 (ufsc-geral); acolhe_ararangua#17 (araranguá) |
| IND08 | prae_atend_indiv, prae_bolsa | prae_bolsa | fora do top-5 | prae_guia_pdf#45 (ufsc-geral); prae_isencao_ru#1 (ufsc-geral); caped#3 (nacional); prae_guia_pdf#6 (ufsc-geral); manual_estudante#5 (ufsc-geral) |
| IND09 | prae_psicologia, caped, acolhe_estudante | caped, acolhe_estudante | 1 | caped#2 (araranguá); acolhe_ararangua#17 (araranguá); dipece_canais#1 (araranguá); acolhe_estudante#1 (ufsc-geral); acolhe_ararangua#21 (araranguá) |
| IND11 | caped, manual_estudante | caped, manual_estudante | fora do top-5 | acolhe_ararangua#16 (araranguá); prae_guia_pdf#5 (ufsc-geral); dipece_canais#1 (araranguá); prae_guia_pdf#13 (ufsc-geral); acolhe_estudante#2 (ufsc-geral) |
| IND12 | manual_estudante, caped | manual_estudante, caped | 1 | manual_estudante#11 (ufsc-geral); manual_estudante#10 (ufsc-geral); prae_guia_pdf#5 (ufsc-geral); caped#3 (nacional); acolhe_ararangua#16 (araranguá) |
| IND13 | prae_psicologia, acolhe_estudante, caped | acolhe_estudante, caped | 1 | caped#3 (nacional); prae_guia_pdf#12 (ufsc-geral); dipece_canais#1 (araranguá); acolhe_ararangua#21 (araranguá); acolhe_estudante#3 (ufsc-geral) |
| IND14 | dipece | dipece | fora do top-5 | dipece_canais#1 (araranguá); manual_estudante#1 (ufsc-geral); manual_estudante#11 (ufsc-geral); acolhe_estudante#2 (ufsc-geral); acolhe_ararangua#16 (araranguá) |
| IND15 | manual_estudante, caped | manual_estudante, caped | 1 | manual_estudante#11 (ufsc-geral); prae_guia_pdf#5 (ufsc-geral); manual_estudante#1 (ufsc-geral); prae_guia_pdf#3 (ufsc-geral); caped#5 (araranguá) |
| IND16 | prae_atend_indiv, prae_psicologia, acolhe_estudante | acolhe_estudante | fora do top-5 | acolhe_ararangua#16 (araranguá); manual_estudante#1 (ufsc-geral); caped#3 (nacional); manual_estudante#8 (ufsc-geral); dipece#1 (araranguá) |

Chunks mais frequentes no top-3 das 13 respondíveis (índice primário): dipece_canais#1 (6/13), caped#3 (6/13), manual_estudante#1 (4/13), acolhe_ararangua#17 (3/13) — indício de dominância de chunks genéricos [I].

## 3. Consultas fora do corpus (descritivo; sem limiar de score)

| Id | Top-3 (chunk, abrangência, score BM25) |
|---|---|
| IND06 | acolhe_estudante#1 (ufsc-geral, 10.42); dipece_canais#1 (araranguá, 8.74); prae_guia_pdf#12 (ufsc-geral, 7.18) |
| IND07 | manual_estudante#6 (ufsc-geral, 13.74); caped#3 (nacional, 6.24); acolhe_ararangua#17 (araranguá, 5.02) |
| IND10 | dipece_canais#1 (araranguá, 9.54); prae_guia_pdf#45 (ufsc-geral, 9.14); acolhe_ararangua#17 (araranguá, 7.06) |

Melhor score do top-3: fora do corpus (n=3) → mín 9.54, mediana 10.42, máx 13.74; respondíveis (n=13) → mín 5.28, mediana 8.87, máx 12.72. Com n tão pequeno e scores BM25 não normalizados entre consultas, a distribuição apenas ilustra se existe separação; não sustenta um limiar.

## 4. Comparação com as consultas de validação

24 consultas normais de validação (armadilhas excluídas), mesma regra de elegibilidade, BM25, índice primário.

| Subconjunto | n | recall@1 | recall@3 | recall@5 | MRR@5 |
|---|---|---|---|---|---|
| validação, so_pergunta, primario | 24 | 19/24 [0.62–0.96] | 24/24 [1.00–1.00] | 24/24 [1.00–1.00] | 0.896 [0.81–0.98] |
| validação, so_pergunta, tudo | 24 | 19/24 [0.62–0.96] | 24/24 [1.00–1.00] | 24/24 [1.00–1.00] | 0.889 [0.80–0.97] |
| validação, pergunta+frase, primario | 24 | 18/24 [0.58–0.92] | 21/24 [0.75–1.00] | 23/24 [0.88–1.00] | 0.833 [0.71–0.95] |
| validação, pergunta+frase, tudo | 24 | 18/24 [0.58–0.92] | 21/24 [0.75–1.00] | 23/24 [0.88–1.00] | 0.831 [0.70–0.95] |
| independentes (só pergunta), primario | 12 | 5/12 [0.17–0.67] | 6/12 [0.25–0.75] | 8/12 [0.42–0.92] | 0.496 [0.25–0.75] |

## 5. Falhas (fonte esperada elegível ausente do top-3) e hipóteses

Hipóteses são [I]: a coluna «hipótese» é gerada por regra (ver `hipotese` no código) e deve ser confirmada lendo os chunks.

| Conjunto | Id | Esperadas elegíveis | Top-3 devolvido | Hipótese |
|---|---|---|---|---|
| independentes | IND01 | prae_bolsa, prae_guia_pdf | dipece_canais#1, caped#3, acolhe_ararangua#17 | vocabulário da pergunta diferente do do corpus ou dominância de outras fontes (verificar lendo os chunks) |
| independentes | IND03 | prae_bolsa, prae_guia_pdf | acolhe_ararangua#16, dipece#1, dipece_canais#1 | vocabulário da pergunta diferente do do corpus ou dominância de outras fontes (verificar lendo os chunks) |
| independentes | IND08 | prae_bolsa | prae_guia_pdf#45, prae_isencao_ru#1, caped#3 | parte das esperadas fora do índice primário (prae_atend_indiv); vocabulário da pergunta diferente do do corpus ou dominância de outras fontes (verificar lendo os chunks) |
| independentes | IND11 | caped, manual_estudante | acolhe_ararangua#16, prae_guia_pdf#5, dipece_canais#1 | vocabulário da pergunta diferente do do corpus ou dominância de outras fontes (verificar lendo os chunks) |
| independentes | IND14 | dipece | dipece_canais#1, manual_estudante#1, manual_estudante#11 | vocabulário da pergunta diferente do do corpus ou dominância de outras fontes (verificar lendo os chunks) |
| independentes | IND16 | acolhe_estudante | acolhe_ararangua#16, manual_estudante#1, caped#3 | parte das esperadas fora do índice primário (prae_atend_indiv, prae_psicologia); vocabulário da pergunta diferente do do corpus ou dominância de outras fontes (verificar lendo os chunks) |

## 6. Antes e depois das emendas E1/E2/E3 (mesmo método, índice primário)

**Declaração:** este conjunto NÃO foi usado para decidir nem afinar nenhuma emenda (E2 resulta da inspeção das recuperações reais do C4 e da regra textual aprovada; E1 da inspeção do bloco de regras; E3 do PIAPE partido em dois chunks). Os números abaixo só mostram o efeito sobre estas consultas e não motivam nenhuma alteração. Versões anteriores preservadas em `reports/f9b_independent_*_pre_emenda.*` e `*_pos_e2.*`.

| Subconjunto | n | recall@1 | recall@3 | recall@5 | MRR@5 |
|---|---|---|---|---|---|
| original (antes de E1/E2) — todas | 12 | 5/12 [0.17–0.67] | 5/12 [0.17–0.67] | 8/12 [0.42–0.92] | 0.479 [0.23–0.73] |
| pós-E2 (antes de E3) — todas | 12 | 5/12 [0.17–0.67] | 6/12 [0.25–0.75] | 8/12 [0.42–0.92] | 0.496 [0.25–0.75] |
| **final (E1+E2+E3)** — todas | 12 | 5/12 [0.17–0.67] | 6/12 [0.25–0.75] | 8/12 [0.42–0.92] | 0.496 [0.25–0.75] |
| original (antes de E1/E2) — ablação índice completo | 13 | 6/13 [0.23–0.77] | 6/13 [0.23–0.77] | 7/13 [0.31–0.77] | 0.481 [0.23–0.77] |
| pós-E2 (antes de E3) — ablação índice completo | 13 | 6/13 [0.23–0.77] | 7/13 [0.31–0.77] | 7/13 [0.31–0.77] | 0.487 [0.23–0.77] |
| **final** — ablação índice completo | 13 | 6/13 [0.23–0.77] | 7/13 [0.31–0.77] | 8/13 [0.38–0.85] | 0.503 [0.25–0.77] |

| Id | 1.º relevante original (antes de E1/E2) | 1.º relevante pós-E2 (antes de E3) | 1.º relevante final | Top-3 final |
|---|---|---|---|---|
| IND01 | 4 | 5 | 5 | dipece_canais#1, caped#3, acolhe_ararangua#17 |
| IND02 | 4 | 2 | 2 | manual_estudante#6, prae_isencao_ru#1, manual_estudante#1 |
| IND03 | 4 | 4 | 4 | acolhe_ararangua#16, dipece#1, dipece_canais#1 |
| IND04 | inalcançável | inalcançável | inalcançável | dipece#1, caped#3, acolhe_ararangua#17 |
| IND05 | 1 | 1 | 1 | caped#3, prae_guia_pdf#18, acolhe_ararangua#21 |
| IND08 | fora do top-5 | fora do top-5 | fora do top-5 | prae_guia_pdf#45, prae_isencao_ru#1, caped#3 |
| IND09 | 1 | 1 | 1 | caped#2, acolhe_ararangua#17, dipece_canais#1 |
| IND11 | fora do top-5 | fora do top-5 | fora do top-5 | acolhe_ararangua#16, prae_guia_pdf#5, dipece_canais#1 |
| IND12 | 1 | 1 | 1 | manual_estudante#11, manual_estudante#10, prae_guia_pdf#5 |
| IND13 | 1 | 1 | 1 | caped#3, prae_guia_pdf#12, dipece_canais#1 |
| IND14 | fora do top-5 | fora do top-5 | fora do top-5 | dipece_canais#1, manual_estudante#1, manual_estudante#11 |
| IND15 | 1 | 1 | 1 | manual_estudante#11, prae_guia_pdf#5, manual_estudante#1 |
| IND16 | fora do top-5 | fora do top-5 | fora do top-5 | acolhe_ararangua#16, manual_estudante#1, caped#3 |

**Ressalva da regra textual (E2):** é conservadora. Serviços que declaram atender todos os campi, a comunidade ou grupos online (SEAVis, COEMA, CDGEN, CAE, PMIQ, MONI, LPCog) também saíram do índice primário porque o texto os situa em Florianópolis e não menciona Araranguá. O campo `alcance_declarado` de `data/corpus/f9_service_names.yaml` (informativo, fora da regra do verificador (f)) regista o que cada um declara; assim, uma recuperação que não os devolve não significa que o serviço não atenda estudantes de Araranguá.
