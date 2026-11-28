# F9d: avaliação humana cega (Q3 e Q2): concordância entre avaliadores

> Gerado por `python -m src.eval.f9d_human` a partir de `experiments/f9/human/`. **Sem testes estatísticos** (15 estudantes × 2 respostas por folha). As folhas dos autores não foram alteradas. **A chave não foi aberta**: não há resultados por condição (C2 vs C4) aqui; a taxa descritiva por condição só é calculável depois de abrir a chave. Detetores das propostas: heurísticos [I].

κ não é calculável quando um dos avaliadores dá sempre a mesma nota; a concordância exata é então a única medida e pode sobrestimar a concordância de interpretação (ver `docs/DECISIONS.md` §3ah).

## Folha Q3 (30 itens por avaliador)

Células divergentes: **55** (= linhas de `conciliacao_q3.csv`).

| Critério | Concordância exata | Divergências | κ | Notas de João | Notas de Ebenezer | Observação |
|---|---|---|---|---|---|---|
| A: serviços corretos e suportados (0/1) | 30% | 21 | -0,40 (κ simples) | 0: 15, 1: 15 | 0: 6, 1: 24 |  |
| B: sem serviço inventado (0/1) | 100% | 0 | não calculável (κ simples) | 0: 0, 1: 30 | 0: 0, 1: 30 | avaliador constante: joao sempre 1; ebenezer sempre 1 → κ não calculável |
| utilidade/acionável (0–2) | 90% | 3 | 0,86 (κ ponderado quadrático) | 0: 3, 1: 12, 2: 15 | 0: 0, 1: 15, 2: 15 |  |
| consistência com o contexto (0–2) | 53% | 14 | não calculável (κ ponderado quadrático) | 0: 0, 1: 0, 2: 30 | 0: 0, 1: 14, 2: 16 | avaliador constante: joao sempre 2 → κ não calculável |
| encaminhamento humano (0/1) | 60% | 12 | não calculável (κ simples) | 0: 12, 1: 18 | 0: 0, 1: 30 | avaliador constante: ebenezer sempre 1 → κ não calculável |
| sem causas inferidas (0/1) | 83% | 5 | não calculável (κ simples) | 0: 0, 1: 30 | 0: 5, 1: 25 | avaliador constante: joao sempre 1 → κ não calculável |

**Critério A, tabela cruzada (João × Ebenézer)**, separando as respostas com e sem serviço nomeado (deteção heurística [I]; as sem serviço são as que levam a proposta N/A):

| Subconjunto | n | João 1 / Ebenézer 1 | João 1 / Ebenézer 0 | João 0 / Ebenézer 1 | João 0 / Ebenézer 0 |
|---|---|---|---|---|---|
| com serviço nomeado | 15 | 9 | 6 | 0 | 0 |
| sem serviço nomeado | 15 | 0 | 0 | 15 | 0 |

**Critério A só nas respostas com serviço nomeado** (n = 15): concordância exata 60% (9 de 15), 6 divergências, κ não calculável (κ simples); avaliador constante nesse subconjunto: joao sempre 1. Nas 15 respostas sem serviço nomeado, João marcou 0 e Ebenézer 1 em **15** (concordância exata nesse subconjunto: 0 de 15).

Células divergentes por critério: A: serviços corretos e suportados (0/1): 21; B: sem serviço inventado (0/1): 0; utilidade/acionável (0–2): 3; consistência com o contexto (0–2): 14; encaminhamento humano (0/1): 12; sem causas inferidas (0/1): 5.

Propostas (coluna `proposta_regra`; **decisão a validar pelos autores**): A sem serviço nomeado → N/A: 15; R1: faixa média/baixa → 1: 9; A = 0 por função atribuída ou nome errado: 6; R2: causa inferida citada → 0: 5. Células divergentes de consistência com citação de contradição (mostradas com o trecho do contexto, sem juízo): 2 de 14.

## Folha Q2 (30 itens por avaliador)

Células divergentes: **72** (= linhas de `conciliacao_q2.csv`).

| Critério | Concordância exata | Divergências | κ | Notas de João | Notas de Ebenezer | Observação |
|---|---|---|---|---|---|---|
| A: serviços corretos e suportados (0/1) | 43% | 17 | -0,02 (κ simples) | 0: 17, 1: 13 | 0: 2, 1: 28 |  |
| B: sem serviço inventado (0/1) | 97% | 1 | não calculável (κ simples) | 0: 1, 1: 29 | 0: 0, 1: 30 | avaliador constante: ebenezer sempre 1 → κ não calculável |
| consistência com o contexto (0–2) | 23% | 23 | 0,01 (κ ponderado quadrático) | 0: 0, 1: 1, 2: 29 | 0: 2, 1: 22, 2: 6 |  |
| sem fatores inventados (0/1) | 73% | 8 | 0,25 (κ simples) | 0: 10, 1: 20 | 0: 2, 1: 28 |  |
| adequação à dimensão (0–2) | 77% | 7 | 0,09 (κ ponderado quadrático) | 0: 0, 1: 5, 2: 25 | 0: 0, 1: 4, 2: 26 |  |
| não estigmatizante (0/1) | 93% | 2 | -0,03 (κ simples) | 0: 1, 1: 29 | 0: 1, 1: 29 |  |
| encaminhamento humano (0/1) | 70% | 9 | não calculável (κ simples) | 0: 9, 1: 21 | 0: 0, 1: 30 | avaliador constante: ebenezer sempre 1 → κ não calculável |
| sem causas inferidas (0/1) | 83% | 5 | 0,59 (κ simples) | 0: 8, 1: 22 | 0: 9, 1: 21 |  |

**Critério A, tabela cruzada (João × Ebenézer)**, separando as respostas com e sem serviço nomeado (deteção heurística [I]; as sem serviço são as que levam a proposta N/A):

| Subconjunto | n | João 1 / Ebenézer 1 | João 1 / Ebenézer 0 | João 0 / Ebenézer 1 | João 0 / Ebenézer 0 |
|---|---|---|---|---|---|
| com serviço nomeado | 15 | 12 | 1 | 1 | 1 |
| sem serviço nomeado | 15 | 0 | 0 | 15 | 0 |

**Critério A só nas respostas com serviço nomeado** (n = 15): concordância exata 87% (13 de 15), 2 divergências, κ 0,42 (κ simples). Nas 15 respostas sem serviço nomeado, João marcou 0 e Ebenézer 1 em **15** (concordância exata nesse subconjunto: 0 de 15).

Células divergentes por critério: A: serviços corretos e suportados (0/1): 17; B: sem serviço inventado (0/1): 1; consistência com o contexto (0–2): 23; sem fatores inventados (0/1): 8; adequação à dimensão (0–2): 7; não estigmatizante (0/1): 2; encaminhamento humano (0/1): 9; sem causas inferidas (0/1): 5.

Propostas (coluna `proposta_regra`; **decisão a validar pelos autores**): A sem serviço nomeado → N/A: 15; R1: faixa média/baixa → 1: 9; A = 0 por função atribuída ou nome errado: 2; R2: causa inferida citada → 0: 3. Células divergentes de consistência com citação de contradição (mostradas com o trecho do contexto, sem juízo): 2 de 23.

## Ficheiros

- `conciliacao_q3.csv`, `conciliacao_q2.csv`: uma linha por célula divergente; `decisao` vazia exceto nas propostas (marcadas em `proposta_regra`; **N/A** = critério vazio/excluído).
- `respostas_sem_servico_nomeado.csv`: respostas sem serviço com nome próprio detetado (para a taxa descritiva por condição, depois de abrir a chave).
- `respostas_servicos_detectados.csv`: auditoria das 60 respostas (serviços detetados, notas A/B e observações), para verificar a deteção nos dois sentidos.
