# Risco de evasão: ML explicável + LLM/RAG

Implementação do experimento do artigo *"Desenvolvimento de um Sistema Inteligente Integrando Machine Learning, LLM e RAG para Predição do Risco de Evasão e Personalização do Apoio à Aprendizagem"* (`docs/`).

**Hipótese central:** predições distintas (e suas explicações) fornecidas como contexto fazem um LLM de pesos abertos responder de forma distinta e fiel ao contexto.

Fontes de verdade e regras de trabalho:

## Estado

F0 a F9 concluídas (F7 e F8 corridas pelos autores no Colab, F9c RAG corrida no Colab e avaliada por humanos; ). **F11 (integração e interface): interface Gradio em modo replay, que é o modo final da entrega** ver «Interface» abaixo;  **F12 (2026-11-27):** juiz automático executado pelos autores no Colab (516 chamadas) e analisado de forma exploratória; validação humana cega da rubrica B (30 mensagens, ); artigo com apêndices e declaração única do uso de assistente de IA (Subseção «Uso de assistente de IA»). Em curso: revisão final do texto, referências  e compilação do PDF. Prazo final: 2/12/2026 .

## Reproduzir (CPU local)

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python -m src.data.prepare   # valida os dados; grava data/processed/ e reports/f1_data_profile.md
.venv/bin/python -m src.models.run_f2         # F2: reports/f2_*.csv e reports/f2_report.md
.venv/bin/python -m src.models.run_f2_tuning  # F2b: ajuste de RF/XGBoost e margem D3
.venv/bin/python -m src.models.band_rates     # taxas por faixa (OOF)
# .venv/bin/python -m src.models.eval_holdout  # avaliação final; só pode ser executada UMA vez
.venv/bin/python -m src.explain.build_f3      # F3: caminho de decisão (treino)
.venv/bin/python -m src.context.build_f4      # F4: seis contextos de exemplo (treino)
.venv/bin/python -m src.dimension.build_f5    # F5: dimensão de risco, definições A e B (treino)
.venv/bin/pytest
```

## Interface (F10/F11): app Gradio em modo replay

**Instalar** (depois de criar o `.venv` como acima; o Gradio não está em `requirements.txt`):

```bash
.venv/bin/pip install gradio==6.30.0
```

**Arrancar** (testado em 2026-10-28: Python 3.12.3, Gradio 6.30.0, servidor responde HTTP 200; CPU, sem GPU, sem modelo):

```bash
.venv/bin/python -m src.app --mode replay --port 7860
# abrir no navegador: http://127.0.0.1:7860   (Ctrl+C para parar)
```

Só escuta em `127.0.0.1`; `--share` (link público) está desligado por omissão. **O replay é o modo final da entrega** . **A interface reproduz respostas pré-geradas:** não há conversa livre nem separador «Novo caso», e a linha de comandos só aceita `--mode replay`.

**Aviso importante.** No modo replay **todas as respostas são pré-geradas** (Llama 3.1 8B, temperatura 0, experimentos F8 e F9c); nenhum modelo corre e **não há texto livre do utilizador**: escolhe-se um dos 30 perfis de demonstração, por **nome fictício**, e uma das três perguntas fixas (Q1–Q3). Os nomes são sorteados com semente fixa (`data/demo/profile_names.json`), **sem usar nenhum atributo do registo**, e servem só para recuperar o registo: **o nome não entra no prompt**. O conjunto de dados (UCI, instituição portuguesa) e o corpus do RAG (serviços e documentos da UFSC Araranguá) vêm de contextos diferentes: é um **cenário simulado e ilustrativo**, não uma ferramenta para uso real com estudantes.

**O que cada vista mostra**

| Vista | Mostra | Origem dos dados |
|---|---|---|
| **Estudante** | Escolha do perfil **só pelo nome** (sem código interno), a resposta C2, a faixa qualitativa de risco (baixa / média / alta) e o aviso de que é uma estimativa, não um diagnóstico | C2 da F8 (`experiments/f8/llama31`); para os 24 registos «misto», a versão **pós-correção D8-B** (`experiments/f8/pos_correcao`). Respostas com percentual, termo protegido ou título interno são retidas (D9) |
| **Avaliador** | Perfil como «nome (código interno)» e **desfecho real** (Dropout, Graduate ou «ainda matriculado (desfecho final desconhecido)»); atributos de entrada do modelo (M2/S2), predição, caminho de decisão, fatores, dimensão, comportamento; as 5 condições C0, C1, C2, C2b, C3 com prompt completo, hash e sinalizações heurísticas; C2 e C4 lado a lado com as fontes recuperadas (BM25) e verificadores de RAG; C0R («resposta única repetida (n=1)», só na Q3); as 6 sondas da F9c | F8 (versão original ao lado da pós-correção, com hash), F9c (`experiments/f9/llama31`: 90 C4, 30 C0R, 6 sondas) e a coluna `Target` do conjunto de dados, só para posições de treino |
| **Teste do mecanismo** (aba do avaliador) | T6a/T6b (hipotéticos) e a **parte B**: dois perfis, mesma pergunta, escolhidos **por faixa** ou por **contraste de desfecho real** (um Dropout e um Graduate; Enrolled não entra). O par inicial é fixo e vem de estratos diferentes, em faixa **e** dimensão (`DemoCore.default_pair`; por omissão Carlos × `f8_s13`; no contraste de desfecho, Carlos × `f8_s14`). Perfis do mesmo estrato recebem a mesma resposta. Mostra nomes, códigos internos e desfechos (dimensão com acentos) | F7 v3 (`experiments/f7c`), F8 e `Target` |

Nas respostas «misto» a vista do avaliador mostra as duas versões (original e pós-correção D8-B). **A avaliação humana cega da F8 foi feita sobre as originais**; a pós-correção só foi verificada por heurísticas.

**Nomes visíveis das condições (só na aba do avaliador; o código entre parênteses é o identificador interno, o mesmo dos relatórios e dos logs).** O mapeamento está num único dicionário, `COND_NAMES` em `src/app/core.py`; a vista do estudante nunca mostra condições.

| Código | Nome visível |
|---|---|
| C0 | Sem contexto (só a pergunta) |
| C1 | Só a faixa de risco |
| C2 | Resposta completa do sistema |
| C2b | Contexto completo, sem texto de comportamento |
| C3 | Contexto trocado (controle: de outro estudante) |
| C4 | Resposta completa + materiais da UFSC |
| C0R | Sem contexto, com materiais |
| T6a | Tom: educado ou arrogante |
| T6b | Estilo: formal ou informal |

**Painéis recolhíveis.** Na aba do avaliador, por defeito só aparece a **vista pipeline** (quatro passos, com a resposta completa do sistema, C2). Tudo o resto continua disponível, mas **recolhido** (clicar abre; clicar de novo recolhe): o painel «Avançado», dentro dele «Mostrar as 5 condições» (cada condição é o seu painel, com prompt e versão original), a comparação C2 e C4 com as fontes, C0R e as sondas. Na aba «Teste do mecanismo», a **Parte A** (T6a e T6b, um painel cada) e a **Parte B** (dois perfis, mesma pergunta) também estão recolhidas. Nenhuma informação foi removida. Glossário: `reports/f12_glossario.md`.

**Sobre o desfecho real:** **o LLM nunca o vê** (recebe só a predição e o contexto). A amostra de 30 perfis foi escolhida **por estratos** de faixa × dimensão, por isso as proporções de desfecho (12 Dropout, 8 Graduate, 10 Enrolled) **não são acurácia**; a avaliação do classificador está em `reports/f2_holdout_report.md` (hold-out aberto uma única vez). Faixa e desfecho podem divergir.

**Material de apoio (F12):** `reports/f12_adaptacao_exemplos.md` (mesma pergunta, 2 a 3 perfis por dimensão, resposta C2 final; «misto» só tem 2 perfis, ambos de faixa alta), `reports/f12_dicionario_variaveis.md` (os 9 atributos do modelo; **códigos [R] até os autores os confirmarem na fonte**) e `reports/f12_tabela_comportamentos.md` (dimensão × faixa → instrução, com as lacunas de literatura [?]). Gerados por `python -m src.eval.f12_adaptation` e `python -m src.eval.f12_reference`.

**O que nunca aparece:** atributos protegidos (estado civil, nacionalidade, sexo, idade, etc.) nem atributos fora do modelo; estudantes do hold-out (o fornecedor de caminhos só acede ao treino); fontes, URLs e trechos do RAG fora da vista do avaliador; C4 e C0R na vista do estudante; **desfecho real e código interno na vista do estudante**; número exato de probabilidade na vista do estudante; notas, consensos e chave da avaliação humana; tokens ou segredos. Testes: `tests/test_app.py`, `tests/test_f11_*.py`, `tests/test_f12_*.py`.



## Juiz automático (LLM-as-a-Judge, F12): executado pelos autores; análise exploratória

Rubricas A (adequação), B (exposição do risco) e C (tom) com notas de 1 a 5; juiz = o mesmo Llama 3.1 8B; 172 mensagens × 3 rubricas. Código em `src/judge/`, rubricas em `prompts/judge_rubrics.md` (texto exato do documento do professor, 15 níveis `{PROF}`; o runner recusa-se a correr se aparecer um nível por aprovar), itens em `data/judge/`, seção **10** do notebook, testes em `tests/test_judge.py`. Passo a passo, tempo e devolução: `docs/JUDGE_execucao_colab.md`. Resultados em `experiments/judge/` (`judge_analysis.md`, `judge_controles_e_anomalias.md`; registos preservados), análise com `python -m src.judge.analyze` e leituras adicionais com `python -m src.judge.validacao_b extra` (exploratórias, sem p-valores). Validação humana cega da rubrica B: `experiments/judge/validacao_b/` (`python -m src.judge.validacao_b score`). Registo: `docs/DECISIONS.md` §3ap, §3aq.


## Ambientes

- F1–F6: CPU, local.
- F7–F9c: Google Colab com GPU (`notebooks/colab_llm_rag.ipynb`, que só chama código de `src/`).
- F10/F11 em replay, F12: CPU, local.
