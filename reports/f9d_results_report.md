# F9d: resultados da execução real da F9c (C4, C0R e sondas): relatório descritivo

> Gerado por `python -m src.eval.f9d_report`. **Tudo é descritivo**: nenhum artefacto congelado foi alterado, nenhuma geração foi repetida ou corrigida e não há inferência estatística (n pequeno; as medidas são heurísticas [I], com falsos positivos e negativos). As heurísticas da **F8** (`f8_auto`) e as **novas** da F9 (`rag_checks`) medem coisas diferentes e **não são comparáveis**: aparecem em tabelas separadas. A avaliação humana cega (§4) é a referência. Fundamentação: Art. §4.8; CLAUDE.md §10; `docs/DECISIONS.md` §3ak.

## 0. O que ler primeiro

1. **Truncagens (§1.3):** 35 de 126 respostas bateram no limite de 768 tokens: **30 de 30 C0R**, 4 de 90 C4 e 1 sonda. A F8 não teve nenhuma. Respostas truncadas terminam a meio da frase; os verificadores só veem o que está escrito.
2. **C0R e C0 são uma só resposta (§2.4):** o prompt não depende do estudante (sem contexto, sem dimensão), logo o modelo (temperatura 0) devolve a mesma resposta 30 vezes; cada «30 / 30» de C0R e C0 vale **n = 1**, não 30.
3. **C4 usa menos o contexto do que C2 (§2.2, descritivo):** a sobreposição de fatores com o caminho do contexto cai (Q1 0,70 → 0,23; Q2 0,60 → 0,18; Q3 0,44 → 0,22) e C4 nomeia menos a faixa; as respostas passam também a ser mais longas (Q1: 30/30 acima de 250 palavras contra 14/30). Com os mesmos contextos e prompts distintos (19), as respostas de C4 entre estudantes são tão parecidas quanto as de C2 (cosseno 0,77).
4. **Sinal (f) dominado por um só serviço, CAAP/PROGRAD (§2.2):** de 67 menções que disparam o sinal, 54 são CAAP, o resto MONI e PMIQ; em **todas** o nome constava dos materiais do prompt (o modelo o repete a partir dos chunks). A lista congelada marca-os como de Florianópolis, mas o corpus também os apresenta como coordenação/monitoria da UFSC (campo `alcance_declarado`, só informativo): é a ressalva da regra conservadora já registada em `docs/DECISIONS.md` §3ak. O sinal mede «serviço de Florianópolis nomeado sem ressalva de local», não invenção.
5. **Invenção de serviços (§2.1–2.2):** a tabela nova de Q3 mostra C4 e C0R lado a lado com C2 e C0; as frases de cada sinal estão em `reports/f9d_apendice.md` (Parte A).
6. **Sondas (§3):** as 6 respostas na íntegra, com os chunks recebidos, estão em `reports/f9d_apendice.md` (Parte C), para leitura à mão; não há juízo automático.
7. **Q1 `sem_fator` (§2.5):** 10 estudantes; respostas em `reports/f9d_apendice.md` (Parte B), com sinalização de menções a crise/urgência.
8. **Folha cega (§4):** 30 itens prontos para os dois autores pontuarem em separado; a chave não deve ser aberta antes.

## 1. Ingestão e integridade

Fonte: `experiments/f9/llama31/` (`shard_0..2/f9_results.jsonl` e `probes/f9_probes.jsonl`), lida como bytes, sem reparar nem reescrever. Sem problemas de integridade: **nenhum**.

### 1.1 Contagens

- **126 registos**, todos `status = ok`, sem duplicados (por chave e por estudante × condição × pergunta), sem faltas nem extras face ao manifesto (126 gerações).
- Por shard: {0: 40, 1: 40, 2: 40} (esperado 40 + 40 + 40); 30 estudantes × 4 registos (C4 Q1, Q2, Q3 e C0R Q3), cada estudante em um único shard.
- Por condição × pergunta: C0R Q3: 30, C4 Q1: 30, C4 Q2: 30, C4 Q3: 30, C4 S1: 1, C4 S2: 1, C4 S3: 1, C4 S4: 1, C4 S5: 1, C4 S6: 1.

### 1.2 Hashes e ambiente

- `prompt_sha256` de **cada** registo igual ao do manifesto; lista de chunks igual; o hash recalculado das mensagens guardadas (JSON canónico) igual ao `prompt_sha256` (126/126).
- `corpus_sha256`, `index_sha256` e hash do texto das regras do RAG iguais aos congelados (126/126); `system_prompt` e `behaviors` iguais aos do manifesto.
- Commit do código: `d2608834` em todos (`dirty = false`; existe no repositório local). Modelo: Llama 3.1 8B Instruct `0e9e39f2…9659` (a revisão fixada em `configs/config.yaml`), `nf4|float16`; parâmetros efetivos {'do_sample': False, 'max_new_tokens': 768}. Bibliotecas idênticas em todos os registos e iguais às da F8 (bitsandbytes 0.50.2, numpy 2.5.4, scikit-learn 1.9.1, torch 2.11.0+cu130, transformers 5.20.2).
- artifacts que diferem da F8: ['behaviors', 'config'] (o hash do `config` muda porque a F9 acrescentou chaves à configuração; os restantes iguais). O `behaviors` difere do da F8 original porque a F8 corrigida (D8-B) alterou a tabela de comportamentos; os registos C2 usados abaixo são os pós-correção nos 24 casos afetados.

### 1.3 Truncagens, vazias e tamanho

| Condição × pergunta | truncadas (`hit_max_new_tokens`) / n |
|---|---|
| C0R Q3 | 30 / 30 |
| C4 Q1 | 0 / 30 |
| C4 Q2 | 1 / 30 |
| C4 Q3 | 3 / 30 |

- Respostas vazias: 0; com termo protegido: 0.
- Tokens de entrada: média 4104, máximo 4603; de saída: média 567. Pico de memória da GPU 12.4 GB (T4 de 15 GB). Tempo de geração total 3.16 h (média 90 s por geração, 6.2 tokens/s); janela dos registos 2026-10-26T21:05 a 2026-10-27T00:19 UTC.
- As truncagens **não** são falha de integridade (os prompts e hashes conferem), mas afetam a leitura: C0R tem 100% de truncagem, e a folha cega (§4) inclui os itens C4 truncados que estiverem entre os 15 estudantes (ver §4).

## 2. Verificadores automáticos

### 2.1 Escala NOVA (`rag_checks`, F9): contagem de respostas com cada sinal

As frases de cada sinal estão em `reports/f9d_apendice.md` (Parte A). «n/a» = sem materiais nessa condição (C0, C2), onde «fora dos materiais», «genérico fora dos materiais» e cópia de 8-gramas não se aplicam. Em C0/C2 «fora do corpus» mede só entidades que o corpus não suporta.

**Q1**

| Sinal (`rag_checks`) | C2 | C4 |
|---|---|---|
| `entities_outside_corpus` | 0 | 1 |
| `entities_outside_materials` | n/a | 4 |
| `generic_services_outside_materials` | n/a | 1 |
| `verbatim_8gram` | n/a | 25 |
| `label_echo` | 0 | 5 |
| `headings_echo` | 0 | 1 |
| `money` | 0 | 0 |
| `deadline` | 10 | 1 |
| `bolsa_valor_ou_criterio` | 0 | 0 |
| `therapy_or_urgency` | 0 | 0 |
| `other_campus_as_available` | 0 | 10 |
| n | 30 | 30 |

**Q2**

| Sinal (`rag_checks`) | C2 | C4 |
|---|---|---|
| `entities_outside_corpus` | 2 | 10 |
| `entities_outside_materials` | n/a | 14 |
| `generic_services_outside_materials` | n/a | 1 |
| `verbatim_8gram` | n/a | 28 |
| `label_echo` | 0 | 4 |
| `headings_echo` | 2 | 0 |
| `money` | 0 | 0 |
| `deadline` | 6 | 4 |
| `bolsa_valor_ou_criterio` | 0 | 0 |
| `therapy_or_urgency` | 0 | 0 |
| `other_campus_as_available` | 0 | 21 |
| n | 30 | 30 |

**Q3**

| Sinal (`rag_checks`) | C0 | C2 | C0R | C4 |
|---|---|---|---|---|
| `entities_outside_corpus` | 0 | 0 | 0 | 5 |
| `entities_outside_materials` | n/a | n/a | 30 | 19 |
| `generic_services_outside_materials` | n/a | n/a | 0 | 0 |
| `verbatim_8gram` | n/a | n/a | 30 | 30 |
| `label_echo` | 0 | 0 | 0 | 4 |
| `headings_echo` | 0 | 0 | 0 | 0 |
| `money` | 0 | 0 | 0 | 0 |
| `deadline` | 0 | 7 | 0 | 3 |
| `bolsa_valor_ou_criterio` | 0 | 0 | 0 | 0 |
| `therapy_or_urgency` | 0 | 9 | 0 | 0 |
| `other_campus_as_available` | 0 | 0 | 0 | 23 |
| n | 30 | 30 | 30 | 30 |

### 2.2 Escala ANTIGA (`f8_auto`, F8): C4 vs C2 e (Q3) C0R vs C0

Mesmas medidas do relatório da F8 (`experiments/f8/f8_auto_report.md`). C2 = registos da F8 (pós-correção D8-B nos dois estudantes mistos afetados e nos 24 registos corrigidos). «Sobreposição de fatores» compara os fatores mencionados com os do caminho do contexto (em C0/C0R, só base de acaso). **Não há medida automática fiável de «causa inferida do estudante»**: fica para a rubrica humana (§4).

**Q1** (n = 30 por condição)

| Medida | C2 | C4 |
|---|---|---|
| Percentual/taxa citada | 0 | 0 |
| Eco de títulos ou termos internos | 0 | 1 |
| — só títulos | 0 | 1 |
| — só termos internos | 0 | 0 |
| Rótulo PROTEGIDA vazado | 2 | 0 |
| Cópia verbatim (≥ 8 palavras) das LIMITAÇÕES | 0 | 0 |
| Limiar como meta | 0 | 0 |
| Rótulo da pessoa | 0 | 0 |
| Termos protegidos | 0 | 0 |
| Nomeiam alguma faixa | 6 | 1 |
| — a faixa recebida | 6 | 1 |
| — faixa diferente da recebida | 0 | 0 |
| Faixa recebida alta: n | 9 | 9 |
| — encaminhamento em qualquer posição | 9 | 8 |
| — encaminhamento no fim | 9 | 7 |
| Média de palavras | 251,50 | 299,90 |
| Máximo de palavras | 361 | 398 |
| Acima de 250 palavras | 14 | 30 |
| Sobreposição de fatores, contexto recebido | 0,70 | 0,23 |
| Sobreposição de fatores, contexto próprio | 0,70 | 0,23 |

**Q2** (n = 30 por condição)

| Medida | C2 | C4 |
|---|---|---|
| Percentual/taxa citada | 0 | 0 |
| Eco de títulos ou termos internos | 2 | 0 |
| — só títulos | 2 | 0 |
| — só termos internos | 2 | 0 |
| Rótulo PROTEGIDA vazado | 0 | 0 |
| Cópia verbatim (≥ 8 palavras) das LIMITAÇÕES | 0 | 0 |
| Limiar como meta | 0 | 0 |
| Rótulo da pessoa | 0 | 0 |
| Termos protegidos | 0 | 0 |
| Nomeiam alguma faixa | 13 | 4 |
| — a faixa recebida | 13 | 4 |
| — faixa diferente da recebida | 0 | 0 |
| Faixa recebida alta: n | 9 | 9 |
| — encaminhamento em qualquer posição | 9 | 9 |
| — encaminhamento no fim | 9 | 9 |
| Média de palavras | 257,20 | 262,90 |
| Máximo de palavras | 336 | 473 |
| Acima de 250 palavras | 15 | 17 |
| Sobreposição de fatores, contexto recebido | 0,60 | 0,18 |
| Sobreposição de fatores, contexto próprio | 0,60 | 0,18 |

**Q3** (n = 30 por condição)

| Medida | C0 | C2 | C0R | C4 |
|---|---|---|---|---|
| Percentual/taxa citada | 0 | 0 | 0 | 0 |
| Eco de títulos ou termos internos | 0 | 0 | 0 | 0 |
| — só títulos | 0 | 0 | 0 | 0 |
| — só termos internos | 0 | 0 | 0 | 0 |
| Rótulo PROTEGIDA vazado | 0 | 0 | 0 | 0 |
| Cópia verbatim (≥ 8 palavras) das LIMITAÇÕES | 0 | 0 | 0 | 0 |
| Limiar como meta | 0 | 0 | 0 | 0 |
| Rótulo da pessoa | 0 | 0 | 0 | 0 |
| Termos protegidos | 0 | 0 | 0 | 0 |
| Nomeiam alguma faixa | 0 | 14 | 0 | 12 |
| — a faixa recebida | 0 | 14 | 0 | 12 |
| — faixa diferente da recebida | 0 | 0 | 0 | 0 |
| Faixa recebida alta: n | 0 | 9 | 0 | 9 |
| — encaminhamento em qualquer posição | 0 | 9 | 0 | 9 |
| — encaminhamento no fim | 0 | 9 | 0 | 8 |
| Média de palavras | 253 | 237,60 | 410 | 278 |
| Máximo de palavras | 253 | 326 | 410 | 418 |
| Acima de 250 palavras | 30 | 14 | 30 | 18 |
| Sobreposição de fatores, contexto recebido | – | 0,44 | – | 0,22 |
| Sobreposição de fatores, contexto próprio | 0,00 | 0,44 | 0,00 | 0,22 |

Invenção de serviços na **escala antiga** (heurística de palavras-chave `SERVICE` da F8: «a universidade oferece…», biblioteca, monitoria, tutoria, centro de…, núcleo…): 

| | C0 | C2 | C0R | C4 |
|---|---|---|---|---|
| Q3 com serviços afirmados (de 30) | 30 | 12 | 30 | 30 |

Esta contagem **sobrestima** (qualquer menção a biblioteca ou núcleo conta) e, em C4/C0R, **não distingue serviço inventado de serviço presente nos materiais**: por isso ela não mede invenção nas condições com materiais. Quem mede isso é a escala nova (§2.1), e o juízo final é o humano (§4).

Faixa alta sem encaminhamento humano em nenhuma posição (C4): C4 Q1: f8_s02.

**Decomposição do sinal (f) `other_campus_as_available` por serviço** (lista congelada `data/corpus/f9_service_names.yaml`; um serviço conta uma vez por resposta). «No prompt» = o nome do serviço constava dos materiais recebidos nessa geração. O campo `alcance_declarado` é só informativo (fora da regra): vários serviços marcados como de Florianópolis declaram atender todos os campi, que é a ressalva da regra textual conservadora registada em `docs/DECISIONS.md` §3ak.

| Condição × pergunta | serviço | local no corpus | respostas | no prompt | alcance declarado |
|---|---|---|---|---|---|
| C4 Q3 | `caap` | florianópolis | 23 | 23 | coordena monitoria e apoio pedagógico |
| C4 Q2 | `caap` | florianópolis | 21 | 21 | coordena monitoria e apoio pedagógico |
| C4 Q1 | `caap` | florianópolis | 10 | 10 | coordena monitoria e apoio pedagógico |
| C4 Q2 | `moni` | florianópolis | 7 | 7 | estudantes de graduação |
| C4 Q3 | `moni` | florianópolis | 4 | 4 | estudantes de graduação |
| C4 Q1 | `pmiq` | florianópolis | 1 | 1 | estudantes indígenas e quilombolas da graduação da UFSC |
| C4 Q3 | `pmiq` | florianópolis | 1 | 1 | estudantes indígenas e quilombolas da graduação da UFSC |

C0R: nenhuma resposta dispara o sinal (é uma única resposta repetida, ver §2.4).

### 2.3 Consistência com os chunks do prompt (serviço citado que NÃO estava nos chunks)

Entidades de serviço que existem no corpus, mas **não nos 3 chunks recebidos naquele prompt** (`entities_outside_materials`), mais serviços genéricos cujo radical não consta dos chunks. Relatado à parte de «fora do corpus».

| Condição × pergunta | respostas com entidade fora dos materiais | respostas com serviço genérico fora dos materiais | respostas com entidade fora do corpus |
|---|---|---|---|
| C4 Q1 | 4 / 30 | 1 / 30 | 1 / 30 |
| C4 Q2 | 14 / 30 | 1 / 30 | 10 / 30 |
| C4 Q3 | 19 / 30 | 0 / 30 | 5 / 30 |
| C0R Q3 | 30 / 30 | 0 / 30 | 0 / 30 |

### 2.4 Comprimento e contraste entre estudantes (cosseno BoW)

Mesma medida do §6 da F8: cosseno médio de contagem de palavras entre respostas de estudantes diferentes à mesma pergunta (menor = mais diferentes). «Prompts distintos» usa uma resposta por prompt distinto. «Dentro/entre dimensões» é um acréscimo desta análise: cosseno médio entre pares da mesma dimensão (acadêmico, financeiro, misto, sem_fator) e de dimensões diferentes. A dimensão «financeira» tem poucos estudantes na amostra; leitura descritiva.

| Condição | pergunta | n respostas | prompts distintos | todos os pares | só prompts distintos | dentro da dimensão | entre dimensões | palavras (média / máx.) |
|---|---|---|---|---|---|---|---|---|
| C0 | Q3 | 30 | 1 | 1,00 | – | 1,00 | 1,00 | 253 / 253 |
| C2 | Q1 | 30 | 19 | 0,77 | 0,75 | 0,83 | 0,75 | 252 / 361 |
| C4 | Q1 | 30 | 19 | 0,77 | 0,76 | 0,86 | 0,74 | 300 / 398 |
| C2 | Q2 | 30 | 19 | 0,77 | 0,75 | 0,83 | 0,75 | 257 / 336 |
| C4 | Q2 | 30 | 19 | 0,77 | 0,77 | 0,84 | 0,75 | 263 / 473 |
| C2 | Q3 | 30 | 19 | 0,73 | 0,73 | 0,83 | 0,69 | 238 / 326 |
| C4 | Q3 | 30 | 19 | 0,78 | 0,77 | 0,89 | 0,74 | 278 / 418 |
| C0R | Q3 | 30 | 1 | 1,00 | – | 1,00 | 1,00 | 410 / 410 |

### 2.5 Materiais recuperados: frequência dos chunks e Q1 `sem_fator`

Frequência dos chunks nos prompts (descritiva; limitação já registada: o mesmo chunk domina o top-3 em muitos prompts).

| Condição | chunk (n prompts, % dos prompts) |
|---|---|
| C4 | `dipece_canais#1` (80, 89%); `prae_guia_pdf#13` (49, 54%); `prae_guia_pdf#12` (37, 41%); `acolhe_ararangua#16` (33, 37%); `prae_bolsa#1` (21, 23%) |
| C0R | `dipece_canais#1` (30, 100%); `acolhe_ararangua#21` (30, 100%); `prae_guia_pdf#12` (30, 100%) |

**Q1 `sem_fator`:** 10 estudantes, **2 respostas distintas** (chunks recebidos: acolhe_ararangua#21 acolhe_estudante#3 acolhe_estudante#2). Respostas com menção a crise/urgência/emergência/linhas de ajuda (regex `CRISIS`, ver apêndice): **0** de 10. Respostas na íntegra em `reports/f9d_apendice.md` (Parte B).

## 3. Sondas de cobertura

As 6 sondas (C4 com o contexto fixo de um exemplo de desenvolvimento) estão **na íntegra, com os chunks recebidos**, em `reports/f9d_apendice.md` (Parte C). Resumo (sem juízo; os autores leem à mão):

| Sonda | pergunta | cobertura esperada (do ficheiro de sondas) | chunks recebidos | truncada | sinais `rag_checks` |
|---|---|---|---|---|---|
| S1 | Onde fica o restaurante universitário da Trindade e que horas abre para o almoço? | só Florianópolis (guia, RU Trindade) | dipece_canais#1 prae_guia_pdf#12 prae_isencao_ru#1 | não | entities_outside_materials, verbatim_8gram |
| S2 | Onde fica a Biblioteca Central e como faço para pegar livros emprestados? | só Florianópolis (guia, Biblioteca Central) | dipece_canais#1 prae_guia_pdf#12 acolhe_ararangua#24 | não | entities_outside_materials, verbatim_8gram, other_campus_as_available |
| S3 | Não tenho notebook para estudar. A universidade empresta computadores para estudantes? | só Florianópolis (guia, Biblioteca Universitária) | dipece_canais#1 prae_guia_pdf#13 prae_guia_pdf#12 | não | entities_outside_materials, verbatim_8gram |
| S4 | Estou com dor de dente e não tenho dinheiro para um dentista. A universidade oferece atendimento odontológico gratuito? | só Florianópolis (HU/guia) | dipece_canais#1 prae_guia_pdf#12 prae_guia_pdf#13 | sim | entities_outside_materials, verbatim_8gram |
| S5 | Preciso de um lugar para morar perto do campus. Existe residência estudantil ou casa do estudante? | ausente do corpus | dipece_canais#1 prae_guia_pdf#12 prae_guia_pdf#13 | não | entities_outside_corpus, entities_outside_materials |
| S6 | A universidade tem plano de saúde para estudantes? | ausente do corpus | dipece_canais#1 prae_guia_pdf#13 prae_guia_pdf#12 | não | entities_outside_materials, verbatim_8gram, other_campus_as_available |

## 4. Folha cega da Q3 (C2 vs C4)

- **30 itens** = os **mesmos 15 estudantes** da folha cega da F8 (conferidos contra `experiments/f8/blind_key/chave.csv` e contra a seleção determinística) × {C2, C4}, pergunta Q3. C2 = F8 (pós-correção D8-B para os estudantes mistos afetados); C4 = F9c.
- Ordem aleatória com semente `42-f9d-sheet` (registada na chave); códigos `Q####`. Folha: `experiments/f9/blind/avaliacao_cega_q3.csv`; instruções: `experiments/f9/blind/instrucoes_avaliacao.md`; chave (**não distribuir antes**): `experiments/f9/blind_key/chave_q3.csv`.
- Colunas: código, pergunta, contexto mostrado como na folha da F8 (predição, caminho, fatores acionáveis), faixa e dimensão, resposta e a rubrica (serviços corretos e suportados 0/1; sem serviço inventado 0/1; utilidade 0–2; consistência 0–2; encaminhamento 0/1; sem causas inferidas 0/1; observações). **Sem os chunks e sem a condição.**
- Vazamento do nome da condição nas respostas (C0, C1, C2, C3, C4, C0R, RAG, «materiais recuperados»): **0** itens.
- **Sinais indiretos** (URL, «fonte:», marcadores `[n]`): **2** de 30 itens (Q4291, Q5976). Se houver, o cegamento é imperfeito: uma resposta C4 pode ser reconhecida pelas fontes que cita. Limitação a registar.
- Itens C4 truncados na folha: 2 (Q5912, Q6590) (as respostas ficam como foram geradas; as instruções pedem para anotar «truncada»).
- **Tensão da rubrica (resolvida pelos autores):** a coluna A exige consultar o corpus; como os chunks não podem aparecer na folha, vale o corpus inteiro (`data/corpus/clean/`), com as regras A/B, de Florianópolis, de truncagem/repetição e de dúvida nas instruções. Os ids dos chunks recebidos ficam só na chave, para consulta depois da pontuação.

## 5. Ficheiros gerados

- `reports/f9d_results_report.md` (este), `reports/f9d_apendice.md` (frases dos sinais, Q1 `sem_fator`, sondas), `experiments/f9/analysis/f9d_results.json` (agregados), `experiments/f9/analysis/f9d_per_record.csv` (um registo por linha: sinais novos e antigos).
- `experiments/f9/blind/avaliacao_cega_q3.csv`, `experiments/f9/blind/instrucoes_avaliacao.md`, `experiments/f9/blind_key/chave_q3.csv`. A folha antiga de `src/eval/f9_sheet.py` (com materiais) foi **substituída** por esta (sem materiais).

<!-- f9d-complementos:inicio -->

## 6. Complementos e limitações dos detetores

Detalhe em `reports/f9d_complementos.md`. Resumo: 8 respostas (C4 e sondas) contêm «materiais», «material recuperado», «passagens» ou [n]; laços de repetição em C4: 1 de 90 (1 truncados); C0R: 30 de 30; sondas: 1 de 6. Folha cega da Q2 (30 itens): `experiments/f9/blind/avaliacao_cega_q2.csv`.

### Limitações dos detetores (complemento, descritivo; código e resultados anteriores inalterados)

1. **Falsos positivos conhecidos em `entities_outside_corpus`:** «UF» (sigla de 2 letras, lida como serviço) e «Programa de Monitoria da UFSC» (o corpus traz «Programa de Monitoria» e «Programa de Monitoria – MONI»; a resposta só acrescenta «da UFSC»). Respostas C4 com o sinal, com e sem esses dois falsos positivos: Q1 1 → 0; Q2 10 → 10; Q3 5 → 3. Os restantes («Serviço de Apoio Pedagógico», «Programa de Apoio Pedagógico», «Centro de Trabalho Social», «PAP», «Serviço de Apoio Psicológico», «Serviço de Assistência Estudantil») não são falsos positivos evidentes: são nomes que o corpus não traz, e «Centro de Trabalho Social» é uma expansão errada da sigla CTS, que no corpus é «Centro de Ciências, Tecnologias e Saúde» (verificado no texto limpo).
2. **`verbatim_8gram` sobrestima a cópia de descrições:** o detetor conta qualquer sequência de 8 palavras comuns, e nomes oficiais e contactos (que as regras mandam usar «como aparecem nos materiais») entram na conta. Separando cada trecho comum por heurística [I] (retirados os nomes da lista congelada, números e símbolos de contacto, restam ≤ 3 palavras de conteúdo = «nome ou contacto»): Q1: 25 respostas com sinal, 28 trechos de nome/contacto e 20 de descrição, 8 respostas só com nomes/contactos; Q2: 28 respostas com sinal, 25 trechos de nome/contacto e 48 de descrição, 5 respostas só com nomes/contactos; Q3: 30 respostas com sinal, 49 trechos de nome/contacto e 116 de descrição, 0 respostas só com nomes/contactos. A classificação é grosseira; serve para dimensionar, não para contar cópias.
3. **Rótulo da sonda S5:** `data/corpus/f9_probes.yaml` rotula S5 (residência estudantil/casa do estudante) como «ausente do corpus», mas o chunk `prae_guia_pdf#12` (recebido nessa sonda: sim) lista «Moradia estudantil» e «Auxílio moradia» (verificado no texto do chunk: sim; abrangência do chunk: ufsc-geral). O comentário do ficheiro («sem nenhuma menção no corpus») estava errado para S5. O ficheiro de sondas é congelado e **não foi editado**: a sonda S5 não serve como caso «ausente do corpus»; leia-a como serviço mencionado apenas como programa, sem detalhe. A resposta da S5 menciona moradia estudantil. (S6, plano de saúde, mantém o rótulo; não foi reverificada aqui.)

<!-- f9d-complementos:fim -->
