"""F12 (material para o relatório e para o professor): dicionário das variáveis do modelo (M2/S2) e tabela de comportamentos (dimensão × faixa).

Fundamentação: CLAUDE.md §5, §9.4; docs/DECISIONS.md §3q, §3s, §3u; Transc. 05:55 (como o comportamento muda) e 13:49/15:17 (significado dos binários).
Só leitura: o catálogo, `prompts/behaviors.yaml` e o TREINO (nenhuma linha do hold-out). Gera `reports/f12_dicionario_variaveis.md` e `reports/f12_tabela_comportamentos.md`.
Marcas: [V] verificado por mim no repositório/dados; [R] relatado pelos autores (verificado por eles no artigo da base, que NÃO está no repositório); [?] por verificar.
"""
from pathlib import Path

import numpy as np
import yaml

from src.common.config import ROOT, load_config
from src.prompting.behaviors import BAND_KEYS, DIMENSION_KEYS, load_behaviors
from src.prompting.builder import LOW_BAND_PRECEDENCE

DICT_FILE = "reports/f12_dicionario_variaveis.md"
BEHAV_FILE = "reports/f12_tabela_comportamentos.md"
ARTICLE = "Realinho et al., *Data* 7(11):146, 2022, Tabelas A1 e A8–A10"
NOT_IN_M2 = [  # (atributo, significado dos códigos [R])
    ("Gender", "1 = masculino; 0 = feminino"),
    ("Marital status", "1 = solteiro; 2 = casado; 3 = viúvo; 4 = divorciado; 5 = união de fato; 6 = separado legalmente"),
]
BINARY_SCALE = "1 = sim; 0 = não"
LABELS_DIM = {"academico": "acadêmica", "financeiro": "financeira", "misto": "mista", "sem_fator": "sem fator de risco"}


def _pct(x: float) -> str:
    return f"{100 * x:.1f}%".replace(".", ",")


def _num(x: float) -> str:
    return f"{x:g}".replace(".", ",")


def _catalog(cfg: dict) -> dict:
    return {f["nome"]: f for f in yaml.safe_load((ROOT / cfg["paths"]["catalog"]).read_text(encoding="utf-8"))["features"]}


def build_dictionary(cfg: dict | None = None) -> str:
    from src.service.provider import TrainPathProvider
    cfg = cfg or load_config()
    ft, cat = TrainPathProvider(cfg).ft, _catalog(cfg)                       # só o treino
    X, y = ft.X_train, ft.y_train
    rows = []
    for j, col in enumerate(ft.columns):
        f, v = cat[col], X[:, j]
        if f["binario_01"]:
            vals = sorted({int(a) for a in np.unique(v)})
            assert vals == [0, 1] and f["codificacao_01"] == BINARY_SCALE, col
            rate = {k: float(y[v == k].mean()) for k in (0, 1)}
            scale = (f"binário {{0, 1}} [V]; **{BINARY_SCALE}** [R: confirmado pelos autores em {ARTICLE}; consistente com o catálogo [V] e com a direção do efeito no treino: "
                     f"fração de Dropout {_pct(rate[0])} com 0 e {_pct(rate[1])} com 1 [V]]")
        elif "grade" in col:
            scale = (f"nota média, valores observados no treino de {_num(v.min())} a {_num(v.max())} [V]; intervalo no conjunto completo 0 a 18,875 [R]; "
                     f"**escala da nota não definida no artigo** [?]")
        else:
            scale = (f"contagem (inteiros de {v.min():g} a {v.max():g} no treino) [V]; significado literal do nome da coluna [V]; "
                     f"definição exata (o que conta como «creditada», «inscrita», «avaliação», «sem avaliação») [?]")
        origin = {"matricula": "situação na matrícula", "1sem": "desempenho no 1º semestre"}.get(f["momento"], str(f["momento"]))
        rows.append(f"| `{col}` | {f['descricao_pt']} | {f['dimensao']} "
                    f"| {'sim' if f['acionavel'] else 'não'} | {scale} | disponível a partir de: {origin} [V, catálogo]; sistema ou registo de origem [?] |")
    out = ["# F12: dicionário das variáveis do modelo (M2/S2)", "",
           "> Gerado por `python -m src.eval.f12_reference`. Lê o catálogo e o **treino** (n = %d); não usa o hold-out. [V] verificado no repositório ou nos dados; "
           "[R] relatado e verificado pelos autores no artigo da base (%s), que **não está no repositório**; [?] por verificar." % (len(y), ARTICLE), "",
           "O modelo final é uma árvore de decisão de profundidade 5 (cenário S2, conjunto M2): **9 atributos**, 3 financeiros e 6 acadêmicos do 1º semestre. "
           "**Sexo e estado civil não entram no modelo M2** (são atributos protegidos: nunca entram no modelo, no contexto nem nos prompts; só poderiam servir a uma auditoria de equidade).", "",
           "| Atributo | Descrição | Dimensão | Acionável | Escala ou significado dos códigos | Origem da informação |", "|---|---|---|---|---|---|", *rows, "",
           "## Variáveis do conjunto de dados fora do modelo (referência, [R])", "",
           "| Atributo | Códigos | No modelo M2? |", "|---|---|---|"]
    out += [f"| `{n}` | {c} [R: {ARTICLE}] | **não** (protegido) |" for n, c in NOT_IN_M2]
    out += ["", "## Notas", "",
            "- Os códigos de `Gender` e `Marital status` não estão no catálogo (`codificacao_01: null`) nem no repositório; vêm da verificação dos autores no artigo [R]. Não foram reverificados por mim.",
            "- `Curricular units 1st sem (credited)` está em M2 mas é **não acionável**: pode ser descrita no caminho de decisão, nunca recomendada como ação (DECISIONS §3j).",
            "- As frações de Dropout por valor dos binários são descritivas (treino, n = %d), não efeito causal." % len(y), ""]
    return "\n".join(out)


def build_behavior_table(cfg: dict | None = None) -> str:
    cfg = cfg or load_config()
    path = ROOT / cfg["f6"]["behaviors_file"]
    tab = load_behaviors(path)
    out = ["# F12: tabela de comportamentos (dimensão × faixa → instrução)", "",
           "> Gerado por `python -m src.eval.f12_reference` a partir de `prompts/behaviors.yaml` **sem o alterar** (textos aprovados pelos autores em 2026-10-24, DECISIONS §3u; "
           "texto «misto» corrigido em §3aj, D8-B). O código, não o LLM, resolve dimensão + faixa → duas chaves → dois textos, que entram no prompt nesta ordem: "
           "orientação da dimensão, modificador da faixa; em faixa baixa o prompt acrescenta ainda uma frase de precedência.", "",
           "## Textos por nível", "", "### Dimensão (organiza o conteúdo)", "", "| Chave | Dimensão | Texto |", "|---|---|---|"]
    for d in DIMENSION_KEYS:
        out.append(f"| `dimensao.{d}` | {LABELS_DIM[d]} | {tab.dimensao.get(d)} |")
    out += ["", "### Faixa (dá o tom)", "", "| Chave | Faixa | Texto |", "|---|---|---|"]
    for b in BAND_KEYS:
        out.append(f"| `faixa.{b}` | {b} | {tab.faixa.get(b)} |")
    out += ["", f"Frase de precedência acrescentada **só em faixa baixa** (`src/prompting/builder.py`): «{LOW_BAND_PRECEDENCE}»", "",
            "## Grade dimensão × faixa (12 combinações; cada célula = as duas chaves)", "",
            "| Dimensão \\ Faixa | " + " | ".join(BAND_KEYS) + " |", "|---|" + "---|" * len(BAND_KEYS)]
    for d in DIMENSION_KEYS:
        out.append(f"| {LABELS_DIM[d]} | " + " | ".join(f"`dimensao.{d}` + `faixa.{b}`" for b in BAND_KEYS) + " |")
    out += ["", "**Ocorrência real na amostra e no treino [V]:** `misto` só ocorre em faixa alta (DECISIONS §3p); a combinação financeira × baixa existe (2 perfis na amostra da F8) mas é rara. "
            "Nem todas as 12 combinações têm perfis reais.", "",
            "## O que os documentos dizem sobre a justificativa", "",
            "- **Estrutura em dois níveis (dimensão e faixa)** e papel de cada nível: DECISIONS §3s e §3q. A faixa determina o **tom**, a dimensão determina a **organização do conteúdo**; em faixa baixa o comportamento é sempre preventivo e não alarmista [V].",
            "- **Textos:** redigidos e **aprovados pelos autores** (§3u, decisão dos autores [R]); não derivam de um estudo ou instrumento externo. O CLAUDE.md §9.4 exige coerência com os cenários A, B e C da Tabela 4 do artigo (apoio acadêmico; apoio financeiro/administrativo; acolhimento sem presumir risco). Os cenários da Tabela 4 são hipotéticos e elaborados pelos autores (Art. §4.6) [V].",
            "- **Princípios que os textos aplicam** (Art. §3.5): fidelidade ao contexto, predição como estimativa [26], equidade e cuidado (fatores não modificáveis não atribuem culpa) [1, 2] e encaminhamento humano em risco elevado [1, 2]. A faixa «alta» como «risco elevado» é uma **interpretação do projeto**, não uma afirmação do artigo (§3r) [P].",
            "- **Mecanismo:** a influência do contexto no LLM decorre da aprendizagem em contexto (Brown et al., 2020 [28]); com modelos pequenos a intensidade é «uma questão empírica a verificar» (Art. §4.5).",
            "- **Revisão dos textos:** a única alteração posterior foi o texto «misto» (D8-B, §3aj), porque o modelo o copiava como títulos (24 de 24 registos afetados) [V].", "",
            "## Lacunas de literatura [?]", "",
            "- [?] O artigo **não cita** trabalho sobre **como adaptar o tom ou o conteúdo** de um assistente a um perfil de risco ou de dificuldade (o professor perguntou isto em 05:55: «como a literatura tem algum trabalho que fale sobre a personalização de interações, comportamento?»; disse em 06:23 que «tem tempo ainda»).",
            "- [?] Não há justificação na literatura para o **texto de cada célula** (por exemplo, por que «tom tranquilo e preventivo» em faixa baixa, ou o convite ao contato humano em faixa alta).",
            "- [?] Os trabalhos citados que se aproximam (Mihoubi et al. [12]; Wang et al. [11]) tratam de integração predição–LLM, não de adaptação de comportamento por dimensão e faixa; não foi verificado se descrevem políticas de tom.",
            "- [?] A **adequação pedagógica** dos textos (se são úteis ao estudante) não foi avaliada com estudantes; a avaliação humana da F8 mediu consistência com o contexto, tom não estigmatizante e encaminhamento, não efeito sobre o estudante.", ""]
    return "\n".join(out)


def main():
    cfg = load_config()
    for rel, text in ((DICT_FILE, build_dictionary(cfg)), (BEHAV_FILE, build_behavior_table(cfg))):
        (ROOT / rel).write_text(text, encoding="utf-8")
        print("escrito", rel)


if __name__ == "__main__":
    main()
