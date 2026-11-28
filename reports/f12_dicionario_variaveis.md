# F12: dicionário das variáveis do modelo (M2/S2)

> Gerado por `python -m src.eval.f12_reference`. Lê o catálogo e o **treino** (n = 3539); não usa o hold-out. [V] verificado no repositório ou nos dados; [R] relatado e verificado pelos autores no artigo da base (Realinho et al., *Data* 7(11):146, 2022, Tabelas A1 e A8–A10), que **não está no repositório**; [?] por verificar.

O modelo final é uma árvore de decisão de profundidade 5 (cenário S2, conjunto M2): **9 atributos**, 3 financeiros e 6 acadêmicos do 1º semestre. **Sexo e estado civil não entram no modelo M2** (são atributos protegidos: nunca entram no modelo, no contexto nem nos prompts; só poderiam servir a uma auditoria de equidade).

| Atributo | Descrição | Dimensão | Acionável | Escala ou significado dos códigos | Origem da informação |
|---|---|---|---|---|---|
| `Debtor` | Devedor | financeira | sim | binário {0, 1} [V]; **1 = sim; 0 = não** [R: confirmado pelos autores em Realinho et al., *Data* 7(11):146, 2022, Tabelas A1 e A8–A10; consistente com o catálogo [V] e com a direção do efeito no treino: fração de Dropout 28,2% com 0 e 64,0% com 1 [V]] | disponível a partir de: situação na matrícula [V, catálogo]; sistema ou registo de origem [?] |
| `Tuition fees up to date` | Mensalidades em dia | financeira | sim | binário {0, 1} [V]; **1 = sim; 0 = não** [R: confirmado pelos autores em Realinho et al., *Data* 7(11):146, 2022, Tabelas A1 e A8–A10; consistente com o catálogo [V] e com a direção do efeito no treino: fração de Dropout 86,9% com 0 e 24,8% com 1 [V]] | disponível a partir de: situação na matrícula [V, catálogo]; sistema ou registo de origem [?] |
| `Scholarship holder` | Bolsista | financeira | sim | binário {0, 1} [V]; **1 = sim; 0 = não** [R: confirmado pelos autores em Realinho et al., *Data* 7(11):146, 2022, Tabelas A1 e A8–A10; consistente com o catálogo [V] e com a direção do efeito no treino: fração de Dropout 38,6% com 0 e 12,9% com 1 [V]] | disponível a partir de: situação na matrícula [V, catálogo]; sistema ou registo de origem [?] |
| `Curricular units 1st sem (credited)` | Unidades curriculares, 1º semestre: creditadas | academica | não | contagem (inteiros de 0 a 20 no treino) [V]; significado literal do nome da coluna [V]; definição exata (o que conta como «creditada», «inscrita», «avaliação», «sem avaliação») [?] | disponível a partir de: desempenho no 1º semestre [V, catálogo]; sistema ou registo de origem [?] |
| `Curricular units 1st sem (enrolled)` | Unidades curriculares, 1º semestre: inscritas | academica | sim | contagem (inteiros de 0 a 26 no treino) [V]; significado literal do nome da coluna [V]; definição exata (o que conta como «creditada», «inscrita», «avaliação», «sem avaliação») [?] | disponível a partir de: desempenho no 1º semestre [V, catálogo]; sistema ou registo de origem [?] |
| `Curricular units 1st sem (evaluations)` | Unidades curriculares, 1º semestre: avaliações | academica | sim | contagem (inteiros de 0 a 45 no treino) [V]; significado literal do nome da coluna [V]; definição exata (o que conta como «creditada», «inscrita», «avaliação», «sem avaliação») [?] | disponível a partir de: desempenho no 1º semestre [V, catálogo]; sistema ou registo de origem [?] |
| `Curricular units 1st sem (approved)` | Unidades curriculares, 1º semestre: aprovadas | academica | sim | contagem (inteiros de 0 a 26 no treino) [V]; significado literal do nome da coluna [V]; definição exata (o que conta como «creditada», «inscrita», «avaliação», «sem avaliação») [?] | disponível a partir de: desempenho no 1º semestre [V, catálogo]; sistema ou registo de origem [?] |
| `Curricular units 1st sem (grade)` | Unidades curriculares, 1º semestre: nota | academica | sim | nota média, valores observados no treino de 0 a 18,875 [V]; intervalo no conjunto completo 0 a 18,875 [R]; **escala da nota não definida no artigo** [?] | disponível a partir de: desempenho no 1º semestre [V, catálogo]; sistema ou registo de origem [?] |
| `Curricular units 1st sem (without evaluations)` | Unidades curriculares, 1º semestre: sem avaliações | academica | sim | contagem (inteiros de 0 a 12 no treino) [V]; significado literal do nome da coluna [V]; definição exata (o que conta como «creditada», «inscrita», «avaliação», «sem avaliação») [?] | disponível a partir de: desempenho no 1º semestre [V, catálogo]; sistema ou registo de origem [?] |

## Variáveis do conjunto de dados fora do modelo (referência, [R])

| Atributo | Códigos | No modelo M2? |
|---|---|---|
| `Gender` | 1 = masculino; 0 = feminino [R: Realinho et al., *Data* 7(11):146, 2022, Tabelas A1 e A8–A10] | **não** (protegido) |
| `Marital status` | 1 = solteiro; 2 = casado; 3 = viúvo; 4 = divorciado; 5 = união de fato; 6 = separado legalmente [R: Realinho et al., *Data* 7(11):146, 2022, Tabelas A1 e A8–A10] | **não** (protegido) |

## Notas

- Os códigos de `Gender` e `Marital status` não estão no catálogo (`codificacao_01: null`) nem no repositório; vêm da verificação dos autores no artigo [R]. Não foram reverificados por mim.
- `Curricular units 1st sem (credited)` está em M2 mas é **não acionável**: pode ser descrita no caminho de decisão, nunca recomendada como ação (DECISIONS §3j).
- As frações de Dropout por valor dos binários são descritivas (treino, n = 3539), não efeito causal.
