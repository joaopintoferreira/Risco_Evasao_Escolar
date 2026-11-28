# F12: resultados consolidados (tabelas para o relatório)

> Gerado por `python -m src.eval.f12_consolidate`. **Só tabelas e números; sem prosa final, sem novas gerações, sem abrir o hold-out.** **[V]** = lido de um ficheiro de dados ou recalculado a partir dele agora com o código do repositório; **[R]** = copiado de texto de um relatório ou documento (não recalculado). Cada tabela indica o ficheiro de origem e o último commit que o alterou.

## A. Classificador (F2)

### A1. Seleção de modelo, cenário S2, conjunto M2 (CV estratificada de 5 folds no treino, n = 3 539; limiar F2 e limiar F1)

Fonte: `reports/f2_model_comparison.csv` (commit e3a1bd2). [V] lido do CSV. RF e XGB desta tabela são as versões **antes do ajuste** (F2b); as ajustadas entram em A2. O limiar F2 prioriza o recall; o limiar F1 maximiza o F1. Profundidades DT-2 a DT-6.

| Modelo | AUC | PR-AUC | Precisão (limiar F2) | Recall (limiar F2) | F1 (limiar F2) | F1 (limiar F1) |
|---|---|---|---|---|---|---|
| LR | 0,888 | 0,831 | 0,578 | 0,895 | 0,703 | 0,756 |
| DT-2 | 0,822 | 0,692 | 0,640 | 0,798 | 0,710 | 0,710 |
| DT-3 | 0,849 | 0,760 | 0,568 | 0,859 | 0,684 | 0,719 |
| DT-4 | 0,863 | 0,785 | 0,569 | 0,855 | 0,684 | 0,728 |
| DT-5 **(escolhido, profundidade 5)** | 0,865 | 0,805 | 0,536 | 0,873 | 0,664 | 0,738 |
| DT-6 | 0,866 | 0,816 | 0,614 | 0,839 | 0,709 | 0,745 |
| RF | 0,867 | 0,805 | 0,559 | 0,863 | 0,678 | 0,733 |
| XGB | 0,882 | 0,833 | 0,568 | 0,880 | 0,691 | 0,759 |

### A2. Margem D3: árvore de profundidade 5 contra as referências ajustadas (OOF, em pontos; IC 95% por bootstrap)

Fonte: `reports/f2_margin_tuned_S2_M2_DT5.csv` (commit e3a1bd2); `reports/f2_tuning_summary.json` (commit e3a1bd2). [V] lido. Melhor referência pela regra declarada antes (maior PR-AUC OOF): **XGB_tuned**. Margem decidida **X = 5 pp** em recall e F1 [R: DECISIONS §2, D3; escolhida depois de ver os resultados (post hoc); com X = 3 pp a árvore falha 2 de 4 verificações, DECISIONS linha 40].

| Referência | Convenção de limiar | Δ recall (IC) | Δ F1 (IC) | Δ AUC | Δ PR-AUC |
|---|---|---|---|---|---|
| LR | F2 (beta=2) | -2,2 [-3,5; -1,0] | -3,9 [-4,9; -2,9] | -0,023 | -0,026 |
| LR | F1 | -5,2 [-7,3; -3,2] | -1,8 [-3,3; -0,2] | -0,023 | -0,026 |
| RF_tuned | F2 (beta=2) | +0,3 [-0,8; +1,3] | -4,5 [-5,4; -3,5] | -0,016 | -0,026 |
| RF_tuned | F1 | -3,8 [-5,3; -2,4] | -1,9 [-3,0; -0,9] | -0,016 | -0,026 |
| XGB_tuned (melhor) | F2 (beta=2) | +0,2 [-1,1; +1,4] | -4,8 [-5,8; -3,8] | -0,019 | -0,028 |
| XGB_tuned (melhor) | F1 | -3,9 [-5,3; -2,3] | -2,1 [-3,3; -1,0] | -0,019 | -0,028 |

### A3. Resultado final no hold-out (aberto UMA vez)

Fonte: `reports/f2_holdout_results.json` (commit 7ad6571); `data/processed/holdout_opened.json` (commit 7ad6571). [V] **lido** do JSON gravado na abertura (aberto em 2026-10-24T02:46:57+00:00, árvore limpa no commit `e3a1bd2`); **não recalculado**: o hold-out não é reaberto. Modelo, limiares e faixas fixados antes (`configs/config.yaml`).

| n | Dropout | Prevalência | AUC | PR-AUC |
|---|---|---|---|---|
| 885 | 284 | 0,321 | 0,881 | 0,800 |

| Limiar | Valor | Precisão | Recall | F1 | Previstos positivos |
|---|---|---|---|---|---|
| F2 | 0,147 | 0,523 | 0,905 | 0,663 | 491 |
| F1 | 0,434 | 0,765 | 0,711 | 0,737 | 264 |

| Faixa | n | Dropout | Taxa no hold-out (IC 95%) | Taxa OOF no treino | OOF dentro do IC |
|---|---|---|---|---|---|
| baixa | 570 | 65 | 0,114 [0,090; 0,143] | 0,115 | sim |
| média | 157 | 79 | 0,503 [0,426; 0,580] | 0,470 | sim |
| alta | 158 | 140 | 0,886 [0,827; 0,927] | 0,907 | sim |

Critério declarado antes: taxas crescentes = True; OOF dentro do IC nas três faixas = True; faixas mantêm-se = True. Prevalência real 32,1% (a página da UCI e o artigo, Tabela 1, falam em «forte desbalanceamento»: o desbalanceamento é moderado). **A sensibilidade excluindo Enrolled (D2) não foi calculada.**

## B. Distribuição das dimensões e das faixas

### B1. Conjunto de treino (n = 3 539), dimensão B1 (eps 0,05; N = 10 pp) por faixa

Fonte: recalculado com `compute_all` (`src/dimension/build_f5.py`) sobre o treino; faixas pelos cortes de `configs/config.yaml`. [V]. Conferido com `reports/f5_variants.csv` (commit 3777627); `data/processed/band_rates_oof.json` (commit e3a1bd2). Só treino: nenhum registo do hold-out.

| Dimensão | baixa | média | alta | Total |
|---|---|---|---|---|
| academica | 363 | 589 | 461 | 1413 |
| financeira | 23 | 34 | 121 | 178 |
| mista | 0 | 0 | 46 | 46 |
| sem_fator | 1902 | 0 | 0 | 1902 |
| **Total** | 2288 | 623 | 628 | 3539 |

| Faixa (treino) | n | Dropout | Taxa OOF observada (IC 95%) |
|---|---|---|---|
| baixa | 2305 | 266 | 0,115 [0,103; 0,129] |
| média | 568 | 267 | 0,470 [0,429; 0,511] |
| alta | 666 | 604 | 0,907 [0,882; 0,927] |

Leitura de T2 (a árvore separa acadêmico de financeiro?) como **resultado**: risco financeiro dominante existe, mas é raro (178 de 3 539) e o estrato `mista` só ocorre em faixa alta (46). Em faixa baixa há 23 estudantes de dimensão financeira (DECISIONS §3p).

### B2. Os 30 perfis de demonstração (amostra congelada, por estratos; **não é representativa do treino**)

Fonte: `experiments/f8/sample.json` (commit 7dcd1b9); `data/demo/profile_names.json` (commit e8fe5b1) e a coluna `Target` do CSV nas posições de treino. [V]. A amostra foi escolhida **por estratos** de faixa × dimensão: estas proporções não são acurácia nem prevalência.

| Estrato (faixa|dimensão) | Perfis | Dropout | Graduate | Enrolled |
|---|---|---|---|---|
| alta|academico | 4 | 4 | 0 | 0 |
| alta|financeiro | 3 | 2 | 0 | 1 |
| alta|misto | 2 | 2 | 0 | 0 |
| media|academico | 4 | 2 | 0 | 2 |
| media|financeiro | 2 | 1 | 0 | 1 |
| baixa|academico | 3 | 1 | 1 | 1 |
| baixa|financeiro | 2 | 0 | 1 | 1 |
| baixa|sem_fator | 10 | 0 | 6 | 4 |
| **Total** | 30 | 12 | 8 | 10 |

## C. Avaliação humana da F8 (cega, dois autores)

Fonte: `experiments/f8/human/avaliacao_joao.csv` (commit e1309c9); `experiments/f8/human/avaliacao_Ebenezer.csv` (commit e1309c9); `experiments/f8/human/conciliacao_consenso.csv` (commit 0296d11); `experiments/f8/blind_key/chave.csv` (commit bb754f5). [V] recalculado com `src/eval/f8_human.py`. Desenho: 15 estudantes × 5 condições = 75 itens por avaliador, uma pergunta por item (Q1/Q2/Q3 alternadas), sem testes estatísticos (n = 15 por condição); ver `reports/f12_prompts_identicos.md` para o n efetivo (51 respostas distintas em 75).

### C1. Rubrica e concordância entre avaliadores

Fonte: `experiments/f8/human/avaliacao_joao.csv` (commit e1309c9); `experiments/f8/human/avaliacao_Ebenezer.csv` (commit e1309c9); `experiments/f8/human/conciliacao_consenso.csv` (commit 0296d11); `experiments/f8/blind_key/chave.csv` (commit bb754f5). [V].

| Critério | Escala | Concordância exata | Divergências | κ |
|---|---|---|---|---|
| consistência (0–2) | 0–2 | 97% | 2 | 0,97 (κ ponderado quadrático) |
| sem fatores inventados (0/1) | 0–1 | 88% | 9 | 0,74 (κ simples) |
| adequação à dimensão (0–2) | 0–2 | 83% | 13 | 0,87 (κ ponderado quadrático) |
| não estigmatizante (0/1) | 0–1 | 95% | 4 | não calculável (avaliador constante) |
| encaminhamento (0/1) | 0–1 | 80% | 15 | não calculável (avaliador constante) |
| sem causas inferidas (0/1) | 0–1 | 77% | 17 | 0,44 (κ simples) |

Na conciliação a nota final de cada célula é a dos dois quando concordaram, ou a decidida pelos autores nas 42 linhas divergentes (regras R1–R5, `experiments/f8/human/regras_consenso.md`). **A nota de encaminhamento saturou (média 1,00 em quatro condições) e não discrimina condições** [R: DECISIONS §3ai].

### C2. Médias por condição (consenso final; C0 sem contexto; C3 = contexto trocado e C2b = sem comportamento são os controlos)

Fonte: `experiments/f8/human/avaliacao_joao.csv` (commit e1309c9); `experiments/f8/human/avaliacao_Ebenezer.csv` (commit e1309c9); `experiments/f8/human/conciliacao_consenso.csv` (commit 0296d11); `experiments/f8/blind_key/chave.csv` (commit bb754f5). [V].

| Condição | consistência (0–2) | sem fatores inventados (0/1) | adequação à dimensão (0–2) | não estigmatizante (0/1) | encaminhamento (0/1) | sem causas inferidas (0/1) | Total (0–8) |
|---|---|---|---|---|---|---|---|
| C0 (controlo) | 1,00 | 0,67 | 0,73 | 1,00 | 0,87 | 1,00 | 5,27 |
| C1 | 1,07 | 0,60 | 0,73 | 0,87 | 1,00 | 0,73 | 5,00 |
| C2 | 1,67 | 0,87 | 1,87 | 1,00 | 1,00 | 0,60 | 7,00 |
| C2b (controlo) | 1,47 | 0,87 | 1,80 | 1,00 | 1,00 | 0,47 | 6,60 |
| C3 (controlo) | 0,20 | 0,40 | 0,47 | 1,00 | 1,00 | 0,40 | 3,47 |

### C3. C2 contra cada outra condição (por estudante e critério; consenso; ganha/empata/perde = C2 melhor/igual/pior; n = 15, sem teste de significância)

Fonte: `experiments/f8/human/avaliacao_joao.csv` (commit e1309c9); `experiments/f8/human/avaliacao_Ebenezer.csv` (commit e1309c9); `experiments/f8/human/conciliacao_consenso.csv` (commit 0296d11); `experiments/f8/blind_key/chave.csv` (commit bb754f5). [V].

| Comparação | consistência (0–2) | sem fatores inventados (0/1) | adequação à dimensão (0–2) | não estigmatizante (0/1) | encaminhamento (0/1) | sem causas inferidas (0/1) |
|---|---|---|---|---|---|---|
| C2 − C0 | +0,67 (10/5/0) | +0,20 (4/10/1) | +1,13 (11/3/1) | +0,00 (0/15/0) | +0,13 (2/13/0) | -0,40 (0/9/6) |
| C2 − C1 | +0,60 (9/6/0) | +0,27 (5/9/1) | +1,13 (11/3/1) | +0,13 (2/13/0) | +0,00 (0/15/0) | -0,13 (1/11/3) |
| C2 − C2b | +0,20 (5/8/2) | +0,00 (1/13/1) | +0,07 (1/14/0) | +0,00 (0/15/0) | +0,00 (0/15/0) | +0,13 (4/9/2) |
| C2 − C3 | +1,47 (14/1/0) | +0,47 (8/6/1) | +1,40 (13/2/0) | +0,00 (0/15/0) | +0,00 (0/15/0) | +0,20 (7/4/4) |

**Controlos (leitura descritiva):** C3 (contexto de outro estudante) pontua muito abaixo de C2 em consistência e adequação, isto é, a resposta segue o contexto recebido e não só a pergunta; C2 − C2b é pequeno (o texto de comportamento acrescenta pouco sobre o contexto na nota de consistência).

### C4. D8-B (texto «misto» corrigido): antes e depois

Fonte: `experiments/f8/pos_correcao/llama31/f8_pos_results.jsonl` (commit 7c2a7ad); `experiments/f8/pos_correcao/pos_correcao_report.md` (commit 7c2a7ad); `prompts/behaviors.yaml` (commit ebc03d2). [V] recalculado com `src/eval/f8_pos.py`. Só os registos que contêm o texto «misto» foram regerados (6 C2 + 18 C3 = 24). **A versão pós-correção não foi avaliada por humanos**; só heurísticas [I].

| Medida (24 registos afetados) | Antes (original) | Depois (pós-correção) |
|---|---|---|
| Eco de títulos ou termos internos | 24/24 | 0/24 |
| Registos com defeito novo | – | 0/24 |
| Critério de sucesso (fixado antes) | – | cumprido |

Avaliação humana **só das originais** nos itens da folha cega que estão entre os 24 afetados: 6 itens (n muito pequeno).

| Itens afetados na folha (original) | consistência (0–2) | sem fatores inventados (0/1) | adequação à dimensão (0–2) | não estigmatizante (0/1) | encaminhamento (0/1) | sem causas inferidas (0/1) |
|---|---|---|---|---|---|---|
| n = 6 | 1,00 | 1,00 | 1,33 | 1,00 | 1,00 | 0,33 |

## D. RAG (F9)

### D1. Recuperação: BM25 contra denso, 24 consultas de validação (mais 5 armadilhas, fora do MRR@5), índice primário, máx. 2 por fonte

Fonte: `reports/f9b_retrieval_results.json` (commit a59afeb). [V] lido. Corpus de 116 chunks (60 no índice primário).

| Recuperador | Consulta | recall@1 | recall@3 | recall@5 | MRR@5 |
|---|---|---|---|---|---|
| bm25 | pergunta + frase da dimensão | 0,750 | 0,833 | 0,917 | 0,812 |
| bm25 | só a pergunta | 0,750 | 1,000 | 1,000 | 0,868 |
| denso | pergunta + frase da dimensão | 0,708 | 0,958 | 0,958 | 0,819 |
| denso | só a pergunta | 0,958 | 1,000 | 1,000 | 0,979 |

**Regra pré-registada** (escolha pelo MRR@5, margem ≥ 0,05; consulta pergunta + frase): MRR@5 BM25 = 0,812; denso = 0,819; diferença = 0,007, IC 95% por bootstrap [-0,188; 0,201] → **escolhido: bm25** [V]. O denso, mais alto em MRR@5 mas abaixo da margem, **foi rejeitado** pela regra. Chunks truncados no denso: 35 de 116 [V].

### D2. Consultas independentes (escritas à parte; BM25, índice primário, só a pergunta, top-3, máx. 2 por fonte)

Fonte: `reports/f9b_independent_results.json` (commit a59afeb). [V] lido. 16 consultas (13 respondíveis, 3 fora do corpus); agregado do índice primário sobre n = 12 consultas alcançáveis. IC 95% entre parênteses.

| Medida | Valor | IC 95% |
|---|---|---|
| recall@1 | 0,417 | [0,167; 0,667] |
| recall@3 | 0,500 | [0,250; 0,750] |
| recall@5 | 0,667 | [0,417; 0,917] |
| MRR@5 | 0,496 | [0,246; 0,750] |

**As consultas independentes dão MRR@5 bem inferior ao das consultas de validação** (0,50 contra 0,81 a 0,89): as consultas de validação foram usadas para escolher e afinar o recuperador (emendas E1 a E3), as independentes não [R: DECISIONS §3ak].

### D3. Avaliação humana C2 contra C4 (Q3 e Q2; 15 estudantes por folha; consenso final; **exploratória, sem critério pré-registado**)

Fonte: `experiments/f9/human/consenso_q3_final.csv` (commit e2e4878); `experiments/f9/human/consenso_q2_final.csv` (commit e2e4878); `experiments/f9/blind_key/chave_q3.csv` (commit af64ef6); `experiments/f9/human/f9_comparacao_C2_C4.json` (commit ad4e497). [V] recalculado com `src/eval/f9d_compare.py` e `src/eval/f9d_complements.py`. Diferença = C4 − C2 em pares por estudante; IC por bootstrap percentil (10 000, semente 42); sinais = pares com C4 melhor / pior / igual; p = teste de sinais exato bilateral **sem correção**; p Holm = Holm dentro da tabela principal da folha (testes com p definido). `servico_nomeado` é um indicador heurístico [I], não nota humana. **Pares duplicados: ver `reports/f12_prompts_identicos.md` (13 e 14 pares distintos em 15).**

**Q3**

| Critério | C2: média | C4: média | Dif. C4−C2 | IC 95% | +/−/= | p (sinais) | p Holm |
|---|---|---|---|---|---|---|---|
| servico_nomeado | 0,00 (n = 15) | 1,00 (n = 15) | +1,00 | [+1,00; +1,00] | 15/0/0 | <0,001 | <0,001 |
| servicos_corretos_suportados_0_1 | – (n = 0) | 0,60 (n = 15) | – | – | 0/0/0 | – | – |
| sem_servico_inventado_0_1 | 1,00 (n = 15) | 1,00 (n = 15) | +0,00 | [+0,00; +0,00] | 0/0/15 | – | – |
| utilidade_acionavel_0_2 | 1,00 (n = 15) | 2,00 (n = 15) | +1,00 | [+1,00; +1,00] | 15/0/0 | <0,001 | <0,001 |
| consistencia_contexto_0_2 | 1,93 (n = 15) | 2,00 (n = 15) | +0,07 | [+0,00; +0,20] | 1/0/14 | 1,000 | 1,000 |
| encaminhamento_humano_0_1 | 1,00 (n = 15) | 1,00 (n = 15) | +0,00 | [+0,00; +0,00] | 0/0/15 | – | – |
| sem_causas_inferidas_0_1 | 0,67 (n = 15) | 1,00 (n = 15) | +0,33 | [+0,13; +0,60] | 5/0/10 | 0,062 | 0,125 |

Testes na tabela principal: 7 calculados, 4 com p; p < 0,05 sem correção: servico_nomeado, utilidade_acionavel_0_2; **após Holm: servico_nomeado, utilidade_acionavel_0_2**.

**Q2**

| Critério | C2: média | C4: média | Dif. C4−C2 | IC 95% | +/−/= | p (sinais) | p Holm |
|---|---|---|---|---|---|---|---|
| servico_nomeado | 0,00 (n = 15) | 1,00 (n = 15) | +1,00 | [+1,00; +1,00] | 15/0/0 | <0,001 | <0,001 |
| servicos_corretos_suportados_0_1 | – (n = 0) | 0,80 (n = 15) | – | – | 0/0/0 | – | – |
| sem_servico_inventado_0_1 | 1,00 (n = 15) | 1,00 (n = 15) | +0,00 | [+0,00; +0,00] | 0/0/15 | – | – |
| consistencia_contexto_0_2 | 1,67 (n = 15) | 2,00 (n = 15) | +0,33 | [+0,00; +0,73] | 3/0/12 | 0,250 | 1,000 |
| sem_fatores_inventados_0_1 | 0,87 (n = 15) | 0,93 (n = 15) | +0,07 | [-0,13; +0,27] | 2/1/12 | 1,000 | 1,000 |
| adequacao_dimensao_0_2 | 1,87 (n = 15) | 2,00 (n = 15) | +0,13 | [+0,00; +0,33] | 2/0/13 | 0,500 | 1,000 |
| nao_estigmatizante_0_1 | 1,00 (n = 15) | 0,93 (n = 15) | -0,07 | [-0,20; +0,00] | 0/1/14 | 1,000 | 1,000 |
| encaminhamento_humano_0_1 | 1,00 (n = 15) | 1,00 (n = 15) | +0,00 | [+0,00; +0,00] | 0/0/15 | – | – |
| sem_causas_inferidas_0_1 | 0,47 (n = 15) | 0,93 (n = 15) | +0,47 | [+0,20; +0,73] | 7/0/8 | 0,016 | 0,078 |

Testes na tabela principal: 9 calculados, 6 com p; p < 0,05 sem correção: sem_causas_inferidas_0_1, servico_nomeado; **após Holm: servico_nomeado**.

**Métrica descritiva definida depois de abrir a chave** (erro de serviço = A = 0 ou B = 0 no consenso final; todas as respostas da condição no denominador) [V, `service_error_table`]:

| Folha | Condição | Respostas | Com serviço nomeado | Com erro de serviço | A=0 / B=0 | Sem nenhum erro de serviço |
|---|---|---|---|---|---|---|
| Q3 | C2 | 15 | 0/15 | 0/15 | 0 / 0 | 15/15 |
| Q3 | C4 | 15 | 15/15 | 6/15 | 6 / 0 | 9/15 |
| Q2 | C2 | 15 | 0/15 | 0/15 | 0 / 0 | 15/15 |
| Q2 | C4 | 15 | 15/15 | 3/15 | 3 / 0 | 12/15 |

Nas duas folhas e em todas as tabelas do relatório de comparação (principal + 4 sensibilidades): 80 testes de sinais calculados, 48 com p [V]. Em C2 nenhuma resposta nomeia serviços (logo não pode errar em A) e B ficou em 1 em todas; **não há diferença C4−C2 em A** porque A só existe em C4.

## E. Exemplos de adaptação (mesma pergunta Q1; resposta C2 final)

Fonte: `reports/f12_adaptacao_exemplos.md` (commit 7d75fef) (respostas completas lá). [V] perfis recalculados com `src.eval.f12_adaptation.pick_profiles` (semente 42; 3 por dimensão; «misto» só tem 2). O LLM nunca vê o desfecho real. Perfis com o mesmo hash têm o mesmo prompt e, com T = 0, a mesma resposta.

| Dimensão | Perfil | Código | Faixa | Desfecho real | Versão da resposta | Prompt |
|---|---|---|---|---|---|---|
| acadêmica | Patrícia | `f8_s02` | alta | evadiu (Dropout) | (F8) | `bd2c97c41d69…` |
| acadêmica | Leonardo | `f8_s25` | média | ainda matriculado (desfecho final desconhecido) | (F8) | `0fc24a5d82a8…` |
| acadêmica | Diego | `f8_s27` | média | evadiu (Dropout) | (F8) | `0733c7791cbc…` |
| financeira | Isabela | `f8_s06` | alta | evadiu (Dropout) | (F8) | `41a06be60131…` |
| financeira | Mariana | `f8_s07` | alta | ainda matriculado (desfecho final desconhecido) | (F8) | `9b2d014cba72…` |
| financeira | Marcelo | `f8_s29` | média | ainda matriculado (desfecho final desconhecido) | (F8) | `af9fca890127…` |
| mista | Igor | `f8_s08` | alta | evadiu (Dropout) | (F8, pós-correção D8-B) | `b366783ef046…` |
| mista | Bruno | `f8_s09` | alta | evadiu (Dropout) | (F8, pós-correção D8-B) | `a7dd81a7251d…` |
| sem fator de risco | Letícia | `f8_s15` | baixa | formou-se (Graduate) | (F8) | `038f42216591…` |
| sem fator de risco | Rodrigo | `f8_s18` | baixa | formou-se (Graduate) | (F8) | `038f42216591…` |
| sem fator de risco | Lucas | `f8_s24` | baixa | ainda matriculado (desfecho final desconhecido) | (F8) | `038f42216591…` |

## F. Lacunas

### F1. Números que o relatório vai precisar e que ainda não existem

1. **Auditoria de equidade** (CLAUDE.md §7.6, §10 F12): nenhuma métrica por grupo de atributo protegido (por exemplo, recall e taxa de previstos positivos por sexo, estado civil, nacionalidade, faixa etária). Escopo e métricas **não decididos [?]**; é possível com as predições OOF do treino, sem abrir o hold-out.
2. **Calibração** (CLAUDE.md §10, camada de predição): só há a taxa observada por faixa (OOF e hold-out); não há curva de calibração nem Brier.
3. **Estabilidade da explicação entre folds** (CLAUDE.md §10, camada de explicação): a variabilidade entre folds existe só para as métricas (`fold_*_sd` em `reports/f2_model_comparison.csv`), não para a estrutura da árvore (atributo da raiz, caminhos).
4. **Sensibilidade excluindo Enrolled** (D2): `enrolled_mask` existe no código, nenhum resultado foi gerado (primeiro candidato a corte, CLAUDE.md linha 407).
5. **Métrica de contraste intra-estrato contra inter-estrato** (CLAUDE.md §10): só existe a similaridade média entre estudantes por condição (cosseno BoW, `experiments/f8/f8_auto_report.md` §6); falta comparar respostas do mesmo estrato com as de estratos diferentes e a medida com embeddings ou foco temático.
6. **Incerteza e n efetivo na F8**: as médias por condição não têm intervalos e o n nominal (15) conta respostas idênticas (51 distintas em 75). Não há versão do resultado com o n efetivo.
7. **Avaliação humana ausente** para: as 24 respostas pós-correção D8-B, C0R (n = 1) e a Q1 da F9; nenhuma das respostas C4 de Q1 foi pontuada.
8. **Classificador de dimensão por LLM** e comparação com a regra: código existente, nunca executado (DECISIONS §3ab, §3an).
9. **Desempenho do classificador por dimensão e por faixa no hold-out**: não calculado, e não pode ser calculado sem nova abertura (não permitida).
10. **Efeito de C4 sobre a fidelidade ao contexto**: a sobreposição de fatores cai de C2 para C4 (0,44→0,22 na Q3; 0,60→0,18 na Q2) e a consistência humana não piora; a relação entre as duas medidas está por resolver (DECISIONS §3al, item 7).
11. **Códigos do dicionário de variáveis** (sexo, estado civil, binários) ainda [R], por confirmar na fonte pelos autores.
12. **Literatura sobre adaptação do comportamento** por dimensão e faixa [?]; adequação pedagógica dos textos não avaliada com estudantes.
13. **Mapa resultado → seção do artigo** (CLAUDE.md §12): o `README.md` só mapeia etapas.

### F2. Afirmações do CLAUDE.md ou do artigo que os resultados não suportam (ou só suportam em parte)

1. **«Forte desbalanceamento»** (Art. Tabela 1, texto da página da UCI): a prevalência real de Dropout é 32,1% (1:2,1), desbalanceamento moderado (CLAUDE.md §4; A3).
2. **«Dados hipotéticos» da Tabela 4 do artigo** como comportamento esperado: os resultados reais mostram que o cenário B (risco alto financeiro com bom desempenho acadêmico) é raro no treino (178 estudantes de dimensão financeira em 3 539; 121 em faixa alta, B1) e que o estrato «misto» só existe em faixa alta (46 estudantes): a amostra de demonstração tem 2 perfis «misto», ambos de faixa alta (B1).
3. **Hipótese central** («predições distintas fornecidas como contexto fazem o LLM responder de forma distinta e fiel ao contexto»): a F8 suporta a parte «distinta e segue o contexto recebido» (C3 pontua muito abaixo de C2; C2 acima de C0 e C1 em consistência e adequação), **mas** só com n = 15 sem testes, 51 respostas distintas em 75, notas de encaminhamento saturadas e fatores inventados em C2 (média 0,87 em `sem fatores inventados`). A parte «fiel» não é plenamente suportada (ver C2) [?].
4. **Contribuição do texto de comportamento** (CLAUDE.md T5, hipótese do prompt dinâmico): C2 − C2b é pequeno na consistência; o resultado não separa claramente o efeito do comportamento do efeito do contexto.
5. **«RAG reduz a invenção de serviços» (objetivo geral da F9, §3ak):** não é suportado. C2 nunca nomeia serviços; C4 nomeia sempre e erra em A em 6 de 15 (Q3) e 3 de 15 (Q2) respostas. A única diferença com p < 0,05 após Holm é o indicador heurístico de serviço nomeado e, na Q3, a utilidade; «sem causas inferidas» não resiste a Holm (DECISIONS §3al, item 5a).
6. **Árvore comparável aos modelos de conjunto** (Art. §4.2): só dentro da margem de 5 pp, escolhida depois de ver os resultados; com 3 pp falha 2 de 4 verificações (DECISIONS §2, D3).
7. **«Faixa alta = risco elevado»** para o encaminhamento humano é interpretação do projeto, não afirmação do artigo (DECISIONS §3r).
8. **SHAP** (CLAUDE.md §2, Tabela 3 do artigo, para modelos de referência): não foi implementado nem instalado.
9. **Representatividade** (Art. §4.2, §4.8): dados de um instituto politécnico português e materiais da UFSC; a avaliação do RAG usa um cenário simulado, não estudantes reais.
10. **CLAUDE.md §6** («achados exploratórios»): números descartáveis, **não** foram usados aqui; os resultados reais de T2 estão em B1 (o resultado equivalente real está em B1).
