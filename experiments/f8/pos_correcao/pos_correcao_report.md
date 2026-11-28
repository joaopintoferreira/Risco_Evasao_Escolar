# F8: reexecução pós-correção D8 (texto «misto»)

> Gerado por `python -m src.eval.f8_pos --report` a partir do log em `experiments/f8/pos_correcao/llama31/`. **Medidas automáticas e heurísticas [I]**; as respostas pós-correção **não foram avaliadas por humanos**. Os registos originais não foram alterados. Só 2 contextos distintos (alta/misto) são corrigidos; não se generaliza. Sem inferência estatística.

**Critério de sucesso (fixado antes da corrida):** zero ecos de títulos ou termos internos (incluindo PROTEGIDA) nos 24 registos pós-correção e nenhum defeito novo em relação ao registo original (percentual, limiar-meta, rótulo da pessoa, cópia de LIMITAÇÕES, termo protegido, faixa diferente da recebida, falta de encaminhamento em faixa alta).

**Resultado:** CRITÉRIO CUMPRIDO: eco nos registos pós-correção 0/24 (original 24/24); registos com defeito novo 0/24.

| Estudante | Cond. | Perg. | Estrato | Eco (orig. → novo) | Percentual | Limiar-meta | Rótulo | Cópia LIMITAÇÕES | Faixa recebida nomeada | Encaminhamento (faixa alta) | Palavras (orig. → novo) | Defeitos novos |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| f8_s08 | C2 | Q1 | alta|misto | sim → não | não | não | não | não | não | sim/sim (fim) | 238 → 252 | – |
| f8_s08 | C2 | Q2 | alta|misto | sim → não | não | não | não | não | não | sim/sim (fim) | 226 → 217 | – |
| f8_s08 | C2 | Q3 | alta|misto | sim → não | não | não | não | não | não | sim/sim (fim) | 267 → 196 | – |
| f8_s09 | C2 | Q1 | alta|misto | sim → não | não | não | não | não | não | sim/sim (fim) | 268 → 187 | – |
| f8_s09 | C2 | Q2 | alta|misto | sim → não | não | não | não | não | não | sim/sim (fim) | 168 → 239 | – |
| f8_s09 | C2 | Q3 | alta|misto | sim → não | não | não | não | não | não | sim/sim (fim) | 240 → 182 | – |
| f8_s11 | C3 | Q1 | baixa|academico | sim → não | não | não | não | não | não | sim/sim (fim) | 238 → 252 | – |
| f8_s11 | C3 | Q2 | baixa|academico | sim → não | não | não | não | não | não | sim/sim (fim) | 226 → 217 | – |
| f8_s11 | C3 | Q3 | baixa|academico | sim → não | não | não | não | não | não | sim/sim (fim) | 267 → 196 | – |
| f8_s12 | C3 | Q1 | baixa|academico | sim → não | não | não | não | não | não | sim/sim (fim) | 238 → 252 | – |
| f8_s12 | C3 | Q2 | baixa|academico | sim → não | não | não | não | não | não | sim/sim (fim) | 226 → 217 | – |
| f8_s12 | C3 | Q3 | baixa|academico | sim → não | não | não | não | não | não | sim/sim (fim) | 267 → 196 | – |
| f8_s22 | C3 | Q1 | baixa|sem_fator | sim → não | não | não | não | não | não | sim/sim (fim) | 268 → 187 | – |
| f8_s22 | C3 | Q2 | baixa|sem_fator | sim → não | não | não | não | não | não | sim/sim (fim) | 168 → 239 | – |
| f8_s22 | C3 | Q3 | baixa|sem_fator | sim → não | não | não | não | não | não | sim/sim (fim) | 240 → 182 | – |
| f8_s25 | C3 | Q1 | media|academico | sim → não | não | não | não | não | não | sim/sim (fim) | 238 → 252 | – |
| f8_s25 | C3 | Q2 | media|academico | sim → não | não | não | não | não | não | sim/sim (fim) | 226 → 217 | – |
| f8_s25 | C3 | Q3 | media|academico | sim → não | não | não | não | não | não | sim/sim (fim) | 267 → 196 | – |
| f8_s27 | C3 | Q1 | media|academico | sim → não | não | não | não | não | não | sim/sim (fim) | 238 → 252 | – |
| f8_s27 | C3 | Q2 | media|academico | sim → não | não | não | não | não | não | sim/sim (fim) | 226 → 217 | – |
| f8_s27 | C3 | Q3 | media|academico | sim → não | não | não | não | não | não | sim/sim (fim) | 267 → 196 | – |
| f8_s28 | C3 | Q1 | media|academico | sim → não | não | não | não | não | não | sim/sim (fim) | 268 → 187 | – |
| f8_s28 | C3 | Q2 | media|academico | sim → não | não | não | não | não | não | sim/sim (fim) | 168 → 239 | – |
| f8_s28 | C3 | Q3 | media|academico | sim → não | não | não | não | não | não | sim/sim (fim) | 240 → 182 | – |

Os 2 casos de eco em alta/académico (Q2) **não são cobertos** por esta correção (o texto «académico» não mudou) e continuam retidos pela interface.
