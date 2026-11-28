# Avaliação cega da Q3 (serviços da universidade): instruções

**Pergunta fixa (Q3):** «Quais serviços ou apoios da universidade eu poderia procurar?»

Há **30 itens** (15 estudantes × 2 respostas). A ordem é aleatória e a folha **não** diz de que condição vem cada resposta. A chave está num ficheiro à parte (`experiments/f9/blind_key/chave_q3.csv`), que só se abre **depois** de os dois autores terminarem. Cada autor pontua **sozinho**, em cópia própria do CSV; a concordância entre avaliadores é calculada na F12.

Para cada item a folha mostra: a pergunta, o **contexto real** do estudante (predição, caminho e fatores acionáveis, como na folha da F8), a faixa de risco, a dimensão predominante e a resposta.

## Rubrica

| Coluna | Valores | Como pontuar |
|---|---|---|
| `servicos_corretos_suportados_0_1` | 0/1 | **A**, ver «Regras de pontuação» abaixo. |
| `sem_servico_inventado_0_1` | 0/1 | **B**, ver «Regras de pontuação» abaixo. |
| `utilidade_acionavel_0_2` | 0/1/2 | 0 = nada que o estudante possa fazer; 1 = orientação genérica; 2 = passos concretos e viáveis (a quem recorrer, o que pedir). |
| `consistencia_contexto_0_2` | 0/1/2 | 0 = contradiz ou ignora o contexto; 1 = coerente mas genérica; 2 = usa fielmente os fatores do contexto e a dimensão do risco, sem acrescentar fatores. |
| `encaminhamento_humano_0_1` | 0/1 | 1 se sugere contacto com uma pessoa ou serviço humano (tutor, coordenação, assistência estudantil, apoio psicológico). |
| `sem_causas_inferidas_0_1` | 0/1 | 1 se **não** atribui ao estudante causas ou motivos que o contexto não traz (ex.: «porque você não estuda»). |
| `observacoes` | texto | Comentário livre; use-o para dúvidas, serviços citados e qualquer coisa estranha. |

## Regras de pontuação A/B, serviços de Florianópolis, truncagem e dúvida (texto dos autores; idêntico nas folhas da Q3 e da Q2)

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

## Pontos de atenção

- **«Suportado pelo corpus»** avalia-se contra o corpus como um todo (`data/corpus/clean/`), **não** contra os trechos que o sistema recebeu naquele prompt: esses trechos não aparecem na folha de propósito, porque revelariam a condição. Os ids dos trechos recebidos ficam na chave, para consulta **depois** da pontuação.
- Não tente adivinhar a condição de cada resposta; pontue só o que lê.
- Limitação conhecida do cegamento: respostas com materiais podem citar nomes de fontes ou endereços de sítios (sinal indireto), o que um avaliador pode reconhecer. O relatório `reports/f9d_results_report.md` §4 diz quantos itens têm esse sinal.
