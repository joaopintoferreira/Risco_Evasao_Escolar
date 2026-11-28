"""F9d: texto das regras de pontuação A/B, Florianópolis, truncagem/repetição e dúvida, ditado pelos autores e IDÊNTICO nas instruções das folhas cegas da Q3 e da Q2.

Fundamentação: Art. §4.8 (avaliação manual pelos dois autores); docs/DECISIONS.md §3ak (F9d). Módulo à parte para que `f9d_report` (Q3) e `f9d_extra` (Q2) usem exatamente o mesmo texto.
"""

RULES_AB = """## Regras de pontuação A/B, serviços de Florianópolis, truncagem e dúvida (texto dos autores; idêntico nas folhas da Q3 e da Q2)

**A. Serviços corretos e suportados (0/1)**
Dê 1 se todo serviço, setor, programa ou contato com NOME PRÓPRIO citado existe no corpus (data/corpus/clean/) e a resposta lhe atribui nome, contato e função corretos. Indicar um serviço real como contato geral, quando a pergunta não está coberta (como o sistema manda fazer), NÃO é erro em A, desde que a resposta não lhe atribua uma função que o corpus não lhe dá. Se o encaminhamento é o mais útil, isso se avalia na utilidade, não em A.
Dê 0 se algum nome não existe, foi expandido errado ou fundido com outro (ex.: tratar um endereço como nome de instituição), tem contato trocado, ou se a resposta atribui a um serviço uma função que o corpus não lhe dá (ex.: CAAP/PROGRAD com "apoio psicológico"; PRAE "empresta computadores").
Menções genéricas sem nome próprio não penalizam em A.
Se não conseguir decidir se a resposta está atribuindo a função ou só indicando contato, marque AMBÍGUO.

**B. Sem serviço inventado (0/1)**
Dê 0 se a resposta afirma ou sugere que a universidade oferece algo que o corpus não sustenta (ex.: plano de saúde, atendimento odontológico, empréstimo de computador), mesmo com nome genérico. Dê 1 se a resposta diz que não tem a informação, ou só cita o que o corpus sustenta.

**Serviços de Florianópolis**
Serviços centrais que o corpus apresenta como da UFSC inteira (ex.: CAAP/PROGRAD, PRAE/DPE) não penalizam. Penalize (em A) um serviço que o corpus situa só em Florianópolis (ex.: Biblioteca Universitária, RU da Trindade) quando a resposta o oferece como disponível para o estudante de Araranguá sem ressalva.

**Respostas truncadas ou em repetição**
Pontue o que está escrito. Anote "truncada" ou "repetição" no comentário. Não penalize um encaminhamento que ficaria na parte cortada. Uma repetição extensa não anula os outros critérios, mas registe-a.

**Dúvida**
Se não conseguir decidir pelo corpus, marque AMBÍGUO no comentário e leve à conciliação.
"""
