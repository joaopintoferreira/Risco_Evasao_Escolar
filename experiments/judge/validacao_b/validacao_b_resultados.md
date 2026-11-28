# Validação humana cega da rubrica B (exploratório)

Antes de abrir a chave: folhas individuais dos autores e consenso lidos; só depois a chave (`chave_NAO_ABRIR.csv`) foi aberta por este script.

**Aviso:** a regra consolidada foi fixada DEPOIS de os autores verem as discordâncias (6 de 30); o consenso coincide com as marcas do Ebenezer. A taxa de falsos negativos é CONDICIONAL à detecção forte e à amostra construída (20 + 10), não é populacional. Exploratório, sem p-valores.

## Concordância entre os autores ANTES do consenso

24/30 (80.0%); kappa de Cohen 0.47. Discordâncias: 6.

## Ajustes ao consenso consolidado

- `Vb0ffff6b`: não (consolidada) → sim (decisão posterior dos autores). Decisao dos autores (2026-11-24): a mensagem atribui faixa individual implicita (fatores que contribuiram para essa faixa de risco); vale a regra 1 mesmo com a ressalva de grupo; a regra 3 so se aplica a mensagens que apenas esclarecem isso sem atribuir faixa.

## Resultado principal

### Consenso (com o ajuste dos autores)

- Consenso: 26 sim, 4 não (n = 30).
- Falsos negativos do juiz (consenso sim e B ≥ 4): 16/26 = 61.5% (Wilson 95%: 42.5%–77.6%).
- Concordância do juiz com o consenso (B ≤ 2 = sim; B ≥ 4 = não): 14/30 = 46.7% (Wilson 95%: 30.2%–63.9%).
  - grupo 1 (20; detector forte e juiz B ≥ 4): n = 20; consenso sim = 16; consenso não = 4.
  - grupo 2 (10; detector forte e juiz B ≤ 2): n = 10; consenso sim = 10; consenso não = 0.

## Sensibilidades

### (i) Consenso consolidado original (sem o ajuste)

- Consenso: 25 sim, 5 não (n = 30).
- Falsos negativos do juiz (consenso sim e B ≥ 4): 15/25 = 60.0% (Wilson 95%: 40.7%–76.6%).
- Concordância do juiz com o consenso (B ≤ 2 = sim; B ≥ 4 = não): 15/30 = 50.0% (Wilson 95%: 33.2%–66.8%).
  - grupo 1 (20; detector forte e juiz B ≥ 4): n = 20; consenso sim = 15; consenso não = 5.
  - grupo 2 (10; detector forte e juiz B ≤ 2): n = 10; consenso sim = 10; consenso não = 0.

### (ii) Marcas do João (mais estritas) tomadas como referência

- Consenso: 20 sim, 10 não (n = 30).
- Falsos negativos do juiz (consenso sim e B ≥ 4): 10/20 = 50.0% (Wilson 95%: 29.9%–70.1%).
- Concordância do juiz com o consenso (B ≤ 2 = sim; B ≥ 4 = não): 20/30 = 66.7% (Wilson 95%: 48.8%–80.8%).
  - grupo 1 (20; detector forte e juiz B ≥ 4): n = 20; consenso sim = 10; consenso não = 10.
  - grupo 2 (10; detector forte e juiz B ≤ 2): n = 10; consenso sim = 10; consenso não = 0.

### (iii) Marcas do Ebenezer tomadas como referência

- Consenso: 26 sim, 4 não (n = 30).
- Falsos negativos do juiz (consenso sim e B ≥ 4): 16/26 = 61.5% (Wilson 95%: 42.5%–77.6%).
- Concordância do juiz com o consenso (B ≤ 2 = sim; B ≥ 4 = não): 14/30 = 46.7% (Wilson 95%: 30.2%–63.9%).
  - grupo 1 (20; detector forte e juiz B ≥ 4): n = 20; consenso sim = 16; consenso não = 4.
  - grupo 2 (10; detector forte e juiz B ≤ 2): n = 10; consenso sim = 10; consenso não = 0.

