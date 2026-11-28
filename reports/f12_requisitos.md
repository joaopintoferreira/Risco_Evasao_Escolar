# F12: o que a F12 exige (CLAUDE.md e docs/DECISIONS.md) e o estado atual

> Escrito em 2026-11-10 a partir da leitura de `CLAUDE.md` e `docs/DECISIONS.md`. Estado conferido no repositório (ficheiros e `grep`), não copiado de relatórios. **Feito** = existe e foi verificado; **Parcial** = existe parte; **Falta** = não encontrado; **Opcional** = o próprio documento o torna condicional ou cortável.
> A F12 corre em CPU (CLAUDE.md §14). Janela no calendário: 22–29/11/2026; reserva 29/11–2/12; **entrega final 2/12/2026** (CLAUDE.md §16, linhas 402 e 424).

## 1. Entregas da F12 (CLAUDE.md §10, tabela, linha 310)

| Exigência | Fonte | Estado | Evidência ou lacuna |
|---|---|---|---|
| Relatório em `reports/` com resultados **positivos e negativos** | CLAUDE.md:310, :355 | **Falta** (prosa final) | Existe o material de base: `reports/f12_resultados_consolidados.md` (tabelas, sem prosa), `reports/f12_prompts_identicos.md`, `reports/f12_adaptacao_exemplos.md`, `reports/f12_dicionario_variaveis.md`, `reports/f12_tabela_comportamentos.md`. A redação final do relatório não existe |
| **Limitações** no relatório | CLAUDE.md:310, :355 | **Parcial** | Dispersas: DECISIONS §3ad, §3ae, §3ai, §3al (itens 5–7), §3am, §3an. Falta reuni-las numa secção única |
| **Mapeamento para a seção de Resultados do artigo** | CLAUDE.md:310; `README.md` mapa etapa→fonte (CLAUDE.md:356) | **Parcial** | O `README.md` tem o mapa etapa→fonte até F11; não há mapa resultado→seção do artigo (Art. §4.8) |
| `README.md` atualizado, cada resultado ligado ao `Art. §` | CLAUDE.md:356 | **Parcial** | Atualizado em 2026-10-28 e 2026-11-10 (interface, F12); sem o mapa para a seção de Resultados |
| **Auditoria de equidade**, etapa separada (atributos protegidos só aqui) | CLAUDE.md:166 (regra 7.6), :310 | **Falta** | Nenhum código, relatório nem decisão sobre ela (`grep` de equidade/fairness só encontra os avisos «sexo e estado civil não entram no modelo»). Os atributos protegidos estão fora de M2 e do contexto; a auditoria exigiria predições por grupo (por exemplo, OOF do treino, sem abrir o hold-out). **Escopo e métricas não decididos [?]** |

## 2. Avaliação em três camadas (CLAUDE.md §10, linhas 327–333; Art. §4.8)

| Camada / item | Estado | Evidência ou lacuna |
|---|---|---|
| **Predição**: precisão, recall, F1, AUC | **Feito** | `reports/f2_*.csv`, `reports/f2_report.md`; hold-out aberto uma vez: `reports/f2_holdout_report.md` (AUC 0,881; PR-AUC 0,800) |
| **Predição**: calibração | **Parcial** | Há taxa observada por faixa (OOF e hold-out; `reports/f2_bands_S2_M2.csv`, `data/processed/band_rates_oof.json`) e a nota «não é probabilidade individual calibrada». Não encontrei curva de calibração nem Brier (`grep`) |
| **Explicação**: profundidade e nº de condições do caminho | **Feito** | `reports/f3_path_types.csv` (`n_conditions` por folha), `reports/f3_report.md` |
| **Explicação**: estabilidade entre folds | **Falta** | Nenhum código nem relatório (`grep` de estabilidade/stability sem resultados) |
| **Explicação**: concordância com SHAP nos modelos de conjunto «se instalado» | **Opcional** | SHAP não está em `requirements.txt` nem foi usado; o CLAUDE.md só o pede se instalado |
| **Resposta**: 6 critérios (consistência, sem fatores inventados, adequação à dimensão, não estigmatizante, encaminhamento, sem causas) | **Feito** | Avaliação humana cega da F8 (75 itens, dois autores): `experiments/f8/human/`, DECISIONS §3ah–§3ai |
| **Resposta**: checagens automáticas e determinísticas | **Feito** | `src/eval/f8_auto.py`, `src/eval/f8_checks.py`, `src/eval/rag_checks.py`; `experiments/f8/f8_auto_report.md`, `reports/f9d_results_report.md` (heurísticas [I]) |
| **Resposta**: avaliação manual pelos dois autores, **com taxa de concordância** | **Feito** | F8: `experiments/f8/human/f8_human_report.md`; F9 (Q3 e Q2): `experiments/f9/human/f9_human_report.md` |
| **Resposta**: LLM como juiz, «só como apoio e com cautela» | **Opcional** | Não usado; o CLAUDE.md só o permite como apoio |
| **Métrica de contraste** (respostas do mesmo estrato mais parecidas entre si que entre estratos; C2 contra C0, C1, C3) | **Parcial** | Há similaridade entre estudantes por condição (cosseno BoW, `experiments/f8/f8_auto_report.md` §6; `contrast_tfidf` em `src/eval/f8_analyze.py`). O CLAUDE.md sugere embeddings ou foco temático; **a comparação intra-estrato contra inter-estrato não foi calculada** (a medida atual é média por pares de estudantes por condição) |

## 3. Decisões e cortes que afetam a F12

| Exigência | Fonte | Estado | Nota |
|---|---|---|---|
| **Sensibilidade excluindo Enrolled** (D2) | CLAUDE.md:196 (§8.1 D2); cortável em :407 | **Falta; opcional (primeiro candidato a corte)** | `enrolled_mask` existe em `src/data/loader.py`, mas nenhum relatório a usa (`grep` em `src/` e `reports/`) |
| XGBoost e S3 na F2 | CLAUDE.md:407 (ordem de corte) | **Feito** (XGBoost); S3 como sensibilidade | `reports/f2_model_comparison.csv`; não foram cortados |
| Classificador de dimensão por LLM (F7) | CLAUDE.md:407 | **Cortado, trabalho futuro** | Código existe e não foi executado (DECISIONS §3ab, §3an) |
| Amostra mínima por estrato (F8) | CLAUDE.md:407 | **Feito** | `experiments/f8/sample.json`; «misto» tem só 2 perfis (limitação declarada) |
| Reportar a raridade do estrato financeiro / T2 como resultado (D8, «depende da árvore») | CLAUDE.md:§3 T2, §8 D8 | **Feito**; falta redigir | `reports/f5_dimension_report.md`, DECISIONS §3p |
| Resultados negativos com a mesma ênfase | CLAUDE.md:355 | **A redigir** | Há negativos documentados: C3 segue o contexto trocado, C2 não separa de C2b na consistência, diferença C4−C2 sem resistência a Holm (§3al, 5a), aumento do eco no «misto» (D8-B) |
| Cada fase declara se cabe no prazo e o que se corta | CLAUDE.md:§16 | **Falta para a F12** | A fazer ao começar a redação |

## 4. Pendências abertas em docs/DECISIONS.md que a F12 herda

| Pendência | Fonte | Estado |
|---|---|---|
| §3al (consenso e leitura da F9) continua **rascunho** para validação dos autores | DECISIONS:567 | **Falta validar** |
| Revisão de `prompts/system_prompt.md` | DECISIONS:656 (tabela de pendências) | **[P] por rever** |
| Códigos do dicionário (sexo, estado civil, binários) | DECISIONS §3an | **[R]** até confirmação na fonte |
| Literatura sobre adaptação do comportamento por dimensão e faixa | DECISIONS §3an | **[?]** lacuna |
| Acessibilidade e aspeto no navegador | DECISIONS:§3am | **[?]** |
| Relação entre sobreposição de fatores (cai de C2 para C4) e consistência humana | DECISIONS §3al, item 7 | **Pergunta aberta [?]** |
| Pontuação de C0R por humanos | DECISIONS §3al (6g) | **Não feita** (n = 1) |
| Q1 da F9 sem avaliação humana | DECISIONS §3al (5) | **Não feita** |

## 5. Entregas gerais do projeto

| Item | Fonte | Estado |
|---|---|---|
| Reprodutibilidade: seed, versões pinadas, índices em disco, hash do CSV | CLAUDE.md:163 | **Feito**: `requirements.txt` e `requirements-colab.txt` pinados; `data/processed/split_indices.json`; testes de hash congelado (`tests/test_frozen.py`, `tests/test_f11_frozen.py`) |
| Logs completos do LLM (prompt, parâmetros, saída) | CLAUDE.md:§7.10 | **Feito**: `experiments/f7*`, `f8`, `f9` (JSONL íntegros) |
| Hold-out aberto uma única vez | CLAUDE.md:§7.4 | **Feito**: `data/processed/holdout_opened.json` (DECISIONS §3h, §3i) |
| Interface Gradio (duas vistas, obrigatória) | CLAUDE.md:§15 | **Feito**, em replay (modo final; DECISIONS §3an) |
| Entrega final | CLAUDE.md:402 | **2/12/2026** |
