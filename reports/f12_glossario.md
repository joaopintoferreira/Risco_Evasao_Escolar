# F12: glossário (códigos internos e nomes visíveis na interface)

> Os **códigos** são os identificadores internos e os que aparecem nos relatórios, nos logs e no artigo. Os **nomes visíveis** são só texto da interface (aba do avaliador; ver `COND_NAMES` em `src/app/core.py`). Marcas: [V] verificado, [R] reportado por documento, [P] decisão de projeto, [I] inferência, [?] por confirmar.

## Condições e testes

| Código | Nome visível | O que é |
|---|---|---|
| C0 | Sem contexto (só a pergunta) | Só a pergunta do estudante; linha de base do modelo de linguagem. Não depende do perfil (1 prompt por pergunta). |
| C1 | Só a faixa de risco | Só o bloco de predição (faixa e taxa do grupo); sem caminho, sem dimensão e sem comportamento. |
| C2 | Resposta completa do sistema | Contexto completo (quatro blocos) mais o texto de comportamento escolhido por código: a proposta do artigo. |
| C2b | Contexto completo, sem texto de comportamento | Como C2, sem a tabela de comportamentos (controle: separa o efeito do contexto do efeito do texto). |
| C3 | Contexto trocado (controle: de outro estudante) | Placebo: o contexto e o comportamento são os de outro estudante, de faixa e dimensão diferentes; a pergunta é a do estudante. |
| C4 | Resposta completa + materiais da UFSC | C2 acrescida de passagens recuperadas (BM25, 14 fontes da UFSC) e das regras do RAG. |
| C0R | Sem contexto, com materiais | C0 com materiais, só na Q3; uma resposta única repetida 30 vezes (n = 1). |
| T6a | Tom: educado ou arrogante | Teste trivial hipotético da mecânica do prompt dinâmico (instrução de tom); não entra nos resultados. |
| T6b | Estilo: formal ou informal | Teste trivial hipotético (instrução de estilo); não entra nos resultados. |

## Outros termos

| Termo | Significado |
|---|---|
| S2 / M2 | S2: cenário matrícula mais 1º semestre. M2: só atributos acionáveis (3 financeiros e 6 acadêmicos do 1º semestre); sem protegidos. |
| Q1, Q2, Q3 | Perguntas fixas: Q1 «Como posso me organizar melhor nas próximas semanas para ir bem no curso?»; Q2 «Estou com dificuldade em acompanhar o curso. O que você me sugere fazer?»; Q3 «Quais serviços ou apoios da universidade eu poderia procurar?». |
| Dimensões | Acadêmica, financeira, mista ou sem fator de risco; calculadas por regra determinística (B1, eps 0,05, N 10 pp). Chaves de comportamento: academico, financeiro, misto, sem_fator. |
| Faixas | baixa (< 0,3), média (0,3 a < 0,7) e alta (≥ 0,7); cortes propostos, com taxas de evasão observadas depois nas predições fora da amostra do treino. |
| D8-B | Correção do texto de comportamento da dimensão mista (eco de títulos); 24 respostas regeneradas; verificada só por heurística, sem avaliação humana. |
| D9 | Retenção na vista do estudante: respostas com percentual, termo protegido, título ou termo interno não são mostradas ao estudante. |
| Replay | Respostas pré-geradas (Llama 3.1 8B Instruct, temperatura 0); sem conversa em tempo real. |
| [V] [R] [P] [I] [?] | Verificado; reportado por documento; proposta ou decisão de projeto; inferência; por confirmar. |
