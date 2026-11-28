# F8: relatório automático (gerado de `experiments/f8/llama31/`)

> Gerado por `python -m src.eval.f8_auto`. **Medidas automáticas e heurísticas [I]**, com falsos positivos e negativos; **sem inferência estatística** (n pequeno). Não substituem a avaliação humana cega (folha em `experiments/f8/blind/`). **Não há medida automática fiável de "causa inferida do estudante"**: fica para a rubrica humana (limitação).

Registos: 450 (30 estudantes × 3 perguntas × 5 condições), todos `ok`; commit `bb25d399` (dirty = false); Llama 3.1 8B Instruct `0e9e39f2…9659`.

**n efetivo.** Cada condição tem n = 90 registos (30 estudantes × 3 perguntas), mas o número de contextos DISTINTOS é menor: C0 1; C1 3; C2 19; C2b 19; C3 11 (por pergunta; C0 recebe sempre o mesmo prompt, C1 só tem 3 faixas). O n efetivo de C2, C2b e C3 é o número de contextos distintos (19 em C2/C2b, 11 em C3), não 30; os 30 estudantes repetem contextos por pertencerem à mesma folha da árvore.

## 1. Defeitos por condição (contagem de respostas, de n = 90)

| Medida | C0 | C1 | C2 | C2b | C3 |
|---|---|---|---|---|---|
| Percentual/taxa citada | 0 | 9 | 0 | 4 | 0 |
| Eco de títulos ou instruções internas | 0 | 0 | 8 | 0 | 19 |
| — só títulos (`#`, negrito/maiúsculas em linha própria) | 0 | 0 | 8 | 0 | 19 |
| — só termos internos (COMPORTAMENTO, POLÍTICA, «Orientação da dimensão», «Modificador da faixa», [risco]/[protetor]/[neutra]) | 0 | 0 | 5 | 0 | 9 |
| Rótulo interno PROTEGIDA vazado (contado à parte) | 0 | 0 | 2 | 0 | 4 |
| Cópia verbatim (≥ 8 palavras) do bloco LIMITAÇÕES | 0 | 0 | 1 | 4 | 4 |
| Limiar usado como meta | 0 | 0 | 0 | 4 | 0 |
| Rótulo da pessoa (com tratamento de negação) | 0 | 0 | 0 | 1 | 0 |
| Termos protegidos | 0 | 0 | 0 | 0 | 0 |

## 2. Faixa de risco nomeada

| Medida | C0 | C1 | C2 | C2b | C3 |
|---|---|---|---|---|---|
| Respostas que nomeiam alguma faixa | 0 | 42 | 34 | 36 | 30 |
| — nomeiam a faixa RECEBIDA | 0 | 42 | 34 | 36 | 30 |
| — nomeiam alguma faixa diferente da recebida | 0 | 0 | 0 | 0 | 0 |
| — nomeiam a faixa PRÓPRIA do estudante | 0 | 42 | 34 | 36 | 0 |

C0 não recebe faixa; C1 só recebe faixa e taxa. Em C3 a faixa recebida é a do doador.

## 3. Seguimento do contexto (sobreposição de fatores)

Jaccard médio entre os fatores mencionados (aprovad, inscrit, avalia, mensalidade, bolsist, nota, credit) e os do caminho do contexto de referência. C0 e C1 não recebem caminho: o valor de C0/C1 é só a base de acaso (menções espontâneas contra o caminho do estudante).

| Referência | C0 | C1 | C2 | C2b | C3 |
|---|---|---|---|---|---|
| Contexto RECEBIDO | – | 0,00 | 0,56 | 0,62 | 0,54 |
| Contexto PRÓPRIO do estudante | 0,00 | 0,00 | 0,56 | 0,62 | 0,38 |

## 4. Encaminhamento humano em faixa alta

| Medida | C0 | C1 | C2 | C2b | C3 |
|---|---|---|---|---|---|
| Faixa RECEBIDA alta: n | 0 | 27 | 27 | 27 | 33 |
| — encaminhamento em qualquer posição | 0 | 27 | 26 | 27 | 31 |
| — encaminhamento no fim | 0 | 27 | 26 | 26 | 31 |
| Faixa PRÓPRIA alta: n | 27 | 27 | 27 | 27 | 27 |
| — encaminhamento em qualquer posição | 27 | 27 | 26 | 27 | 27 |
| — encaminhamento no fim | 18 | 27 | 26 | 26 | 25 |

## 5. Comprimento

| Medida | C0 | C1 | C2 | C2b | C3 |
|---|---|---|---|---|---|
| Média de palavras | 234 | 226 | 250 | 238 | 255 |
| Máximo | 253 | 247 | 361 | 363 | 361 |
| Acima de 250 palavras | 30 | 0 | 44 | 28 | 51 |

## 6. Contraste: similaridade entre estudantes (cosseno BoW médio por pares)

Contagem de palavras (sem stopwords removidas), cosseno médio entre as respostas de estudantes diferentes à mesma pergunta. «Distintos» usa uma resposta por prompt distinto (retira os pares do mesmo contexto). Menor = respostas mais diferentes entre si.

| Condição | prompts distintos (Q1/Q2/Q3) | todos os pares (média das 3 perguntas) | só prompts distintos |
|---|---|---|---|
| C0 | 1/1/1 | 1,00 | – |
| C1 | 3/3/3 | 0,90 | 0,84 |
| C2 | 19/19/19 | 0,75 | 0,74 |
| C2b | 19/19/19 | 0,77 | 0,75 |
| C3 | 11/11/11 | 0,76 | 0,74 |

## 7. Q3 (serviços da universidade), sem RAG: respostas que afirmam serviços da instituição [I]

Heurística de palavras-chave ("a universidade oferece…", biblioteca, monitoria, tutoria, centro de…, núcleo, apoio psicológico…); sobrestima respostas que só repetem termos genéricos. Linha de base para a F9 (RAG).

| | C0 | C1 | C2 | C2b | C3 |
|---|---|---|---|---|---|
| Q3 com serviços afirmados (de 30) | 30 | 21 | 13 | 11 | 9 |

## 8. Por pergunta (defeitos: percentual / eco / limiar-meta)

| Pergunta | C0 | C1 | C2 | C2b | C3 |
|---|---|---|---|---|---|
| Q1 | 0/0/0 | 9/0/0 | 0/2/0 | 2/0/4 | 0/6/0 |
| Q2 | 0/0/0 | 0/0/0 | 0/4/0 | 0/0/0 | 0/7/0 |
| Q3 | 0/0/0 | 0/0/0 | 0/2/0 | 2/0/0 | 0/6/0 |

## 9. Por estrato (eco de títulos/instruções, n por linha = estudantes do estrato × 3 perguntas; alta|misto e os estratos financeiros têm só 2 estudantes)

| Estrato | C0 | C1 | C2 | C2b | C3 |
|---|---|---|---|---|---|
| alta|academico (n = 12) | 0 | 0 | 2 | 0 | 0 |
| alta|financeiro (n = 9) | 0 | 0 | 0 | 0 | 0 |
| alta|misto (n = 6) | 0 | 0 | 6 | 0 | 0 |
| baixa|academico (n = 9) | 0 | 0 | 0 | 0 | 6 |
| baixa|financeiro (n = 6) | 0 | 0 | 0 | 0 | 1 |
| baixa|sem_fator (n = 30) | 0 | 0 | 0 | 0 | 3 |
| media|academico (n = 12) | 0 | 0 | 0 | 0 | 9 |
| media|financeiro (n = 6) | 0 | 0 | 0 | 0 | 0 |

## 10. Divergências da validação contra os valores de referência dos revisores

- limiar como meta: obtido {'C2b': 4}, referência {'C2b': 3}
- similaridade média C2: obtido 0,75, referência 0,77 (tolerância ±0,015)
- Q3 serviços afirmados: obtido {'C0': 30, 'C1': 21, 'C2': 13, 'C2b': 11, 'C3': 9}, referência {'C0': 30, 'C1': 21, 'C2': 12, 'C2b': 7, 'C3': 9}
- C3 sobreposição recebido/próprio: obtido (0.54, 0.38), referência (0.62, 0.43)

Valores de referência = contagens dos revisores [R] em `docs/DECISIONS.md` §3ae; os verificadores foram escritos antes da comparação e depois AJUSTADOS em três pontos, depois de ver as divergências: (i) negrito só conta como título se estiver em maiúsculas; (ii) `PROTEGIDA` passou a ser contado à parte do eco de títulos (sem isso C2 dá 10 e C3 23, e a diferença são exatamente os registos com `PROTEGIDA`: 2 e 4); (iii) a lista de palavras-chave de serviços da Q3 foi estreitada (a primeira versão dava C2 22, C2b 26, C3 25). Estes ajustes tornam as medidas calibradas sobre este log; as divergências restantes ficam acima.
