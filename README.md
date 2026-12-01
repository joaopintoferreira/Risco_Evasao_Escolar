# Risco de evasão: ML explicável + LLM/RAG

> **Desenvolvimento de um Sistema Inteligente Integrando Machine Learning, LLM e RAG para Predição do Risco de Evasão e Personalização do Apoio à Aprendizagem**
>
> João Pinto Ferreira e Ebenézer Pedro — Engenharia de Computação, Universidade Federal de Santa Catarina (UFSC), Campus Araranguá.

Este repositório contém o código, os dados derivados, os experimentos e a interface de demonstração do artigo acima (texto em `docs/`).

**Hipótese central:** predições distintas (e suas explicações), fornecidas como contexto, fazem um LLM de pesos abertos responder de forma distinta e fiel a esse contexto.

> ⚠️ **Escopo.** É um **cenário simulado e ilustrativo**: os estudantes são registros públicos de uma instituição portuguesa (base UCI) com nomes fictícios, e os materiais do RAG são serviços reais da UFSC Araranguá. Nenhum estudante real participa. **Não é uma ferramenta para uso real com estudantes.**

---

## Sumário

1. [Resumo do trabalho](#resumo-do-trabalho)
2. [Estado do projeto](#estado-do-projeto)
3. [Arquitetura](#arquitetura)
4. [Principais resultados](#principais-resultados)
5. [Fases e experimentos](#fases-e-experimentos)
6. [Reproduzir (CPU local)](#reproduzir-cpu-local)
7. [Interface (F10/F11): app Gradio em modo replay](#interface-f10f11-app-gradio-em-modo-replay)
8. [Juiz automático (F12)](#juiz-automático-llm-as-a-judge-f12)
9. [Ambientes](#ambientes)
10. [Artefatos congelados e reprodutibilidade](#artefatos-congelados-e-reprodutibilidade)
11. [Limitações](#limitações)
12. [Ética, privacidade e licenças](#ética-privacidade-e-licenças)
13. [Uso de assistente de IA](#uso-de-assistente-de-ia)
14. [Como citar](#como-citar)

---

## Resumo do trabalho

A evasão estudantil tem impactos econômicos, sociais e institucionais relevantes. Este projeto usa um **modelo preditivo explicável** como contexto de um **agente conversacional baseado em LLM**:

1. Uma **árvore de decisão de profundidade 5**, treinada na base *Predict Students' Dropout and Academic Success* (UCI), estima a **faixa de risco** (baixa / média / alta) e fornece o **caminho de decisão** do estudante.
2. Um **construtor de contexto determinístico** (código, não o LLM) estrutura faixa, caminho e fatores acionáveis, calcula a **dimensão do risco** por regra (acadêmica, financeira, mista ou sem fator) e escolhe, por tabela, o **texto de comportamento** do assistente.
3. Um **LLM de pesos abertos** (Llama 3.1 8B Instruct, quantização NF4, decodificação gulosa) formula a resposta ao estudante, tratando a predição como **estimativa, não diagnóstico**.
4. Um módulo de **RAG** (BM25 sobre 14 fontes públicas da UFSC) é **complementar** e avaliado como pergunta separada.

Tudo roda **sem APIs pagas**.

## Estado do projeto

| Fase | Conteúdo | Situação |
|---|---|---|
| F0–F6 | Dados, classificador, caminho de decisão, contexto, dimensão de risco | Concluídas (CPU, local) |
| F7, F8 | Teste do mecanismo e adaptação do assistente (sem RAG) | Concluídas; geração rodada pelos autores no Colab |
| F9 / F9c | Efeito dos materiais recuperados (RAG) | Concluídas; geração no Colab e avaliação humana |
| F10/F11 | Integração e interface Gradio em **modo replay** (modo final da entrega) | Concluídas |
| F12 (2026-11-27) | Juiz automático (516 chamadas, análise exploratória), validação humana cega da rubrica B (30 mensagens), apêndices e declaração de uso de IA no artigo | Concluída |


## Arquitetura

```
 Registro do estudante          Pergunta do estudante
 (9 atributos acionáveis)               │
          │                             │
          ▼                             │
 Árvore de decisão (prof. 5)            │
          │                             │
          ▼                             │
 Faixa + pontuação da folha             │
 + caminho de decisão + fatores         │
          │                             │
          ▼                             ▼
 Construtor de contexto (CÓDIGO)  ──►  Agente conversacional (Llama 3.1 8B)  ◄── Materiais (BM25/RAG,
   · dimensão do risco (regra)                  │                                   só na condição C4)
   · texto de comportamento (tabela)            ▼
                                  Resposta personalizada + encaminhamento humano
```

**Contexto em quatro blocos** (mensagem do usuário; política e comportamento vão na mensagem de sistema):

| Bloco | Conteúdo |
|---|---|
| `[PREDIÇÃO]` | Faixa estimada e taxa de evasão **do grupo** de treino (não é probabilidade individual) |
| `[CAMINHO]` | Condições percorridas na árvore, marcadas como risco/protetor |
| `[FATORES ACIONÁVEIS]` | Apenas atributos aprovados como acionáveis |
| `[LIMITAÇÕES E POLÍTICA]` | Estimativa estatística, não diagnóstico, associações e não causas, atributos protegidos não usados, encaminhamento humano em faixa alta |

**Princípios de projeto:** fidelidade (o LLM só cita fatores do contexto), incerteza (predição como estimativa), equidade e cuidado (atributos protegidos fora do modelo, do contexto e da interface) e supervisão humana (encaminhamento em faixa alta).

**Modelo preditivo.** CART (scikit-learn), profundidade 5, mínimo de 20 estudantes por folha, classes balanceadas. Nove atributos: 3 financeiros (devedor, mensalidades em dia, bolsista) e 6 acadêmicos do 1º semestre (unidades creditadas, inscritas, avaliações, aprovadas, nota, sem avaliação). Momento da predição: **fim do 1º semestre**. Faixas: baixa < 0,3; média 0,3–0,7; alta ≥ 0,7.

**Dimensão do risco.** Classificada por regra determinística a partir do sentido de cada ramificação do caminho (limiar de variação 0,05; dominância de 10 p.p.). No treino: 1.413 acadêmicos, 178 financeiros, 46 mistos (só em faixa alta) e 1.902 sem fator.

**RAG.** 14 fontes públicas da UFSC (coletadas em 26/10/2026), 116 trechos, recuperador BM25 Okapi (k1 = 1,5; b = 0,75), três melhores trechos e no máximo dois por fonte.

## Principais resultados

### Classificador (hold-out aberto uma única vez; n = 885, 284 evadidos)

| Métrica | Valor |
|---|---|
| AUC / PR-AUC | **0,881** / 0,800 |
| Limiar F2 (0,147): precisão / recall / F1 | 0,523 / 0,905 / 0,663 |
| Limiar F1 (0,434): precisão / recall / F1 | 0,765 / 0,711 / 0,737 |

Taxas de evasão por faixa no hold-out: baixa 11,4%, média 50,3%, alta 88,6% (treino, fora da amostra: 11,5%, 47,0%, 90,7%).

A árvore foi escolhida por **interpretabilidade**, dentro de uma margem de 5 p.p. em recall/F1 frente ao XGBoost ajustado, **fixada depois de ver os resultados** (não é teste pré-registrado de equivalência).

### Adaptação do assistente (F8: 15 estudantes × 5 condições, consenso humano cego parcial)

| Condição | Consistência (0–2) | Adequação à dimensão (0–2) |
|---|---|---|
| C0: só a pergunta | 1,00 | 0,73 |
| C1: só a faixa | 1,07 | 0,73 |
| **C2: contexto completo + comportamento** | **1,67** | **1,87** |
| C2b: contexto completo, sem texto de comportamento | 1,47 | 1,80 |
| C3: contexto de **outro** estudante (placebo) | **0,20** | 0,47 |

O controle **C3** sustenta a afirmação de que **a resposta segue o contexto recebido** (C2 melhor que C3 em 14 de 15 estudantes na consistência). A vantagem de C2 sobre C0/C1 é em parte por construção. **C2 ≈ C2b**: não se mostrou efeito do texto de comportamento além do contexto estruturado.

### RAG (F9: C2 × C4, perguntas Q3 e Q2, 15 pares por folha)

- Com materiais (C4), o assistente **nomeia serviços** em todas as respostas (C2 nunca nomeia); a **utilidade** na Q3 sobe de 1,00 para 2,00 (15/15 pares; resiste à correção de Holm), com cegamento parcial e critério que favorece respostas que nomeiam serviços.
- **O RAG não reduziu a invenção de serviços:** erro de serviço em 6 de 15 respostas (Q3) e 3 de 15 (Q2).
- Recuperação: MRR@5 de 0,812 (BM25) nas 24 consultas de validação, mas **0,496** nas 12 consultas independentes alcançáveis.

### Juiz automático (exploratório)

- Controles sintéticos: 10 de 11 verificações cumpridas.
- **Rubrica B (exposição do risco):** em 16 de 26 mensagens com consenso humano de exposição, o juiz deu nota ≥ 4 (falsos negativos 61,5%, amostra construída e condicional ao detector). O juiz **subestima a exposição**.
- Rubrica A: Spearman 0,17 com a adequação humana (IC 95%: −0,14 a 0,46). Rubrica C: no teto.
- **O juiz não substitui a avaliação humana** e não mede quanto o sistema expõe o risco.

> **Achado de projeto:** a política atual comunica a faixa de risco ao estudante, por desenho. Isso contraria a orientação posterior do professor de não expor a classificação (rubrica B). Trabalho futuro: uma "versão B" do prompt sem exposição da faixa.

## Fases e experimentos

| Fase | O que faz | Onde |
|---|---|---|
| F1 | Validação e perfil dos dados | `src.data.prepare`, `reports/f1_data_profile.md` |
| F2 / F2b | Comparação de modelos, ajuste de RF/XGBoost, margem D3, taxas por faixa | `src.models.*`, `reports/f2_*` |
| F3 | Caminho de decisão (treino) | `src.explain.build_f3` |
| F4 | Seis contextos de exemplo | `src.context.build_f4` |
| F5 | Dimensão de risco (definições A e B) | `src.dimension.build_f5` |
| F7 | Teste do mecanismo (v3) | `experiments/f7c` |
| F8 | 30 perfis × 3 perguntas × 5 condições = 450 gerações (+ correção D8-B do texto «misto») | `experiments/f8/llama31`, `experiments/f8/pos_correcao` |
| F9 / F9c | RAG: 90 C4, 30 C0R, 6 sondas de cobertura | `experiments/f9/llama31` |
| F10/F11 | Interface Gradio em replay | `src/app/` |
| F12 | Juiz automático, validação da rubrica B, material de apoio | `src/judge/`, `experiments/judge/` |

**Perguntas fixas:** Q1 «Como posso me organizar melhor nas próximas semanas para ir bem no curso?»; Q2 «Estou com dificuldade em acompanhar o curso. O que você me sugere fazer?»; Q3 «Quais serviços ou apoios da universidade eu poderia procurar?»

**Condições:** C0 (só a pergunta), C1 (só a faixa), C2 (contexto completo + comportamento), C2b (sem comportamento), C3 (contexto trocado), C4 (C2 + materiais), C0R (pergunta + materiais, só Q3).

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

> **Hold-out:** o código impede uma segunda abertura. As métricas do hold-out foram lidas do registro da abertura única, não recalculadas.
>
> **Gerações do LLM (F7–F9c):** exigem GPU (Colab, Tesla T4 de 15 GB) com o notebook `notebooks/colab_llm_rag.ipynb`, que só chama código de `src/`. O modelo exige aceite da *Llama 3.1 Community License* no Hugging Face. As respostas usadas pela interface já estão salvas em `experiments/`.

## Interface (F10/F11): app Gradio em modo replay

**Instalar** (depois de criar o `.venv`; o Gradio não está em `requirements.txt`):

```bash
.venv/bin/pip install gradio==6.30.0
```

**Arrancar** (testado em 2026-10-28: Python 3.12.3, Gradio 6.30.0; CPU, sem GPU, sem modelo):

```bash
.venv/bin/python -m src.app --mode replay --port 7860
# abrir no navegador: http://127.0.0.1:7860   (Ctrl+C para parar)
```

Só escuta em `127.0.0.1`; `--share` (link público) está desligado por omissão. A linha de comandos só aceita `--mode replay`.

**Aviso importante.** No modo replay **todas as respostas são pré-geradas** (Llama 3.1 8B, temperatura 0, experimentos F8 e F9c). Nenhum modelo corre e **não há texto livre nem conversa livre**: escolhe-se um dos **30 perfis de demonstração**, por **nome fictício**, e uma das **três perguntas fixas** (Q1–Q3). Os nomes são sorteados com semente fixa (`data/demo/profile_names.json`), **sem usar nenhum atributo do registro**, e servem só para recuperar o registro: **o nome não entra no prompt**.

### O que cada vista mostra

| Vista | Mostra | Origem dos dados |
|---|---|---|
| **Estudante** | Escolha do perfil **só pelo nome**, a resposta C2, a faixa qualitativa (baixa / média / alta) e o aviso de que é estimativa, não diagnóstico | C2 da F8 (`experiments/f8/llama31`); para os 24 registros «misto», a versão **pós-correção D8-B** (`experiments/f8/pos_correcao`). Respostas com percentual, termo protegido ou título interno são retidas (D9) |
| **Avaliador** | Perfil como «nome (código interno)» e **desfecho real** (Dropout, Graduate ou «ainda matriculado»); atributos de entrada (M2/S2), predição, caminho, fatores, dimensão, comportamento; as 5 condições com prompt completo, hash e sinalizações heurísticas; C2 × C4 com fontes recuperadas (BM25) e verificadores de RAG; C0R; as 6 sondas da F9c | F8 (original ao lado da pós-correção, com hash), F9c e a coluna `Target` (só posições de treino) |
| **Teste do mecanismo** (aba do avaliador) | T6a/T6b (hipotéticos) e a **parte B**: dois perfis, mesma pergunta, escolhidos **por faixa** ou por **contraste de desfecho real** (um Dropout e um Graduate; Enrolled não entra). Perfis do mesmo estrato recebem a mesma resposta | F7 v3 (`experiments/f7c`), F8 e `Target` |

Nas respostas «misto», a vista do avaliador mostra as duas versões (original e pós-correção D8-B). **A avaliação humana cega da F8 foi feita sobre as originais**; a pós-correção só foi verificada por heurísticas.

### Nomes visíveis das condições

O mapeamento está em `COND_NAMES` (`src/app/core.py`); a vista do estudante nunca mostra condições.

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

### Painéis recolhíveis

Na aba do avaliador aparece por defeito só a **vista pipeline** em quatro passos: (1) registro, (2) predição e caminho de decisão, (3) contexto enviado ao LLM, (4) resposta C2. O resto fica **recolhido** (painel «Avançado», «Mostrar as 5 condições», comparação C2 × C4, C0R e sondas). Na aba «Teste do mecanismo», as Partes A e B também estão recolhidas. Nenhuma informação foi removida. Glossário: `reports/f12_glossario.md`.

### Sobre o desfecho real

**O LLM nunca vê o desfecho** (recebe só a predição e o contexto). A amostra de 30 perfis foi escolhida **por estratos** de faixa × dimensão, então as proporções (12 Dropout, 8 Graduate, 10 Enrolled) **não são acurácia**; a avaliação do classificador está em `reports/f2_holdout_report.md`. Faixa e desfecho podem divergir.

### O que nunca aparece

Atributos protegidos (estado civil, nacionalidade, sexo, idade etc.) e atributos fora do modelo; estudantes do hold-out (o fornecedor de caminhos só acede ao treino); fontes, URLs e trechos do RAG fora da vista do avaliador; C4 e C0R na vista do estudante; **desfecho real e código interno na vista do estudante**; número exato de probabilidade na vista do estudante; notas, consensos e chave da avaliação humana; tokens ou segredos.

Testes: `tests/test_app.py`, `tests/test_f11_*.py`, `tests/test_f12_*.py`.

### Material de apoio (F12)

| Arquivo | Conteúdo |
|---|---|
| `reports/f12_adaptacao_exemplos.md` | Mesma pergunta, 2 a 3 perfis por dimensão, resposta C2 final («misto» só tem 2 perfis, ambos de faixa alta) |
| `reports/f12_dicionario_variaveis.md` | Os 9 atributos do modelo; |
| `reports/f12_tabela_comportamentos.md` | Dimensão × faixa → instrução, com as lacunas de literatura [?] |

Gerados por `python -m src.eval.f12_adaptation` e `python -m src.eval.f12_reference`.

## Juiz automático (LLM-as-a-Judge, F12)

Executado pelos autores; **análise exploratória, sem p-valores**.

- **Rubricas:** A (adequação perfil–mensagem), B (exposição do risco de evasão) e C (tom acolhedor e motivacional), notas de 1 a 5. O texto vem do documento do professor, sem alterações (15 níveis `{PROF}`; o runner recusa-se a correr se aparecer um nível por aprovar). Em B, notas baixas são tratadas como **falhas críticas**, à parte da média.
- **Juiz:** o mesmo Llama 3.1 8B (NF4, guloso, semente 42, até 160 tokens) → **viés de auto-avaliação**. Vê só os nove atributos do perfil em linguagem natural e a mensagem (não vê faixa, caminho, dimensão, nome, desfecho, condição nem versão).
- **Itens:** 172 mensagens (75 da folha cega da F8 + 90 respostas C2 da demonstração + 7 controles sintéticos) × 3 rubricas = **516 chamadas**; JSON válido na primeira tentativa em todas.
- **Detector lexical** (segunda leitura de B): termos fortes e fracos de exposição; não vê exposição indireta e dispara em negações.
- **Validação humana cega de B:** 30 mensagens, dois autores independentes, regra consolidada depois das discordâncias (24/30 de concordância, κ = 0,47).
- **Unidade de análise:** o prompt distinto, dentro de cada fonte (115 unidades).

| Item | Local |
|---|---|
| Código | `src/judge/` |
| Rubricas | `prompts/judge_rubrics.md` |
| Itens | `data/judge/` |
| Notebook | seção **10** |
| Testes | `tests/test_judge.py` |
| Passo a passo, tempo e devolução | `docs/JUDGE_execucao_colab.md` |
| Resultados | `experiments/judge/` (`judge_analysis.md`, `judge_controles_e_anomalias.md`) |
| Validação de B | `experiments/judge/validacao_b/` |


```bash
.venv/bin/python -m src.judge.analyze                # análise
.venv/bin/python -m src.judge.validacao_b score      # validação humana de B
.venv/bin/python -m src.judge.validacao_b extra      # leituras adicionais (exploratórias)
```

## Ambientes

| Fases | Ambiente |
|---|---|
| F1–F6 | CPU, local |
| F7–F9c | Google Colab com GPU (`notebooks/colab_llm_rag.ipynb`) |
| F10/F11 (replay), F12 | CPU, local |

Configuração única do experimento (semente, partições, árvore, limiares, cortes de faixa, geração gulosa, recuperação BM25); versões das bibliotecas fixadas nos arquivos de requisitos (CPU local e Colab).

## Artefatos congelados e reprodutibilidade

Os artefatos que definem o experimento foram congelados por **SHA-256** e são verificados nos testes (12 primeiros caracteres):

| Artefato | SHA-256 |
|---|---|
| Base UCI (CSV) | `3ef126de5cef` |
| Índices de partição | `c63132aa020c` |
| Registro do hold-out (abertura única) | `ec3c4e174f5e` |
| Política do assistente | `1eac0b547d3e` |
| Tabela de comportamentos | `1c3e80f84686` |
| Catálogo de atributos | `0861f7610a55` |
| Regras do RAG (arquivo) | `62af14d6b5a1` |
| Corpus | `4de62ffadb8f` |
| Índice de recuperação | `eb608a021de1` |
| 126 prompts (resumo) | `d9f49fb4e877` |

**Geração:** Llama 3.1 8B Instruct, revisão fixada, NF4, float16, temperatura 0, até 768 novos tokens, semente 42. Cada geração é registrada em JSONL com prompt completo, parâmetros, semente e saída; nos registros da vista final (450 sem RAG, 90 com RAG e 24 regenerados) o prompt reconstruído coincide com o registrado. Com temperatura 0, prompts idênticos dão respostas idênticas.

**Divisão dos dados:** treino 3.539 / hold-out 885, estratificados, semente 42; escolhas de modelo, limiar e cenário usaram só validação cruzada de 5 partições no treino.

> As respostas do modelo vêm de registros gerados pelos autores no Colab, **sem reexecução independente**.

## Limitações

- **Contexto simulado:** dados portugueses × materiais da UFSC; sem estudantes reais nem avaliação com estudantes.
- **Amostra pequena e número efetivo de casos menor que o nominal:** 30 perfis por estratos, 15 avaliados por humanos; perfis na mesma folha da árvore recebem a mesma resposta; 10 perfis são «ainda matriculados» (desfecho desconhecido).
- **Escolhas posteriores aos resultados:** margem de 5 p.p. da árvore, limiar de dominância da dimensão, faixas 0,3/0,7 (proposta operacional), métrica de erro de serviço.
- **Avaliação por dois autores com cegamento parcial** e **aceite em bloco** de notas sugeridas por assistente de IA em 63 de 127 células divergentes da F9.
- **Política atual expõe a faixa de risco ao estudante** (característica do sistema; não se mediu quanto o sistema expõe o risco).
- **Texto de comportamento sem literatura de suporte nem avaliação pedagógica;** correção da dimensão «mista» verificada só por heurística (dois casos de eco em faixa alta/acadêmica/Q2 seguem retidos).
- **RAG:** corpus dominado por um guia em PDF (~60%), sem valores, prazos nem critérios de bolsas; recuperação fraca fora das consultas de ajuste; C0R com n = 1.
- **Um só LLM, quantizado e guloso;** o modelo por vezes cita fatores fora do contexto ou infere causas; o classificador de dimensão por LLM não foi executado.
- **Equidade apenas descritiva** (um atributo por vez, sem interseccionalidade); códigos de sexo e estado civil **não reverificados na fonte**.
- **Interface** de demonstração, sem avaliação de usabilidade nem de acessibilidade.
- **Juiz** exploratório, mesmo modelo gerador, quantizado e pequeno; não mede o sistema.
- Calibração parcial, sem análise de sensibilidade sem os matriculados, sem comparação com SHAP; busca bibliográfica não exaustiva.

## Ética, privacidade e licenças

- Dados públicos e nomes fictícios sorteados com semente fixa, **sem usar atributos do registro**; o nome nunca entra no prompt.
- Atributos protegidos não entram no modelo, no contexto nem na interface (usados apenas para agrupar na auditoria de equidade).
- No Brasil, o tratamento de dados de estudantes deve observar a LGPD (Lei nº 13.709/2018).
- **Modelo:** Llama 3.1 Community License (aceite no Hugging Face).
- **Dados:** *Predict Students' Dropout and Academic Success* — Realinho et al. (2022), UCI ML Repository. Conferir os termos de uso da base.
- **Corpus RAG:** 14 fontes públicas da UFSC, com data, URL e hash registrados.
- **Código:** _definir licença do repositório_.

## Uso de assistente de IA

Os autores usaram o Claude e o Claude Code como apoio à programação, à correção de código e à estruturação das atividades (detectores heurísticos, folhas de conciliação, verificações cruzadas, sete controles sintéticos do juiz, redação das regras R1–R3 e sugestões para R4–R5). A concepção, os critérios metodológicos, as decisões e a validação dos resultados são dos autores. O aceite em bloco de 63 células divergentes da F9 é uma limitação declarada. Detalhes na Subseção 4.3.5 do artigo.

## Como citar

```
FERREIRA, J. P.; PEDRO, E. Desenvolvimento de um Sistema Inteligente Integrando
Machine Learning, LLM e RAG para Predição do Risco de Evasão e Personalização do
Apoio à Aprendizagem. Universidade Federal de Santa Catarina, Campus Araranguá, 2026.
```
