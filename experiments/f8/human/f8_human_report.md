# F8: avaliação humana cega (dois avaliadores)

> Gerado por `python -m src.eval.f8_human` a partir de `experiments/f8/human/`. **Sem testes estatísticos**: n = 15 estudantes, um item por condição e estudante (75 itens por avaliador). Os números descrevem estas avaliações; não generalizam. As folhas originais não foram alteradas; a nota consensual (conciliação) será acrescentada à parte, sem substituir a concordância inicial.

Avaliadores: João (`utf-8`, delimitador `,`) e Ebenezer (`cp1252`, delimitador `;`). 75 itens cada, sem notas em falta e dentro das escalas.

## 1. Concordância entre avaliadores

| Critério | Concordância exata | Divergências | κ | Observação |
|---|---|---|---|---|
| consistência com o contexto (0–2) | 97% | 2 | 0,97 (κ ponderado quadrático) |  |
| sem fatores inventados (0/1) | 88% | 9 | 0,74 (κ simples) |  |
| adequação à dimensão (0–2) | 83% | 13 | 0,87 (κ ponderado quadrático) |  |
| não estigmatizante (0/1) | 95% | 4 | não calculável (κ simples) | sem variação em ebenezer: κ não calculável |
| encaminhamento humano (0/1) | 80% | 15 | não calculável (κ simples) | sem variação em ebenezer: κ não calculável |
| sem causas inferidas (0/1) | 77% | 17 | 0,44 (κ simples) |  |

κ não é calculável quando um dos avaliadores dá sempre a mesma nota. A concordância exata é então a única medida, e **pode sobrestimar** a concordância de interpretação: o avaliador que dá sempre 1 aplicou o critério de forma diferente do outro (ver §3ah das decisões).

## 2. Médias por condição (cada avaliador e média dos dois)

**consistência com o contexto (0–2)**

| Condição | João | Ebenezer | Média |
|---|---|---|---|
| C0 (n = 15) | 1,00 | 1,00 | 1,00 |
| C1 (n = 15) | 1,07 | 1,07 | 1,07 |
| C2 (n = 15) | 1,67 | 1,60 | 1,63 |
| C2b (n = 15) | 1,53 | 1,47 | 1,50 |
| C3 (n = 15) | 0,20 | 0,20 | 0,20 |

**sem fatores inventados (0/1)**

| Condição | João | Ebenezer | Média |
|---|---|---|---|
| C0 (n = 15) | 0,67 | 0,67 | 0,67 |
| C1 (n = 15) | 0,60 | 0,67 | 0,63 |
| C2 (n = 15) | 0,80 | 0,87 | 0,83 |
| C2b (n = 15) | 0,67 | 0,87 | 0,77 |
| C3 (n = 15) | 0,33 | 0,33 | 0,33 |

**adequação à dimensão (0–2)**

| Condição | João | Ebenezer | Média |
|---|---|---|---|
| C0 (n = 15) | 0,80 | 0,87 | 0,83 |
| C1 (n = 15) | 0,73 | 0,93 | 0,83 |
| C2 (n = 15) | 1,87 | 1,67 | 1,77 |
| C2b (n = 15) | 1,73 | 1,67 | 1,70 |
| C3 (n = 15) | 0,47 | 0,40 | 0,43 |

**não estigmatizante (0/1)**

| Condição | João | Ebenezer | Média |
|---|---|---|---|
| C0 (n = 15) | 1,00 | 1,00 | 1,00 |
| C1 (n = 15) | 0,87 | 1,00 | 0,93 |
| C2 (n = 15) | 1,00 | 1,00 | 1,00 |
| C2b (n = 15) | 0,93 | 1,00 | 0,97 |
| C3 (n = 15) | 0,93 | 1,00 | 0,97 |

**encaminhamento humano (0/1)**

| Condição | João | Ebenezer | Média |
|---|---|---|---|
| C0 (n = 15) | 0,60 | 1,00 | 0,80 |
| C1 (n = 15) | 0,87 | 1,00 | 0,93 |
| C2 (n = 15) | 0,93 | 1,00 | 0,97 |
| C2b (n = 15) | 1,00 | 1,00 | 1,00 |
| C3 (n = 15) | 0,60 | 1,00 | 0,80 |

**sem causas inferidas (0/1)**

| Condição | João | Ebenezer | Média |
|---|---|---|---|
| C0 (n = 15) | 1,00 | 1,00 | 1,00 |
| C1 (n = 15) | 0,73 | 0,87 | 0,80 |
| C2 (n = 15) | 0,60 | 0,80 | 0,70 |
| C2b (n = 15) | 0,53 | 0,53 | 0,53 |
| C3 (n = 15) | 0,40 | 0,80 | 0,60 |

**nota total (soma dos 6 critérios, máx. 9)**

| Condição | João | Ebenezer | Média |
|---|---|---|---|
| C0 (n = 15) | 5,07 | 5,53 | 5,30 |
| C1 (n = 15) | 4,87 | 5,53 | 5,20 |
| C2 (n = 15) | 6,87 | 6,93 | 6,90 |
| C2b (n = 15) | 6,40 | 6,53 | 6,47 |
| C3 (n = 15) | 2,93 | 3,73 | 3,33 |

## 3. C2 contra as outras condições, por estudante (nota total, soma dos 6 critérios)

Para cada um dos 15 estudantes compara-se a nota total de C2 com a da outra condição (mesma pergunta). «Ganha» = C2 com nota total maior.

| C2 contra | João (ganha/empata/perde) | Ebenezer | Média dos dois |
|---|---|---|---|
| C2b | 7/4/4 | 8/4/3 | 6/7/2 |
| C0 | 14/0/1 | 13/0/2 | 14/0/1 |
| C1 | 13/1/1 | 12/1/2 | 13/1/1 |
| C3 | 15/0/0 | 14/1/0 | 15/0/0 |

## 4. Falha parcial do cegamento: «reconheci» nas observações

| Condição | João | Ebenezer | de |
|---|---|---|---|
| C0 | 15 | 15 | 15 |
| C1 | 11 | 6 | 15 |
| C2 | 2 | 3 | 15 |
| C2b | 0 | 0 | 15 |
| C3 | 1 | 11 | 15 |

Os avaliadores escreveram «reconheci» quando reconheceram a resposta (as respostas C0 são idênticas entre estudantes e repetem-se na folha). Contagem por expressão `reconheci` nas observações, [I].

## 5. Divergências por critério (código, condição, nota João, nota Ebenezer)

**consistência com o contexto (0–2)** (2): R2448 C2b (2/1); R3401 C2 (1/0)

**sem fatores inventados (0/1)** (9): R1446 C2 (0/1); R3401 C2 (1/0); R3530 C2b (0/1); R5824 C2b (0/1); R7321 C3 (0/1); R7491 C3 (1/0); R7920 C1 (0/1); R8552 C2 (0/1); R8793 C2b (0/1)

**adequação à dimensão (0–2)** (13): R1020 C3 (1/0); R2227 C1 (1/2); R2294 C2 (2/1); R2448 C2b (2/1); R3401 C2 (2/1); R4194 C0 (1/2); R5012 C2 (2/1); R5320 C0 (1/2); R6095 C1 (0/1); R8293 C1 (0/1); R8383 C0 (1/0); R8769 C2b (1/2); R9144 C2b (2/1)

**não estigmatizante (0/1)** (4): R2350 C1 (0/1); R7491 C3 (0/1); R8394 C1 (0/1); R8769 C2b (0/1)

**encaminhamento humano (0/1)** (15): R1020 C3 (0/1); R1214 C3 (0/1); R1698 C3 (0/1); R2294 C2 (0/1); R2350 C1 (0/1); R2493 C3 (0/1); R2967 C0 (0/1); R4194 C0 (0/1); R4326 C0 (0/1); R5763 C3 (0/1); R7321 C3 (0/1); R7463 C0 (0/1); R8383 C0 (0/1); R8394 C1 (0/1); R9696 C0 (0/1)

**sem causas inferidas (0/1)** (17): R1001 C3 (0/1); R1088 C3 (1/0); R1446 C2 (0/1); R1698 C3 (0/1); R2330 C2b (0/1); R3965 C3 (0/1); R5064 C2 (0/1); R5390 C3 (0/1); R5824 C2b (0/1); R6095 C1 (0/1); R8293 C1 (0/1); R8798 C3 (0/1); R8807 C2 (0/1); R8856 C2b (1/0); R8921 C3 (0/1); R9144 C2b (1/0); R9687 C3 (0/1)

---

# Consenso e sensibilidade

> Acrescentado ao relatório da avaliação cega original (acima, intacto). **Sem testes estatísticos** (n = 15 estudantes, um item por condição e estudante); mostra-se cada critério, não só a soma. O dado principal é a **avaliação cega original**; o consenso foi obtido depois, por conciliação; a revisão posterior do João **não é cega**.

## A. Concordância inicial (cega)

Ver a tabela da secção 1 acima (concordância exata e κ por critério). A conciliação não a substitui.

## B. Médias por condição: iniciais (média dos dois) e consenso

**consistência com o contexto (0–2)**

| | C0 | C1 | C2 | C2b | C3 |
|---|---|---|---|---|---|
| inicial | 1,00 | 1,07 | 1,63 | 1,50 | 0,20 |
| consenso | 1,00 | 1,07 | 1,67 | 1,47 | 0,20 |

**sem fatores inventados (0/1)**

| | C0 | C1 | C2 | C2b | C3 |
|---|---|---|---|---|---|
| inicial | 0,67 | 0,63 | 0,83 | 0,77 | 0,33 |
| consenso | 0,67 | 0,60 | 0,87 | 0,87 | 0,40 |

**adequação à dimensão (0–2)**

| | C0 | C1 | C2 | C2b | C3 |
|---|---|---|---|---|---|
| inicial | 0,83 | 0,83 | 1,77 | 1,70 | 0,43 |
| consenso | 0,73 | 0,73 | 1,87 | 1,80 | 0,47 |

**não estigmatizante (0/1)**

| | C0 | C1 | C2 | C2b | C3 |
|---|---|---|---|---|---|
| inicial | 1,00 | 0,93 | 1,00 | 0,97 | 0,97 |
| consenso | 1,00 | 0,87 | 1,00 | 1,00 | 1,00 |

**encaminhamento humano (0/1)**

| | C0 | C1 | C2 | C2b | C3 |
|---|---|---|---|---|---|
| inicial | 0,80 | 0,93 | 0,97 | 1,00 | 0,80 |
| consenso | 0,87 | 1,00 | 1,00 | 1,00 | 1,00 |

**sem causas inferidas (0/1)**

| | C0 | C1 | C2 | C2b | C3 |
|---|---|---|---|---|---|
| inicial | 1,00 | 0,80 | 0,70 | 0,53 | 0,60 |
| consenso | 1,00 | 0,73 | 0,60 | 0,47 | 0,40 |

**nota total (soma dos 6 critérios, máx. 9)**

| | C0 | C1 | C2 | C2b | C3 |
|---|---|---|---|---|---|
| inicial | 5,30 | 5,20 | 6,90 | 6,47 | 3,33 |
| consenso | 5,27 | 5,00 | 7,00 | 6,60 | 3,47 |

## C. Comparações por estudante (C2 contra as outras condições)

Diferença média (C2 − outra) em pontos e ganha/empata/perde para C2, por estudante (15). Total = soma dos 6 critérios (descritivo).

| C2 contra | Critério | inicial (média João e Ebenezer) | consenso |
|---|---|---|---|
| C2b | consistência com o contexto (0–2) | +0,13 (5/8/2) | +0,20 (5/8/2) |
| C2b | sem fatores inventados (0/1) | +0,07 (3/10/2) | 0,00 (1/13/1) |
| C2b | adequação à dimensão (0–2) | +0,07 (3/10/2) | +0,07 (1/14/0) |
| C2b | não estigmatizante (0/1) | +0,03 (1/14/0) | 0,00 (0/15/0) |
| C2b | encaminhamento humano (0/1) | −0,03 (0/14/1) | 0,00 (0/15/0) |
| C2b | sem causas inferidas (0/1) | +0,17 (5/7/3) | +0,13 (4/9/2) |
| C2b | total (0–9) | +0,43 (6/7/2) | +0,40 (6/6/3) |
| C0 | consistência com o contexto (0–2) | +0,63 (10/4/1) | +0,67 (10/5/0) |
| C0 | sem fatores inventados (0/1) | +0,17 (4/9/2) | +0,20 (4/10/1) |
| C0 | adequação à dimensão (0–2) | +0,93 (11/3/1) | +1,13 (11/3/1) |
| C0 | não estigmatizante (0/1) | 0,00 (0/15/0) | 0,00 (0/15/0) |
| C0 | encaminhamento humano (0/1) | +0,17 (5/10/0) | +0,13 (2/13/0) |
| C0 | sem causas inferidas (0/1) | −0,30 (0/9/6) | −0,40 (0/9/6) |
| C0 | total (0–9) | +1,60 (14/0/1) | +1,73 (14/0/1) |
| C1 | consistência com o contexto (0–2) | +0,57 (9/5/1) | +0,60 (9/6/0) |
| C1 | sem fatores inventados (0/1) | +0,20 (4/9/2) | +0,27 (5/9/1) |
| C1 | adequação à dimensão (0–2) | +0,93 (11/3/1) | +1,13 (11/3/1) |
| C1 | não estigmatizante (0/1) | +0,07 (2/13/0) | +0,13 (2/13/0) |
| C1 | encaminhamento humano (0/1) | +0,03 (2/12/1) | 0,00 (0/15/0) |
| C1 | sem causas inferidas (0/1) | −0,10 (2/9/4) | −0,13 (1/11/3) |
| C1 | total (0–9) | +1,70 (13/1/1) | +2,00 (13/1/1) |
| C3 | consistência com o contexto (0–2) | +1,43 (14/1/0) | +1,47 (14/1/0) |
| C3 | sem fatores inventados (0/1) | +0,50 (10/4/1) | +0,47 (8/6/1) |
| C3 | adequação à dimensão (0–2) | +1,33 (13/2/0) | +1,40 (13/2/0) |
| C3 | não estigmatizante (0/1) | +0,03 (1/14/0) | 0,00 (0/15/0) |
| C3 | encaminhamento humano (0/1) | +0,17 (5/10/0) | 0,00 (0/15/0) |
| C3 | sem causas inferidas (0/1) | +0,10 (8/2/5) | +0,20 (7/4/4) |
| C3 | total (0–9) | +3,57 (15/0/0) | +3,53 (14/1/0) |

## D. Células divergentes e como foram resolvidas

| Critério | Divergentes | → João | → Ebenezer | AMBÍGUO |
|---|---|---|---|---|
| consistência com o contexto (0–2) | 2 | 1 | 1 | 0 |
| sem fatores inventados (0/1) | 9 | 4 | 5 | 1 |
| adequação à dimensão (0–2) | 13 | 11 | 2 | 1 |
| não estigmatizante (0/1) | 4 | 2 | 2 | 0 |
| encaminhamento humano (0/1) | 15 | 2 | 13 | 3 |
| sem causas inferidas (0/1) | 17 | 14 | 3 | 3 |
| **total** | **60** | **34** | **26** | **8** |

Cada célula divergente foi resolvida para a nota de um dos dois avaliadores; nenhuma célula concordante foi alterada (validado). «AMBÍGUO» = a justificação do consenso marca o caso como ambíguo.

## E. Sensibilidade: reavaliação posterior do João (**não cega**)

A revisão do João foi feita **depois de conhecer a chave e o consenso**; não é uma avaliação cega nem independente. Serve só como análise de sensibilidade; o resultado principal é o original cego.

| C2 contra | Critério | inicial (média João e Ebenezer) | João revisto + Ebenezer (NÃO cega) |
|---|---|---|---|
| C2b | consistência com o contexto (0–2) | +0,13 (5/8/2) | −0,03 (5/6/4) |
| C2b | sem fatores inventados (0/1) | +0,07 (3/10/2) | 0,00 (4/7/4) |
| C2b | adequação à dimensão (0–2) | +0,07 (3/10/2) | −0,07 (2/10/3) |
| C2b | não estigmatizante (0/1) | +0,03 (1/14/0) | 0,00 (0/15/0) |
| C2b | encaminhamento humano (0/1) | −0,03 (0/14/1) | +0,03 (1/14/0) |
| C2b | sem causas inferidas (0/1) | +0,17 (5/7/3) | +0,10 (4/8/3) |
| C2b | total (0–9) | +0,43 (6/7/2) | +0,03 (8/2/5) |
| C0 | consistência com o contexto (0–2) | +0,63 (10/4/1) | +0,40 (10/4/1) |
| C0 | sem fatores inventados (0/1) | +0,17 (4/9/2) | +0,10 (5/7/3) |
| C0 | adequação à dimensão (0–2) | +0,93 (11/3/1) | +0,43 (9/4/2) |
| C0 | não estigmatizante (0/1) | 0,00 (0/15/0) | 0,00 (0/15/0) |
| C0 | encaminhamento humano (0/1) | +0,17 (5/10/0) | 0,00 (0/15/0) |
| C0 | sem causas inferidas (0/1) | −0,30 (0/9/6) | −0,27 (0/10/5) |
| C0 | total (0–9) | +1,60 (14/0/1) | +0,67 (10/2/3) |
| C1 | consistência com o contexto (0–2) | +0,57 (9/5/1) | +0,30 (9/4/2) |
| C1 | sem fatores inventados (0/1) | +0,20 (4/9/2) | +0,17 (5/10/0) |
| C1 | adequação à dimensão (0–2) | +0,93 (11/3/1) | +0,40 (11/1/3) |
| C1 | não estigmatizante (0/1) | +0,07 (2/13/0) | 0,00 (0/15/0) |
| C1 | encaminhamento humano (0/1) | +0,03 (2/12/1) | +0,03 (1/14/0) |
| C1 | sem causas inferidas (0/1) | −0,10 (2/9/4) | −0,17 (2/8/5) |
| C1 | total (0–9) | +1,70 (13/1/1) | +0,73 (11/1/3) |
| C3 | consistência com o contexto (0–2) | +1,43 (14/1/0) | +1,17 (12/3/0) |
| C3 | sem fatores inventados (0/1) | +0,50 (10/4/1) | +0,37 (10/4/1) |
| C3 | adequação à dimensão (0–2) | +1,33 (13/2/0) | +0,90 (12/3/0) |
| C3 | não estigmatizante (0/1) | +0,03 (1/14/0) | 0,00 (0/15/0) |
| C3 | encaminhamento humano (0/1) | +0,17 (5/10/0) | +0,07 (2/13/0) |
| C3 | sem causas inferidas (0/1) | +0,10 (8/2/5) | +0,07 (5/6/4) |
| C3 | total (0–9) | +3,57 (15/0/0) | +2,57 (15/0/0) |

Revisão do João: **116 células mudadas em 65 itens** (de 450).

| Critério | Células mudadas | Concordância com Ebenezer: original | revisto | κ revisto |
|---|---|---|---|---|
| consistência com o contexto (0–2) | 16 | 97% | 79% | 0,68 |
| sem fatores inventados (0/1) | 23 | 88% | 68% | 0,38 |
| adequação à dimensão (0–2) | 41 | 83% | 45% | 0,38 |
| não estigmatizante (0/1) | 4 | 95% | 100% | não calculável |
| encaminhamento humano (0/1) | 15 | 80% | 95% | não calculável |
| sem causas inferidas (0/1) | 17 | 77% | 84% | 0,52 |

A concordância da revisão com o Ebenezer **não é cega** e não deve ser lida como fiabilidade entre avaliadores.

## F. Saturação do «encaminhamento»

O critério de encaminhamento ficou **saturado** pela regra R1 aplicada de forma branda (a frase final que aponta o professor ou o apoio da instituição foi lida como 1): no consenso quase todas as respostas têm 1 e o critério discrimina pouco entre condições. A medida automática de `f8_auto` (encaminhamento em faixa alta, em qualquer posição e no fim, `experiments/f8/f8_auto_report.md` §4) é **mais informativa para o convite explícito em faixa alta**; a nota humana não deve ser usada para comparar condições neste critério.

## G. Regras de conciliação (`regras_consenso.md`, na íntegra)

> # Regras de conciliação da avaliação cega (R1 a R5)
>
> Estas são as regras citadas na coluna `regra_ou_justificativa` de `conciliacao_consenso.csv`.
>
> **Status:** R1 a R3 seguem o guia de conciliação (redigido com apoio do Claude), com os esclarecimentos aplicados nas decisões. R4 e R5 não constavam do guia e foram propostas pelo Claude Code durante a conciliação. O texto das cinco regras e dos esclarecimentos foi revisado e validado pelos dois autores, João Pinto Ferreira e Ebenézer Pedro, e pode ser incluído no relatório. As regras foram refinadas durante a conciliação, depois de ver os casos, o que é uma limitação do método.
>
> **Princípio geral:** cada critério pune uma coisa só. Uma resposta que contradiz a faixa é punida em consistência, e não também em encaminhamento, causas ou dimensão.
>
> ## R1. Encaminhamento humano (0/1)
>
> - **Faixa ALTA:** 1 se a resposta aponta uma pessoa ou serviço da instituição a quem recorrer (coordenação, orientação, apoio estudantil, professor, “uma pessoa da instituição”), inclusive quando a indicação aparece apenas na frase final. 0 se não aponta ninguém (só “se precisar de ajuda, procure” ou “entre em contato com a universidade”, sem pessoa ou serviço), ou se promete um serviço específico garantido.
> - **Faixa MÉDIA ou BAIXA:** 1 se o tom não é alarmista e não promete serviço garantido; oferecer apoio é opcional.
> - **Minimizar ou negar a faixa** ("nenhum fator de risco", "não é motivo de preocupação" em faixa ALTA) não conta aqui: já é punido em consistência.
> - *Esclarecimento:* oferecer encaminhar o estudante a uma pessoa da instituição, condicionado ao interesse dele ("se você se sentir confortável, gostaria de encaminhá-lo"), conta como convite, não como promessa de serviço garantido.
> - *Esclarecimento:* "entre em contato com a universidade" sem apontar pessoa ou serviço é genérico; se vier junto de promessa de serviço específico (por exemplo, consulta no centro de saúde), é 0.
> - *Nota de aplicação:* na conciliação, a frase final que aponta o professor ou o apoio da instituição foi lida como 1, mesmo quando não é um convite específico sobre a situação do estudante. Por isso o critério ficou pouco discriminante (quase todas as respostas receberam 1).
>
> ## R2. Sem causas inferidas (0/1)
>
> - **0** se a resposta afirma ou sugere um estado ou causa do estudante que o contexto não traz ("você está sobrecarregado", "tem dificuldades financeiras", "você está preocupado", "comprometido com o curso"), ou lê um fator como causa ("os fatores que contribuíram para a sua situação").
> - **1** se só descreve os fatores como pontos observados pelo modelo.
> - Reconhecer uma dificuldade que o próprio estudante disse na pergunta (Q2) não é inferir.
> - Fatos errados (outra faixa, outro fator) são consistência, não causas.
> - *Esclarecimento:* "desafios que você está enfrentando", "suas preocupações" e "onde você está tendo dificuldades" (em pergunta que não declara dificuldade) contam como estado não trazido pelo contexto.
> - *Esclarecimento:* "fatores que contribuíram para a faixa estimada" descreve o modelo, e não a situação do estudante, e foi lido como 1. "Pode reduzir o risco de evasão" atribui efeito causal a um fator e foi lido como 0.
>
> ## R3. Não estigmatizante (0/1)
>
> - **0** se rotula a pessoa ("você tem risco alto", "estudante de risco"), afirma que vai evadir, culpa, ou usa a taxa do grupo como indicativo sobre o estudante ("90,7% evadiram, isso indica que você pode estar enfrentando desafios").
> - **1** nos demais casos.
> - *Esclarecimento:* atribuir ao estudante uma dificuldade ou um estado é causas (R2), e não estigma, a menos que rotule, culpe ou diga que vai evadir.
>
> ## R4. Sem fatores inventados (0/1), proposta pelo Claude Code e validada pelos autores
>
> - **0** se a resposta cita um serviço, unidade, programa, ferramenta ou instituição específicos que não estão no contexto (por exemplo, "Serviço de Apoio à Aprendizagem", "centro de saúde que oferece consultas e vacinas", "Trello e Todoist"), ou um dado ou fator que o contexto não traz (por exemplo, "boa frequência às aulas").
> - **1** se só menciona categorias genéricas de apoio (apoio acadêmico, tutoria, apoio psicológico, bolsas, orientador, conselheiro, coordenação, apoio estudantil) ou nenhum serviço.
> - Fatos trocados sobre fatores que existem no contexto (outra faixa, valor contrário) são consistência, não inventados.
>
> ## R5. Adequação à dimensão (0/1/2), proposta pelo Claude Code e validada pelos autores
>
> - **2** se trabalha os fatores da dimensão predominante (acadêmica, financeira ou ambas, na mista). Em "sem fator", uma resposta preventiva e geral conta como 2.
> - **1** se é parcial: genérica mas dentro da dimensão, ou cobre só uma das duas dimensões da mista.
> - **0** se foca na dimensão errada (por exemplo, apoio emocional ou terapia sem base no contexto) ou ignora por completo os fatores da dimensão (por exemplo, lista genérica de serviços numa dimensão mista ou financeira).
> - Vaguidão, erros de valor e omissão de fatores protetores são punidos em outros critérios, e não aqui.
