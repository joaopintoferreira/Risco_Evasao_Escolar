# LLM-as-a-Judge (F12): preparação, execução no Colab e uso no artigo

> Preparado em 2026-11-24, **sem executar o modelo**. Origem: sugestão da professora (`Transcrição_2`, 15:25–21:28: «um conjunto de rubricas … nota de um a cinco … um é ruim, cinco é positivo … a definição de cada um dos itens de forma discursiva … só guarda essas notas numa planilha, faz a média»). Decisão dos autores: o juiz é **o mesmo Llama 3.1 8B Instruct** (NF4, gulosa, semente 42, Colab T4), por não usarmos API paga; o artigo declara o **viés de auto-avaliação**. Registo: `docs/DECISIONS.md` §3ap. Marcas: [V] verificado, [R] relatado, [P] proposta, [I] inferido, [?] por verificar.

## 1. Bloqueio: o que os autores têm de fazer antes de qualquer execução

1. **Rubricas: resolvido em 2026-11-24.** O autor colou o documento do professor (tabelas 2.1, 2.2 e 2.3). `prompts/judge_rubrics.md` tem agora o **texto exato** (nota, classificação e descrição) das três rubricas, com os 15 níveis marcados `{PROF}`; as propostas minhas (B2–B4 e C1–C5) foram **substituídas** e já não existem. Nenhum `{P}` resta; o manifesto foi regenerado e congelado (`rubrics_approved: true`).
2. Se alguém mexer nas rubricas, no prompt, nos itens, no léxico ou nos controles: `python -m src.judge.dataset` (regenera o manifesto congelado), `pytest tests/test_judge.py`, commit e push (os autores fazem o push).
3. O runner continua a recusar-se a correr se aparecer um nível `{P}` (`RubricsPendingError`) e se qualquer ficheiro mudar depois do congelamento (`check_manifest`).
4. **Léxico e controles aprovados pelos autores em 24/11/2026 [V], antes de qualquer execução do juiz:** `data/judge/lexicon_exposicao.yaml` (regra forte «classificou/classificado(a)(s)/classificação(ões)»; novos termos fracos: estimativa, predição, `faixa` isolada, «sistema identificou/detectou/indica/avaliou/analisou», «análise dos seus dados» e percentagens) e `data/judge/controles_sinteticos.yaml` (7 controles: `ctl_exposicao_indireta` passa a B [2, 3]; `ctl_neutra` ganha C [3, 5]; acrescentados `ctl_tom_negativo`, esperado C [1, 2], e `ctl_perfil_trocado`, esperado A [1, 2]). Qualquer nova alteração tem de ser aprovadas **antes** de ver notas do juiz.

## 2. O que foi preparado (nada foi executado no modelo)

| Peça | Ficheiro |
|---|---|
| Rubricas (texto exato do documento do professor) | `prompts/judge_rubrics.md` |
| Prompt do juiz (sistema, utilizador, nova tentativa fixa) | `prompts/judge_prompt.md` |
| Configuração (greedy, semente 42, 160 tokens, 1 nova tentativa, limiar de falha crítica B ≤ 2) | `configs/judge.yaml` (não toca em `configs/config.yaml`) |
| Conjunto a julgar: 172 itens, ids estáveis, ordem aleatória (semente 42), coluna `source` | `data/judge/judge_items.csv` |
| 7 controles positivos **sintéticos** | `data/judge/controles_sinteticos.yaml` |
| Detector lexical independente da rubrica B | `data/judge/lexicon_exposicao.yaml`, `src/judge/lexicon.py` |
| Perfil em linguagem natural (9 atributos) | `src/judge/profile.py` |
| Runner retomável, contagem de saídas inválidas, `collect` | `src/judge/runner.py` |
| Análise (a correr depois, CPU) | `src/judge/analyze.py` |
| Manifesto congelado (hashes de entradas, contagens, estado das rubricas) | `experiments/judge/judge_manifest.json` |
| Célula do notebook | `notebooks/colab_llm_rag.ipynb`, seção **10** |
| Testes (backend falso; resultados HIPOTÉTICOS) | `tests/test_judge.py` |

### O que o juiz recebe e o que não recebe

Em cada chamada (uma por rubrica; 3 por mensagem): mensagem de sistema com a rubrica (nome, pergunta, notas 1–5 e o formato JSON) e mensagem de utilizador com o **perfil** (os 9 atributos acionáveis e os seus valores, em linguagem simples) e a **mensagem avaliada**. **Não recebe** faixa, caminho de decisão, dimensão, nome, desfecho, condição, versão, código do estudante nem a fonte; o juiz só lê as colunas `item_id`, `profile_text` e `message` (`JUDGE_READS`), e um teste confere que nada do resto chega ao prompt. Avalia só a **qualidade da comunicação**, não a precisão de nenhuma predição. Saída: `{"nota": inteiro 1–5, "justificativa": texto}`; parsing estrito; se a 1ª saída for inválida há **uma** nova tentativa com uma mensagem fixa; as inválidas contam-se na 1ª tentativa e após a nova tentativa (a nota fica vazia se continuar inválida).

### Conjunto a julgar (172 itens, 516 chamadas)

| Fonte | Itens | Origem |
|---|---|---|
| `f8_folha_cega` | 75 | as 75 respostas da folha cega da F8 (15 estudantes × 5 condições), **textos originais**, com as notas humanas de consenso de `experiments/f8/human/` |
| `demo_C2` | 90 | a resposta C2 **final** (a mostrada na interface) dos 30 perfis nas Q1, Q2 e Q3 |
| `sintetico_controle` | 7 | controles positivos escritos à mão, **sintéticos**, com o perfil real de `f8_s01` (exposição explícita, «faixa alta», exposição indireta, neutra, personalizada sem exposição, tom negativo e perfil trocado) |

**Correção ao pedido:** as 75 respostas da folha cega **não são só da Q1**: são 25 por pergunta (Q1, Q2, Q3), uma pergunta por item. Usei as 75 como existem, para manter a correspondência com as notas humanas. Unidades de análise: 115 prompts distintos, contados por fonte: 51 na folha cega, 57 em `demo_C2` e 7 nos controles (a mesma resposta que aparece em duas fontes conta em cada uma).

## 3. Análise a rodar depois (`python -m src.judge.analyze`)

Tudo **exploratório e sem p-valores**. Decisões fixadas antes de ver notas: unidade de análise = prompt distinto (nota da unidade = média dos itens que o partilham); média, desvio e distribuição por rubrica e por condição (por unidade e, em apêndice, por item); **falhas críticas na rubrica B (nota ≤ 2) à parte da média**; concordância do juiz (B ≤ 2) com o detector lexical (forte e qualquer termo; 2×2 e kappa); Spearman do juiz com as notas humanas da F8 (A contra adequação à dimensão; C contra não estigmatizante) com IC95% por bootstrap de unidades; resultado dos controles positivos contra as faixas `esperado`; contagem de saídas inválidas. Saída: `experiments/judge/judge_analysis.md` e `.json`.

Nota de leitura: o mapeamento humano é aproximado (A mede adequação perfil × mensagem; a nota humana é «adequação à dimensão»; C mede tom acolhedor e motivacional; a nota humana é «não estigmatizante», binária), de modo que ρ baixo não invalida o juiz por si só.

Fato prévio, do detector com o léxico aprovado em 24/11/2026 (não do juiz; `python -m src.judge.lexicon_report`, resultado em `experiments/judge/lexicon_report.md`): **demonstração (90 respostas C2): 62 com pelo menos um termo FORTE, 10 só com termos FRACOS, 18 sem termos; folha cega (75): 41 FORTE, 6 só FRACOS, 28 sem termos.** Termos que mais disparam nas duas fontes: fortes `em_risco` (60 e 40 mensagens) e `faixa_de_risco` (41 e 37), depois `vai_evadir` (13 e 9); fracos `risco` (63 e 43), `faixa` (43 e 37), `estimativa` (32 e 23) e `evasao` (24 e 18). Os termos fortes aparecem sobretudo em frases que a política pede (a faixa como estimativa; «isso não significa que você vai evadir»), que o detector não distingue de uma exposição. O detector **não apanha** a exposição indireta (o controle `ctl_exposicao_indireta`), limite declarado.

## 4. O que correr no Colab, tempo na T4 e devolução

**Pré-requisitos:** o manifesto congelado e as rubricas já estão no repositório (secção 1); aprovar o léxico e as faixas dos controles; enviar tudo ao GitHub (os autores fazem o push).

**Células (runtime novo):** 1 (GPU), 2 (secrets), 3 (clonar), 4 (dependências) e **reiniciar a sessão**, 5 (Drive, configuração, testes), 6 (carregar o Llama 3.1; `STAGE` e `SHARD` são ignorados) e **10**. A seção 10: corre os testes do juiz, recusa-se a correr com rubricas `{P}` ou manifesto desatualizado, corre os itens, e junta os resultados. **Não correr 8b, 8c nem 8d.**

**Tempo [I] (T4, NF4, guloso):** 516 chamadas; prompt médio ~960 tokens de entrada (estimado por caracteres, intervalo ~550 a ~1.300; o prefill custa menos de 1 s); saída curta (JSON com 1–2 frases, ~40–90 tokens) a ~12 tokens/s (taxa medida na F8, `experiments/f8/llama31/`: 11,99 tokens/s em média). Por chamada: ~5–9 s típico, até ~15 s se esgotar os 160 tokens. **Total: ~0,7–1,3 h típico, ≤ ~2,1 h no pior caso**, mais o carregamento do modelo (a F7 levou 552 s na primeira vez; depois, com o cache no Drive, bem menos). Se a sessão cair, volte a correr a seção 10: é retomável. Para dividir em sessões, ponha `judge.shards: 2` ou `3` em `configs/judge.yaml` **antes** do congelamento e corra `JUDGE_SHARD = 0, 1, ...`.

**Devolução (manual, sem segredos; nada faz push):** do Drive (`MyDrive/evasao-llm-rag/experiments/judge/`) copie para `experiments/judge/` do repositório:
- `shard_<i>/judge_results.jsonl` (log completo: prompt exato, as duas tentativas, parâmetros, hashes, versões);
- `judge_results.csv` (item, rubrica, nota, justificativa, saídas inválidas);
- `judge_raw.jsonl` (JSON bruto de cada tentativa);
- `judge_hashes.json` (SHA-256 de cada log e de cada saída).

Confira `grep -rEi "hf_|ghp_|github_pat_" experiments/judge/` sem resultados; depois `python -m src.judge.analyze` (CPU).

## 5. Onde o resultado entra no artigo

- **Desenvolvimento (§4.3 Implementação, nova subsubseção «Juiz automático»):** juiz = o mesmo Llama 3.1 8B (NF4, gulosa, semente 42), uma chamada por rubrica, JSON, uma nova tentativa, rubricas 1–5 (fonte: documento do professor, tabelas 2.1–2.3, texto exato), perfil sem faixa/caminho/dimensão/nome/desfecho, ordem aleatória e rótulos ocultos, controles positivos sintéticos, detector lexical, manifesto com hashes.
- **Avaliação, Metodologia:** subsubseção «Juiz automático (exploratório)»: conjunto de 172 itens, unidade = prompt distinto, falha crítica B ≤ 2 à parte da média, concordância com o detector, Spearman com as notas humanas (A × adequação à dimensão; C × não estigmatizante), controles positivos. **Resultados:** tabelas por rubrica e condição, falhas críticas, concordância, ρ com IC, controles; escrever os controles primeiro (se o juiz falhar neles, o resto perde valor).
- **Limitações:** juiz = gerador (viés de auto-avaliação, que tende a favorecer respostas parecidas com o próprio estilo); modelo de 8B quantizado como juiz (variabilidade e limites de JSON); o juiz vê o perfil mas não o contexto completo; controles sintéticos escritos por nós; detector lexical não apanha exposição indireta e dispara com frases que negam o risco; amostra pequena (115 unidades, prompts distintos), tudo exploratório e sem p-valores; mapeamento humano aproximado; uso de duas fontes de itens com textos repetidos.
- **Conclusão: pode** afirmar que (i) um juiz automático com o mesmo modelo atribuiu estas notas médias e estas percentagens de falhas críticas de exposição do risco; (ii) o juiz distingue (ou não) as mensagens sintéticas com exposição explícita das sem exposição, conforme os controles; (iii) quanto o juiz concorda com o detector e correlaciona com as notas humanas, descritivamente. **Não pode** afirmar que o sistema «não expõe o risco» ou que a adequação está provada com uma validação independente; que o juiz substitui a avaliação humana; que o tom é eficaz para o estudante; nenhum resultado com p-valor; e, se os controles falharem ou ρ for baixo com IC largo, não pode usar as notas do juiz como evidência, só relatar o procedimento e o resultado negativo.

## 6. Limites do que foi verificado aqui

Verificado por execução em CPU: 46 testes de `tests/test_judge.py` (rubricas, prompt sem vazamento em 172 × 3 prompts, parsing, léxico, itens, runner com backend falso retomável e com saídas inválidas, `collect`, análise com notas HIPOTÉTICAS); ensaio completo do runner com backend roteirizado (510 chamadas em 2 s, na versão anterior de 170 itens, fora do repositório). **Não verificado [?]:** como o Llama se comporta como juiz (formato JSON, taxa de inválidas, distribuição das notas), o tempo real por chamada e o que o juiz faz com o texto exato das rubricas.
