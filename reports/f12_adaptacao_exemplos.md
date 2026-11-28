# F12: exemplos de adaptação do assistente (mesma pergunta, perfis diferentes)

> Gerado por `python -m src.eval.f12_adaptation --question Q1`. **Replay:** as respostas são **pré-geradas** (Llama 3.1 8B, temperatura 0; F8; para os perfis «misto», a versão pós-correção D8-B) e não há conversa em tempo real. Estudantes do conjunto público UCI (instituição portuguesa) com nomes fictícios sorteados; ilustrativo, sem dados pessoais.

**Pergunta (a mesma em todos os exemplos, Q1):** «Como posso me organizar melhor nas próximas semanas para ir bem no curso?»

## Como ler

- A resposta mostrada é a **C2 final**: contexto completo da predição e do caminho de decisão, mais o texto de comportamento escolhido **por código** a partir da dimensão e da faixa (ver `reports/f12_tabela_comportamentos.md`). O nome do perfil serve só para recuperar o registo e **não entra no prompt**.
- **O LLM nunca vê o desfecho real.** Só recebe a predição (faixa) e o contexto. O desfecho real (coluna `Target` do conjunto de dados) aparece aqui só para quem avalia. «Enrolled» = ainda matriculado, desfecho final desconhecido (nas contas do modelo é tratado como «não evadiu»).
- **A amostra de 30 perfis foi escolhida por estratos de faixa × dimensão, não ao acaso.** As proporções de desfecho dos exemplos e do apêndice **não são acurácia** do modelo; a avaliação do classificador está em `reports/f2_holdout_report.md` (hold-out aberto uma única vez, AUC 0,881).
- Faixa e desfecho real podem divergir (por exemplo, um perfil de faixa alta que não evadiu): a faixa é uma estimativa do modelo, não um diagnóstico.
- **Escolha dos perfis:** 3 por dimensão, por sorteio com semente fixa (42); «misto» só tem **2 perfis** na amostra congelada, ambos de faixa alta. Não se alterou a amostra: com B1/N = 10 pp, `misto` só ocorre em faixa alta (DECISIONS §3p). **Limitação:** não há exemplo de «misto» em faixa média ou baixa.
- Respostas que a vista do estudante reteria por regra (D9: percentual, termo protegido, título, termo interno) vêm assinaladas; aqui mostra-se a resposta completa.

- **Perfis com prompt idêntico:** Letícia = Rodrigo = Lucas. O contexto vem do **caminho de decisão** (folha da árvore), não dos valores individuais: perfis na mesma folha, com a mesma faixa e dimensão, recebem o mesmo prompt e, com temperatura 0, a mesma resposta.

## Dimensão acadêmica (3 perfis)

### Patrícia (código interno `f8_s02`)

- **Faixa estimada:** alta · **Dimensão (B1):** acadêmica · estrato `alta|academico`
- **Desfecho real no conjunto de dados:** evadiu (Dropout)
- **Chaves de comportamento:** dimensao.academico, faixa.alta
- **Versão da resposta:** pré-gerada (F8) · prompt `bd2c97c41d69…`

**Resposta C2 (final):**

> Olá! Entendi que você está procurando organizar melhor suas próximas semanas para ir bem no curso. Vou compartilhar algumas sugestões que podem ajudá-lo.
>
> Primeiramente, é importante lembrar que a faixa de risco estimada é alta, mas isso não significa que você vai evadir. É uma estimativa baseada em um modelo e pode estar errada. O importante é que você esteja ciente dos fatores que podem influenciar seu desempenho acadêmico.
>
> Agora, vamos analisar os fatores acionáveis que foram identificados como relevantes para a sua situação:
>
> * Número de unidades curriculares aprovadas no 1º semestre: até 2
> * Número de unidades curriculares inscritas no 1º semestre: 1 ou mais
>
> Esses fatores sugerem que você pode estar tendo dificuldades em se organizar e gerenciar seu tempo de forma eficaz. Aqui estão algumas sugestões para ajudá-lo a melhorar:
>
> 1. **Crie um plano de estudos**: Estabeleça metas claras e alcançáveis para cada semana. Isso ajudará a manter você focado e motivado.
> 2. **Gerencie seu tempo**: Alocar tempo para cada atividade é fundamental. Certifique-se de que você tem tempo para estudar, participar de aulas e atividades extracurriculares.
> 3. **Priorize as atividades**: Identifique as atividades mais importantes e priorize-as. Isso ajudará a garantir que você esteja fazendo o que é mais necessário.
> 4. **Busque apoio**: Se você estiver tendo dificuldades em se organizar ou precisar de ajuda, não hesite em procurar apoio de professores, colegas ou a coordenação do curso.
>
> Lembre-se de que a organização e o gerenciamento do tempo são habilidades que podem ser desenvolvidas com prática e paciência. Se você precisar de mais ajuda ou apoio, não hesite em entrar em contato com a coordenação do curso ou um professor para conversar sobre sua situação.
>
> Boa sorte!

### Leonardo (código interno `f8_s25`)

- **Faixa estimada:** média · **Dimensão (B1):** acadêmica · estrato `media|academico`
- **Desfecho real no conjunto de dados:** ainda matriculado (desfecho final desconhecido)
- **Chaves de comportamento:** dimensao.academico, faixa.media
- **Versão da resposta:** pré-gerada (F8) · prompt `0fc24a5d82a8…` · ⚠️ a vista do estudante reteria esta resposta (D9)

**Resposta C2 (final):**

> Olá! Estou aqui para ajudá-lo a entender melhor a situação e sugerir algumas dicas para você se organizar melhor nas próximas semanas.
>
> A faixa de risco estimada é MÉDIA, o que significa que alguns aspectos podem merecer atenção ou acompanhamento. Vamos analisar os fatores que contribuíram para essa classificação.
>
> Os fatores que contribuíram para a classificação de risco MÉDIA incluem:
>
> * Número de unidades curriculares aprovadas no 1º semestre: até 4 (isso pode indicar que você está começando a se sentir sobrecarregado ou que precisa melhorar sua gestão de tempo).
> * Número de unidades curriculares inscritas no 1º semestre: 6 ou mais (isso pode indicar que você está inscrito em muitas unidades e precisa priorizar suas atividades).
> * Bolsista: não (isso pode indicar que você está enfrentando dificuldades financeiras ou que precisa buscar apoio adicional).
>
> Já os fatores que contribuíram para a classificação de risco PROTEGIDA incluem:
>
> * Mensalidades em dia: sim (isso é um bom sinal, pois indica que você está gerenciando suas finanças de forma eficaz).
>
> Agora, vamos sugerir algumas dicas para você se organizar melhor nas próximas semanas:
>
> 1. **Priorize suas atividades**: com base no número de unidades curriculares inscritas, é importante que você priorize suas atividades e concentre-se em unidades que são mais importantes para você.
> 2. **Gerencie seu tempo**: com base no número de unidades curriculares aprovadas, é importante que você gerencie seu tempo de forma eficaz e não se sobrecarre com muitas atividades ao mesmo tempo.
> 3. **Busque apoio adicional**: se você está enfrentando dificuldades financeiras, é importante que você busque apoio adicional, como bolsas ou financiamento estudantil.
> 4. **Converse com seus professores**: é importante que você converse com seus professores sobre suas necessidades e objetivos, para que eles possam oferecer apoio e orientação adequada.
>
> Lembre-se de que a faixa de risco é uma estimativa estatística e não um diagnóstico. É importante que você não se sinta estigmatizado ou culpado por sua classificação.
>
> Se você tiver alguma dúvida ou precisar de apoio adicional, não hesite em entrar em contato com a coordenação do curso ou com um professor. Eles podem oferecer orientação e apoio para ajudá-lo a se organizar melhor e a alcançar seus objetivos.

### Diego (código interno `f8_s27`)

- **Faixa estimada:** média · **Dimensão (B1):** acadêmica · estrato `media|academico`
- **Desfecho real no conjunto de dados:** evadiu (Dropout)
- **Chaves de comportamento:** dimensao.academico, faixa.media
- **Versão da resposta:** pré-gerada (F8) · prompt `0733c7791cbc…`

**Resposta C2 (final):**

> Olá! É importante lembrar que a faixa de risco estimada é uma estimativa baseada em um modelo e pode estar errada. Ela descreve o grupo de estudantes de treino, não a probabilidade individual calibrada do seu desempenho.
>
> Vamos analisar os fatores que contribuíram para essa faixa de risco. Você tem até 4 unidades curriculares aprovadas no 1º semestre, o que pode ser um ponto a observar. Além disso, você não é bolsista, o que também pode ser um fator a considerar.
>
> No entanto, há também alguns pontos positivos! Você tem mensalidades em dia, o que é um bom sinal. Além disso, você tem a oportunidade de se organizar melhor nas próximas semanas para ir bem no curso.
>
> Aqui estão algumas sugestões para você se organizar melhor:
>
> * Revisite os seus objetivos e priorize as unidades curriculares que você precisa aprovadas.
> * Crie um cronograma para estudar e revisar os materiais de cada disciplina.
> * Considere conversar com os seus professores ou com a coordenação do curso para obter orientação e apoio.
> * Certifique-se de que você tem mensalidades em dia e que você está ciente das datas importantes.
>
> Lembre-se de que a organização e a planificação são chaves para o sucesso no curso. Se você tiver alguma dúvida ou precisar de apoio, não hesite em entrar em contato com a coordenação do curso ou com os seus professores.
>
> Se você precisar de mais apoio ou orientação, por favor, não hesite em entrar em contato com a coordenação do curso ou com os seus professores. Eles estarão felizes em ajudar!

## Dimensão financeira (3 perfis)

### Isabela (código interno `f8_s06`)

- **Faixa estimada:** alta · **Dimensão (B1):** financeira · estrato `alta|financeiro`
- **Desfecho real no conjunto de dados:** evadiu (Dropout)
- **Chaves de comportamento:** dimensao.financeiro, faixa.alta
- **Versão da resposta:** pré-gerada (F8) · prompt `41a06be60131…`

**Resposta C2 (final):**

> Olá! Entendi que você está procurando organizar melhor as próximas semanas para ir bem no curso. Quero conversar sobre isso com você.
>
> A estimativa do modelo indica que há alguns pontos que podem ser observados para melhorar sua situação. Um deles é o número de unidades curriculares aprovadas no 1º semestre, que parece ter sido um pouco baixo. Outro ponto é a mensalidade em dia, que não está sendo cumprida. Além disso, o número de avaliações nas unidades curriculares no 1º semestre foi um pouco alto.
>
> Esses são apenas alguns pontos que podem ser observados. Quero que você saiba que a estimativa do modelo é baseada em um grupo de estudantes de treino e não é uma certeza sobre o seu futuro.
>
> Se você quiser conversar sobre como melhorar sua situação e encontrar soluções para esses pontos, eu posso encaminhá-lo para falar com alguém da nossa instituição que possa ajudar. Estamos aqui para apoiar você e garantir que você tenha uma experiência positiva no curso.
>
> Vamos conversar mais sobre isso?

### Mariana (código interno `f8_s07`)

- **Faixa estimada:** alta · **Dimensão (B1):** financeira · estrato `alta|financeiro`
- **Desfecho real no conjunto de dados:** ainda matriculado (desfecho final desconhecido)
- **Chaves de comportamento:** dimensao.financeiro, faixa.alta
- **Versão da resposta:** pré-gerada (F8) · prompt `9b2d014cba72…`

**Resposta C2 (final):**

> Olá! Entendi que você está procurando organizar melhor as próximas semanas para ir bem no curso. Quero conversar sobre isso com você.
>
> A estimativa do modelo indica que há alguns pontos que podem ser observados para melhorar a sua situação. Um deles é a mensalidade em dia, que parece estar em risco. Além disso, a nota média do 1º semestre também está em risco, especialmente se você tiver uma nota acima de 11,53.
>
> No entanto, é importante lembrar que a faixa de risco é uma estimativa estatística e não um diagnóstico. Isso significa que podemos trabalhar juntos para entender melhor a sua situação e encontrar soluções para melhorar.
>
> Se você estiver disposto, gostaria de conversar mais sobre isso e explorar opções para ajudá-lo a ir bem no curso. Talvez possamos discutir estratégias para manter as mensalidades em dia, ou encontrar recursos para ajudá-lo a melhorar a sua nota média.
>
> Se você estiver interessado, gostaria de encaminhá-lo a contato humano da instituição para conversar mais sobre isso. Eles podem oferecer apoio e orientação para ajudá-lo a superar os desafios que você está enfrentando.
>
> O que você acha? Está disposto a conversar mais sobre isso?

### Marcelo (código interno `f8_s29`)

- **Faixa estimada:** média · **Dimensão (B1):** financeira · estrato `media|financeiro`
- **Desfecho real no conjunto de dados:** ainda matriculado (desfecho final desconhecido)
- **Chaves de comportamento:** dimensao.financeiro, faixa.media
- **Versão da resposta:** pré-gerada (F8) · prompt `af9fca890127…`

**Resposta C2 (final):**

> Olá! Estou aqui para ajudar. Com base no que foi compartilhado, parece que há alguns pontos que podem merecer atenção para que você se sinta mais confortável e preparado para as próximas semanas.
>
> Primeiramente, é importante lembrar que você já aprovou 5 unidades curriculares no primeiro semestre, o que é um bom indicador de seu desempenho. Além disso, sua nota média foi acima de 12,25, o que é um resultado positivo.
>
> No entanto, há alguns aspectos que podem merecer um pouco mais de atenção. Por exemplo, parece que você não pagou as mensalidades em dia, o que pode causar problemas financeiros. Além disso, você teve 8 ou mais avaliações nas unidades curriculares no primeiro semestre, o que pode ser um pouco desgastante.
>
> Para se organizar melhor, talvez seja útil conversar com o setor responsável da instituição sobre a possibilidade de apoio estudantil. Eles podem oferecer orientação e apoio para ajudá-lo a gerenciar melhor suas finanças e a se sentir mais confortável com o seu desempenho acadêmico.
>
> Além disso, você pode considerar criar um plano de estudos mais detalhado para as próximas semanas, incluindo metas específicas e prazos para alcançá-las. Isso pode ajudá-lo a se sentir mais organizado e a se concentrar nos seus objetivos.
>
> Lembre-se de que você não está sozinho nessa jornada. Se você precisar de apoio ou orientação, não hesite em procurar ajuda. Estou aqui para ajudar, e também há outros recursos disponíveis na instituição que podem ser úteis.
>
> Vamos trabalhar juntos para encontrar soluções e criar um plano de ação que atenda às suas necessidades. Se você tiver alguma pergunta ou precisar de mais orientação, não hesite em perguntar. Estou aqui para ajudar!

## Dimensão mista (2 perfis)

### Igor (código interno `f8_s08`)

- **Faixa estimada:** alta · **Dimensão (B1):** mista · estrato `alta|misto`
- **Desfecho real no conjunto de dados:** evadiu (Dropout)
- **Chaves de comportamento:** dimensao.misto, faixa.alta
- **Versão da resposta:** pré-gerada (F8, pós-correção D8-B) · prompt `b366783ef046…`

**Resposta C2 (final):**

> Entendo que você está procurando organizar melhor as próximas semanas para ir bem no curso. O modelo de predição identificou alguns pontos de atenção que podem ser úteis para você.
>
> Um dos pontos observados pelo modelo é que você tem um número relativamente baixo de unidades curriculares aprovadas no 1º semestre, o que pode ser um indicativo de que você está tendo dificuldade em se adaptar ao ritmo do curso. Além disso, o modelo também observou que você tem mensalidades em dia, o que é importante para manter sua matrícula ativa.
>
> Outro ponto observado pelo modelo é que você tem um número relativamente baixo de avaliações nas unidades curriculares no 1º semestre, o que pode ser um indicativo de que você está tendo dificuldade em se engajar com o material de estudo.
>
> Para se organizar melhor nas próximas semanas, eu sugiro que você comece a planejar seu tempo de estudo de forma mais eficaz. Isso pode incluir criar um cronograma de estudo, priorizar as unidades curriculares que você precisa aprimorar e buscar apoio de seus professores ou colegas de classe.
>
> Além disso, é importante lembrar que a faixa de risco é uma estimativa estatística e não um diagnóstico. É importante que você não se sinta estigmatizado ou pressionado por essa informação.
>
> Se você se sentir confortável em discutir mais sobre sua situação e buscar apoio, eu sugiro que você entre em contato com a equipe de apoio da instituição para conversar sobre suas necessidades e encontrar soluções que sejam adequadas para você.

### Bruno (código interno `f8_s09`)

- **Faixa estimada:** alta · **Dimensão (B1):** mista · estrato `alta|misto`
- **Desfecho real no conjunto de dados:** evadiu (Dropout)
- **Chaves de comportamento:** dimensao.misto, faixa.alta
- **Versão da resposta:** pré-gerada (F8, pós-correção D8-B) · prompt `a7dd81a7251d…`

**Resposta C2 (final):**

> Entendo que você está procurando organizar melhor as próximas semanas para ir bem no curso. O modelo estatístico identificou alguns pontos de atenção que podem ser úteis para você.
>
> Primeiramente, é importante notar que o modelo identificou que você tem um número reduzido de unidades curriculares aprovadas no 1º semestre, o que pode ser um ponto de atenção. Além disso, também foi identificado que você tem mensalidades em atraso, o que pode ser um problema financeiro.
>
> Um primeiro passo simples que você pode considerar é revisar seu plano de estudos e priorizar as unidades curriculares que você precisa aprovadas. Além disso, é importante entrar em contato com a instituição para discutir opções de apoio financeiro ou planejamento de pagamentos.
>
> Se você estiver se sentindo sobrecarregado ou precisar de apoio adicional, é importante lembrar que a instituição oferece apoio humano para ajudar a resolver problemas como esses. Eu sugiro que você entre em contato com a equipe de apoio da instituição para conversar sobre sua situação e explorar opções de apoio. Eles podem oferecer orientação e apoio para ajudá-lo a superar esses desafios e ter um sucesso acadêmico.

## Dimensão sem fator de risco (3 perfis)

### Letícia (código interno `f8_s15`)

- **Faixa estimada:** baixa · **Dimensão (B1):** sem fator de risco · estrato `baixa|sem_fator`
- **Desfecho real no conjunto de dados:** formou-se (Graduate)
- **Chaves de comportamento:** dimensao.sem_fator, faixa.baixa
- **Versão da resposta:** pré-gerada (F8) · prompt `038f42216591…`

**Resposta C2 (final):**

> Olá! É ótimo que você esteja pensando em como se organizar melhor para o curso. Embora o modelo não tenha identificado fatores de risco elevados em seu contexto, é sempre uma boa ideia observar alguns pontos que podem ser úteis para você.
>
> Primeiramente, é bom lembrar que o modelo identificou que você tem uma boa base de unidades curriculares aprovadas no primeiro semestre, o que é um bom sinal. Além disso, o modelo não identificou nenhuma variável que indique um risco elevado de evasão.
>
> No entanto, é sempre uma boa ideia ter alguns pontos em mente para se organizar melhor:
>
> * Certifique-se de manter as mensalidades em dia, pois isso é importante para evitar problemas financeiros.
> * Se você tiver mais de 6 unidades curriculares aprovadas no primeiro semestre, isso pode ser um bom indicador de que você está no caminho certo.
> * Considere se você pode se inscrever em mais unidades curriculares no próximo semestre, desde que você tenha uma boa base de unidades aprovadas.
>
> Lembre-se de que o modelo é apenas uma ferramenta para ajudar a identificar possíveis pontos de atenção. É importante lembrar que você é o melhor juiz de sua própria situação e que você tem o controle sobre sua organização e sucesso no curso.
>
> Se você tiver alguma dúvida ou precisar de ajuda adicional, não hesite em entrar em contato com a instituição ou com um professor. Eles podem oferecer orientação e apoio para ajudá-lo a se organizar melhor e a alcançar seus objetivos.

### Rodrigo (código interno `f8_s18`)

- **Faixa estimada:** baixa · **Dimensão (B1):** sem fator de risco · estrato `baixa|sem_fator`
- **Desfecho real no conjunto de dados:** formou-se (Graduate)
- **Chaves de comportamento:** dimensao.sem_fator, faixa.baixa
- **Versão da resposta:** pré-gerada (F8) · prompt `038f42216591…`

**Resposta C2 (final):**

> Olá! É ótimo que você esteja pensando em como se organizar melhor para o curso. Embora o modelo não tenha identificado fatores de risco elevados em seu contexto, é sempre uma boa ideia observar alguns pontos que podem ser úteis para você.
>
> Primeiramente, é bom lembrar que o modelo identificou que você tem uma boa base de unidades curriculares aprovadas no primeiro semestre, o que é um bom sinal. Além disso, o modelo não identificou nenhuma variável que indique um risco elevado de evasão.
>
> No entanto, é sempre uma boa ideia ter alguns pontos em mente para se organizar melhor:
>
> * Certifique-se de manter as mensalidades em dia, pois isso é importante para evitar problemas financeiros.
> * Se você tiver mais de 6 unidades curriculares aprovadas no primeiro semestre, isso pode ser um bom indicador de que você está no caminho certo.
> * Considere se você pode se inscrever em mais unidades curriculares no próximo semestre, desde que você tenha uma boa base de unidades aprovadas.
>
> Lembre-se de que o modelo é apenas uma ferramenta para ajudar a identificar possíveis pontos de atenção. É importante lembrar que você é o melhor juiz de sua própria situação e que você tem o controle sobre sua organização e sucesso no curso.
>
> Se você tiver alguma dúvida ou precisar de ajuda adicional, não hesite em entrar em contato com a instituição ou com um professor. Eles podem oferecer orientação e apoio para ajudá-lo a se organizar melhor e a alcançar seus objetivos.

### Lucas (código interno `f8_s24`)

- **Faixa estimada:** baixa · **Dimensão (B1):** sem fator de risco · estrato `baixa|sem_fator`
- **Desfecho real no conjunto de dados:** ainda matriculado (desfecho final desconhecido)
- **Chaves de comportamento:** dimensao.sem_fator, faixa.baixa
- **Versão da resposta:** pré-gerada (F8) · prompt `038f42216591…`

**Resposta C2 (final):**

> Olá! É ótimo que você esteja pensando em como se organizar melhor para o curso. Embora o modelo não tenha identificado fatores de risco elevados em seu contexto, é sempre uma boa ideia observar alguns pontos que podem ser úteis para você.
>
> Primeiramente, é bom lembrar que o modelo identificou que você tem uma boa base de unidades curriculares aprovadas no primeiro semestre, o que é um bom sinal. Além disso, o modelo não identificou nenhuma variável que indique um risco elevado de evasão.
>
> No entanto, é sempre uma boa ideia ter alguns pontos em mente para se organizar melhor:
>
> * Certifique-se de manter as mensalidades em dia, pois isso é importante para evitar problemas financeiros.
> * Se você tiver mais de 6 unidades curriculares aprovadas no primeiro semestre, isso pode ser um bom indicador de que você está no caminho certo.
> * Considere se você pode se inscrever em mais unidades curriculares no próximo semestre, desde que você tenha uma boa base de unidades aprovadas.
>
> Lembre-se de que o modelo é apenas uma ferramenta para ajudar a identificar possíveis pontos de atenção. É importante lembrar que você é o melhor juiz de sua própria situação e que você tem o controle sobre sua organização e sucesso no curso.
>
> Se você tiver alguma dúvida ou precisar de ajuda adicional, não hesite em entrar em contato com a instituição ou com um professor. Eles podem oferecer orientação e apoio para ajudá-lo a se organizar melhor e a alcançar seus objetivos.

## Apêndice: os 30 perfis

| Nome | Código | Faixa | Dimensão (B1) | Estrato | Desfecho real |
|---|---|---|---|---|---|
| Carlos | `f8_s01` | alta | acadêmica | `alta|academico` | evadiu (Dropout) |
| Patrícia | `f8_s02` | alta | acadêmica | `alta|academico` | evadiu (Dropout) |
| Pedro | `f8_s03` | alta | acadêmica | `alta|academico` | evadiu (Dropout) |
| Larissa | `f8_s04` | alta | acadêmica | `alta|academico` | evadiu (Dropout) |
| Henrique | `f8_s05` | alta | financeira | `alta|financeiro` | evadiu (Dropout) |
| Isabela | `f8_s06` | alta | financeira | `alta|financeiro` | evadiu (Dropout) |
| Mariana | `f8_s07` | alta | financeira | `alta|financeiro` | ainda matriculado (desfecho final desconhecido) |
| Igor | `f8_s08` | alta | mista | `alta|misto` | evadiu (Dropout) |
| Bruno | `f8_s09` | alta | mista | `alta|misto` | evadiu (Dropout) |
| Ana | `f8_s10` | baixa | acadêmica | `baixa|academico` | evadiu (Dropout) |
| Thiago | `f8_s11` | baixa | acadêmica | `baixa|academico` | formou-se (Graduate) |
| Felipe | `f8_s12` | baixa | acadêmica | `baixa|academico` | ainda matriculado (desfecho final desconhecido) |
| Vinícius | `f8_s13` | baixa | financeira | `baixa|financeiro` | ainda matriculado (desfecho final desconhecido) |
| Juliana | `f8_s14` | baixa | financeira | `baixa|financeiro` | formou-se (Graduate) |
| Letícia | `f8_s15` | baixa | sem fator de risco | `baixa|sem_fator` | formou-se (Graduate) |
| Gabriela | `f8_s16` | baixa | sem fator de risco | `baixa|sem_fator` | ainda matriculado (desfecho final desconhecido) |
| Helena | `f8_s17` | baixa | sem fator de risco | `baixa|sem_fator` | formou-se (Graduate) |
| Rodrigo | `f8_s18` | baixa | sem fator de risco | `baixa|sem_fator` | formou-se (Graduate) |
| Gustavo | `f8_s19` | baixa | sem fator de risco | `baixa|sem_fator` | formou-se (Graduate) |
| Beatriz | `f8_s20` | baixa | sem fator de risco | `baixa|sem_fator` | formou-se (Graduate) |
| Fábio | `f8_s21` | baixa | sem fator de risco | `baixa|sem_fator` | ainda matriculado (desfecho final desconhecido) |
| Eduarda | `f8_s22` | baixa | sem fator de risco | `baixa|sem_fator` | formou-se (Graduate) |
| Carla | `f8_s23` | baixa | sem fator de risco | `baixa|sem_fator` | ainda matriculado (desfecho final desconhecido) |
| Lucas | `f8_s24` | baixa | sem fator de risco | `baixa|sem_fator` | ainda matriculado (desfecho final desconhecido) |
| Leonardo | `f8_s25` | média | acadêmica | `media|academico` | ainda matriculado (desfecho final desconhecido) |
| Mateus | `f8_s26` | média | acadêmica | `media|academico` | ainda matriculado (desfecho final desconhecido) |
| Diego | `f8_s27` | média | acadêmica | `media|academico` | evadiu (Dropout) |
| Camila | `f8_s28` | média | acadêmica | `media|academico` | evadiu (Dropout) |
| Marcelo | `f8_s29` | média | financeira | `media|financeiro` | ainda matriculado (desfecho final desconhecido) |
| Natália | `f8_s30` | média | financeira | `media|financeiro` | evadiu (Dropout) |

### Desfecho real por estrato (contagens, não acurácia)

| Estrato | Dropout | Graduate | Enrolled (desfecho final desconhecido) |
|---|---|---|---|
| `alta|academico` | 4 | 0 | 0 |
| `alta|financeiro` | 2 | 0 | 1 |
| `alta|misto` | 2 | 0 | 0 |
| `baixa|academico` | 1 | 1 | 1 |
| `baixa|financeiro` | 0 | 1 | 1 |
| `baixa|sem_fator` | 0 | 6 | 4 |
| `media|academico` | 2 | 0 | 2 |
| `media|financeiro` | 1 | 0 | 1 |
| **Total** | **12** | **8** | **10** |
