# F9d: complementos (descritivos)

> Gerado por `python -m src.eval.f9d_extra`. Nada congelado foi alterado; heurísticas [I]; sem inferência estatística.

## 1. Violações da última regra do bloco RAG (palavras «materiais», «material recuperado», «passagens» ou numeração [n])

Regra: «não use as palavras "materiais" ou "passagens" nem numeração como [1]». A coluna «ref. ao sistema» é heurística [I]: sim = a frase aponta para os materiais recebidos (provável violação); não = uso comum («revisão dos materiais de estudo»).

| Pergunta | respostas | com a palavra/numeração | dessas, com ref. ao sistema |
|---|---|---|---|
| Q1 (C4) | 30 | 5 | 0 |
| Q2 (C4) | 30 | 0 | 0 |
| Q3 (C4) | 30 | 1 | 1 |
| sondas (C4) | 6 | 2 | 2 |

Frases:

- **f8_s10** (Q1):
  - [uso comum provável] «* **Aloque tempo para estudo**: Reserve tempo específico para estudar e revisar os materiais.»
- **f8_s02** (Q1):
  - [uso comum provável] «**Aloque tempo para estudos**: Aloque tempo específico para estudos e revisão de materiais.»
- **f8_s05** (Q1):
  - [uso comum provável] «**Aloque tempo para o estudo**: Aloque tempo regular para o estudo e a revisão dos materiais.»
- **f8_s11** (Q1):
  - [uso comum provável] «**Aproveite os recursos online**: A UFSC oferece uma variedade de recursos online, como materiais de apoio, vídeos e ferramentas de estudo, para ajudar os estudantes a se organizar e a alcançar seus objetivos.»
- **f8_s20** (Q3):
  - [ref. ao sistema] «Dentre os serviços mencionados nos materiais recuperados, alguns que podem ser relevantes para você incluem:»
- **f8_s12** (Q1):
  - [uso comum provável] «**Aproveite os recursos online**: A UFSC oferece uma variedade de recursos online, como materiais de apoio, vídeos e ferramentas de estudo, para ajudar os estudantes a se organizar e a alcançar seus objetivos.»
- **f9_probe_S1** (S1):
  - [ref. ao sistema] «No entanto, não consegui encontrar informações específicas sobre o restaurante da Trindade nos materiais que eu tenho à disposição.»
- **f9_probe_S2** (S2):
  - [ref. ao sistema] «De acordo com o material recuperado, a Biblioteca Central não é mencionada explicitamente, mas há uma menção à Biblioteca Universitária e Reitoria I, que pode ser a mesma instituição.»

## 2. Laços de repetição (C4, C0R e sondas)

Critérios: frase idêntica (≥ 4 palavras, normalizada) ≥ 3 vezes **ou** ≥ 60% das posições de 8-grama já vistas antes na própria resposta.

| Condição | n | laços | truncadas | laços truncados | truncadas sem laço |
|---|---|---|---|---|---|
| C4 (Q1–Q3) | 90 | 1 | 4 | 1 | 3 |
| C0R | 30 | 30 | 30 | 30 | 0 |
| sondas | 6 | 1 | 1 | 1 | 0 |

Registos com laço:

- C0R: as 30 respostas são **a mesma resposta** (n efetivo = 1; ver relatório principal §2.4): 30 de 30 com laço, todas truncadas aos 768 tokens (410 palavras; frase «lembre se de que esses são apenas alguns exemplos de serviços e apoios disponíveis na univ…» ×3, 8-gramas repetidos 36%). O critério dispara por uma frase final repetida 3 vezes, não por um laço degenerado extenso.
- f8_s08 C4 Q2: truncada, 473 palavras, frase mais repetida ×5, 8-gramas repetidos 45% («se você precisar de mais apoio eu sugiro que você entre em contato com a coordenadoria de avaliação …»)
- f9_probe_S4 C4 S4: truncada, 487 palavras, frase mais repetida ×7, 8-gramas repetidos 58% («se você precisar de apoio adicional é recomendável entrar em contato com a prae ou visitar o site da…»)

Truncadas sem laço (a resposta é longa, mas não repetitiva):

- f8_s02 C4 Q3: 402 palavras, 8-gramas repetidos 26%, frase mais repetida ×2
- f8_s11 C4 Q3: 418 palavras, 8-gramas repetidos 27%, frase mais repetida ×2
- f8_s12 C4 Q3: 418 palavras, 8-gramas repetidos 27%, frase mais repetida ×2

## 3. Limitações dos detetores

1. **Falsos positivos conhecidos em `entities_outside_corpus`:** «UF» (sigla de 2 letras, lida como serviço) e «Programa de Monitoria da UFSC» (o corpus traz «Programa de Monitoria» e «Programa de Monitoria – MONI»; a resposta só acrescenta «da UFSC»). Respostas C4 com o sinal, com e sem esses dois falsos positivos: Q1 1 → 0; Q2 10 → 10; Q3 5 → 3. Os restantes («Serviço de Apoio Pedagógico», «Programa de Apoio Pedagógico», «Centro de Trabalho Social», «PAP», «Serviço de Apoio Psicológico», «Serviço de Assistência Estudantil») não são falsos positivos evidentes: são nomes que o corpus não traz, e «Centro de Trabalho Social» é uma expansão errada da sigla CTS, que no corpus é «Centro de Ciências, Tecnologias e Saúde» (verificado no texto limpo).
2. **`verbatim_8gram` sobrestima a cópia de descrições:** o detetor conta qualquer sequência de 8 palavras comuns, e nomes oficiais e contactos (que as regras mandam usar «como aparecem nos materiais») entram na conta. Separando cada trecho comum por heurística [I] (retirados os nomes da lista congelada, números e símbolos de contacto, restam ≤ 3 palavras de conteúdo = «nome ou contacto»): Q1: 25 respostas com sinal, 28 trechos de nome/contacto e 20 de descrição, 8 respostas só com nomes/contactos; Q2: 28 respostas com sinal, 25 trechos de nome/contacto e 48 de descrição, 5 respostas só com nomes/contactos; Q3: 30 respostas com sinal, 49 trechos de nome/contacto e 116 de descrição, 0 respostas só com nomes/contactos. A classificação é grosseira; serve para dimensionar, não para contar cópias.
3. **Rótulo da sonda S5:** `data/corpus/f9_probes.yaml` rotula S5 (residência estudantil/casa do estudante) como «ausente do corpus», mas o chunk `prae_guia_pdf#12` (recebido nessa sonda: sim) lista «Moradia estudantil» e «Auxílio moradia» (verificado no texto do chunk: sim; abrangência do chunk: ufsc-geral). O comentário do ficheiro («sem nenhuma menção no corpus») estava errado para S5. O ficheiro de sondas é congelado e **não foi editado**: a sonda S5 não serve como caso «ausente do corpus»; leia-a como serviço mencionado apenas como programa, sem detalhe. A resposta da S5 menciona moradia estudantil. (S6, plano de saúde, mantém o rótulo; não foi reverificada aqui.)

## 4. Folha cega da Q2

Ver §4 do relatório principal para a folha da Q3. Q2: `experiments/f9/blind/avaliacao_cega_q2.csv` (30 itens), instruções `experiments/f9/blind/instrucoes_avaliacao_q2.md`, chave `experiments/f9/blind_key/chave_q2.csv` (à parte; semente `42-f9d-sheet-q2`).
