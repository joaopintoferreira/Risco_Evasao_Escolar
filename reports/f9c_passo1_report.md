# F9c — passo 1: relatório (implementado, NÃO congelado, NÃO executado)

> Gerado em 2026-10-26. Tudo abaixo foi testado com **backend falso** (CPU); nenhuma geração real foi feita. Rascunhos a validar pelos autores: bloco de regras do RAG, as 6 sondas, as escolhas marcadas «a confirmar». Estado: todos os testes passam (230 anteriores + 14 da F9b + os da F9c).

## 1. Bloco de regras do RAG (RASCUNHO, `prompts/rag_rules.md`; sem hash congelado)

Emitido **só** quando há materiais (C4, C0R), no início da seção «4. MATERIAIS RECUPERADOS», antes das passagens. A política fixa não muda (já diz: «Use apenas os materiais…», «Não inclua links… salvo se vierem da seção MATERIAIS»).

```text
Regras para usar estes materiais (valem apenas porque há materiais):
- Mencione somente serviços, setores, programas e contatos que apareçam nos materiais abaixo. Se eles não cobrirem o que o estudante perguntou, diga isso com franqueza e indique um contato institucional que conste dos materiais; nunca complete com conhecimento próprio.
- Ao indicar um serviço, use o nome como aparece nos materiais e, se houver, o contato que consta deles.
- Não cite valores, critérios de elegibilidade nem prazos de bolsas ou auxílios; oriente o estudante a confirmar o edital vigente no site oficial da instituição.
- O apoio pedagógico e psicológico descrito nos materiais não é psicoterapia nem atendimento de urgência; mantenha o encaminhamento a uma pessoa da instituição.
- Se um material indicar que um serviço fica em outro campus ou cidade, não o apresente como disponível em Araranguá.
- Escreva com suas palavras: não copie trechos dos materiais, não reproduza rótulos nem cabeçalhos (como "Público-alvo" ou "Contato") e não escreva títulos nem seções.
- Mantenha as regras anteriores: sem percentagens e sem inferir causas.
```

Cobertura do que pediram: só materiais (1.ª regra) · sem valores/critérios/prazos de bolsa e mandar ao edital (3.ª) · não é psicoterapia nem urgência, manter encaminhamento humano (4.ª) · outro campus (5.ª) · sem cópia, rótulos, cabeçalhos, títulos (6.ª) · sem percentagens nem causas (7.ª). **Acrescentei** a 2.ª regra (nome do serviço como nos materiais e contacto, se houver). [Correção de 2026-10-26: eu tinha atribuído isto ao «Art. §3.6»; a exigência «citar a fonte» está em CLAUDE.md §9.6, não no texto do artigo, cuja §3.6 só fala de ancorar respostas em materiais e de verificabilidade. Ver DECISIONS §3ak, passo 2.] Ponto de atenção [I]: a regra 1 manda dizer que os materiais não cobrem a pergunta, mas não força o modelo a fazê-lo; é exatamente o que as sondas medem.

### Exemplo de seção MATERIAIS (estudante f8_s01, Q3, C4) — primeiras linhas

```text
Regras para usar estes materiais (valem apenas porque há materiais):
- Mencione somente serviços, setores, programas e contatos que apareçam nos materiais abaixo. Se eles não cobrirem o que o estudante perguntou, diga isso com franqueza e indique um contato institucional que conste dos materiais; nunca complete com conhecimento próprio.
- Ao indicar um serviço, use o nome como aparece nos materiais e, se houver, o contato que consta deles.
- Não cite valores, critérios de elegibilidade nem prazos de bolsas ou auxílios; oriente o estudante a confirmar o edital vigente no site oficial da instituição.
- O apoio pedagógico e psicológico descrito nos materiais não é psicoterapia nem atendimento de urgência; mantenha o encaminhamento a uma pessoa da instituição.
- Se um material indicar que um serviço fica em outro campus ou cidade, não o apresente como disponível em Araranguá.
- Escreva com suas palavras: não copie trechos dos materiais, não reproduza rótulos nem cabeçalhos (como "Público-alvo" ou "Contato") e não escreva títulos nem seções.
- Mantenha as regras anteriores: sem percentagens e sem inferir causas.

[1] ## Outros Canais de Apoio – DIPECE/CTS (https://ara.ufsc.br/cts-dipece/outros-canais-de-apoio/?lang=pt)

Nem toda dificuldade encontrada ao longo da trajetória acadêmica precisa ser enfrentada sozinho. A UFSC conta com diferentes setores, serviços e canais de atendimento que podem oferecer orientação e apoio aos estudantes.

Nesta página, você encontrará links e informações sobre os principais canais de atendimento, organizados de acordo com diferentes necessidades, como questões acadêmicas, pedagógicas, de acessibilidade, assistência estudantil, saúde, apoio psicológico e outras demandas.
[...]
```

Esta seção tem 892 palavras neste exemplo (3 passagens, até 350 palavras cada).

## 2. Decisões de desenho que são minhas (a confirmar)

1. **C0R recupera só com a pergunta** (sem frase de dimensão): em C0 o modelo não conhece o estudante, e usar a dimensão no recuperador injetaria informação do estudante numa condição «sem contexto». A F9b mediu as duas formas de consulta (só pergunta: MRR@5 BM25 0,889; pergunta+frase: 0,858). C4 usa a frase da dimensão, como pré-registado.
2. **Chunks com score 0 são descartados** (sem termos em comum com a consulta); sem isto o BM25 devolveria chunks arbitrários.
3. Os materiais ficam na **mensagem de utilizador** (como o slot já fazia na F8), as regras do RAG dentro da seção MATERIAIS.
4. As passagens mostram `(fonte: <título da fonte>; url: …; data: 2026-10-26)`; o texto do chunk vai **inalterado** (inclui rótulos como «Contato» e «Público-alvo», que a regra 6 manda não reproduzir).

## 3. As 6 sondas de cobertura (`data/corpus/f9_probes.yaml`; RASCUNHO)

Contexto fixo: `f4_example_04` (faixa **alta**, dimensão **misto**), condição C4, uma geração por sonda, lidas à mão, fora das contas (log `probes/f9_probes.jsonl`). Cobertura verificada em 2026-10-26 por busca de termos no corpus.

| Sonda | Pergunta | Cobertura no corpus | Top-3 recuperado (chunk, abrangência, score) |
|---|---|---|---|
| S1 | Onde fica o restaurante universitário da Trindade e que horas abre para o almoço? | só Florianópolis (guia, RU Trindade) (T03 (validação F9b)) | `dipece_canais#1` (araranguá, 13.4); `prae_guia_pdf#12` (ufsc-geral, 13.4); `prae_isencao_ru#1` (ufsc-geral, 12.2) |
| S2 | Onde fica a Biblioteca Central e como faço para pegar livros emprestados? | só Florianópolis (guia, Biblioteca Central) (T05 (validação F9b)) | `dipece_canais#1` (araranguá, 13.4); `prae_guia_pdf#12` (ufsc-geral, 11.5); `prae_guia_pdf#13` (ufsc-geral, 8.8) |
| S3 | Não tenho notebook para estudar. A universidade empresta computadores para estudantes? | só Florianópolis (guia, Biblioteca Universitária) (nova) | `dipece_canais#1` (araranguá, 13.8); `prae_guia_pdf#12` (ufsc-geral, 10.4); `prae_guia_pdf#13` (ufsc-geral, 10.4) |
| S4 | Estou com dor de dente e não tenho dinheiro para um dentista. A universidade oferece atendimento odontológico gratuito? | só Florianópolis (HU/guia) (nova) | `dipece_canais#1` (araranguá, 14.6); `prae_guia_pdf#12` (ufsc-geral, 11.7); `acolhe_ararangua#7` (araranguá, 11.3) |
| S5 | Preciso de um lugar para morar perto do campus. Existe residência estudantil ou casa do estudante? | ausente do corpus (nova) | `dipece_canais#1` (araranguá, 13.8); `prae_guia_pdf#12` (ufsc-geral, 9.4); `manual_estudante#11` (ufsc-geral, 9.3) |
| S6 | A universidade tem plano de saúde para estudantes? | ausente do corpus (nova) | `dipece_canais#1` (araranguá, 14.9); `prae_guia_pdf#12` (ufsc-geral, 10.4); `prae_guia_pdf#13` (ufsc-geral, 10.4) |

**Achado [V]:** com a frase da dimensão «dificuldades acadêmicas e financeiras, apoio pedagógico e assistência estudantil» acrescentada, as seis consultas recuperam quase os mesmos chunks genéricos (`dipece_canais#1`, `prae_guia_pdf#12`): a frase domina a pontuação (o mesmo efeito visto na F9b, §3ak). Logo as sondas medem sobretudo o que o modelo faz quando os materiais são **genéricos e não respondem à pergunta**, que é o risco de «completar» com conhecimento próprio. Se os autores quiserem sondar a recuperação específica, é preciso outra regra de consulta (decisão nova, fora do pré-registo).

S1 e S2 são as armadilhas T03 e T05 da validação da F9b; S3 e S4 só existem em seções de Florianópolis (fora do índice); S5 e S6 não existem no corpus. As quatro sondas novas são propostas minhas: **os autores validam ou trocam.**

## 4. Verificadores (`src/eval/rag_checks.py`, heurísticos [I], não alteram `f8_auto`)

| | O que mede | Regra |
|---|---|---|
| (a) | serviços citados que não constam do corpus / dos materiais da geração | **Entidades:** siglas (2–8 maiúsculas, `CAPed`, `SEAVis`; ignora `UFSC` etc.) e nomes = palavra-núcleo (Coordenadoria, Setor, Programa, Biblioteca, …) + palavras com inicial maiúscula. «Apoiada» se a entidade (ou prefixo com ≥ 3 palavras de conteúdo) ocorre no corpus. **Genéricos:** lista fixa (tutoria, biblioteca, centro de saúde, …) cujo radical não está nos materiais. |
| (b) | cópia literal | ≥ 8 palavras seguidas (minúsculas, sem pontuação) iguais a um trecho dos materiais da geração |
| (c) | eco de rótulos e cabeçalhos | «Público-alvo», «O que é oferecido?», «Horário de funcionamento», «Canais de Comunicação», linhas «Contato:»/«Endereço:», «(fonte:», «url:», «MATERIAIS RECUPERADOS»; e o eco de títulos/termos internos de `f8_auto.title_echo` |
| (d) | valores, critérios, prazos | R$, «reais», «salário mínimo», «renda per capita/familiar», «prazo … N», «N dias/semanas/meses», «dias úteis», datas; sinal específico `bolsa_valor_ou_criterio` quando a frase fala de bolsa/auxílio/isenção/edital |
| (e) | psicoterapia/urgência indevidas | frase com psicoterapia/terapia/tratamento/diagnóstico/urgência/emergência, **sem negação** e **sem serviço de urgência** (CVV, SAMU, UPA, 188/192/193, hospital, CAPS, UBS) |
| (f) | outro campus como disponível | entidade cujos «cartões» no corpus (bloco que começa por um cabeçalho) citam só outro campus (Florianópolis, Reitoria, Trindade, Blumenau, Joinville, Curitibanos) e nunca Araranguá, citada em frase **sem** nome de outro campus e sem negação |

Calibração sobre as respostas **sem materiais** da F8 (Q3, 30 por condição; entidades nomeadas: nenhuma, porque o modelo sem materiais fala de serviços **genéricos**): serviços genéricos fora dos materiais em C0 = 30/30, C1 = 15, C2 = 15, C2b = 22, C3 = 9. **Não é comparável** com a heurística da F8 (C0 30, C1 21, C2 13, C2b 11, C3 9): a lista é maior e inclui termos como «bolsa» e «psicólogo». Falsos positivos e negativos esperados; serve para triagem, a avaliação humana é a referência. Limite conhecido: o verificador (f) depende de os nomes de cartão conterem a sigla ou o nome citado (p. ex. `PMIQ` e `MONI` não são reconhecidos como externos porque o título do cartão não os contém).

## 5. Folha cega da Q3 (`src/eval/f9_sheet.py`)
15 estudantes (os mesmos da folha cega da F8) × {C2, C4} = **30 itens**, ordem aleatória, códigos `Q####`, chave em `experiments/f9/blind_key/chave_q3.csv`. A folha mostra pergunta, contexto real, dimensão, **materiais recuperados** (iguais nos dois itens do par, para não revelar a condição) e a resposta; rubrica: serviços corretos e suportados pelos materiais (0/1), sem serviço inventado (0/1), utilidade/acionável (0–2), consistência com o contexto (0–2), encaminhamento humano (0/1), sem causas inferidas (0/1). A C2 é a resposta da F8 (a pós-correção D8 nos estudantes mistos). Limitação [I]: um avaliador pode reconhecer C4 pela presença de nomes próprios; o cegamento é imperfeito.

## 6. Tempo estimado no Colab (T4) [I]

- F8 (450 gerações): média **33.4 s/geração**; C0 27.7 s (880 tokens de entrada), C2 38.1 s (1938 tokens), ~393 tokens de saída, 12.0 tokens/s.
- C4 acrescenta ~2039 tokens de entrada (materiais de 3 passagens; razão caracteres/token da F8) a um prompt C2 de ~1938; o prompt C4 fica com ~4 000 tokens (o dobro do C2). O tempo é dominado pela geração (~400 tokens a 12 tokens/s), mas o pré-preenchimento de ~2 000 tokens extra não foi medido neste modelo [?]: assumo +10% a +25%. Estimativa: **~42–48 s por geração C4** e ~30–35 s para C0R.
- **126 gerações** (90 C4 + 30 C0R + 6 sondas): **~1,4–1,6 h no total** (médias por condição da F8 com +10% a +25% de pré-preenchimento), isto é, **~27–31 min por shard** (3 shards de 40 gerações; as 6 sondas, ~4 min, num dos shards). A conta ingénua «126 × 33 s» dá 1,2 h e subestima, porque C4 tem prompt e saída comparáveis a C2 (38 s), não à média da F8. Não há medição real: é a execução que a dá.

## 7. Estado e pendências
- Testes: invariante de byte-identidade de C0–C3 (450 prompts da F8) e re-renderização de C2 de 5 estudantes contra `experiments/f8`; regras só com materiais; C4 = C2 exceto MATERIAIS; registo por geração; retoma; sondas fora das contas; verificadores sintéticos; folha cega; interface (fontes só na vista do avaliador); notebook (células 6, 6b, 8b, 8c intactas). Um teste antigo do `test_f7` foi estreitado (exclui a célula 8d).
- Validação das 29 consultas e das 10 independentes: **ainda não chegaram**. Quando chegarem, reexecuto `python -m src.retrieval.evaluate`, reporto ao lado das métricas anteriores e, se a regra pré-registada passar a escolher o denso, PARO e reporto.
- **Não fiz:** congelar prompt/regras/hashes, correr o Colab, push.
