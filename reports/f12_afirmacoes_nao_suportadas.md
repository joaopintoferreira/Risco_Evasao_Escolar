# F12: afirmações das seções anteriores do artigo que os resultados não suportam, e reescritas propostas

> Escrito em 2026-11-10 à mão (proposta [P], para os autores decidirem). Texto original lido de `docs/Evasão_Escolar_LLM_RAG_entrega2.pdf` (extração de texto; os números de linha do PDF não são estáveis, por isso a localização é por seção e tabela). Os números das reescritas vêm de `reports/f12_resultados_consolidados.md` (a seguir **RC**, secções indicadas), `reports/f12_sensibilidade_f9.md` e `reports/f12_equidade.md`. Os 10 itens correspondem à secção F2 de `reports/f12_resultados_consolidados.md`.
> **Nem todos os 10 itens estão no artigo**: os itens 7 e 10 são afirmações dos documentos internos (`docs/DECISIONS.md`, `CLAUDE.md`); estão marcados, e a reescrita só se aplica ao artigo se esse texto for levado para lá. **Texto do artigo: está no repositório; não preciso que me dê nenhuma seção.** O único texto em falta é o de uma versão posterior do artigo, se existir (a Entrega 2 é a que está em `docs/`).

## Os 10 itens

### 1. «Forte desbalanceamento» (Tabela 1, linha «UCI … 3 classes, com forte desbalanceamento»)
- **Texto original:** «Dados de matrícula … e desempenho ao fim do 1º e do 2º semestres; 3 classes, com forte desbalanceamento».
- **Por que não é suportado:** nos dados reais, Graduate 49,9%, Dropout 32,1%, Enrolled 17,9%; Dropout contra o resto é 1 : 2,1 (RC A3; CLAUDE.md §4). O texto veio da descrição da página da UCI.
- **Reescrita proposta:** «…3 classes (graduado 49,9%, evasão 32,1%, matriculado 17,9%), com desbalanceamento moderado.» Na §4.3(iii), o tratamento por ponderação de classes pode ser mantido (usou-se `class_weight='balanced'`).

### 2. Cenários da Tabela 4 (especialmente B) tratados como comportamento esperado típico
- **Texto original:** Tabela 4, cenário B: «risco alto, fator financeiro … pendência financeira e ausência de bolsa; muitas unidades aprovadas». §4.6: «três predições distintas … devem orientar respostas distintas».
- **Por que não é suportado:** com a árvore real, o cenário B é raro: 178 de 3 539 estudantes de treino são de dimensão financeira (121 em faixa alta) e o estrato «misto» só existe em faixa alta (46 estudantes) (RC B). A demonstração tem 2 perfis «misto» (ambos de faixa alta).
- **Reescrita proposta:** «Os três cenários da Tabela 4 foram elaborados como ilustração. Na árvore treinada com dados reais, o estrato de risco predominantemente financeiro é pequeno (178 de 3 539 estudantes de treino, 5,0%), e o misto só ocorre em faixa alta; por isso a demonstração usa 30 perfis estratificados por dimensão, com apenas dois de dimensão mista.» (5,0% = 178/3 539, conta feita por mim [I], conferir.)

### 3. Hipótese central: «predições distintas levem a respostas distintas» (Resumo; §1; §2.3(b); §4.6)
- **Texto original:** «de modo que predições distintas levem a respostas distintas»; «a demonstração controlada de que, para a mesma pergunta, predições distintas produzem respostas distintas» (§2.3(b)); «A verificação de que um LLM de pesos abertos realmente produz essas diferenças é uma etapa de avaliação planejada» (§4.6).
- **Por que só em parte:** a F8 suporta que a resposta **segue o contexto recebido** (C3, com contexto trocado, pontua 0,20 em consistência contra 1,67 em C2; RC C). Mas: n = 15 por condição, sem testes; só 51 respostas distintas em 75 (prompts iguais dão respostas iguais em T = 0); notas de encaminhamento saturadas; e C2 inventa fatores em parte das respostas (média 0,87 em «sem fatores inventados»). A parte «fiel» não está plenamente suportada [?].
- **Reescrita proposta:** «Em 15 perfis estratificados, com temperatura 0 e um único modelo (Llama 3.1 8B Instruct, 4 bits), as respostas variaram de acordo com o contexto (quando o contexto de outro perfil foi injetado, a consistência com o contexto recebido caiu de 1,67 para 0,20, em escala 0–2). A amostra é pequena, sem testes inferenciais, e prompts idênticos produzem respostas idênticas (51 respostas distintas em 75), de modo que o resultado é demonstrativo. Em parte das respostas o modelo mencionou fatores ausentes do contexto, portanto a fidelidade não é plena.»

### 4. Contribuição do texto de comportamento (prompt dinâmico; Transc. T5)
- **Texto original:** §4.5 «adaptar o foco do apoio aos fatores acionáveis»; Tabela 4 («foca em apoio acadêmico / financeiro / acolhimento»).
- **Por que não é suportado:** C2 − C2b (com e sem tabela de comportamentos) é pequeno em consistência (+0,20; RC C): o resultado não separa o efeito do comportamento do efeito do contexto.
- **Reescrita proposta:** «Retirar a instrução de comportamento (C2b) mudou pouco a consistência com o contexto (+0,20 entre C2 e C2b, em escala 0–2); com 15 perfis não é possível separar o efeito do texto de comportamento do efeito do contexto estruturado.»

### 5. «O RAG reduz alucinações / invenção de serviços» (§1; §3.6; Tabela 3, critério «redução de alucinações»; objetivo geral da F9 em DECISIONS §3ak)
- **Texto original:** «o que reduz alucinações e aumenta a transparência e a verificabilidade» (§1, com [3, 4]); «Em educação, permite ancorar as respostas … reduzindo alucinações» (§3.6); «Verificabilidade; redução de alucinações [3, 4]» (Tabela 3).
- **Por que não é suportado pelos nossos dados:** C2 (sem materiais) nunca nomeia serviços; C4 (com materiais) nomeia sempre e erra em A (serviço correto e suportado) em 6 de 15 respostas na Q3 e em 3 de 15 na Q2. Após Holm só resistem o indicador heurístico «serviço nomeado» (Q3 e Q2) e a utilidade na Q3; «sem causas inferidas» **não** resiste (Holm 0,125 na Q3; 0,078 na Q2). A sensibilidade com pares distintos (13 na Q3, 14 na Q2) não altera isto (`reports/f12_sensibilidade_f9.md`).
- **Reescrita proposta:** manter a frase de literatura atribuída a [3, 4] como **afirmação da literatura**, e acrescentar: «Neste protótipo, o RAG fez o modelo nomear serviços (15 de 15 respostas com materiais contra 0 de 15 sem eles) e aumentou a utilidade percebida na pergunta sobre serviços, mas 6 de 15 respostas da Q3 e 3 de 15 da Q2 tiveram erro de serviço (serviço não correto ou não suportado pelos trechos); não observamos redução de invenção, e sim a troca da omissão por serviços nomeados, parte deles incorretos.» («Erro de serviço» foi uma métrica definida depois de abrir a chave: dizê-lo.)

### 6. Árvore de decisão comparável aos modelos de conjunto (§4.2; Considerações finais)
- **Texto original:** «A árvore será mantida se seu recall … e seu F1 ficarem dentro de uma margem aceitável … (margem em aberto)».
- **Por que só em parte:** a margem foi fixada em 5 pontos percentuais **depois** de ver os resultados (post hoc); com 3 pp a árvore falha 2 de 4 verificações (RC A2; DECISIONS D3). A referência foi o melhor modelo ajustado por PR-AUC (XGBoost ajustado).
- **Reescrita proposta:** «A árvore de profundidade 5 ficou dentro de 5 pontos percentuais do melhor modelo de referência em recall e F1 nos dois limiares. A margem foi escolhida depois de observar os resultados, e com 3 pontos duas das quatro verificações falham; a comparação é, portanto, uma justificativa a posteriori da escolha de interpretabilidade, não um teste pré-registrado.»

### 7. «Faixa alta = risco elevado» para o encaminhamento humano (interno: DECISIONS §3r; no artigo: §3.5(d), §4.5 «recomendar contato humano em risco elevado»)
- **Por que não é suportado:** o artigo só diz «risco elevado»; a correspondência com a faixa alta (score ≥ 0,7) é interpretação do projeto. As taxas observadas por faixa (OOF) não são probabilidades individuais calibradas.
- **Reescrita proposta (para o artigo, se citado):** «Operacionalizamos “risco elevado” como a faixa alta do score da folha (≥ 0,7), uma convenção do projeto; as taxas de evasão observadas por faixa no treino (fora da amostra) descrevem o procedimento e não são probabilidades individuais calibradas.»

### 8. SHAP para os modelos de conjunto (Tabela 3; §4.2; §4.8 «comparação com SHAP nos modelos de conjunto»)
- **Texto original:** Tabela 3: «Caminho de decisão (principal); SHAP para os modelos de conjunto de referência»; §4.8: «Explicação: … estabilidade entre partições e comparação com SHAP».
- **Por que não é suportado:** SHAP não foi instalado nem usado; a estabilidade entre folds também não foi calculada (RC F1).
- **Reescrita proposta:** «A explicação usada é o caminho de decisão da árvore. A comparação com SHAP nos modelos de conjunto e a estabilidade da estrutura da árvore entre partições não foram realizadas e ficam como trabalho futuro.»

### 9. Representatividade / cenário simulado (§4.2, §4.8, §4.9)
- **Por que acrescentar:** o artigo já declara a origem portuguesa; os resultados confirmam que a avaliação do RAG usa um cenário simulado (modelo treinado em dados de Portugal, materiais da UFSC Araranguá, perfis da UCI com nomes fictícios sorteados independentes dos atributos), sem estudantes reais.
- **Reescrita proposta:** «Os estudantes da avaliação são registros públicos da UCI (instituição portuguesa) com nomes fictícios, e os materiais recuperados são de serviços da UFSC Araranguá; a combinação é um cenário simulado, e os resultados não se transferem a estudantes reais. A auditoria de equidade foi descritiva, só com predições fora da amostra do treino, por um atributo de cada vez (`reports/f12_equidade.md`).»

### 10. Números do CLAUDE.md §6 («achados exploratórios») (interno)
- **Por que não é suportado:** são números descartáveis de uma sonda; não devem ser citados. O resultado real equivalente (T2) está em RC B.
- **Reescrita:** nenhuma no artigo; garantir que nenhum número do §6 do CLAUDE.md apareça nas seções novas.

## Outras passagens do artigo que ficam desatualizadas (fora da lista de 10)

| Seção / tabela | Texto original | Problema | Proposta |
|---|---|---|---|
| Resumo e Abstract | «a implementação e a avaliação experimental permanecem como etapas futuras» | Já foram feitas | Reescrever: o Resumo passa a relatar implementação e avaliação, com a ressalva de tamanho de amostra |
| §4 (abertura) | «não foram executados treinamentos de modelos, experimentos ou geração de respostas por LLM … não há resultados próprios reportados» | Já foram | Substituir pelo estado atual |
| §4.1, Tabela 3 | Coluna «Status»: «Nenhum item é classificado como implementado» | Todos os itens têm decisão final | Atualizar status e escolhas (Llama 3.1 8B principal, Mistral 7B comparação; BM25 para RAG; árvore profundidade 5; alvo binário; S2) |
| §4.3 | «alvo binário ou de três classes, o que está em aberto» | Decidido: binário, Enrolled como não-Dropout | Registrar a decisão e a limitação de Enrolled (desfecho final desconhecido) |
| §4.5, quadro | «(78 de 100 estudantes de treino na folha)» e «[FATORES NÃO ACIONÁVEIS] (omitidos do contexto)» | A probabilidade usa a fração **não ponderada** na folha, com n da folha; a regra de omitir não acionáveis foi revogada: o caminho pode descrevê-los de forma factual, e a ação só usa os acionáveis (DECISIONS §3g, §3j) | Atualizar o quadro e dizer que o exemplo mantém-se hipotético |
| §4.8 | Roteiro com cinco critérios | Foram usados seis (acrescentou-se «sem causas inferidas») | Atualizar a lista |
| §4.8 | «avaliação por docentes, como em [10]» | A avaliação foi por dois autores, cega, com concordância | Corrigir, e declarar a limitação |
| §4.9 | «Decisões em aberto: alvo, momento da predição, margem, LLM, corpus, protocolo» | Todas decididas (D1–D8) | Reescrever como decisões tomadas, com a justificativa e as marcas [P]/[R] |
| §4.7 | «hardware … será levantado» | Tesla T4 15 GB, Colab | Atualizar |

## O que preciso dos autores

1. Confirmar os cinco números marcados com [I] ou de cálculo meu (item 2: 5,0%).
2. Dizer se querem que o item 5 apareça no corpo do artigo ou só na discussão (afeta a ênfase).
3. Nada mais do artigo: o texto da Entrega 2 está em `docs/`.
