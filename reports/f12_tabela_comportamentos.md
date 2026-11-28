# F12: tabela de comportamentos (dimensão × faixa → instrução)

> Gerado por `python -m src.eval.f12_reference` a partir de `prompts/behaviors.yaml` **sem o alterar** (textos aprovados pelos autores em 2026-10-24, DECISIONS §3u; texto «misto» corrigido em §3aj, D8-B). O código, não o LLM, resolve dimensão + faixa → duas chaves → dois textos, que entram no prompt nesta ordem: orientação da dimensão, modificador da faixa; em faixa baixa o prompt acrescenta ainda uma frase de precedência.

## Textos por nível

### Dimensão (organiza o conteúdo)

| Chave | Dimensão | Texto |
|---|---|---|
| `dimensao.academico` | acadêmica | O principal ponto de atenção está no desempenho acadêmico. Acolha a dúvida do estudante e relacione a resposta apenas aos fatores acadêmicos listados no contexto e pertinentes à pergunta. Quando apropriado, sugira passos concretos e gerais, como organizar os estudos ou conversar com professores ou com a coordenação do curso. Não cite programas, setores ou serviços específicos, nem presuma causas que não estejam documentadas. |
| `dimensao.financeiro` | financeira | O principal ponto de atenção está na situação financeira. Acolha sem julgamento e sem presumir a situação familiar, as condições econômicas ou as necessidades do estudante. Quando pertinente, sugira conversar com o setor responsável da instituição sobre a possibilidade de apoio estudantil, sem citar programas, valores ou prazos específicos e sem garantir a disponibilidade de apoio. |
| `dimensao.misto` | mista | O contexto traz pontos de atenção acadêmicos e financeiros. Escreva em texto corrido, sem títulos nem seções. Comece respondendo ao que o estudante perguntou, mencione os dois pontos de forma breve e como pontos observados pelo modelo, sem sobrecarregá-lo, e sugira um primeiro passo simples ligado à necessidade que ele expressou. Não presuma causas nem relações entre os dois pontos. |
| `dimensao.sem_fator` | sem fator de risco | O contexto não aponta fatores de risco elegíveis identificados pelo modelo. Responda normalmente à dúvida, sem inventar problemas nem alarmar. Não interprete a ausência de fatores no contexto como prova de que o estudante não enfrenta dificuldades; se a pergunta revelar uma necessidade, responda a ela com base nas informações efetivamente fornecidas. |

### Faixa (dá o tom)

| Chave | Faixa | Texto |
|---|---|---|
| `faixa.baixa` | baixa | Use um tom tranquilo e preventivo. Não use linguagem de alerta nem sugira risco elevado. Se houver pontos de atenção no contexto, apresente-os como aspectos a observar, sem os transformar em previsão de evasão ou em rótulos sobre o estudante. Priorize orientações proporcionais à pergunta e à situação descrita. |
| `faixa.media` | media | Use um tom atento e encorajador. Quando o contexto justificar, indique que alguns aspectos podem merecer atenção ou acompanhamento e ofereça próximos passos simples e proporcionais à pergunta. Não trate a faixa como certeza sobre o futuro nem apresente a taxa observada do grupo como probabilidade individual. |
| `faixa.alta` | alta | Use um tom acolhedor, direto e não alarmista, sem rótulos ou afirmações de que o estudante vai evadir. Explique, quando pertinente, que a faixa representa uma estimativa do modelo, não uma certeza sobre o futuro. Incentive o contato com apoio humano da instituição para conversar sobre a situação e avaliar possibilidades de acompanhamento, sem afirmar que um serviço específico ou uma solução está garantida. |

Frase de precedência acrescentada **só em faixa baixa** (`src/prompting/builder.py`): «Em caso de conflito entre a orientação da dimensão e o modificador da faixa baixa, prevalece o modificador da faixa: tom preventivo e não alarmista.»

## Grade dimensão × faixa (12 combinações; cada célula = as duas chaves)

| Dimensão \ Faixa | baixa | media | alta |
|---|---|---|---|
| acadêmica | `dimensao.academico` + `faixa.baixa` | `dimensao.academico` + `faixa.media` | `dimensao.academico` + `faixa.alta` |
| financeira | `dimensao.financeiro` + `faixa.baixa` | `dimensao.financeiro` + `faixa.media` | `dimensao.financeiro` + `faixa.alta` |
| mista | `dimensao.misto` + `faixa.baixa` | `dimensao.misto` + `faixa.media` | `dimensao.misto` + `faixa.alta` |
| sem fator de risco | `dimensao.sem_fator` + `faixa.baixa` | `dimensao.sem_fator` + `faixa.media` | `dimensao.sem_fator` + `faixa.alta` |

**Ocorrência real na amostra e no treino [V]:** `misto` só ocorre em faixa alta (DECISIONS §3p); a combinação financeira × baixa existe (2 perfis na amostra da F8) mas é rara. Nem todas as 12 combinações têm perfis reais.

## O que os documentos dizem sobre a justificativa

- **Estrutura em dois níveis (dimensão e faixa)** e papel de cada nível: DECISIONS §3s e §3q. A faixa determina o **tom**, a dimensão determina a **organização do conteúdo**; em faixa baixa o comportamento é sempre preventivo e não alarmista [V].
- **Textos:** redigidos e **aprovados pelos autores** (§3u, decisão dos autores [R]); não derivam de um estudo ou instrumento externo. O CLAUDE.md §9.4 exige coerência com os cenários A, B e C da Tabela 4 do artigo (apoio acadêmico; apoio financeiro/administrativo; acolhimento sem presumir risco). Os cenários da Tabela 4 são hipotéticos e elaborados pelos autores (Art. §4.6) [V].
- **Princípios que os textos aplicam** (Art. §3.5): fidelidade ao contexto, predição como estimativa [26], equidade e cuidado (fatores não modificáveis não atribuem culpa) [1, 2] e encaminhamento humano em risco elevado [1, 2]. A faixa «alta» como «risco elevado» é uma **interpretação do projeto**, não uma afirmação do artigo (§3r) [P].
- **Mecanismo:** a influência do contexto no LLM decorre da aprendizagem em contexto (Brown et al., 2020 [28]); com modelos pequenos a intensidade é «uma questão empírica a verificar» (Art. §4.5).
- **Revisão dos textos:** a única alteração posterior foi o texto «misto» (D8-B, §3aj), porque o modelo o copiava como títulos (24 de 24 registos afetados) [V].

## Lacunas de literatura [?]

- [?] O artigo **não cita** trabalho sobre **como adaptar o tom ou o conteúdo** de um assistente a um perfil de risco ou de dificuldade (o professor perguntou isto em 05:55: «como a literatura tem algum trabalho que fale sobre a personalização de interações, comportamento?»; disse em 06:23 que «tem tempo ainda»).
- [?] Não há justificação na literatura para o **texto de cada célula** (por exemplo, por que «tom tranquilo e preventivo» em faixa baixa, ou o convite ao contato humano em faixa alta).
- [?] Os trabalhos citados que se aproximam (Mihoubi et al. [12]; Wang et al. [11]) tratam de integração predição–LLM, não de adaptação de comportamento por dimensão e faixa; não foi verificado se descrevem políticas de tom.
- [?] A **adequação pedagógica** dos textos (se são úteis ao estudante) não foi avaliada com estudantes; a avaliação humana da F8 mediu consistência com o contexto, tom não estigmatizante e encaminhamento, não efeito sobre o estudante.
