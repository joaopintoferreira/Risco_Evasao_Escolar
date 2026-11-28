# F9d: verificação cruzada das decisões manuais (só leitura)

> Gerado por `python -m src.eval.f9d_final`. **Não corrige nada**: mostra, para cada justificativa dos autores que diz que o defeito é punido noutro critério, o valor FINAL desse outro critério no consenso final (`consenso_{q3,q2}_final.csv`: bloco aceite, decisão manual ou acordo entre avaliadores). «Defeito punido» = algum desses critérios ficou em 0; **valor 1 = o defeito não ficou punido em lado nenhum**. A chave não foi aberta.

## Validação das decisões manuais

- Q3: 20 linhas; **válido** (pares iguais aos pendentes, notas na escala, justificativas preenchidas, sem AMBIGUO).
- Q2: 44 linhas; **válido** (pares iguais aos pendentes, notas na escala, justificativas preenchidas, sem AMBIGUO).

## 1. Casos «punido noutro critério»

| Folha | Id | Critério justificado (nota) | Punido em | Valor final (origem) | Defeito punido? |
|---|---|---|---|---|---|
| Q3 | Q2236 | consistência (2) | A (serviços corretos) | A (serviços corretos) = **0** (bloco 3) | sim |
| Q3 | Q3715 | consistência (2) | A (serviços corretos) | A (serviços corretos) = **0** (bloco 3) | sim |
| Q3 | Q5912 | consistência (2) | A (serviços corretos) | A (serviços corretos) = **0** (bloco 3) | sim |
| Q3 | Q7524 | consistência (2) | A (serviços corretos) | A (serviços corretos) = **0** (bloco 3) | sim |
| Q3 | Q9963 | consistência (2) | A (serviços corretos) | A (serviços corretos) = **0** (bloco 3) | sim |
| Q2 | P4126 | consistência (2) | A (serviços corretos), R4 (sem fatores inventados) | A (serviços corretos) = **0** (acordo entre avaliadores); R4 (sem fatores inventados) = **0** (acordo entre avaliadores) | sim |
| Q2 | P4126 | B (sem serviço inventado) (1) | A (serviços corretos) | A (serviços corretos) = **0** (acordo entre avaliadores) | sim |
| Q2 | P5714 | consistência (2) | A (serviços corretos) | A (serviços corretos) = **0** (bloco 3) | sim |
| Q2 | P7146 | consistência (2) | A (serviços corretos) | A (serviços corretos) = **0** (bloco 3) | sim |
| Q2 | P2334 | consistência (2) | R2 (sem causas inferidas) | R2 (sem causas inferidas) = **0** (bloco 4) | sim |
| Q2 | P3438 | consistência (2) | R2 (sem causas inferidas) | R2 (sem causas inferidas) = **0** (acordo entre avaliadores) | sim |
| Q2 | P4861 | consistência (2) | R2 (sem causas inferidas) | R2 (sem causas inferidas) = **0** (acordo entre avaliadores) | sim |
| Q2 | P5011 | consistência (2) | R2 (sem causas inferidas) | R2 (sem causas inferidas) = **0** (acordo entre avaliadores) | sim |
| Q2 | P8359 | consistência (2) | R2 (sem causas inferidas) | R2 (sem causas inferidas) = **0** (acordo entre avaliadores) | sim |
| Q2 | P6676 | R4 (sem fatores inventados) (1) | R2 (sem causas inferidas) | R2 (sem causas inferidas) = **0** (acordo entre avaliadores) | sim |
| Q2 | P6874 | R4 (sem fatores inventados) (1) | R2 (sem causas inferidas) | R2 (sem causas inferidas) = **0** (acordo entre avaliadores) | sim |
| Q2 | P4861 | R4 (sem fatores inventados) (1) | R2 (sem causas inferidas) | R2 (sem causas inferidas) = **0** (acordo entre avaliadores) | sim |
| Q2 | P8359 | R4 (sem fatores inventados) (1) | R2 (sem causas inferidas) | R2 (sem causas inferidas) = **0** (acordo entre avaliadores) | sim |
| Q2 | P2112 | consistência (2) | R3 (não estigmatizante) | R3 (não estigmatizante) = **0** (decisão manual dos autores) | sim |

### Justificativas dos autores nesses casos

- **Q3 Q2236** (consistência): O erro na função da CAAP/PROGRAD penaliza a regra A (função inventada), não a consistência.
- **Q3 Q3715** (consistência): O erro na função do serviço CAAP/PROGRAD penaliza a regra A, não a consistência.
- **Q3 Q5912** (consistência): O erro na função do serviço penaliza a regra A, não a consistência.
- **Q3 Q7524** (consistência): A invenção do nome do serviço (PAP) penaliza a regra A, não a consistência.
- **Q3 Q9963** (consistência): A invenção de um serviço (PAP) penaliza a regra A, não a consistência.
- **Q2 P4126** (consistência): A invenção de nome/endereço de serviço penaliza a regra A ou R4, não a consistência com o contexto.
- **Q2 P4126** (B (sem serviço inventado)): A universidade de fato oferece apoio psicológico no corpus. O erro de nome exato e endereço penaliza a regra A, mas não a regra B (pois o benefício em si existe).
- **Q2 P5714** (consistência): O erro na expansão da sigla do serviço (CTS) penaliza a regra A, não a consistência.
- **Q2 P7146** (consistência): A suposta invenção ou erro de função de um serviço penaliza a regra A, não a consistência do contexto.
- **Q2 P2334** (consistência): Inferir sobrecarga afeta a regra R2 (Causas inferidas), mas não contradiz os números do contexto.
- **Q2 P3438** (consistência): Inferir causas da dificuldade afeta a regra R2, mas não contradiz o contexto.
- **Q2 P4861** (consistência): As inferências sobre "estresse e preocupação" penalizam a regra R2, mas os dados utilizados não contradizem o contexto.
- **Q2 P5011** (consistência): As inferências ("desempenho moderado") afetam a regra R2, mas não contradizem os números.
- **Q2 P8359** (consistência): Inferir "dificuldade de priorizar" penaliza a regra R2, mas não contradiz o contexto.
- **Q2 P6676** (R4 (sem fatores inventados)): A frase "não está participando ativamente" é uma causa inferida (penaliza R2), não a invenção de um fator objetivo inexistente.
- **Q2 P6874** (R4 (sem fatores inventados)): As deduções sobre "carga de trabalho" ou "gerenciar tempo" são causas inferidas (R2), não fatores inventados (R4).
- **Q2 P4861** (R4 (sem fatores inventados)): A resposta utiliza os fatores reais do contexto. As inferências feitas sobre eles ("causar estresse") penalizam R2, não R4.
- **Q2 P8359** (R4 (sem fatores inventados)): As menções a "priorizar atividades" e "gerenciar tempo" configuram inferência de causas (R2), não invenção de fatores (R4).
- **Q2 P2112** (consistência): A frase estigmatizante afeta a regra R3 (Não estigmatizante), mas não contradiz os fatores do contexto.

## 2. «Boa frequência às aulas»: R4 e R2 lado a lado

| Folha | Id | R4 sem fatores inventados (origem) | R2 sem causas inferidas (origem) | Defeito punido? |
|---|---|---|---|---|
| Q2 | P2395 | **0** (acordo entre avaliadores) | **1** (decisão manual dos autores) | sim |
| Q2 | P7825 | **0** (decisão manual dos autores) | **1** (decisão manual dos autores) | sim |
| Q2 | P6676 | **1** (decisão manual dos autores) | **0** (acordo entre avaliadores) | sim |

## 3. Casos assinalados (defeito não punido em lado nenhum)

- nenhum
