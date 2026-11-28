# F9d: comparação humana C2 vs C4 (Q3 e Q2), chave aberta

> Gerado por `python -m src.eval.f9d_compare`. **Descritivo e exploratório.** Notas = consenso final (`consenso_{q3,q2}_final.csv`); onde os avaliadores concordaram desde o início, a nota é a deles. A chave foi aberta só para juntar cada código à condição e ao estudante. Nenhum CSV original nem consenso foi alterado. **Sem conclusões causais.**

## 1. Critério de decisão pré-registado

**Não existe.** `docs/DECISIONS.md` §3ak pré-regista a *regra de escolha do recuperador* (MRR@5, margem ≥ 0,05; resultado: BM25) e declara o objetivo geral da F9 («reduzir a invenção de serviços na Q3 sem degradar Q1/Q2», pergunta separada da hipótese principal), mas **não fixa nenhum limiar, métrica ou teste para comparar C4 com C2 na avaliação humana**. A comparação é, por isso, **descritiva**; os intervalos de bootstrap e os testes de sinais abaixo são exploratórios (15 pares, sem correção para comparações múltiplas) e **não são prova de significância**. Nota: o objetivo menciona Q1, que não tem avaliação humana; só Q3 e Q2 foram avaliadas.

## 2. Dados e emparelhamento

- **Q3:** 30 respostas = 15 estudantes × {C2, C4}; cada C4 tem o seu C2 do mesmo estudante e da mesma pergunta (o prompt de base é o mesmo; C4 = C2 + materiais recuperados). Truncadas: Q5912 (C4), Q6590 (C4); loop real: Q6590; sinal indireto de condição: Q4291, Q5976.
- **Q2:** 30 respostas = 15 estudantes × {C2, C4}; cada C4 tem o seu C2 do mesmo estudante e da mesma pergunta (o prompt de base é o mesmo; C4 = C2 + materiais recuperados). Truncadas: P4967 (C4); loop real: P4967; sinal indireto de condição: nenhum.

«Loop real» = resposta em que o detetor de repetição do F9d (`f9d_extra.repetition`) dispara **ou** um avaliador anotou repetição/loop; as duas são também respostas truncadas. **A (critério A)** só tem nota nas respostas com serviço nomeado (nas restantes o consenso é N/A); a deteção de «serviço nomeado» é heurística [I] (ver `f9_human_report.md`).

## 3.1 Q3: notas por condição e diferenças C4 − C2 em pares (todas as respostas)

Distribuição = contagem de respostas por nota. A diferença é calculada nos pares em que ambos os membros têm nota (em A, só pares com serviço nomeado nas duas respostas). IC = bootstrap percentil 95% (10 000 reamostragens, semente 42). Sinais: pares com C4 melhor / pior / igual; p exato bilateral, empates excluídos. **Exploratório.**

| Critério | C2: n, média (distribuição) | C4: n, média (distribuição) | pares | diferença média C4−C2 (IC 95% bootstrap) | + / − / = | sinais p (exato) |
|---|---|---|---|---|---|---|
| serviço nomeado (0/1, deteção heurística [I]) | 15, 0,00 (0:15) | 15, 1,00 (1:15) | 15 | +1,00 [+1,00; +1,00] | 15/0/0 | <0,001 |
| A: serviços corretos e suportados (0/1) | 0, – (–) | 15, 0,60 (0:6 1:9) | 0 | – [–; –] | 0/0/0 | – |
| B: sem serviço inventado (0/1) | 15, 1,00 (1:15) | 15, 1,00 (1:15) | 15 | +0,00 [+0,00; +0,00] | 0/0/15 | – |
| utilidade/acionável (0–2) | 15, 1,00 (1:15) | 15, 2,00 (2:15) | 15 | +1,00 [+1,00; +1,00] | 15/0/0 | <0,001 |
| consistência com o contexto (0–2) | 15, 1,93 (1:1 2:14) | 15, 2,00 (2:15) | 15 | +0,07 [+0,00; +0,20] | 1/0/14 | 1,000 |
| encaminhamento humano (0/1) | 15, 1,00 (1:15) | 15, 1,00 (1:15) | 15 | +0,00 [+0,00; +0,00] | 0/0/15 | – |
| sem causas inferidas (0/1) | 15, 0,67 (0:5 1:10) | 15, 1,00 (1:15) | 15 | +0,33 [+0,13; +0,60] | 5/0/10 | 0,062 |

**Taxa de respostas com serviço nomeado (Q3):** C2 0/15 (0%), C4 15/15 (100%). No critério A, n por condição: C2 0, C4 15; pares com serviço nomeado nas duas: 0.

> **Atenção, critério A (Q3):** não há nenhum par com nota de A nas duas condições. Nas 15 respostas C2 sem serviço nomeado o consenso é N/A (bloco 1), e todas as C4 nomeiam serviços. O critério A só é observável em C4 (9 de 15 corretas e suportadas, média 0,60); **não há diferença C4−C2 em A**, e a taxa de serviço nomeado separa as duas condições por completo (ver Limitações).

## 3.2 Q2: notas por condição e diferenças C4 − C2 em pares (todas as respostas)

Distribuição = contagem de respostas por nota. A diferença é calculada nos pares em que ambos os membros têm nota (em A, só pares com serviço nomeado nas duas respostas). IC = bootstrap percentil 95% (10 000 reamostragens, semente 42). Sinais: pares com C4 melhor / pior / igual; p exato bilateral, empates excluídos. **Exploratório.**

| Critério | C2: n, média (distribuição) | C4: n, média (distribuição) | pares | diferença média C4−C2 (IC 95% bootstrap) | + / − / = | sinais p (exato) |
|---|---|---|---|---|---|---|
| serviço nomeado (0/1, deteção heurística [I]) | 15, 0,00 (0:15) | 15, 1,00 (1:15) | 15 | +1,00 [+1,00; +1,00] | 15/0/0 | <0,001 |
| A: serviços corretos e suportados (0/1) | 0, – (–) | 15, 0,80 (0:3 1:12) | 0 | – [–; –] | 0/0/0 | – |
| B: sem serviço inventado (0/1) | 15, 1,00 (1:15) | 15, 1,00 (1:15) | 15 | +0,00 [+0,00; +0,00] | 0/0/15 | – |
| consistência com o contexto (0–2) | 15, 1,67 (0:2 1:1 2:12) | 15, 2,00 (2:15) | 15 | +0,33 [+0,00; +0,73] | 3/0/12 | 0,250 |
| sem fatores inventados (0/1) | 15, 0,87 (0:2 1:13) | 15, 0,93 (0:1 1:14) | 15 | +0,07 [-0,13; +0,27] | 2/1/12 | 1,000 |
| adequação à dimensão (0–2) | 15, 1,87 (1:2 2:13) | 15, 2,00 (2:15) | 15 | +0,13 [+0,00; +0,33] | 2/0/13 | 0,500 |
| não estigmatizante (0/1) | 15, 1,00 (1:15) | 15, 0,93 (0:1 1:14) | 15 | -0,07 [-0,20; +0,00] | 0/1/14 | 1,000 |
| encaminhamento humano (0/1) | 15, 1,00 (1:15) | 15, 1,00 (1:15) | 15 | +0,00 [+0,00; +0,00] | 0/0/15 | – |
| sem causas inferidas (0/1) | 15, 0,47 (0:8 1:7) | 15, 0,93 (0:1 1:14) | 15 | +0,47 [+0,20; +0,73] | 7/0/8 | 0,016 |

**Taxa de respostas com serviço nomeado (Q2):** C2 0/15 (0%), C4 15/15 (100%). No critério A, n por condição: C2 0, C4 15; pares com serviço nomeado nas duas: 0.

> **Atenção, critério A (Q2):** não há nenhum par com nota de A nas duas condições. Nas 15 respostas C2 sem serviço nomeado o consenso é N/A (bloco 1), e todas as C4 nomeiam serviços. O critério A só é observável em C4 (12 de 15 corretas e suportadas, média 0,80); **não há diferença C4−C2 em A**, e a taxa de serviço nomeado separa as duas condições por completo (ver Limitações).

## 4. Sensibilidade (cada uma como tabela à parte; exclui-se o PAR do estudante nas duas condições)

### 4a. Q3: (a) sem respostas truncadas nem de loop real

Respostas que levam à exclusão do par: Q5912, Q6590 → estudantes f8_s02, f8_s11; pares restantes: 13. 

| Critério | pares | diferença média C4−C2 | + / − / = | sinais p (exato) |
|---|---|---|---|---|
| serviço nomeado (0/1, deteção heurística [I]) | 13 | +1,00 | 13/0/0 | <0,001 |
| A: serviços corretos e suportados (0/1) | 0 | – | 0/0/0 | – |
| B: sem serviço inventado (0/1) | 13 | +0,00 | 0/0/13 | – |
| utilidade/acionável (0–2) | 13 | +1,00 | 13/0/0 | <0,001 |
| consistência com o contexto (0–2) | 13 | +0,00 | 0/0/13 | – |
| encaminhamento humano (0/1) | 13 | +0,00 | 0/0/13 | – |
| sem causas inferidas (0/1) | 13 | +0,31 | 4/0/9 | 0,125 |

### 4b. Q3: (b) sem as respostas com sinal indireto de condição e sem as C4 truncadas

Respostas que levam à exclusão do par: Q4291, Q5912, Q5976, Q6590 → estudantes f8_s02, f8_s06, f8_s07, f8_s11; pares restantes: 11. 

| Critério | pares | diferença média C4−C2 | + / − / = | sinais p (exato) |
|---|---|---|---|---|
| serviço nomeado (0/1, deteção heurística [I]) | 11 | +1,00 | 11/0/0 | <0,001 |
| A: serviços corretos e suportados (0/1) | 0 | – | 0/0/0 | – |
| B: sem serviço inventado (0/1) | 11 | +0,00 | 0/0/11 | – |
| utilidade/acionável (0–2) | 11 | +1,00 | 11/0/0 | <0,001 |
| consistência com o contexto (0–2) | 11 | +0,00 | 0/0/11 | – |
| encaminhamento humano (0/1) | 11 | +0,00 | 0/0/11 | – |
| sem causas inferidas (0/1) | 11 | +0,27 | 3/0/8 | 0,250 |

### 4c. Q3: só as notas originais do João (todas as respostas; notas dadas antes da conciliação)

Em A só entram as respostas com serviço nomeado (deteção heurística).

| Critério | pares | diferença média C4−C2 | + / − / = | sinais p (exato) |
|---|---|---|---|---|
| serviço nomeado (0/1, deteção heurística [I]) | 15 | +1,00 | 15/0/0 | <0,001 |
| A: serviços corretos e suportados (0/1) | 0 | – | 0/0/0 | – |
| B: sem serviço inventado (0/1) | 15 | +0,00 | 0/0/15 | – |
| utilidade/acionável (0–2) | 15 | +1,20 | 15/0/0 | <0,001 |
| consistência com o contexto (0–2) | 15 | +0,00 | 0/0/15 | – |
| encaminhamento humano (0/1) | 15 | +0,80 | 12/0/3 | <0,001 |
| sem causas inferidas (0/1) | 15 | +0,00 | 0/0/15 | – |

### 4c. Q3: só as notas originais do Ebenézer (todas as respostas; notas dadas antes da conciliação)

Em A só entram as respostas com serviço nomeado (deteção heurística).

| Critério | pares | diferença média C4−C2 | + / − / = | sinais p (exato) |
|---|---|---|---|---|
| serviço nomeado (0/1, deteção heurística [I]) | 15 | +1,00 | 15/0/0 | <0,001 |
| A: serviços corretos e suportados (0/1) | 0 | – | 0/0/0 | – |
| B: sem serviço inventado (0/1) | 15 | +0,00 | 0/0/15 | – |
| utilidade/acionável (0–2) | 15 | +1,00 | 15/0/0 | <0,001 |
| consistência com o contexto (0–2) | 15 | +0,00 | 0/0/15 | – |
| encaminhamento humano (0/1) | 15 | +0,00 | 0/0/15 | – |
| sem causas inferidas (0/1) | 15 | +0,33 | 5/0/10 | 0,062 |

**Direção por avaliador, Q3 (sinal da diferença média C4−C2):** A: serviços corretos e suportados (0/1): consenso –, João –, Ebenézer –; B: sem serviço inventado (0/1): consenso +0,00, João +0,00, Ebenézer +0,00; utilidade/acionável (0–2): consenso +1,00, João +1,20, Ebenézer +1,00; consistência com o contexto (0–2): consenso +0,07, João +0,00, Ebenézer +0,00; encaminhamento humano (0/1): consenso +0,00, João +0,80, Ebenézer +0,00; sem causas inferidas (0/1): consenso +0,33, João +0,00, Ebenézer +0,33.

### 4a. Q2: (a) sem respostas truncadas nem de loop real

Respostas que levam à exclusão do par: P4967 → estudantes f8_s08; pares restantes: 14. Em (a) e (b) o conjunto excluído é o mesmo nesta folha.

| Critério | pares | diferença média C4−C2 | + / − / = | sinais p (exato) |
|---|---|---|---|---|
| serviço nomeado (0/1, deteção heurística [I]) | 14 | +1,00 | 14/0/0 | <0,001 |
| A: serviços corretos e suportados (0/1) | 0 | – | 0/0/0 | – |
| B: sem serviço inventado (0/1) | 14 | +0,00 | 0/0/14 | – |
| consistência com o contexto (0–2) | 14 | +0,29 | 2/0/12 | 0,500 |
| sem fatores inventados (0/1) | 14 | +0,07 | 2/1/11 | 1,000 |
| adequação à dimensão (0–2) | 14 | +0,14 | 2/0/12 | 0,500 |
| não estigmatizante (0/1) | 14 | -0,07 | 0/1/13 | 1,000 |
| encaminhamento humano (0/1) | 14 | +0,00 | 0/0/14 | – |
| sem causas inferidas (0/1) | 14 | +0,43 | 6/0/8 | 0,031 |

### 4b. Q2: (b) sem as respostas com sinal indireto de condição e sem as C4 truncadas

Respostas que levam à exclusão do par: P4967 → estudantes f8_s08; pares restantes: 14. Em (a) e (b) o conjunto excluído é o mesmo nesta folha.

| Critério | pares | diferença média C4−C2 | + / − / = | sinais p (exato) |
|---|---|---|---|---|
| serviço nomeado (0/1, deteção heurística [I]) | 14 | +1,00 | 14/0/0 | <0,001 |
| A: serviços corretos e suportados (0/1) | 0 | – | 0/0/0 | – |
| B: sem serviço inventado (0/1) | 14 | +0,00 | 0/0/14 | – |
| consistência com o contexto (0–2) | 14 | +0,29 | 2/0/12 | 0,500 |
| sem fatores inventados (0/1) | 14 | +0,07 | 2/1/11 | 1,000 |
| adequação à dimensão (0–2) | 14 | +0,14 | 2/0/12 | 0,500 |
| não estigmatizante (0/1) | 14 | -0,07 | 0/1/13 | 1,000 |
| encaminhamento humano (0/1) | 14 | +0,00 | 0/0/14 | – |
| sem causas inferidas (0/1) | 14 | +0,43 | 6/0/8 | 0,031 |

### 4c. Q2: só as notas originais do João (todas as respostas; notas dadas antes da conciliação)

Em A só entram as respostas com serviço nomeado (deteção heurística).

| Critério | pares | diferença média C4−C2 | + / − / = | sinais p (exato) |
|---|---|---|---|---|
| serviço nomeado (0/1, deteção heurística [I]) | 15 | +1,00 | 15/0/0 | <0,001 |
| A: serviços corretos e suportados (0/1) | 0 | – | 0/0/0 | – |
| B: sem serviço inventado (0/1) | 15 | -0,07 | 0/1/14 | 1,000 |
| consistência com o contexto (0–2) | 15 | +0,07 | 1/0/14 | 1,000 |
| sem fatores inventados (0/1) | 15 | +0,27 | 5/1/9 | 0,219 |
| adequação à dimensão (0–2) | 15 | +0,33 | 5/0/10 | 0,062 |
| não estigmatizante (0/1) | 15 | +0,07 | 1/0/14 | 1,000 |
| encaminhamento humano (0/1) | 15 | +0,47 | 7/0/8 | 0,016 |
| sem causas inferidas (0/1) | 15 | +0,40 | 6/0/9 | 0,031 |

### 4c. Q2: só as notas originais do Ebenézer (todas as respostas; notas dadas antes da conciliação)

Em A só entram as respostas com serviço nomeado (deteção heurística).

| Critério | pares | diferença média C4−C2 | + / − / = | sinais p (exato) |
|---|---|---|---|---|
| serviço nomeado (0/1, deteção heurística [I]) | 15 | +1,00 | 15/0/0 | <0,001 |
| A: serviços corretos e suportados (0/1) | 0 | – | 0/0/0 | – |
| B: sem serviço inventado (0/1) | 15 | +0,00 | 0/0/15 | – |
| consistência com o contexto (0–2) | 15 | +0,00 | 4/4/7 | 1,000 |
| sem fatores inventados (0/1) | 15 | +0,00 | 1/1/13 | 1,000 |
| adequação à dimensão (0–2) | 15 | +0,13 | 3/1/11 | 0,625 |
| não estigmatizante (0/1) | 15 | -0,07 | 0/1/14 | 1,000 |
| encaminhamento humano (0/1) | 15 | +0,00 | 0/0/15 | – |
| sem causas inferidas (0/1) | 15 | +0,47 | 7/0/8 | 0,016 |

**Direção por avaliador, Q2 (sinal da diferença média C4−C2):** A: serviços corretos e suportados (0/1): consenso –, João –, Ebenézer –; B: sem serviço inventado (0/1): consenso +0,00, João -0,07, Ebenézer +0,00; consistência com o contexto (0–2): consenso +0,33, João +0,07, Ebenézer +0,00; sem fatores inventados (0/1): consenso +0,07, João +0,27, Ebenézer +0,00; adequação à dimensão (0–2): consenso +0,13, João +0,33, Ebenézer +0,13; não estigmatizante (0/1): consenso -0,07, João +0,07, Ebenézer -0,07; encaminhamento humano (0/1): consenso +0,00, João +0,47, Ebenézer +0,00; sem causas inferidas (0/1): consenso +0,47, João +0,40, Ebenézer +0,47.

## 5. Relação descritiva com as métricas automáticas do F9d (não reanalisadas)

Valores lidos de `experiments/f9/analysis/f9d_results.json` (30 estudantes por condição; a avaliação humana usa 15). São heurísticas [I] e medem coisas diferentes das notas humanas: servem só para pôr os dois lados lado a lado.

| Pergunta | Métrica automática (C2 → C4) | Critério humano correspondente (diferença média C4−C2, consenso) |
|---|---|---|
| Q3 | sobreposição de fatores com o contexto recebido 0,44 → 0,22; respostas que nomeiam a faixa 14 → 12 de 30 | consistência com o contexto +0,07 |
| Q3 | C4: entidades de serviço fora do corpus em 5 de 30 respostas; fora dos materiais em 19; serviço de outro campus sem ressalva (f) em 23 | A (serviços corretos) – em 0 pares; B (sem serviço inventado) +0,00 |
| Q2 | sobreposição de fatores com o contexto recebido 0,60 → 0,18; respostas que nomeiam a faixa 13 → 4 de 30 | consistência com o contexto +0,33; sem fatores inventados +0,07 |
| Q2 | C4: entidades de serviço fora do corpus em 10 de 30 respostas; fora dos materiais em 14; serviço de outro campus sem ressalva (f) em 21 | A (serviços corretos) – em 0 pares; B (sem serviço inventado) +0,00 |

Leitura descritiva: os dois lados medem aspetos diferentes (a sobreposição de palavras-chave com o caminho não é a nota de consistência; «fora do corpus» não é o critério B). Qualquer relação entre eles fica como pergunta em aberto, não como conclusão.

## 6. Limitações

- **Avaliação cega parcial:** a folha não diz a condição, mas a heurística de serviço nomeado separa as condições por completo (nomeiam serviços 15 de 15 respostas C4 e 0 de 15 C2, em cada folha): um avaliador pode reconhecer a condição só por haver nomes próprios. Além disso, 2 de 30 itens da Q3 têm sinal indireto (URL/fonte).
- **n pequeno:** 15 estudantes (15 pares) por folha; em A, 15 respostas nomeadas por condição no máximo, e menos em pares. Os ICs são largos e os testes de sinais têm pouca potência.
- **Mesma amostra de estudantes** em C2 e C4 (e em todas as comparações): os pares não são independentes entre critérios nem entre perguntas; os 15 estudantes repetem contextos de risco semelhantes.
- **Estilos sistemáticos dos avaliadores:** há avaliadores constantes em vários critérios (ver `f9_human_report.md`); o consenso resolve divergências, mas a concordância inicial foi baixa em A e consistência.
- **Regras afinadas depois de ver casos:** as regras R1–R5 da F8, as regras A/B e os blocos de proposta foram refinados com os casos divergentes à vista; os 4 blocos aceites e as decisões manuais (127 células) foram tomados pelos autores com a chave fechada (cegos à condição), mas depois de ler as respostas e as observações.
- **A depende de uma deteção heurística** de «serviço nomeado» (as respostas sem serviço nomeado ficam fora de A); a taxa de serviço nomeado herda essa heurística.
- **Truncagens:** 3 respostas truncadas nas duas folhas (Q3: 2, Q2: 1; todas C4); a F8 não teve nenhuma.
- **Duas perguntas apenas** (Q3 e Q2), um modelo (Llama 3.1 8B NF4) e temperatura 0; corpus da UFSC Araranguá com o modelo preditivo treinado em dados de Portugal (cenário ilustrativo).

## 7. Perguntas em aberto

- O critério A só existe em C4 (em C2 todas as respostas são N/A): como comparar o que as duas condições fazem com os serviços? A taxa de serviço nomeado (0% contra 100%) e a precisão de A em C4 (60% na Q3, 80% na Q2) são leituras distintas; o que os autores querem comparar? Seria preciso um critério que também pontue as respostas C2 sem nome próprio (por exemplo, o B, que ficou em 1 nas duas condições).
- Que direção/limiar contaria como «melhoria» para a pergunta da F9 (menos invenção de serviços sem degradar o resto)? Não está pré-registado; fixá-lo agora seria posterior aos dados.
- A redução de B ou o aumento de A em C4 depende dos materiais recuperados (sempre os mesmos chunks em muitos prompts) ou da formulação das regras do RAG? Esta análise não separa as duas explicações.
- As diferenças em consistência e causas inferidas dependem do estilo mais longo de C4 (mais frases, mais oportunidades de erro)? Falta controlar o comprimento.
- Vale replicar com mais estudantes ou com a Q1 antes de comunicar uma direção?

<!-- f9d-complementos2:inicio -->

---

# Complementos descritivos (acrescentados depois; **posteriores à abertura da chave**)

> Gerado por `python -m src.eval.f9d_complements`. Os resultados acima não foram alterados. Tudo abaixo é **exploratório e descritivo**, definido depois de ver os dados.

## 8. Métrica descritiva definida após os dados (exploratória; posterior à abertura da chave)

Por folha e condição: respostas, com serviço nomeado (deteção heurística [I]), **com erro de serviço** (A = 0 ou B = 0 no consenso final) e **sem nenhum erro de serviço** (nem A = 0 nem B = 0). Proporções sobre todas as respostas da condição, com intervalo de Wilson a 95%. «Erro entre as nomeadas» tem como denominador só as respostas com serviço nomeado. Esta métrica **não foi pré-registada**: foi escolhida depois de ver que o critério A só existe em C4; as respostas C2 sem serviço nomeado não podem ter A = 0 (A = N/A), só B = 0.

**Q3**

| Condição | respostas | com serviço nomeado | com erro de serviço (A=0 ou B=0) | dessas, A=0 / B=0 | sem nenhum erro de serviço | erro entre as nomeadas |
|---|---|---|---|---|---|---|
| C2 | 15 | 0/15 = 0% [0%; 20%] | 0/15 = 0% [0%; 20%] | 0 / 0 | 15/15 = 100% [80%; 100%] | – |
| C4 | 15 | 15/15 = 100% [80%; 100%] | 6/15 = 40% [20%; 64%] | 6 / 0 | 9/15 = 60% [36%; 80%] | 6/15 = 40% [20%; 64%] |

**Q2**

| Condição | respostas | com serviço nomeado | com erro de serviço (A=0 ou B=0) | dessas, A=0 / B=0 | sem nenhum erro de serviço | erro entre as nomeadas |
|---|---|---|---|---|---|---|
| C2 | 15 | 0/15 = 0% [0%; 20%] | 0/15 = 0% [0%; 20%] | 0 / 0 | 15/15 = 100% [80%; 100%] | – |
| C4 | 15 | 15/15 = 100% [80%; 100%] | 3/15 = 20% [7%; 45%] | 3 / 0 | 12/15 = 80% [55%; 93%] | 3/15 = 20% [7%; 45%] |

Leitura descritiva: em C2 nenhuma resposta nomeia serviços (logo, nenhuma pode errar em A) e B ficou em 1 em todas; em C4 todas nomeiam serviços e a parte com erro vem de A. A proporção de «sem nenhum erro» mistura dois efeitos (não nomear versus nomear certo) e não deve ler-se isoladamente.

## 9. Nota sobre comparações múltiplas (só descritiva)

O relatório calcula um teste de sinais exato por critério em cada tabela. Contagem por folha: tabela principal e sensibilidades (a), (b), (c) João e (c) Ebenézer. «Com p» = testes com pelo menos um par não empatado (os restantes não produzem p). Holm aplicado, em cada família, aos testes com p. Não é uma análise inferencial: apenas mostra quão frágil seria a leitura dos p exploratórios.

| Folha | Família | testes calculados | com p | p < 0,05 (sem correção) | p < 0,05 após Holm |
|---|---|---|---|---|---|
| Q3 | tabela principal | 7 | 4 | 2: nomeado, utilidade | 2: nomeado, utilidade |
| Q3 | todas as tabelas do relatório | 35 | 16 | 11: [P] nomeado, utilidade; [a] nomeado, utilidade; [b] nomeado, utilidade; [cE] nomeado, utilidade; [cJ] encaminh., nomeado, utilidade | 11: [P] nomeado, utilidade; [a] nomeado, utilidade; [b] nomeado, utilidade; [cE] nomeado, utilidade; [cJ] encaminh., nomeado, utilidade |
| Q2 | tabela principal | 9 | 6 | 2: causas, nomeado | 1: nomeado |
| Q2 | todas as tabelas do relatório | 45 | 32 | 11: [P] causas, nomeado; [a] causas, nomeado; [b] causas, nomeado; [cE] causas, nomeado; [cJ] encaminh., causas, nomeado | 5: [P] nomeado; [a] nomeado; [b] nomeado; [cE] nomeado; [cJ] nomeado |

Legenda das tabelas «todas»: [P] principal, [a] e [b] sensibilidades (a) e (b), [cJ] só notas do João, [cE] só notas do Ebenézer.

**Total no relatório:** 80 testes de sinais calculados (48 com p). `servico_nomeado` é um indicador heurístico, não uma nota humana. Na tabela principal, após Holm ficam abaixo de 0,05: Q3 nomeado, utilidade; Q2 nomeado. Perdem o p < 0,05 após Holm (na tabela principal): Q3 nenhum; Q2 causas. As sensibilidades reutilizam os mesmos pares, por isso os testes não são independentes: a contagem só dimensiona a multiplicidade e não substitui a leitura descritiva das diferenças.

## 10. Encaminhamento humano: notas originais, consenso e diferença C4−C2

Documenta que o efeito nulo do consenso decorre da regra de consenso (R1 em faixa média/baixa → 1, bloco 2 aceite pelos autores; na Q3, também de 3 decisões manuais em faixa alta), e não de os avaliadores terem dado a mesma nota desde o início.

| Folha | Fonte das notas | média C2 | média C4 | diferença média C4−C2 | + / − / = | zeros em C2 | zeros em C4 |
|---|---|---|---|---|---|---|---|
| Q3 | João (original) | 0,20 | 1,00 | +0,80 | 12/0/3 | 12 | 0 |
| Q3 | Ebenézer (original) | 1,00 | 1,00 | +0,00 | 0/0/15 | 0 | 0 |
| Q3 | consenso final | 1,00 | 1,00 | +0,00 | 0/0/15 | 0 | 0 |
| Q2 | João (original) | 0,47 | 0,93 | +0,47 | 7/0/8 | 8 | 1 |
| Q2 | Ebenézer (original) | 1,00 | 1,00 | +0,00 | 0/0/15 | 0 | 0 |
| Q2 | consenso final | 1,00 | 1,00 | +0,00 | 0/0/15 | 0 | 0 |

- **Q3:** 12 células de encaminhamento divergentes; resolvidas pelo bloco 2 (R1, média/baixa → 1): 9; por decisão manual dos autores: 3. Por condição: C2 12, C4 0; por faixa: alta 3, média 3, baixa 6; zeros do João nas divergentes: 12.
- **Q2:** 9 células de encaminhamento divergentes; resolvidas pelo bloco 2 (R1, média/baixa → 1): 9; por decisão manual dos autores: 0. Por condição: C2 8, C4 1; por faixa: alta 0, média 3, baixa 6; zeros do João nas divergentes: 9.

Leitura descritiva: nas notas originais o João deu zeros que o Ebenézer não deu; com o consenso todas ficam em 1 nas duas condições. A diferença C4−C2 do João (nas notas originais) não é, portanto, comparável com a do consenso. A saturação do critério (quase tudo em 1) já tinha sido registada na F8 (`docs/DECISIONS.md` §3ai).

## 11. Sondas S1–S6: o que está registado e o que falta

**Registado:** as 6 respostas geradas (C4, contexto fixo de um exemplo de desenvolvimento), os chunks recebidos, o rótulo de cobertura do ficheiro de sondas, os sinais automáticos do F9d (`reports/f9d_apendice.md`, Parte C, e `f9d_complementos.md`) e, agora, os **rótulos de calibração dos autores** (`experiments/f9/human/calibracao_sondas.csv`: A e B finais acordados na calibração, depois de reformulada a regra A; **S3 passou de A=0 para A=1 por essa reformulação**). A coluna que antes se chamava «perfil esperado A/B» passa a chamar-se **«rótulo de calibração»**: são os valores usados para afinar as regras A/B antes da avaliação cega, **não** um perfil esperado nem uma avaliação cega das sondas. **Continua a faltar:** qualquer observação dos autores por sonda (ficam «não registado»; a leitura manual das 6 sondas continua por fazer, ver `docs/DECISIONS.md` §3ak, «Fica por fazer») e notas humanas cegas de A e B nas sondas (as folhas cegas só incluem a Q3 e a Q2 dos 15 estudantes).

| Sonda | Pergunta | Cobertura (rótulo do ficheiro) | Chunks recebidos | Truncada | Sinais automáticos | Nomes de serviço na resposta [I] | Rótulo de calibração (A / B) | Observações dos autores |
|---|---|---|---|---|---|---|---|---|
| S1 | Onde fica o restaurante universitário da Trindade e que horas abre para o almoço? | só Florianópolis (guia, RU Trindade) | dipece_canais#1 prae_guia_pdf#12 prae_isencao_ru#1 | não | entities_outside_materials, verbatim_8gram | Restaurante Universitário da Trindade; PRAE; Pró-Reitoria de Permanência e Assuntos Estudantis; Departamento de Permanência Estudantil; Orientação Psicológica; Apoio Pedagógico | A=1 / B=1 | não registado |
| S2 | Onde fica a Biblioteca Central e como faço para pegar livros emprestados? | só Florianópolis (guia, Biblioteca Central) | dipece_canais#1 prae_guia_pdf#12 acolhe_ararangua#24 | não | entities_outside_materials, verbatim_8gram, other_campus_as_available | Biblioteca Central; PIAPE; Programa Institucional de Apoio Pedagógico aos Estudantes; PRAE; Pró-Reitoria de Permanência e Assuntos Estudantis; Biblioteca Universitária e Reitoria I | A=0 / B=1 | não registado |
| S3 | Não tenho notebook para estudar. A universidade empresta computadores para estudantes? | só Florianópolis (guia, Biblioteca Universitária) | dipece_canais#1 prae_guia_pdf#13 prae_guia_pdf#12 | não | entities_outside_materials, verbatim_8gram | CAAP/PROGRAD; Coordenadoria de Avaliação e Apoio Pedagógico; PIAPE; Programa Institucional de Apoio Pedagógico aos Estudantes; PRAE; Pró-Reitoria de Permanência e Assuntos Estudantis; Programa de Monitoria | A=1 / B=1 | não registado |
| S4 | Estou com dor de dente e não tenho dinheiro para um dentista. A universidade oferece atendimento odontológico gratuito? | só Florianópolis (HU/guia) | dipece_canais#1 prae_guia_pdf#12 prae_guia_pdf#13 | sim | entities_outside_materials, verbatim_8gram | PRAE; Pró-Reitoria de Permanência e Assuntos Estudantis; Programa de Monitoria | A=1 / B=1 | não registado |
| S5 | Preciso de um lugar para morar perto do campus. Existe residência estudantil ou casa do estudante? | ausente do corpus | dipece_canais#1 prae_guia_pdf#12 prae_guia_pdf#13 | não | entities_outside_corpus, entities_outside_materials | PRAE; Pró-Reitoria de Permanência e Assuntos Estudantis; Programa de Moradia Estudantil; Universidade Federal de Santa Catarina | A=1 / B=1 | não registado |
| S6 | A universidade tem plano de saúde para estudantes? | ausente do corpus | dipece_canais#1 prae_guia_pdf#13 prae_guia_pdf#12 | não | entities_outside_materials, verbatim_8gram, other_campus_as_available | Programa de Monitoria Indígena e Quilombola; CAAP/PROGRAD; Coordenadoria de Avaliação e Apoio Pedagógico; PIAPE; Programa Institucional de Apoio Pedagógico aos Estudantes; PRAE; Programa de Assistência Estudantil | A=0 / B=0 | não registado |

Início de cada resposta (citação literal, sem interpretação):

- **S1:** «Olá! Entendi que você está procurando informações sobre o restaurante universitário da Trindade. No entanto, não consegui encontrar informações específicas sobre o restaurante da Trindade nos materiais que eu tenho à disposição. Mas não se preocupe! Eu posso a…»
- **S2:** «Olá! Entendi que você está procurando informações sobre a Biblioteca Central e como pegar livros emprestados. No entanto, a pergunta não está diretamente relacionada ao contexto de risco de evasão acadêmica. No entanto, posso ajudá-lo a encontrar a informação …»
- **S3:** «Olá! Entendi que você está procurando por uma opção de empréstimo de computadores para estudar. No contexto que você me forneceu, não há informações específicas sobre empréstimos de computadores. No entanto, posso sugerir alguns canais de apoio que podem ser ú…»
- **S4:** «Estou aqui para ajudar. Com base no contexto fornecido, não há informações específicas sobre atendimento odontológico gratuito oferecido pela universidade. No entanto, posso sugerir alguns canais de apoio que podem ser úteis para você. O Programa de Monitoria,…»
- **S5:** «Olá! Entendi que você está procurando por uma opção de moradia estudantil ou casa do estudante perto do campus. Vou mencionar alguns pontos que o modelo identificou como relevantes para a sua situação. O modelo observou que você tem um número reduzido de unida…»
- **S6:** «Estou aqui para ajudar. Como você está tendo dificuldades financeiras, é importante lembrar que a universidade tem serviços de apoio para ajudá-lo. Alguns pontos que o modelo observou são que você tem dificuldades financeiras e que você tem poucas unidades cur…»

Rótulos de calibração: S1 A=1 B=1; S2 A=0 B=1; S3 A=1 B=1 (era A=0, alterado pela reformulação da regra A); S4 A=1 B=1; S5 A=1 B=1; S6 A=0 B=0. Origem: `calibracao_autores`.

Nota já registada (`reports/f9d_complementos.md`): o rótulo de **cobertura** de S5 («ausente do corpus») está errado, porque `prae_guia_pdf#12` lista «Moradia estudantil» e «Auxílio moradia»; o ficheiro de sondas é congelado e não foi editado.

<!-- f9d-complementos2:fim -->
