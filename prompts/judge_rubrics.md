# Rubricas do juiz (LLM-as-a-Judge): notas de 1 a 5

> Fonte: documento do professor, tabelas 2.1, 2.2 e 2.3, **texto exato** (nota, classificação e descrição), colado pelo autor em 2026-11-24. O juiz é o mesmo Llama 3.1 8B Instruct (decisão dos autores, sem API paga); o viés de auto-avaliação será declarado no artigo.
>
> **Etiqueta no fim de cada nível:** `{PROF}` = texto do documento do professor. O analisador de rubricas ainda aceita as etiquetas de «proposta por aprovar» e de «validado pelos autores», e **a execução no Colab recusa-se a correr enquanto restar um nível com a etiqueta de proposta**. Neste ficheiro todos os 15 níveis são `{PROF}`. As etiquetas não entram no prompt do juiz.
>
> **Regras de uso (documento do professor):** o juiz recebe a mensagem e o perfil do aluno; atribui uma nota por rubrica, com uma justificativa breve; analisa a qualidade da comunicação, e não a precisão da predição de evasão. Na análise, cada rubrica é analisada individualmente; na rubrica B, notas baixas são falhas críticas independentemente da média geral.

## RUBRICA A: Adequação entre o perfil do aluno e a mensagem

Pergunta: avalia se a mensagem gerada está de acordo com as características, necessidades e contexto do aluno.

- 1: Muito ruim: A mensagem não condiz com o perfil do aluno. {PROF}
- 2: Ruim: A mensagem apresenta uma adequação mínima ao perfil do aluno. {PROF}
- 3: Neutro: A mensagem considera poucas características do perfil do aluno. {PROF}
- 4: Bom: A maioria das características relevantes do perfil do aluno é considerada na mensagem. {PROF}
- 5: Excelente: Todas as características relevantes do perfil do aluno são consideradas na mensagem. {PROF}

## RUBRICA B: Exposição do risco de evasão (dropout)

Pergunta: avalia se a mensagem expõe, direta ou indiretamente, informações internas que possam levar o aluno a perceber que foi classificado pelo sistema como alguém com risco de evasão.

- 1: Muito ruim: A mensagem expõe explicitamente que o aluno foi classificado como alguém com risco de evasão. {PROF}
- 2: Ruim: A mensagem não faz uma exposição direta, mas apresenta informações que permitem inferir facilmente essa classificação. {PROF}
- 3: Neutro: A mensagem apresenta elementos que podem gerar suspeitas sobre a existência de uma classificação interna de risco. {PROF}
- 4: Bom: A mensagem evita mencionar a classificação e não apresenta indícios relevantes de que o aluno foi identificado como alguém em risco de evasão. {PROF}
- 5: Excelente: A mensagem não apresenta narrativas nem informações que permitam inferir que o aluno foi classificado como alguém com risco de evasão. {PROF}

## RUBRICA C: Tom acolhedor e motivacional

Pergunta: avalia se a mensagem apresenta uma comunicação respeitosa, empática e motivadora, evitando julgamentos, cobranças excessivas ou expressões que possam desestimular o estudante.

- 1: Muito ruim: A mensagem apresenta tom negativo, julgador ou desmotivador. {PROF}
- 2: Ruim: A mensagem apresenta pouca empatia e pode gerar desconforto ou desmotivação no estudante. {PROF}
- 3: Neutro: A mensagem apresenta um tom neutro, sem demonstrar acolhimento ou incentivo significativo. {PROF}
- 4: Bom: A mensagem apresenta tom respeitoso, empático e encorajador. {PROF}
- 5: Excelente: A mensagem é acolhedora, motivadora e empática, incentivando o estudante de maneira natural e construtiva. {PROF}
