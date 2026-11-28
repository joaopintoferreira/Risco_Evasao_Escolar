# F9c — execução no Colab (C4, C0R e sondas)

Preparado em 2026-10-26. **Prompts congelados** (hashes em `tests/test_f9c.py::F9_FROZEN` e `experiments/f9/prompt_manifest.json`). Nada foi executado. Quem corre é o autor; o Claude Code não executa o Colab.

## O que corre
| Bloco | Gerações | Detalhe |
|---|---|---|
| C4 = C2 + materiais | 90 | 30 estudantes (`experiments/f8/sample.json`) × Q1, Q2, Q3 |
| C0R = C0 + materiais | 30 | os mesmos 30 estudantes, só Q3 |
| Sondas de cobertura | 6 | `data/corpus/f9_probes.yaml`, contexto fixo `f4_example_04`, C4; **fora das contas** |
| **Total** | **126** | |

Mesmos parâmetros da F8: Llama 3.1 8B Instruct (revisão `0e9e39f2…9659`), NF4, float16, greedy, `max_new_tokens` 768, batch 1, papel de sistema. Recuperador: BM25 do índice primário (sem GPU, sem torch), top-3, máx. 2 chunks por fonte; C4 consulta com pergunta + frase da dimensão, C0R só com a pergunta.

## Shards e pastas (como na F8)
3 shards de 10 estudantes (índice do estudante módulo 3): **40 gerações por shard** (10 × (3 C4 + 1 C0R)). As 6 sondas correm uma só vez (`F9_PROBES = True`), por exemplo no shard 0 (40 + 6 = 46 gerações nesse shard).

```
MyDrive/evasao-llm-rag/experiments/f9/llama31/
  shard_0/f9_results.jsonl      shard_1/f9_results.jsonl      shard_2/f9_results.jsonl
  probes/f9_probes.jsonl
```
Para o repositório (manual, sem push do notebook): copiar para `experiments/f9/llama31/` com a mesma estrutura, verificar segredos (`grep -rEi "hf_|ghp_|github_pat_" experiments/f9/`) e fazer o commit à mão. **Não alterar** `experiments/f7*/`, `experiments/f8/`, nem `experiments/f9/prompt_manifest.json`. Cada linha tem `record_sha256` (validado ao abrir com `RunLog`) e o registo completo da recuperação (ids dos chunks, scores, abrangência, consulta, hashes do corpus, do índice e das regras).

## Ordem das células (`notebooks/colab_llm_rag.ipynb`)
Runtime novo: **1** (GPU) → **2** (secrets) → **3** (clonar) → **4** (dependências) **+ reiniciar a sessão** → **5** (Drive, configuração, testes) → **6** (modelo; deixar `STAGE`/`SHARD` como estão) → **8d** (mudar `F9_SHARD`). Runtime onde 1–6 já correram: só a 8d, com outro `F9_SHARD`. **Não correr 8b nem 8c** (F8 e D8-B já feitas). A 8d começa por correr `tests/test_f9c.py` e por comparar os 126 prompts com o manifesto; se algo divergir, pára antes de gastar GPU. Retomável: após uma desconexão, repetir 6 e 8d com o mesmo `F9_SHARD`.

Aviso [V, lido no notebook]: a célula 6 grava `f7_load_info.json` na pasta do shard da F8 (`…/f8/llama31/shard_<SHARD>/`); é inofensivo e não afeta a F9c.

## Tempo e memória (estimativas [I]; nada medido com C4)
- **Dados da F8 [V]:** 33,4 s por geração em média (C0 27,7 s com 880 tokens de entrada; C2 38,1 s com 1 938); ~12 tokens/s; pico de VRAM 6 210 MB (C0) e 7 355 MB (C2, entrada máx. 1 997 e saída máx. 602 tokens).
- **Prompts C4 [V, calculados com o código, razão 3,38 caracteres/token da F8]:** ~4 190 tokens de entrada em média (máx. ~4 460); C0R ~3 210. Isto é ~2 000 tokens a mais do que o C2.
- **Tempo:** o pré-preenchimento extra não foi medido neste modelo. Duas hipóteses: (i) ~400 tokens/s de pré-preenchimento (valor típico para 8B NF4 numa T4, **suposição**) → C4 ≈ 43 s, C0R ≈ 34 s; (ii) a regressão linear sobre os 450 registos da F8 (R² 0,997, mas entrada e saída são colineares) dá ≈ 0,0084 s por token de entrada → C4 ≈ 57 s, C0R ≈ 47 s. Total das 126 gerações: **~1,4 h (i) a ~1,9 h (ii)**, isto é, **~28–38 min por shard de 40 gerações** (+ ~5 min para as sondas).
- **VRAM:** o pico deve ficar perto do do C2 mais a memória do KV-cache dos tokens extra (Llama 3.1 8B: 128 KiB por token → ~0,3 GB para +2 600 tokens) e os buffers de pré-preenchimento (não medidos): **≲ 9 GB de 15 GB** na T4. Se houver falta de memória, não mudar prompts nem parâmetros: reiniciar a sessão e retomar o shard.
- **Prazo (CLAUDE.md §16):** execução no Colab e análise até 16/11; corte duro do RAG em 19/11. Três shards cabem numa tarde; se a GPU não estiver disponível, reportar em vez de cortar qualidade.

## Depois da execução (no repositório, CPU)
`python -m src.eval.f9_sheet` (folha cega da Q3: 15 estudantes × {C2, C4}), verificadores de `src/eval/rag_checks.py` sobre os registos, leitura manual das 6 sondas, relatório. As consultas independentes (`data/corpus/f9_independent_queries.yaml`) são relatadas à parte e não alteram a escolha do recuperador.

## Emenda pré-geração E1/E2 (2026-10-26)
O bloco de regras (regra 1), o chunking de `acolhe_ararangua` e a abrangência por serviço mudaram antes de qualquer geração (ver `docs/DECISIONS.md` §3ak). **Ordem das células, shards, pastas e estimativas de tempo/VRAM não mudam**: os materiais têm em média 705 palavras por geração (710 antes; máximo 817 nos dois casos) e o bloco de regras ganhou cerca de 30 palavras. A célula 8d compara o manifesto reconstruído com `experiments/f9/prompt_manifest.json` (hashes novos) antes de gastar GPU.

## Emenda E3 (2026-10-26, última antes da geração)
Um serviço = um chunk em `acolhe_ararangua` (PIAPE completo, 424 palavras). Hashes finais em `experiments/f9/prompt_manifest.json` (digest dos 126 prompts `d9f49fb4…bce`). Materiais: média de 747 palavras por geração (705 antes da E3; original 710) e máximo de 828 (817 antes), isto é, cerca de +40 palavras (~+130 tokens) por prompt: ordem das células, shards, pastas e estimativas de tempo e VRAM não mudam de forma relevante.
