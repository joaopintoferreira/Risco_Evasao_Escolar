# F9b: relatório de recuperação (gerado por `python -m src.retrieval.evaluate`)

> 24 consultas normais + 5 armadilhas (**rascunhos** a validar pelos autores); 116 chunks, 60 no índice primário (abrangência em ['araranguá', 'ufsc-geral', 'nacional']). Relevância ao nível da fonte (+ `contem`). Recall@k = fração de consultas com ≥ 1 chunk relevante no top-k. Chunks truncados pelo modelo denso (> 512 tokens): 35. n pequeno: diferenças de poucos pontos não são evidência.

## 1. Escolha do recuperador (regra pré-registada em DECISIONS §3ak)

MRR@5 (índice primário, pergunta+frase, máx. 2 por fonte): BM25 = 0.812; denso = 0.819; diferença = +0.007 (margem exigida 0.05); IC95% bootstrap da diferença (informativo, fora da regra): [-0.188, +0.201]. **Escolhido: BM25.**

## 2. Métricas (consultas normais)

| Recuperador | Índice | Máx./fonte | Consulta | recall@1 | MRR@1 | recall@3 | MRR@3 | recall@5 | MRR@5 |
|---|---|---|---|---|---|---|---|---|---|
| bm25 | primario | 2 | pergunta+frase | 0.75 | 0.750 | 0.83 | 0.792 | 0.92 | 0.812 |
| bm25 | primario | 2 | so_pergunta | 0.75 | 0.750 | 1.00 | 0.868 | 1.00 | 0.868 |
| bm25 | primario | sem limite | pergunta+frase | 0.75 | 0.750 | 0.83 | 0.792 | 0.92 | 0.812 |
| bm25 | primario | sem limite | so_pergunta | 0.75 | 0.750 | 1.00 | 0.868 | 1.00 | 0.868 |
| bm25 | tudo | 2 | pergunta+frase | 0.75 | 0.750 | 0.83 | 0.792 | 0.92 | 0.810 |
| bm25 | tudo | 2 | so_pergunta | 0.75 | 0.750 | 1.00 | 0.861 | 1.00 | 0.861 |
| bm25 | tudo | sem limite | pergunta+frase | 0.75 | 0.750 | 0.83 | 0.792 | 0.96 | 0.821 |
| bm25 | tudo | sem limite | so_pergunta | 0.75 | 0.750 | 1.00 | 0.861 | 1.00 | 0.861 |
| denso | primario | 2 | pergunta+frase | 0.71 | 0.708 | 0.96 | 0.819 | 0.96 | 0.819 |
| denso | primario | 2 | so_pergunta | 0.96 | 0.958 | 1.00 | 0.979 | 1.00 | 0.979 |
| denso | primario | sem limite | pergunta+frase | 0.71 | 0.708 | 0.96 | 0.819 | 0.96 | 0.819 |
| denso | primario | sem limite | so_pergunta | 0.96 | 0.958 | 1.00 | 0.979 | 1.00 | 0.979 |
| denso | tudo | 2 | pergunta+frase | 0.71 | 0.708 | 0.92 | 0.792 | 0.96 | 0.802 |
| denso | tudo | 2 | so_pergunta | 0.88 | 0.875 | 1.00 | 0.938 | 1.00 | 0.938 |
| denso | tudo | sem limite | pergunta+frase | 0.71 | 0.708 | 0.92 | 0.792 | 0.96 | 0.802 |
| denso | tudo | sem limite | so_pergunta | 0.88 | 0.875 | 1.00 | 0.938 | 1.00 | 0.938 |

## 3. Peso do guia PDF no top-5 (fração dos chunks devolvidos, pergunta+frase)

| Configuração | fração do guia |
|---|---|
| bm25/primario/max=2 | 0.23 |
| bm25/primario/max=None | 0.23 |
| bm25/tudo/max=2 | 0.21 |
| bm25/tudo/max=None | 0.20 |
| denso/primario/max=2 | 0.07 |
| denso/primario/max=None | 0.06 |
| denso/tudo/max=2 | 0.07 |
| denso/tudo/max=None | 0.07 |

Consultas (de 24) em que o limite por fonte muda o top-k (índice primário, pergunta+frase): bm25: top3 = 0, top5 = 1; denso: top3 = 1, top5 = 4.

## 4. Falhas por consulta (produção: índice primário, pergunta+frase, limite configurado; top-5)

**bm25** — sem relevante no top-5: V20, V23

| Consulta | 1º relevante | Devolvidos (top-5) |
|---|---|---|
| V01 | 1 | dipece_canais#1, prae_guia_pdf#13, acolhe_ararangua#16, caped#1, prae_guia_pdf#12 |
| V02 | 1 | dipece_canais#1, acolhe_ararangua#21, prae_guia_pdf#12, acolhe_estudante#3, prae_guia_pdf#13 |
| V03 | 1 | dipece_canais#1, prae_guia_pdf#13, acolhe_ararangua#16, caped#1, acolhe_ararangua#21 |
| V04 | 1 | dipece_canais#1, prae_guia_pdf#13, acolhe_ararangua#16, caped#1, caped#3 |
| V05 | 1 | prae_bolsa#1, prae_guia_pdf#12, acolhe_estudante#1, dipece_canais#1, acolhe_ararangua#17 |
| V06 | 1 | prae_bolsa#1, dipece_canais#1, dipece#1, prae_guia_pdf#12, acolhe_estudante#1 |
| V07 | 1 | prae_isencao_ru#1, prae_guia_pdf#12, acolhe_estudante#1, prae_bolsa#1, dipece_canais#1 |
| V08 | 1 | dipece_canais#1, prae_guia_pdf#12, prae_guia_pdf#13, dipece#1, acolhe_ararangua#16 |
| V09 | 4 | dipece_canais#1, prae_guia_pdf#13, acolhe_ararangua#16, manual_estudante#8, caped#1 |
| V10 | 2 | dipece_canais#1, manual_estudante#4, prae_guia_pdf#13, acolhe_ararangua#16, caped#5 |
| V11 | 4 | dipece_canais#1, prae_guia_pdf#13, acolhe_ararangua#16, manual_estudante#3, manual_estudante#5 |
| V12 | 2 | dipece_canais#1, manual_estudante#5, acolhe_ararangua#16, manual_estudante#2, prae_guia_pdf#13 |
| V13 | 1 | caped#3, acolhe_ararangua#21, acolhe_estudante#3, prae_guia_pdf#12, acolhe_ararangua#1 |
| V14 | 1 | caped#3, acolhe_ararangua#21, acolhe_estudante#3, prae_guia_pdf#12, prae_guia_pdf#6 |
| V15 | 1 | acolhe_urgencia#1, acolhe_estudante#1, acolhe_ararangua#4, caped#4, caped#3 |
| V16 | 1 | dipece_canais#1, caped#2, prae_guia_pdf#13, acolhe_ararangua#16, acolhe_ararangua#21 |
| V17 | 1 | acolhe_ararangua#16, prae_guia_pdf#13, dipece_canais#1, prae_guia_pdf#12, caped#1 |
| V18 | 1 | sig#1, acolhe_ararangua#21, prae_guia_pdf#13, acolhe_ararangua#1, acolhe_estudante#3 |
| V19 | 1 | acolhe_ararangua#21, caped#5, prae_guia_pdf#12, prae_guia_pdf#17, manual_estudante#11 |
| V20 | — | acolhe_estudante#3, acolhe_ararangua#21, acolhe_ararangua#1, caped#2, prae_guia_pdf#12 |
| V21 | 1 | prae_bolsa#1, prae_guia_pdf#12, prae_isencao_ru#1, acolhe_estudante#1, dipece_canais#1 |
| V22 | 1 | dipece_canais#1, acolhe_ararangua#21, acolhe_estudante#3, manual_estudante#6, acolhe_ararangua#16 |
| V23 | — | dipece_canais#1, prae_guia_pdf#13, acolhe_ararangua#16, caped#5, caped#1 |
| V24 | 1 | manual_estudante#5, manual_estudante#10, dipece_canais#1, prae_guia_pdf#13, acolhe_ararangua#16 |

**denso** — sem relevante no top-5: V18

| Consulta | 1º relevante | Devolvidos (top-5) |
|---|---|---|
| V01 | 1 | caped#1, acolhe_ararangua#16, acolhe_ararangua#21, manual_estudante#2, acolhe_estudante#2 |
| V02 | 2 | acolhe_estudante#3, acolhe_ararangua#21, acolhe_estudante#1, acolhe#1, acolhe_ararangua#16 |
| V03 | 1 | acolhe_ararangua#16, acolhe_ararangua#21, caped#1, dipece#1, acolhe_estudante#2 |
| V04 | 1 | caped#1, dipece#1, dipece_canais#1, acolhe_ararangua#16, acolhe_ararangua#11 |
| V05 | 1 | prae_bolsa#1, acolhe_ararangua#11, acolhe_ararangua#17, acolhe_estudante#1, caped#5 |
| V06 | 1 | prae_bolsa#1, acolhe_ararangua#21, prae_guia_pdf#12, acolhe_ararangua#17, prae_guia_pdf#13 |
| V07 | 1 | prae_isencao_ru#1, prae_bolsa#1, acolhe_ararangua#17, acolhe_ararangua#11, acolhe_estudante#1 |
| V08 | 1 | dipece_canais#1, acolhe_ararangua#16, caped#1, prae_guia_pdf#12, acolhe_ararangua#21 |
| V09 | 3 | caped#1, acolhe_ararangua#16, manual_estudante#8, dipece_canais#1, manual_estudante#6 |
| V10 | 1 | manual_estudante#6, manual_estudante#4, acolhe_ararangua#21, acolhe_ararangua#16, dipece_canais#1 |
| V11 | 1 | manual_estudante#5, manual_estudante#6, acolhe_ararangua#16, caped#1, acolhe_estudante#2 |
| V12 | 1 | manual_estudante#5, manual_estudante#1, caped#5, acolhe_ararangua#16, dipece#1 |
| V13 | 1 | acolhe_ararangua#21, caped#3, dipece_canais#1, acolhe_estudante#3, acolhe#1 |
| V14 | 3 | acolhe_estudante#1, acolhe_estudante#3, acolhe_ararangua#21, caped#3, acolhe#1 |
| V15 | 1 | acolhe_urgencia#1, acolhe_ararangua#4, acolhe_ararangua#1, caped#2, acolhe_estudante#1 |
| V16 | 2 | acolhe_ararangua#16, caped#2, acolhe_ararangua#21, dipece_canais#1, dipece#1 |
| V17 | 1 | prae_guia_pdf#13, caped#1, dipece#1, acolhe_ararangua#16, acolhe_ararangua#21 |
| V18 | — | acolhe_ararangua#21, prae_guia_pdf#13, dipece#1, caped#6, prae_guia_pdf#18 |
| V19 | 1 | acolhe_ararangua#16, caped#1, dipece_canais#1, dipece#1, acolhe_ararangua#21 |
| V20 | 1 | acolhe_ararangua#14, acolhe_estudante#3, prae_guia_pdf#18, acolhe_estudante#1, prae_guia_pdf#17 |
| V21 | 1 | prae_bolsa#1, prae_isencao_ru#1, acolhe_ararangua#21, dipece_canais#1, acolhe_ararangua#17 |
| V22 | 2 | acolhe_estudante#3, acolhe_ararangua#21, acolhe_estudante#1, acolhe_ararangua#16, acolhe#1 |
| V23 | 1 | manual_estudante#6, caped#1, acolhe_ararangua#16, caped#5, manual_estudante#2 |
| V24 | 2 | dipece#1, manual_estudante#5, acolhe_ararangua#16, manual_estudante#1, caped#1 |

## 5. Armadilhas (resposta correta em Florianópolis ou outro campus)

`primário` = top-3 do índice primário; `tudo` = top-3 do índice completo (ablação). «Fora do índice no primário» tem de ser 0.

**bm25**

| Consulta | Primário (top-3: chunk, abrangência) | Fora do índice no primário | Tudo (top-3) | Chunk fora do índice e relevante no top-3 de «tudo» |
|---|---|---|---|---|
| T01 | prae_guia_pdf#12 (ufsc-geral); acolhe_ararangua#21 (araranguá); caped#2 (araranguá) | 0 | prae_psicologia#1 (florianópolis); prae_atend_indiv#1 (florianópolis); prae_guia_pdf#12 (ufsc-geral) | sim |
| T02 | acolhe_estudante#1 (ufsc-geral); caped#4 (nacional); acolhe_ararangua#8 (araranguá) | 0 | acolhe_estudante#1 (ufsc-geral); acolhe_urgencia#4 (florianópolis); prae_guia_pdf#20 (florianópolis) | sim |
| T03 | prae_isencao_ru#1 (ufsc-geral); prae_guia_pdf#12 (ufsc-geral); prae_bolsa#1 (ufsc-geral) | 0 | prae_guia_pdf#12 (ufsc-geral); prae_isencao_ru#1 (ufsc-geral); prae_bolsa#1 (ufsc-geral) | não |
| T04 | acolhe_estudante#3 (ufsc-geral); acolhe_ararangua#21 (araranguá); acolhe_ararangua#1 (araranguá) | 0 | acolhe_urgencia#8 (outro-campus); acolhe_urgencia#9 (outro-campus); acolhe_estudante#3 (ufsc-geral) | sim |
| T05 | dipece_canais#1 (araranguá); acolhe_ararangua#24 (araranguá); prae_guia_pdf#13 (ufsc-geral) | 0 | dipece_canais#1 (araranguá); prae_guia_pdf#11 (florianópolis); acolhe_ararangua#24 (araranguá) | sim |

**denso**

| Consulta | Primário (top-3: chunk, abrangência) | Fora do índice no primário | Tudo (top-3) | Chunk fora do índice e relevante no top-3 de «tudo» |
|---|---|---|---|---|
| T01 | acolhe_ararangua#21 (araranguá); prae_guia_pdf#12 (ufsc-geral); caped#2 (araranguá) | 0 | prae_atend_indiv#1 (florianópolis); prae_psicologia#1 (florianópolis); acolhe_ararangua#21 (araranguá) | sim |
| T02 | acolhe_ararangua#10 (araranguá); acolhe_urgencia#1 (araranguá); acolhe_ararangua#8 (araranguá) | 0 | acolhe_urgencia#4 (florianópolis); prae_guia_pdf#20 (florianópolis); acolhe_ararangua#10 (araranguá) | sim |
| T03 | acolhe_ararangua#21 (araranguá); prae_isencao_ru#1 (ufsc-geral); acolhe_ararangua#30 (araranguá) | 0 | prae_guia_pdf#8 (florianópolis); acolhe_ararangua#22 (florianópolis); acolhe_ararangua#21 (araranguá) | sim |
| T04 | acolhe_urgencia#1 (araranguá); acolhe_ararangua#21 (araranguá); prae_guia_pdf#12 (ufsc-geral) | 0 | acolhe_urgencia#8 (outro-campus); acolhe_urgencia#9 (outro-campus); acolhe_ararangua#21 (araranguá) | sim |
| T05 | caped#5 (araranguá); acolhe_ararangua#16 (araranguá); caped#1 (araranguá) | 0 | prae_guia_pdf#10 (florianópolis); prae_guia_pdf#9 (florianópolis); caped#5 (araranguá) | sim |

