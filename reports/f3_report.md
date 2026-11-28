# F3: caminho de decisão da árvore final

Gerado por `python -m src.explain.build_f3`. **Só dados de treino; o hold-out não foi aberto nem lido.**

## Árvore

- Hash estrutural: `72cb557e2cda6fcbefcb1ab937978fe11cdc1ffacb767d834490e481c1847877`
- Hiperparâmetros: S2/M2, profundidade 5, min_samples_leaf 20, class_weight balanced, seed 42
- Nós: 51; folhas: 26; estudantes de treino: 3539
- Identidade: não existia artefacto serializado da árvore da F2. Reconstruída de forma determinística e verificada contra o código usado no hold-out (`tests/test_explain.py`).

## Classificação das condições (eps = 0.05, decisão nova [P]) e sensibilidade com eps = 0.02

- Arestas da árvore (pai → filho): 50; mudam de classe: **8** ({'protetor → neutro': 5, 'risco → neutro': 3}).
- Passos de caminho dos 3539 estudantes de treino: 17533; mudam de classe: **3654** (20.8%).
- A classificação descreve a variação da fração observada de Dropout no nó, não um efeito causal.

## Tipos de caminho = folhas (contagens no treino)

Total de estudantes de treino: 3539 (= conjunto de treino disponível).

| folha | n treino | faixa | condições | financeiro (presença) | acadêmico (presença) | credited | misto (presença) | risco financeiro | risco acadêmico |
|---|---|---|---|---|---|---|---|---|---|
| 42 | 1023 | baixa | 5 | sim | sim | sim | sim | não | não |
| 11 | 265 | alta | 5 | não | sim | não | não | não | sim |
| 40 | 256 | baixa | 5 | sim | sim | sim | sim | não | não |
| 39 | 224 | baixa | 5 | sim | sim | sim | sim | não | não |
| 43 | 207 | baixa | 5 | sim | sim | sim | sim | não | não |
| 14 | 193 | média | 5 | sim | sim | não | sim | não | sim |
| 26 | 189 | média | 5 | sim | sim | não | sim | sim | sim |
| 24 | 176 | baixa | 5 | sim | sim | não | sim | não | sim |
| 49 | 149 | baixa | 5 | sim | sim | sim | sim | não | sim |
| 10 | 137 | alta | 5 | não | sim | não | não | não | sim |
| 47 | 111 | baixa | 5 | sim | sim | sim | sim | não | sim |
| 6 | 95 | média | 5 | sim | sim | não | sim | sim | sim |
| 23 | 66 | média | 5 | sim | sim | não | sim | não | sim |
| 13 | 59 | alta | 5 | sim | sim | não | sim | sim | sim |
| 46 | 46 | média | 5 | sim | sim | sim | sim | não | sim |
| 27 | 43 | baixa | 5 | sim | sim | não | sim | não | sim |
| 50 | 43 | baixa | 5 | sim | sim | sim | sim | não | sim |
| 19 | 36 | alta | 5 | sim | sim | não | sim | sim | sim |
| 35 | 34 | média | 4 | sim | sim | não | sim | sim | sim |
| 7 | 33 | baixa | 5 | sim | sim | não | sim | não | sim |
| 32 | 32 | alta | 4 | sim | sim | não | sim | sim | sim |
| 20 | 31 | alta | 4 | sim | sim | não | sim | sim | sim |
| 18 | 26 | alta | 5 | sim | sim | não | sim | sim | sim |
| 34 | 23 | baixa | 4 | sim | sim | não | sim | sim | não |
| 31 | 22 | alta | 4 | sim | sim | não | sim | sim | sim |
| 4 | 20 | alta | 4 | sim | sim | não | sim | sim | sim |

## Resumos (treino)

Contagens descritivas: presença de atributos (qualquer classe) e presença de condições classificadas como risco (eps = 0,05). **Não é a dimensão de risco da F5**, que continua por fazer.

| grupo | folhas | estudantes |
|---|---|---|
| faixa baixa | 11 | 2288 |
| faixa média | 6 | 623 |
| faixa alta | 9 | 628 |
| com atributo financeiro no caminho | 24 | 3137 |
| com credited no caminho | 8 | 2059 |
| misto (acadêmico e financeiro presentes) | 24 | 3137 |
| com condição de RISCO financeira | 11 | 567 |
| com condição de RISCO acadêmica | 21 | 1806 |
| com condições de risco acadêmica E financeira | 10 | 544 |
| só acadêmico | 2 | 402 |
| só financeiro | 0 | 0 |
