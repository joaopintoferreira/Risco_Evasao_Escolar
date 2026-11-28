# Matriz de rastreabilidade: exigências, estado e evidência

> Gerada em 2026-11-14. Três fontes: (1) `docs/Transcrição revisada.odt` (lida por inteiro, extraída do ODT; o ficheiro não é versionado nem copiado); (2) texto de `artigo_final.tex` (Desenvolvimento e Implementação, Avaliação, Conclusão); (3) objetivos geral e específicos do mesmo artigo. **Estado**: Feito / Parcial / Não feito / Fora do escopo por decisão. «Verificado nesta execução» significa que o comando foi corrido por mim hoje (§V); o resto da evidência é um ficheiro, função, teste (a suite passou, §V.1) ou commit. Marcas do projeto: [V] verificado, [R] relatado, [I] inferido, [?] por verificar.
>
> Limites: não reexecuto o LLM (sem GPU), por isso as respostas vêm dos logs dos autores; o conteúdo das 540 mensagens enviadas é reconstruído por código e o hash confere com o registrado.

## Resumo

| Fonte | Linhas | Estados |
|---|---|---|
| (1) Transcrição (T) | 31 | Feito: 21 · Parcial: 5 · Não feito: 0 · Fora do escopo por decisão: 5 |
| (2a) Desenvolvimento e Implementação (D) | 44 | Feito: 37 · Parcial: 6 · Não feito: 0 · Fora do escopo por decisão: 1 |
| (2b) Avaliação (V) | 26 | Feito: 21 · Parcial: 4 · Não feito: 1 · Fora do escopo por decisão: 0 |
| (2c) Conclusão (C) | 7 | Feito: 5 · Parcial: 1 · Não feito: 0 · Fora do escopo por decisão: 1 |
| (3) Objetivos (G) | 7 | Feito: 5 · Parcial: 2 · Não feito: 0 · Fora do escopo por decisão: 0 |
| **Total** | **115** | Feito: 89 · Parcial: 18 · Não feito: 1 · Fora do escopo por decisão: 7 |

Cada linha da fonte (2) é uma afirmação do texto que compromete o trabalho (um número, uma escolha ou um procedimento); as descrições sem compromisso verificável não foram transformadas em linhas.

## 1. Transcrição: pedidos do professor

| ID | Exigência (texto literal) | Estado | Evidência | Motivo e onde está registado (Parcial, Não feito, Fora do escopo) |
|---|---|---|---|---|
| T01 | [02:29] «Então na interface vão ser aquelas perguntas fixas, não vai ser uma coisa ao vivo, em que se entra com um prompt e ele responde?» | **Feito** | Interface em replay com perguntas fixas Q1–Q3 (`configs/config.yaml`, `src/app/ui.py`); verificado nesta execução (só `--mode replay`, ver §V) |  |
| T02 | [02:57] «para a disciplina, vocês não precisam desenvolver o sistema de interação. Vocês podem ficar com a perspectiva de observar a adaptação e o comportamento do agente conversacional em relação a esse input do modelo de predição de evasão» | **Feito** | Replay como modo final: `docs/DECISIONS.md` §3an; `tests/test_f12_profiles.py::test_cli_offers_only_replay`, `::test_no_novo_caso_tab_or_free_text_even_with_a_live_core`; artigo §4.2 (Interface) |  |
| T03 | [03:16] «para a mesma interação, modificar o indivíduo que vai passar pelo sistema de predição de evasão; ele dá a classificação, isso é incorporado no prompt e, para a mesma interação, vocês precisariam mostrar no final interações diferentes» | **Feito** | Parte B do teste do mecanismo e `reports/f12_adaptacao_exemplos.md`; `tests/test_f12_profiles.py::test_contrast_choices_and_compare_by_outcome`; verificado nesta execução (Dropout vs Graduate, Q1–Q3: prompts e respostas diferentes) |  |
| T04 | [03:16] «o classificador tem a justificativa da árvore de decisão … e, para aquele que vai evadir, interações em que ele teria um comportamento diferente» | **Feito** | Caminho de decisão no bloco [CAMINHO] do prompt (`src/explain/path.py`, `src/context/builder.py`); prompt impresso no apêndice A |  |
| T05 | [03:59] «O projeto de vocês é fundamentado nisso, principalmente nessas classes de evasão e, talvez, naquele rastreamento da ramificação de uma árvore de decisão» | **Feito** | `src/explain/`, `src/dimension/rules.py`; `reports/f3_report.md`, `reports/f5_dimension_report.md` |  |
| T06 | [04:16] «Essa parte do modelo preditivo, que é antes de interagir com a LLM, vocês conseguiram já resolver? Está funcional?» | **Feito** | `src/models/`, `reports/f2_report.md`, `reports/f2_holdout_report.md` (AUC 0,881); `tests/test_models.py` |  |
| T07 | [04:56] «é interessante olhar só os registros que têm explícito a evasão ou não … e testar com eles» | **Parcial** | Os 30 perfis são registros reais do treino com `Target` conhecido (`src/app/profiles.py`, `tests/test_f12_profiles.py::test_outcomes_counts_and_only_training_rows`); o contraste Dropout vs Graduate exclui Enrolled | 10 dos 30 perfis são «Enrolled» (desfecho final desconhecido): a amostra foi estratificada por faixa e dimensão, não por desfecho explícito. Registado em `docs/DECISIONS.md` §3an (decisão 2) e no artigo §4.2/§5 |
| T08 | [05:13] «Primeiro introduz … que quem está falando é o Joãozinho, que tem uma entrada no dataset … e tem a classe específica … Aí depois pega uma outra, a Mariazinha … e mostra a mesma interação — exatamente as mesmas mensagens» | **Feito** | Parte B, modo «desfecho»: mesma pergunta, um Dropout e um Graduate (`src/app/core.py::compare_students`); verificado por execução, ver §V.3 |  |
| T09 | [05:55] «de como ele altera o comportamento: que alterações de comportamento ele vai ter a partir dessa informação … como a literatura tem algum trabalho que fale sobre a personalização de interações» | **Parcial** | Tabela de comportamentos aprovada (`prompts/behaviors.yaml`, `reports/f12_tabela_comportamentos.md`); busca limitada de literatura no artigo §4.2 (arevalo2026, pereira2026, bird2019) | Não há literatura que fundamente adaptar tom/conteúdo à dimensão e à faixa; adequação pedagógica dos textos não avaliada com estudantes. Registado em `docs/DECISIONS.md` §3an e §3ao e no artigo (Limitações) |
| T10 | [07:47] «“Como se preparar para as próximas semanas?”, “Terei recursos?”, “Tenho alguma dificuldade em acompanhar o curso?”, “O que você sugere que eu faça?”» | **Feito** | Três perguntas fixas em `configs/config.yaml` (Q1 organização, Q2 dificuldade, Q3 serviços/apoios) | «Terei recursos?» não consta literalmente; Q3 («Quais serviços ou apoios …») é a aproximação |
| T11 | [07:12] «a grande contribuição … é dar essa informação para o modelo de linguagem, para ver como ele vai se comportar em relação a ter essa informação adicional» | **Feito** | Experimento de contraste C0–C3 e C2b (450 gerações, `experiments/f8/llama31/`), análise humana cega (`experiments/f8/human/f8_human_report.md`); artigo §5.2 |  |
| T12 | [08:51] «tentem fazer também com o dataset do modelo original de evasão que vocês pegaram» | **Feito** | Base UCI (`data/raw/`, `src/data/loader.py`); `tests/test_loader.py` |  |
| T13 | [10:43] «essas informações sejam recuperadas de alguma forma … a partir do momento que ele entende “é a Maria”, ele recupera as informações … e passa para um classificador, para definir em qual dessas classes a pessoa se enquadra» | **Feito** | Nome fictício → registro → classificação por código (`src/app/profiles.py`, `src/service/provider.py`, `src/app/core.py`); vista pipeline passo 1–3; `tests/test_f12_pipeline_view.py` | Em replay, a geração do LLM é pré-gravada; o contexto e o prompt são reconstruídos por código e o hash coincide com o registrado (450 + 90) |
| T14 | [11:21] «passa a Maria e a pergunta, mas não passa qual é a classe da pessoa. Ela vai ter que descobrir.» | **Parcial** | O LLM nunca recebe o desfecho real do registro (0 ocorrências em 540 prompts, §V.4; `tests/test_f12_profiles.py::test_name_never_enters_any_prompt`, `tests/test_f11_privacy.py`). Recebe, porém, a faixa prevista (ALTA/MÉDIA/BAIXA), o caminho e, em C2/C3/C4, a dimensão do risco (rótulo entre parênteses mais texto de comportamento) | A frase é ambígua e o próprio professor diz depois (11:47, 12:05) que o modelo recebe «a pergunta e mais a classe» vinda do classificador. O LLM não «descobre» a classe: a classe é calculada por código (T5 da transcrição/CLAUDE.md §9.4). Ver §V.4 e decisão pendente 1 |
| T15 | [11:47] «classifica e passa para o modelo a pergunta e mais a classe … essa classe vem do mecanismo de classificação que está no pipeline anterior» | **Feito** | Faixa e dimensão vêm da árvore e da regra (`src/context/`, `src/dimension/rules.py`); prompt impresso no apêndice A |  |
| T16 | [12:13] «passam duas, três pessoas por classe, só para fazer a demonstração» | **Feito** | `reports/f12_adaptacao_exemplos.md` (três por dimensão, dois na «mista»); Parte B da interface |  |
| T17 | [12:13] «a grande questão é talvez testar o modelo de classificação» | **Feito** | Hold-out aberto uma vez: AUC 0,881, PR-AUC 0,800 (`reports/f2_holdout_report.md`, `data/processed/holdout_opened.json`); `tests/test_split.py` (segunda abertura levanta `PermissionError`) | A «90%» da transcrição é um exemplo do professor, não resultado nosso (`docs/DECISIONS.md` §3an) |
| T18 | [12:45] «usa os próprios registros do dataset português: pega e atribui ao ID … Joãozinho, Mariazinha» | **Feito** | `data/demo/profile_names.json`, `src/app/profiles.py`; `tests/test_f12_profiles.py` (nomes determinísticos, 36 nomes, semente 42) |  |
| T19 | [12:45] «testa o sexo e tal, para dar semântica ao nome; se tem a informação do sexo no dataset, dá o nome para esses IDs» / [14:16] «pega pelo sexo, tipo dois, três do sexo feminino, e atribui» | **Fora do escopo por decisão** | Sorteio dos nomes sem usar `Gender` nem outro atributo (`tests/test_f12_profiles.py::test_name_draw_uses_no_record_attribute`) | `Gender` é atributo protegido (CLAUDE.md §7.6). Registado em `docs/DECISIONS.md` §3an (decisão 1) |
| T20 | [13:49] «Tem que ver lá no dataset o que é o um, o que é o zero.» / [15:17] «Tem que entender o que é cada um desses binários.» | **Parcial** | `reports/f12_dicionario_variaveis.md`; semântica das seis flags binárias confirmada pelos autores em 2026-10-23 (CLAUDE.md §8.1) | Códigos de sexo e estado civil seguem [R] até confirmação na fonte (Realinho et al. 2022, Tabelas A1, A8–A10). Registado em `docs/DECISIONS.md` §3an, §4 e no artigo §4.2 |
| T21 | [14:37] «A abordagem vai ter que associar esse nome ao registro na planilha, passar pelo processo de classificação … pega a classificação e a pergunta e passa para o modelo responder. Aí fica o pipeline completo de execução.» | **Feito** | Pipeline completo em código (`src/service/service.py` (`AssistantService`), `src/app/core.py`); `tests/test_f11_integration.py` | Execução ao vivo com o LLM existe só como código testado com backend falso; o modo final é replay (T02) |
| T22 | [16:16] «essas integrações que eu estou sugerindo que vocês façam no mesmo código, no mesmo pipeline — que é o mais interessante do trabalho de vocês» | **Feito** | Um único fluxo em `src/` (dados → árvore → contexto → prompt dinâmico → LLM → interface); `tests/test_f11_integration.py` |  |
| T23 | [16:20] «já tem um modelo, tipo um Random Forest, que faz classificação … então usa pronto.» | **Fora do escopo por decisão** | Árvore treinada do zero, com RF/XGBoost/LR como referência (`reports/f2_model_comparison.csv`) | Árvore de profundidade 5 porque o caminho de decisão é a explicação. Registado em `docs/DECISIONS.md` §3an («Divergência sobre Random Forest»); rota «modelo pronto» = plano B (CLAUDE.md T7) |
| T24 | [16:45] «talvez tenha que olhar para a ramificação da árvore — se é uma ramificação relacionada a questões financeiras — para fazer a classificação “evasão por questões financeiras”» | **Feito** | `src/dimension/rules.py` (B1, eps 0,05, N 10 pp); `reports/f5_dimension_report.md`; `tests/test_dimension.py` |  |
| T25 | [17:34] «Target é só binário, né? … como chegar naquelas classes, talvez seja uma questão também de usar o próprio modelo para fazer essa classificação» | **Feito** | Alvo binário (D2); classes (dimensão) por regra determinística; classificador por LLM não executado (T27) |  |
| T26 | [17:59] «vocês conseguem recuperar a inferência também — qual é a regra dele?» / [18:37] «como se fosse uma regra lógica que descreve o porquê» | **Feito** | `src/explain/path.py` (`decision_path`); `tests/test_explain.py::test_1_conditions_reconstruct_leaf_and_prediction`, `::test_2_agrees_with_export_text` |  |
| T27 | [18:54] «se vocês perguntarem para o próprio modelo — o Llama — “ah, essa regra, a qual dessas classes?” — elas são quatro — ele vai te dar a classe certinha» | **Fora do escopo por decisão** | Código existe e não foi executado (`src/dimension/llm_classifier.py`, `src/eval/f7_runner.py`) | Cortado pela ordem de corte aprovada (CLAUDE.md §16). Registado em `docs/DECISIONS.md` §3ab e §3an; artigo §4.2 e Conclusão (trabalho futuro) |
| T28 | [19:08] «só passar isso e, na engenharia de prompt, dar o conjunto de classes e a pergunta direto: ele já classifica e responde a pergunta de acordo com a classificação» | **Fora do escopo por decisão** | Não implementado: o projeto escolhe o comportamento por código (tabela), não pelo LLM | Desenho diferente do adotado (CLAUDE.md T5). Registado em `docs/DECISIONS.md` §3an («Sugestões 17 e 18») |
| T29 | [19:29] «usar aquele dataset que vocês construíram, onde vocês definiram as classes … mas daí vocês usam esse mesmo modelo para fazer a classificação» | **Feito** | Classes (dimensões) definidas por regra e aplicadas aos registros da UCI classificados pelo mesmo modelo (`reports/f5_leaf_classification.csv`) |  |
| T30 | [20:21] «agora é só a entrega final mesmo: finalizar a implementação, avaliar e botar essa avaliação no relatório» | **Parcial** | Implementação e avaliação concluídas (`reports/`, `experiments/`); texto em `artigo_final.tex`/`artigo_limpo.tex` | Pendentes: 11 `[REF?]` em `docs/relatorio/pendencias_artigo.md`; compilação em PDF não feita (sem pdflatex) |
| T31 | [17:13] «dá para, talvez, a gente escrever alguma coisa, eventualmente submeter, se vocês quiserem» | **Fora do escopo por decisão** | Sem ação nesta fase | Oferta, não exigência; registada em `docs/DECISIONS.md` §3an |

## 2. Texto da entrega: Desenvolvimento e Implementação

| ID | Exigência (texto literal) | Estado | Evidência | Motivo e onde está registado (Parcial, Não feito, Fora do escopo) |
|---|---|---|---|---|
| D01 | «O nome de cada perfil é um rótulo sorteado … o modelo de linguagem nunca o vê.» | **Feito** | Verificado: 0 ocorrências em 540 prompts (§V.4); `tests/test_f12_profiles.py::test_name_never_enters_any_prompt` |  |
| D02 | «O desfecho real do registro … aparece só na vista do avaliador e nos relatórios, e o modelo de linguagem também nunca o recebe.» | **Feito** | Verificado: 0 termos do desfecho real em 540 prompts (§V.4); `tests/test_f12_profiles.py::test_student_view_never_shows_outcome_or_internal_code` |  |
| D03 | «As etapas do pipeline são: (1) … (7) avaliação das predições, das explicações e das respostas.» | **Feito** | `src/data`, `src/models`, `src/explain`, `src/context`, `src/retrieval`, `src/eval`; fases F1–F12 no `README.md` (mapa etapa → fonte) | Etapa de explicação: estabilidade entre folds e concordância com SHAP não foram feitas (ver V25) |
| D04 | «O contexto é construído em quatro blocos (predição, caminho de decisão, fatores acionáveis e limitações com política de comunicação).» | **Feito** | `src/context/builder.py`, `src/context/templates.py`; `tests/test_context.py`; prompt no apêndice A |  |
| D05 | «O texto de comportamento e a política vão na mensagem de sistema, e o contexto, os materiais e a pergunta, na mensagem do usuário.» | **Feito** | Verificado no prompt impresso (apêndice A): `[SYSTEM]` com POLÍTICA e COMPORTAMENTO; `[USER]` com CONTEXTO, MATERIAIS e PERGUNTA |  |
| D06 | «O conjunto … com 4.424 estudantes e 36 atributos … treino (3.539 estudantes) e hold-out (885), estratificados, com semente 42» | **Feito** | `src/data/loader.py`, `src/data/split.py`, `data/processed/split_indices.json`; `tests/test_loader.py`, `tests/test_split.py` |  |
| D07 | «escolhas de modelo, limiar e cenário usaram apenas validação cruzada estratificada de 5 partições no treino» | **Feito** | `src/models/run_f2.py`, `reports/f2_report.md`; `tests/test_explain.py::test_8_holdout_untouched` |  |
| D08 | «Estudantes com situação matriculado contam como não evasão … a análise de sensibilidade sem esse grupo não foi feita.» | **Parcial** | Declarado como limitação; `enrolled_mask` em `src/data/loader.py` sem uso em relatórios | Sensibilidade sem Enrolled cortada (CLAUDE.md §16, primeiro corte; `docs/DECISIONS.md` §3ae/§3an). Artigo §4.2 e Limitações |
| D09 | «O momento da predição é o final do primeiro semestre … O modelo usa nove atributos acionáveis» | **Feito** | `configs/config.yaml` (cenário S2, M2), `catalog/feature_catalog.yaml`; `tests/test_catalog.py` |  |
| D10 | «Atributos protegidos … não entram no modelo, no contexto do modelo de linguagem nem na interface.» | **Feito** | `tests/test_context.py::test_02_no_protected_attribute_or_value_in_any_block`, `tests/test_f11_privacy.py::test_no_protected_attribute_in_any_view_or_prompt` |  |
| D11 | «árvore de decisão … de profundidade 5, com pelo menos 20 estudantes por folha e ponderação balanceada das classes» | **Feito** | `configs/config.yaml`, `src/models/tune.py`; `tests/test_tune.py`, `tests/test_explain.py::test_9_tree_identity` |  |
| D12 | «A pontuação … é a fração não ponderada de evasão entre os estudantes de treino da mesma folha» | **Feito** | `src/explain/tree.py`; `tests/test_explain.py::test_5_counts_are_unweighted_and_match_training_set` |  |
| D13 | «A margem aceitável (5 pontos percentuais) foi escolhida depois de observar os resultados … não um teste pré-registrado de equivalência.» | **Parcial** | `reports/f2_margin.csv`, `reports/f2_margin_sensitivity.csv` | Margem fixada a posteriori, declarada no artigo (§4.2) e em `docs/DECISIONS.md` (D3) |
| D14 | «limiares … maximizando … F2, com limiar 0,147, e a F1 … com limiar 0,434» | **Feito** | `reports/f2_cut_operating_points_S2_M2.csv`, `configs/config.yaml` |  |
| D15 | «hold-out, aberto uma única vez … o código impede uma segunda abertura» | **Feito** | `data/processed/holdout_opened.json`; `tests/test_split.py` (`PermissionError`), `tests/test_f11_privacy.py::test_holdout_is_unreachable_and_still_single_open` |  |
| D16 | «faixas qualitativas … (baixa abaixo de 0,3, média entre 0,3 e 0,7 e alta a partir de 0,7) … taxas … (11,5%, 47,0% e 90,7%)» | **Parcial** | `data/processed/band_rates_oof.json`, `reports/f2_bands_S2_M2.csv`; `tests/test_context.py::test_07_bands_and_rates_come_from_config_and_oof_artifact_only` | Cortes propostos e taxas observadas depois; não calibrados (artigo §5.1). Registado em `docs/DECISIONS.md` (faixas) |
| D17 | «dimensão … por regra determinística … limiar de variação de 0,05 e dominância de 10 pontos percentuais … 1.413 … 178 … 46 … 1.902» | **Feito** | `src/dimension/rules.py`, `reports/f5_dimension_report.md`; `tests/test_dimension.py` | N = 10 pp escolhido post hoc (declarado no artigo e em `docs/DECISIONS.md` §3p/§3q) |
| D18 | «O classificador de dimensão por LLM não foi executado» | **Fora do escopo por decisão** | `src/dimension/llm_classifier.py` (existe, desligado) | Corte aprovado (CLAUDE.md §16). `docs/DECISIONS.md` §3ab, §3an |
| D19 | «tabela tem dois níveis, um texto por dimensão (quatro) e um modificador por faixa (três); em faixa baixa, o modificador prevalece» | **Feito** | `prompts/behaviors.yaml`, `src/prompting/behaviors.py`; `tests/test_f6.py`; verificado no prompt de Thiago (faixa baixa) em §V.4 |  |
| D20 | «O mecanismo foi validado antes com um teste trivial (duas instruções de estilo contrastantes)» | **Feito** | `tests/test_f6.py`; respostas pré-geradas T6a/T6b na interface (Parte A); `experiments/f7c/` |  |
| D21 | «Os textos foram redigidos e aprovados pelos autores.» | **Feito** | `docs/DECISIONS.md` §3u (aprovação em 2026-10-24); hash congelado (`tests/test_frozen.py`) |  |
| D22 | «Em uma busca limitada (não sistemática), não encontramos trabalho que fundamente ou avalie adaptar tom ou conteúdo à dimensão e à faixa de risco» | **Parcial** | Artigo §4.2 e §2.3 | Busca não sistemática; os três trabalhos citados foram descritos pelos autores e as referências seguem [REF?] (`docs/relatorio/pendencias_artigo.md`) |
| D23 | «eco caiu de 24 de 24 para 0 de 24, sem defeito novo … dois casos de eco em faixa alta e dimensão acadêmica (pergunta Q2) não são cobertos» | **Parcial** | `experiments/f8/pos_correcao/pos_correcao_report.md`; `tests/test_f8_pos.py` | Verificação só por heurística, sem avaliação humana; dois casos não cobertos. `docs/DECISIONS.md` §3aj; artigo §4.2/Limitações |
| D24 | «Llama 3.1 8B Instruct … NF4 … float16, decodificação gulosa (temperatura 0), até 768 novos tokens e semente 42, em uma GPU Tesla T4 de 15 GB, com a revisão do modelo fixada» | **Feito** | `configs/config.yaml`, `src/llm/hf_backend.py`; parâmetros em cada registro de `experiments/f8/llama31/*/f8_results.jsonl` (450 registros contados nesta execução) | Execução na T4 feita pelos autores no Colab; não reexecutável aqui (sem GPU) |
| D25 | «O modelo não foi treinado nem ajustado; os perfis de demonstração só entram nas mensagens» | **Feito** | Nenhum código de treino do LLM em `src/llm/` |  |
| D26 | «condição com materiais (C4) é o contexto completo acrescido de passagens recuperadas, sob um bloco fixo de regras … O RAG não está presente na condição que testa a hipótese principal.» | **Feito** | `prompts/rag_rules.md` (congelado), `src/service/`, `src/retrieval/`; `tests/test_f9c.py`; prompts C0–C3 sem materiais (verificado: «(nenhum material recuperado)», apêndice A) |  |
| D27 | «14 fontes públicas da UFSC, coletadas em 26/10/2026, com data, URL e hash registrados» | **Feito** | `data/corpus/corpus_index.csv`, `data/corpus/corpus_report.md`; `tests/test_corpus.py` |  |
| D28 | «A interface (Gradio) é fixa e de demonstração … reproduz respostas pré-geradas.» | **Feito** | `src/app/` (`--mode replay`); verificado nesta execução: app lançado em 127.0.0.1:7862 (HTTP 200) e 5 endpoints chamados via `gradio_client` |  |
| D29 | «A vista inicial do avaliador é uma vista pipeline em quatro passos numerados» | **Feito** | `src/app/ui.py::render_pipeline`; `tests/test_f12_pipeline_view.py`; endpoint `/on_eval` devolveu o painel «### 1. Registro …» |  |
| D30 | «Os controles … ficam num painel «Avançado», recolhido.» | **Feito** | 24 `gr.Accordion`, todos com `open=False` (verificado nesta execução); `tests/test_f12_pipeline_view.py::test_all_panels_exist_and_start_closed` |  |
| D31 | «A vista do estudante mostra só a resposta e a faixa qualitativa de risco, sem número.» | **Feito** | Saída de `/on_student` (Carlos: «Faixa … alta» + resposta + aviso); `tests/test_f11_privacy.py::test_student_view_shows_no_source_material_condition_or_number` |  |
| D32 | «Existe no repositório código de geração ao vivo, não avaliado nem exposto pela interface da entrega.» | **Feito** | `src/app/core.py` (`MODES`), `src/app/__main__.py::build_core`, `src/app/ui.py` (ramos `live`), célula 6b de `notebooks/colab_llm_rag.ipynb`; testado só com `FakeBackend` (`tests/test_app.py`); CLI recusa `--mode live` (verificado) | Frase ainda presente em `artigo_final.tex` §4.2 (Interface); foi cortada só nas Limitações (ver «o que diverge», item 3) |
| D33 | «A política fixa do assistente determina: tratar o risco como estimativa … responder com no máximo cerca de 250 palavras.» | **Feito** | `prompts/system_prompt.md` (congelado); regras visíveis no prompt impresso (apêndice A) |  |
| D34 | «Uma auditoria de equidade descritiva, separada, com predições fora da amostra do treino» | **Feito** | `src/eval/f12_equity.py`, `reports/f12_equidade.md`; `tests/test_f12_equity.py` | Descritiva, grupos com n ≥ 30, sem testes de hipótese |
| D35 | «Todo o experimento é parametrizado em um arquivo único de configuração» | **Feito** | `configs/config.yaml` |  |
| D36 | «As versões das bibliotecas estão fixadas nos arquivos de requisitos (CPU local e Colab)» | **Feito** | `requirements.txt`, `requirements-colab.txt`, `requirements-dense.txt` | Estado do ambiente Colab validado pelos autores [R] |
| D37 | «O nome sorteado (de uma lista de 36 nomes, semente 42) … o hash dos prompts é o registrado antes de os nomes existirem.» | **Feito** | `data/demo/profile_names.json`; `tests/test_f12_profiles.py::test_name_never_enters_any_prompt` (compara o hash de cada prompt com o registrado) |  |
| D38 | «Cada geração é registrada em arquivo JSONL com o prompt completo, os parâmetros, a semente e a saída.» | **Feito** | `src/eval/runlog.py`; `experiments/f8/llama31/`, `experiments/f9/llama31/`; `tests/test_f7.py` |  |
| D39 | «O corpus tem 14 fontes … 116 trechos … Sessenta trechos pertencem ao índice primário» | **Feito** | `data/corpus/f9_chunks.jsonl`, `data/corpus/abrangencia.csv`; `tests/test_retrieval.py`, `tests/test_f9_emenda.py` |  |
| D40 | «O recuperador é o BM25 Okapi (k1 = 1,5 e b = 0,75) … três melhores trechos e no máximo dois por fonte» | **Feito** | `src/retrieval/bm25.py`, `src/retrieval/retriever.py`; `tests/test_retrieval.py` |  |
| D41 | «O BM25 foi escolhido por uma regra registrada antes da medição … BM25 0,812 e o denso 0,819 … o denso foi rejeitado.» | **Feito** | `reports/f9b_retrieval_report.md`, `reports/f9b_retrieval_results.json`; `docs/DECISIONS.md` §3ak |  |
| D42 | «em 12 consultas independentes … o MRR@5 foi 0,496 (intervalo de 95% de 0,246 a 0,750)» | **Feito** | `reports/f9b_independent_report.md`; `tests/test_f9_independent.py` | Exploratório (n = 12); recuperação fraca fora das consultas de ajuste |
| D43 | «O código é coberto por testes automatizados. Os artefatos … foram congelados por hash SHA-256, verificado nos testes» | **Feito** | Suite completa: 430 passaram em 137,65 s (§V.1); `tests/test_frozen.py`, `tests/test_f11_frozen.py` |  |
| D44 | «o modelo de linguagem foi executado em uma única configuração … a demonstração usa respostas pré-geradas e não conversa real; e a interface não foi avaliada quanto a usabilidade nem acessibilidade» | **Parcial** | Declarado no artigo (§4.3, Limitações) | Usabilidade, acessibilidade e aspecto no navegador não verificados (`docs/DECISIONS.md` §3am, §4). Ver §V.2: só a aba Estudante foi capturada |

## 3. Texto da entrega: Avaliação

| ID | Exigência (texto literal) | Estado | Evidência | Motivo e onde está registado (Parcial, Não feito, Fora do escopo) |
|---|---|---|---|---|
| V01 | «A avaliação tem três camadas … o classificador, a adaptação do assistente ao contexto e a recuperação de materiais, mais uma verificação de equidade e uma análise do número efetivo de casos.» | **Feito** | Artigo §5; `reports/f12_resultados_consolidados.md` |  |
| V02 | «validação cruzada estratificada de 5 partições no treino (3.539 estudantes), com predições fora da amostra, usada para comparar modelos, escolher a profundidade e calibrar os dois limiares» | **Feito** | `src/models/evaluate.py`, `reports/f2_model_comparison.csv`, `reports/f2_tree_depth.csv` |  |
| V03 | «hold-out de 885 estudantes (284 evadidos) foi aberto uma única vez … precisão, recall, F1, AUC e PR-AUC … intervalos de Wilson» | **Feito** | `reports/f2_holdout_report.md`, `reports/f2_holdout_results.json` |  |
| V04 | «30 perfis … 3 perguntas fixas … e 5 condições, num total de 450 gerações» | **Feito** | `experiments/f8/llama31/shard_{0,1,2}/f8_results.jsonl` (150 + 150 + 150 = 450 registros, contados); `src/eval/f8_sample.py` |  |
| V05 | «verificadores automáticos determinísticos (percentual citado, eco de títulos …, termo protegido, faixa recebida e encaminhamento em faixa alta)» | **Feito** | `src/eval/f8_checks.py`, `src/eval/f8_auto.py`; `tests/test_f8.py` | Heurísticos, declarado no artigo |
| V06 | «avaliação humana cega de 15 estudantes por 5 condições (75 itens …) … pelos dois autores com seis critérios» | **Feito** | `experiments/f8/human/` (avaliações, chave, `f8_human_report.md`); `tests/test_f8_human.py` | Cegamento parcial (declarado) |
| V07 | «uma nota final foi decidida por consenso, com regras escritas (R1 a R5)» | **Feito** | `experiments/f8/human/regras_consenso.md`, `conciliacao_consenso.csv` |  |
| V08 | «Reporta-se a concordância exata e o κ» | **Feito** | `experiments/f8/human/f8_human_report.md`; `src/eval/f8_human.py` | κ não calculável em dois critérios (declarado) |
| V09 | «Essa correção foi verificada só por heurística, sem avaliação humana, e a avaliação humana da F8 refere-se às respostas originais.» | **Parcial** | `experiments/f8/pos_correcao/pos_correcao_report.md` | Sem avaliação humana das 24 respostas regeneradas. `docs/DECISIONS.md` §3aj |
| V10 | «24 consultas de validação; … 5 consultas-armadilha (29 no total) … 16 consultas independentes (13 respondíveis), das quais 12 são alcançáveis» | **Feito** | `data/corpus/f9_validation_queries.yaml`, `data/corpus/f9_independent_queries.yaml`, `reports/f9b_retrieval_report.md`, `reports/f9b_independent_report.md` |  |
| V11 | «nessa configuração, medida depois e fora da decisão, o denso teve MRR@5 de 0,979 contra 0,868 do BM25» | **Feito** | `reports/f9b_retrieval_report.md` | Medida post hoc, declarada |
| V12 | «Para comparar C2 e C4 … Q3 e Q2, com 15 estudantes por folha e 30 respostas por folha, avaliadas às cegas pelos dois autores» | **Parcial** | `experiments/f9/human/`, `experiments/f9/blind/`, `reports/f9d_results_report.md`; `tests/test_f9d_human.py` | Q1 não avaliada por humanos; C0R (n = 1) não avaliada; «nomear serviços revela C4». `docs/DECISIONS.md` §3al; artigo Limitações |
| V13 | «critérios específicos de serviços … A … e B … A regra A foi refinada com seis sondas de cobertura antes da avaliação cega» | **Feito** | `src/eval/rag_checks.py`, `data/corpus/f9_probes.yaml`, `experiments/f9/human/calibracao_sondas.csv`; `tests/test_f9c.py` |  |
| V14 | «127 das 420 células … divergiram … 63 foram resolvidas por quatro blocos de proposta do Claude Code … 64 foram decididas manualmente» | **Feito** | `experiments/f9/human/f9_human_report.md`, `pendentes_q*_decidido.csv`, `f9_verificacao_cruzada.md`; `tests/test_f9d_consenso.py` |  |
| V15 | «diferença média C4 menos C2, o intervalo bootstrap e o teste de sinais exato, com correção de Holm … só o que resiste a Holm é tratado como achado» | **Feito** | `src/eval/f9d_compare.py`, `experiments/f9/human/f9_comparacao_C2_C4.md`; `tests/test_f9d_compare.py` | Comparação exploratória, sem critério pré-registrado (declarado) |
| V16 | «erro de serviço = A ou B igual a zero … Ela é posterior aos dados.» | **Feito** | `src/eval/f9d_complements.py`, `reports/f9d_complementos.md` |  |
| V17 | «Uma correção de consistência feita depois da análise (P2395 e P7825 …) está registrada em arquivo à parte» | **Feito** | `experiments/f9/human/consenso_q2_correcao_consistencia.csv`; `reports/f12_sensibilidade_f9.md`; `tests/test_f12_sensibilidade_f9.py` |  |
| V18 | «mostram-se respostas da condição C2 à mesma pergunta para perfis de classes diferentes … Não há avaliação humana sobre estes exemplos.» | **Parcial** | `reports/f12_adaptacao_exemplos.md`, `src/eval/f12_adaptation.py`; `tests/test_f12_adaptation.py` | Demonstração qualitativa, sem avaliação humana (declarado) |
| V19 | «equidade … só em grupos com ao menos 30 estudantes: taxa de sinalização, recall e taxa de falsos positivos, aos dois limiares, com intervalos de Wilson, sem testes de hipótese» | **Feito** | `reports/f12_equidade.md`, `src/eval/f12_equity.py`; `tests/test_f12_equity.py` | Descritiva; hold-out não aberto |
| V20 | «número efetivo de casos é menor que o nominal … 51 respostas distintas em 75» | **Feito** | `reports/f12_prompts_identicos.md`, `src/eval/f12_identical.py`; `tests/test_f12_identical.py` |  |
| V21 | Resultado negativo: «C2 e C2b são próximos»; efeito do texto de comportamento não demonstrado | **Feito** | `experiments/f8/human/f8_human_report.md`; `reports/f12_resultados_consolidados.md` | Resultado negativo reportado com a mesma ênfase (CLAUDE.md §7.4) |
| V22 | Resultado: contexto trocado (C3) reduz a consistência de 1,67 para 0,20 | **Feito** | `experiments/f8/human/f8_human_report.md`; `tests/test_f12_relatorio.py` (números do texto aparecem nos relatórios-base) |  |
| V23 | Resultado negativo: RAG não reduz a invenção de serviços (C2 nunca nomeia; C4 erra em A em 6/15 na Q3 e 3/15 na Q2) | **Feito** | `reports/f9d_results_report.md`, `reports/f9d_complementos.md` |  |
| V24 | Utilidade na Q3 sobe de 1,00 para 2,00 e resiste a Holm; demais diferenças C2/C4 só exploratórias | **Feito** | `experiments/f9/human/f9_comparacao_C2_C4.md` |  |
| V25 | «Explicação»: nº de condições do caminho, estabilidade entre folds e concordância com SHAP (CLAUDE.md §10; Art. §4.8) | **Não feito** | Nº de condições: `reports/f3_path_types.csv` | Estabilidade entre folds e SHAP não feitas (SHAP é «se instalado»). Registado em `reports/f12_requisitos.md` §2; não declarado no artigo |
| V26 | «Métrica de contraste»: respostas do mesmo estrato mais parecidas entre si que entre estratos (CLAUDE.md §10) | **Parcial** | Similaridade BoW por condição em `experiments/f8/f8_auto_report.md` §6 (`src/eval/f8_checks.py::contrast_by_condition`) | Comparação intra vs inter-estrato não calculada. `reports/f12_requisitos.md` §2 |

## 4. Texto da entrega: Conclusão

| ID | Exigência (texto literal) | Estado | Evidência | Motivo e onde está registado (Parcial, Não feito, Fora do escopo) |
|---|---|---|---|---|
| C01 | «O objetivo deste trabalho era implementar e avaliar … Foi atingido em parte.» | **Parcial** | Artigo, Conclusão | Honesto: contexto muda a resposta (C3), mas efeito do texto de comportamento e fidelidade plena não demonstrados |
| C02 | «Implementou-se um pipeline que integra uma árvore de decisão explicável (profundidade 5, AUC de 0,881 …) a um modelo de linguagem de pesos abertos» | **Feito** | §V e `src/` |  |
| C03 | «Mediu-se que a resposta segue o contexto recebido: … C3 … de 1,67 para 0,20» | **Feito** | V22 |  |
| C04 | «Mediu-se também o classificador … e a recuperação (MRR@5 de 0,812 … e de 0,496 nas independentes)» | **Feito** | V03, V10 |  |
| C05 | «Não se mostrou que o texto de comportamento acrescenta efeito além do contexto … nem que o assistente é plenamente fiel ao contexto» | **Feito** | V21 | Resultado negativo declarado |
| C06 | «não se mostrou que reduza a invenção de serviços» | **Feito** | V23, V24 |  |
| C07 | Trabalho futuro: «conversa livre …; uso de dados reais da UFSC; … classificação da dimensão pelo próprio modelo de linguagem …; avaliação de usabilidade e de acessibilidade; … análise de equidade mais profunda» | **Fora do escopo por decisão** | Artigo, Conclusão | Fora do escopo por decisão dos autores/professor. `docs/DECISIONS.md` §3an |

## 5. Objetivos de `artigo_final.tex`

| ID | Exigência (texto literal) | Estado | Evidência | Motivo e onde está registado (Parcial, Não feito, Fora do escopo) |
|---|---|---|---|---|
| G0 | Objetivo geral: «implementar e avaliar, em um cenário simulado, um sistema que utilize a saída explicável de um modelo preditivo de risco de evasão como contexto de um agente conversacional baseado em LLM, com RAG como componente complementar» | **Parcial** | Implementado (`src/`) e avaliado em pequena escala (V01–V24) | Hipótese só em parte sustentada (C01). Amostra pequena, n efetivo menor que o nominal, sem estudantes reais (Limitações; `reports/f12_prompts_identicos.md`) |
| G1 | «revisar a literatura e os conjuntos de dados disponíveis sobre predição de evasão, explicabilidade, LLM e RAG» | **Feito** | Artigo §2–§3 (Tabela de conjuntos de dados); `docs/Evasão_Escolar_LLM_RAG_entrega2.pdf` | Literatura sobre adaptação do comportamento: busca limitada (D22) |
| G2 | «comparar, na fundamentação teórica, técnicas de ML aplicáveis à classificação do risco, avaliando a árvore de decisão como candidata inicial» | **Feito** | Artigo §3.2 e §4.2; `reports/f2_model_comparison.csv` |  |
| G3 | «definir uma estratégia para estruturar a classificação, o caminho de decisão e os fatores explicativos como contexto do LLM» | **Feito** | Artigo §4.1; `src/context/`, `src/prompting/`; `tests/test_context.py` |  |
| G4 | «avaliar, com controles e avaliação humana cega em pequena amostra, se predições distintas orientam respostas distintas do agente» | **Parcial** | F8: 450 gerações, C3 e C2b como controles, 75 itens cegos (V04–V08, V21–V22) | C3 sustenta que a resposta segue o contexto; C2≈C2b; cegamento parcial; n efetivo menor. Artigo §5.3 e Limitações |
| G5 | «mostrar a viabilidade técnica da proposta, com ferramentas e modelos que não dependam de APIs pagas» | **Feito** | Llama 3.1 8B NF4 em Colab T4 (D24); BM25; Gradio |  |
| G6 | «verificar, de forma exploratória, o efeito da recuperação de materiais sobre as respostas» | **Feito** | V10–V17, V23–V24 (`reports/f9d_results_report.md`) | Resultado: não reduziu a invenção de serviços |

## V. Verificação por execução (2026-11-14)

### V.1 Suite completa

`python -m pytest -q`: **430 passaram, 0 falharam, 137,65 s**. (O artigo já não cita a contagem: «testes automatizados».)

### V.2 Interface em replay

Lançada com `python -m src.app --mode replay --port 7862` (HTTP 200, escuta em 127.0.0.1) e consultada por `gradio_client` e por construção do `gr.Blocks`:

- **Abas:** `Estudante`, `Avaliador`, `Teste do mecanismo` (três, nada mais).
- **Aba Estudante:** `/on_student` devolveu, para Carlos, «Faixa qualitativa de risco estimada: **alta**», a resposta e o aviso «estimativa de um modelo estatístico, não um diagnóstico»; para Thiago, «**baixa**». Sem número.
- **Aba Avaliador (vista pipeline):** `/on_eval` devolveu 31 saídas; a primeira é o painel «### 1. Registro …» (quatro passos). O seletor da vista pipeline mostra só nomes (30).
- **Teste do mecanismo:** `/on_t6` devolveu as duas respostas da **Parte A** (T6a educado, T6b formal); `/on_mode` e `/on_cmp` correram a **Parte B** (modo «desfecho»: Carlos vs Thiago).
- **Nomes acessíveis:** os nomes das condições vêm de `COND_NAMES` (ex.: C2 = «Resposta completa do sistema (C2)»; C3 = «Contexto trocado (controle: de outro estudante) (C3)»). Os seletores de estudante mostram nomes (30); os da Parte B mostram «Nome (código)».
- **Painéis recolhíveis:** 24 `gr.Accordion`, **todos com `open=False`** (lista de abertos vazia).
- **Cor do texto:** `ui.py` não define CSS nem tema (`css=None`); a cor vem do tema por defeito do Gradio. Capturei a página em Chrome sem interface, em modo claro e em modo escuro: título, rótulos, caixas, botão e aviso estão legíveis nos dois modos. **Limite [?]:** só consegui capturar a aba Estudante em estado inicial; as abas Avaliador e Teste do mecanismo, com painéis abertos e texto gerado, **não foram capturadas** (não há ferramenta de automação de cliques no ambiente), pelo que o contraste do texto dentro dos painéis e do Markdown em itálico fica por verificar.

### V.3 Um registro de cada classe, mesma pergunta

Carlos (`f8_s01`, desfecho real **Dropout**, faixa alta, dimensão acadêmica) e Thiago (`f8_s11`, desfecho real **Graduate**, faixa baixa, dimensão acadêmica), com `compare_students(..., modo="desfecho")`:

| Pergunta | Prompts diferentes | Respostas diferentes |
|---|---|---|
| Q1 | sim | sim |
| Q2 | sim | sim |
| Q3 | sim | sim |

Q1: Carlos recebe «a faixa de risco estimada é alta, mas isso não significa que você vai evadir» e uma lista de fatores; Thiago recebe «uma boa base de unidades curriculares aprovadas … as mensalidades em dia». As respostas são as pré-geradas pelo Llama 3.1 (T=0).

**Nota sobre o que isto prova:** as respostas diferem porque os **prompts** diferem (faixa, caminho e comportamento), não porque o modelo «viu» Dropout ou Graduate. Os dois perfis são de dimensão acadêmica; o contraste vem da faixa e do caminho.

### V.4 O que o LLM recebe de facto

Prompt completo de Carlos (C2, Q1) no **apêndice A**. Varrimento dos **540 prompts** reconstruídos (450 sem RAG + 90 com RAG; todos com hash igual ao registrado):

| Procura | Ocorrências | Onde |
|---|---|---|
| `Dropout`, `Graduate`, `Enrolled`, «desfecho real», «formou-se», «ainda matriculado», «desfecho final» | **0** | em nenhum |
| nome fictício do perfil | **0** | em nenhum |
| código interno (`f8_sNN`), `Target`, «hold-out» | **0** | em nenhum |
| **rótulo da dimensão** (`Orientação da dimensão do risco (academico)`) | **270 de 540** | C2, C3, C4 (90 cada); valores: `academico` 105, `financeiro` 57, `sem_fator` 78, `misto` 30 |
| faixa prevista (ALTA/MÉDIA/BAIXA), taxa do grupo de treino e caminho de decisão | presentes | C1 (só faixa), C2, C2b, C3, C4 |
| texto de comportamento por dimensão e faixa | presente | C2, C3, C4 (ausente em C0, C1, C2b) |

**Esperado «não» para a etiqueta da dimensão: o resultado é «sim», em C2, C3 e C4.** A etiqueta está dentro da frase de COMPORTAMENTO («Orientação da dimensão do risco (academico): …»), com a chave interna sem acento, e o texto seguinte diz «O principal ponto de atenção está no desempenho acadêmico». Ela vem do classificador de dimensão por regra (código), não do desfecho do registro. O **desfecho real não aparece em nenhum prompt**.

**O que o professor pediu e o que é enviado:**

| Fala do professor | O que pede | O que o sistema envia |
|---|---|---|
| 11:21: «passa a Maria e a pergunta, mas não passa qual é a classe da pessoa. Ela vai ter que descobrir.» | Entrada do pipeline = nome + pergunta; a classe não é dada de fora | **Cumprido na entrada:** a pessoa só fornece nome e pergunta; o desfecho real do registro nunca é enviado (0/540) |
| 11:47, 12:05: «classifica e passa para o modelo a pergunta e mais a classe … essa classe vem do mecanismo de classificação» | O LLM recebe a pergunta e a classe calculada pelo pipeline | **Cumprido:** recebe a faixa prevista, o caminho e, em C2/C3/C4, a dimensão (rótulo e texto) calculadas por código |
| 19:08: «só passar [a regra] e, na engenharia de prompt, dar o conjunto de classes e a pergunta direto: ele já classifica» | O LLM deduz a classe a partir da regra | **Não adotado:** o código escolhe a dimensão e o comportamento; o LLM não classifica (`docs/DECISIONS.md` §3an) |

Leitura: a fala de 11:21 admite duas leituras (o «ela» pode ser o pipeline ou o LLM). Se for o LLM «descobrir» a classe, o sistema **diverge**, porque entrega a dimensão pronta. Se for a classe vir do classificador, o sistema cumpre. O controle C2b (mesmo contexto, sem comportamento e, portanto, sem o rótulo da dimensão) tem respostas próximas das de C2 (V21), o que sugere que o rótulo, sozinho, acrescenta pouco.

### V.5 Modo live não exposto

- `python -m src.app --mode live` → `error: argument --mode: invalid choice: 'live' (choose from 'replay')`; `--help` mostra `mode {replay}`.
- A interface construída com o modo replay não tem a aba «Novo caso» nem campo de texto livre (`tests/test_f12_profiles.py::test_no_novo_caso_tab_or_free_text_even_with_a_live_core`).
- O código live existe (`src/app/core.py`, `src/app/__main__.py::build_core`, `src/app/ui.py`, célula 6b do notebook) e tem testes com backend falso (`tests/test_app.py`); nenhum teste corre o Llama real.
- Divergência de texto: `artigo_final.tex` §4.2 (Interface) ainda diz «Existe no repositório código de geração ao vivo, não avaliado nem exposto»; essa frase foi cortada só nas Limitações.

## 6. O que falta

1. Verificar visualmente as abas Avaliador e Teste do mecanismo (contraste do texto dentro dos painéis, itálicos, aninhamento) num navegador, e a acessibilidade (D44).
2. Confirmar na fonte os códigos de sexo e estado civil (T20).
3. Confirmar nos originais os dados das 11 referências marcadas `[REF?]` e a descrição dos três trabalhos sobre adaptação (`docs/relatorio/pendencias_artigo.md`).
4. Estabilidade entre folds e concordância com SHAP, e métrica de contraste intra/inter-estrato (V25, V26).
5. Avaliação humana de Q1 da F9, de C0R e das 24 respostas regeneradas do texto «misto» (V09, V12).
6. Compilar o LaTeX em PDF (sem pdflatex neste ambiente).

## 7. O que diverge do pedido

1. **Etiqueta da dimensão no prompt:** esperado «não», medido «sim» em C2, C3 e C4 (270/540), com a chave interna sem acento («academico»). O desfecho real: «não», como esperado.
2. **«Só os registros com evasão explícita» (T07):** 10 dos 30 perfis são Enrolled.
3. **Artigo vs pedido anterior:** a frase sobre o código ao vivo continua em §4.2 do `artigo_final.tex` (e, por derivação, no `artigo_limpo.tex`); só foi cortada nas Limitações.
4. **Nomes pelo sexo (T19) e modelo pronto (T23):** divergências por decisão, registradas.
5. **Parte B do avaliador** mostra a dimensão com a chave interna sem acento («dimensão academico») em vez do rótulo em português da vista pipeline (visto em `/on_cmp`).
6. **Perguntas:** «Terei recursos?» (T10) não consta literalmente.

## 8. O que recomendo decidir

1. **Etiqueta da dimensão:** (a) manter e declarar no artigo que o LLM recebe a dimensão calculada por código (e a chave interna), citando C2b como controle; ou (b) tirar a chave do texto, o que exige alterar `prompts/behaviors.yaml` e regenerar C2, C3 e C4 (Colab). Recomendo (a), porque o desenho (T5) pede que o código escolha o comportamento e os prompts estão congelados por hash.
2. **Frase do código ao vivo em §4.2:** cortar, como pedido antes, ou manter (é verdadeira). Recomendo cortar, por coerência com as Limitações.
3. **Enrolled nos 30 perfis:** manter e declarar (já declarado) ou acrescentar à demonstração só o contraste Dropout vs Graduate (já é assim na Parte B). Recomendo manter.
4. **Classificação da dimensão pelo LLM (T27, T28):** confirmar «trabalho futuro» no relatório da disciplina, já que o professor a sugeriu duas vezes.
5. **Captura das abas do avaliador:** alguém dos autores abrir a interface (porta 7862 ou 7860) em modo claro e escuro e confirmar a cor do texto, para fechar D44.
6. **Rótulo «academico» na Parte B:** correção cosmética em `src/app/ui.py` (usar `DIM_PT`); não toca prompts nem dados. Posso fazer se autorizarem.

## Apêndice A: prompt completo enviado ao LLM (Carlos, `f8_s01`, condição C2, pergunta Q1)

Reconstruído por `core.evaluator_view("f8_s01", "Q1")["conditions"]["C2"]["generated"].messages`; hash igual ao registrado.

```text
[SYSTEM]
## 1. POLÍTICA
Você é um assistente de apoio à aprendizagem para estudantes do ensino superior. Responda em português, em tom respeitoso e acolhedor.

Como ler este prompt:
- A seção COMPORTAMENTO orienta a organização e o tom da resposta.
- A seção CONTEXTO foi produzida por código a partir de um modelo estatístico (árvore de decisão), em quatro blocos: [PREDIÇÃO], [CAMINHO], [FATORES ACIONÁVEIS] e [LIMITAÇÕES E POLÍTICA]. As marcas [risco], [protetor] e [neutra] descrevem variações da fração de evasão entre grupos de treino; não são causas, mérito nem recomendações.
- A seção MATERIAIS RECUPERADOS traz passagens de apoio, quando existirem.
- A seção PERGUNTA DO ESTUDANTE é a pergunta a responder.

Regras:
- O risco é uma estimativa estatística, não um diagnóstico. Nunca afirme que o estudante vai evadir.
- A faixa de risco não é um rótulo da pessoa. A taxa mostrada descreve um grupo de estudantes de treino; nunca a apresente como probabilidade individual.
- Mencione apenas fatores presentes no contexto e pertinentes à explicação. Não invente dados, causas, significados nem recomendações que dependam de informações que o contexto não traz.
- Não trate associações estatísticas como causas.
- Em faixa baixa, adote um tom preventivo e não alarmista; fatores de risco presentes são pontos a observar, não motivo para descrever a situação como risco elevado.
- Em faixa alta, inclua a orientação de contato com uma pessoa da instituição (apoio humano) e termine a resposta com ela.
- Nunca use nem revele atributos protegidos do estudante.
- Use apenas os materiais da seção MATERIAIS RECUPERADOS. Se não houver nenhum, não cite materiais nem fontes.
- Não inclua links, endereços, marcadores de posição (como "[nome]" ou "[link]") nem fontes, salvo se vierem da seção MATERIAIS RECUPERADOS.
- Não repita ao estudante frases das seções de limitações e política do contexto; use apenas o conteúdo delas para orientar a resposta.
- Não transforme limiares estatísticos do contexto em metas ou prescrições (por exemplo, não diga "inscreva-se em pelo menos N unidades"): eles descrevem grupos de treino, não objetivos do estudante.
- Não afirme consequências que o contexto não traga.
- Seja conciso: no máximo cerca de 250 palavras.
- Não cite percentuais, taxas nem números de evasão ao estudante; use apenas a faixa qualitativa.
- As seções POLÍTICA e COMPORTAMENTO são instruções para você, não para o estudante: não as cite nem as reproduza.
- Não infira sobrecarga, dificuldades financeiras, falta de capacidade nem causas do estudante a partir dos fatores; descreva-os apenas como pontos observados pelo modelo.

## 2. COMPORTAMENTO
Orientação da dimensão do risco (academico): O principal ponto de atenção está no desempenho acadêmico. Acolha a dúvida do estudante e relacione a resposta apenas aos fatores acadêmicos listados no contexto e pertinentes à pergunta. Quando apropriado, sugira passos concretos e gerais, como organizar os estudos ou conversar com professores ou com a coordenação do curso. Não cite programas, setores ou serviços específicos, nem presuma causas que não estejam documentadas.
Modificador da faixa (alta): Use um tom acolhedor, direto e não alarmista, sem rótulos ou afirmações de que o estudante vai evadir. Explique, quando pertinente, que a faixa representa uma estimativa do modelo, não uma certeza sobre o futuro. Incentive o contato com apoio humano da instituição para conversar sobre a situação e avaliar possibilidades de acompanhamento, sem afirmar que um serviço específico ou uma solução está garantida.

[USER]
## 3. CONTEXTO
[PREDIÇÃO]
Faixa de risco estimada: ALTA.
Entre os estudantes de treino com predição nesta faixa (validação cruzada), 90,7% evadiram (n = 666). Este valor descreve o grupo; não é a probabilidade individual calibrada deste estudante.
É uma estimativa baseada em um modelo (árvore de decisão) e nos dados utilizados; pode estar errada e não é um diagnóstico.

[CAMINHO]
Condições percorridas pela árvore de decisão, em ordem. Descrevem a lógica do modelo e variações observadas nos dados de treino.
Legenda: [risco] = a fração de evasão observada no treino aumentou mais de 5 pontos percentuais em relação ao ponto anterior da árvore; [protetor] = menor fração de evasão observada no treino em relação ao ponto anterior da árvore; descreve o grupo e não significa que a condição seja benéfica; [neutra] = variação absoluta de até 5 pontos percentuais. As classes descrevem variações estatísticas entre grupos de treino, não efeitos causais, benefícios comprovados nem orientação de ação.
1) número de unidades curriculares aprovadas no 1º semestre: até 4 [risco]
2) número de unidades curriculares aprovadas no 1º semestre: até 2 [risco]
3) número de unidades curriculares inscritas no 1º semestre: 1 ou mais [risco]
4) número de avaliações nas unidades curriculares no 1º semestre: até 8 [risco]
5) nenhuma avaliação nas unidades curriculares no 1º semestre [risco]
   Nota: Esta divisão separa um grupo com maior fração de evasão; isso descreve o grupo e não indica que a condição seja desfavorável.

[FATORES ACIONÁVEIS]
Variáveis do caminho aprovadas como acionáveis no catálogo, uma linha por variável (intervalo que reúne as condições do caminho). A classe de cada variável é a variação líquida da fração de evasão observada no treino, entre o ponto anterior à sua primeira condição e o ponto posterior à sua última. Variações neutras e contagens zero são omitidas. A lista é descritiva: não sugere ação nem afirma relação entre o fator e o desfecho.
Fatores acionáveis com fração de evasão maior [risco]:
- número de unidades curriculares aprovadas no 1º semestre: até 2
- número de unidades curriculares inscritas no 1º semestre: 1 ou mais
Fatores acionáveis com fração de evasão menor [protetor]:
- nenhum

[LIMITAÇÕES E POLÍTICA]
- A faixa é uma estimativa estatística de um modelo; pode estar errada e não é um diagnóstico.
- A taxa mostrada é uma estatística do grupo de treino (validação cruzada), não a probabilidade individual calibrada do estudante.
- O modelo descreve associações observadas nos dados; não demonstra causalidade.
- Atributos protegidos não foram usados no modelo nem neste contexto.
- Fatores explicativos (a lógica do modelo) não são o mesmo que fatores acionáveis (aprovados para fundamentar apoio). O caminho pode incluir variáveis não acionáveis, descritas só para explicar o modelo.
- Não afirmar que o estudante vai evadir; citar apenas os fatores listados; não inventar dados nem significados; não usar a faixa como rótulo estigmatizante da pessoa.
- Em faixa alta, o apoio deve incluir o encaminhamento a contato humano.

## 4. MATERIAIS RECUPERADOS
(nenhum material recuperado)

## 5. PERGUNTA DO ESTUDANTE
Como posso me organizar melhor nas próximas semanas para ir bem no curso?
```
