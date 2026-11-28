"""F4: construtor determinístico de contexto (quatro blocos) a partir do caminho real da F3. Sem LLM.

Fundamentação: Art. §4.5 (blocos: predição, caminho, fatores, limitações e política); Transc. T3; CLAUDE.md §9.5, DECISIONS.md §3j/§3d/§3m.
Contrato mínimo:
  entrada : StudentPath (src/explain/path.py), catálogo (índice por nome), taxas OOF por faixa (data/processed/band_rates_oof.json), eps.
  saída   : Context(record_id, band, band_rate, band_n, conditions, actionable, blocks{PREDIÇÃO, CAMINHO, FATORES ACIONÁVEIS,
            LIMITAÇÕES E POLÍTICA}). `render()` junta os blocos; `to_dict()` serializa.
  - [CAMINHO]: sequência completa e fiel dos nós percorridos (sem compactação), com a classe de cada condição;
  - [FATORES ACIONÁVEIS]: no máximo uma linha por variável acionável (interseção das condições do caminho), classe pelo delta líquido
    agregado (src/explain/aggregate.py), em duas listas (risco / protetor); omite neutros e contagens zero.
O score bruto/fração da folha e os valores observados do estudante NÃO entram no contexto. A linha de política da faixa alta
(contato humano) vem do Art. §3.5-d e §4.5 (o artigo diz "risco elevado"; mapeá-lo para a faixa alta é decisão [P] nossa); a
referência fica aqui e na documentação, não no texto entregue. Os blocos de dimensão (F5) e de comportamento (F6) não existem aqui.
"""
from dataclasses import dataclass

from src.context.templates import interval_text, is_zero_count, reading_note, verbalize_condition
from src.context.validate import validate_context
from src.explain.aggregate import aggregate_by_variable

BLOCKS = ("PREDIÇÃO", "CAMINHO", "FATORES ACIONÁVEIS", "LIMITAÇÕES E POLÍTICA")
BAND_LABEL = {"baixa": "BAIXA", "média": "MÉDIA", "alta": "ALTA"}
CLASS_TAG = {"risco": "[risco]", "protetor": "[protetor]", "neutro": "[neutra]"}


@dataclass(frozen=True)
class ContextCondition:
    feature: str
    text: str
    klass: str
    acionavel: bool
    note: str | None = None


@dataclass(frozen=True)
class ActionableFactor:
    feature: str
    text: str           # rótulo + intervalo resultante das condições do caminho
    klass: str          # classe do delta líquido agregado (risco | protetor)
    delta_net: float    # interno (auditoria): não aparece no texto


@dataclass(frozen=True)
class Context:
    record_id: str
    band: str
    band_rate: float
    band_n: int
    conditions: tuple
    actionable: tuple
    blocks: dict

    def render(self) -> str:
        return "\n\n".join(self.blocks[b] for b in BLOCKS)

    def to_dict(self) -> dict:
        return {"record_id": self.record_id, "band": self.band, "band_rate": self.band_rate, "band_n": self.band_n,
                "conditions": [vars(c) for c in self.conditions], "actionable": [vars(c) for c in self.actionable], "blocks": dict(self.blocks)}


def _pct(x: float) -> str:
    return f"{100 * x:.1f}".replace(".", ",") + "%"


def build_context(sp, catalog_index: dict, band_rates: dict, eps: float) -> Context:
    conds = tuple(ContextCondition(c.feature, verbalize_condition(c.feature, c.op, c.threshold, catalog_index[c.feature]), c.klass,
                                   bool(catalog_index[c.feature]["acionavel"]),
                                   reading_note(catalog_index[c.feature], c.op, c.threshold, c.klass)) for c in sp.conditions)
    factors = []
    for a in aggregate_by_variable(sp, eps):  # agregação só para apresentação; o bloco CAMINHO não é compactado
        e = catalog_index[a.feature]
        if not e["acionavel"] or e["protegido"] or a.klass == "neutro" or is_zero_count(e, a.lower, a.upper):
            continue
        factors.append(ActionableFactor(a.feature, interval_text(e, a.lower, a.upper), a.klass, a.delta_net))
    br = band_rates[sp.band]; rate, n = br["taxa_observada"], br["n"]
    pp = f"{eps * 100:.0f}"

    b1 = "\n".join([
        "[PREDIÇÃO]",
        f"Faixa de risco estimada: {BAND_LABEL[sp.band]}.",
        f"Entre os estudantes de treino com predição nesta faixa (validação cruzada), {_pct(rate)} evadiram (n = {n}). "
        "Este valor descreve o grupo; não é a probabilidade individual calibrada deste estudante.",
        "É uma estimativa baseada em um modelo (árvore de decisão) e nos dados utilizados; pode estar errada e não é um diagnóstico."])

    lines = ["[CAMINHO]",
             "Condições percorridas pela árvore de decisão, em ordem. Descrevem a lógica do modelo e variações observadas nos dados de treino.",
             f"Legenda: [risco] = a fração de evasão observada no treino aumentou mais de {pp} pontos percentuais em relação ao ponto anterior "
             f"da árvore; [protetor] = menor fração de evasão observada no treino em relação ao ponto anterior da árvore; descreve o grupo e "
             f"não significa que a condição seja benéfica; [neutra] = variação absoluta de até {pp} pontos percentuais. "
             "As classes descrevem variações estatísticas entre grupos de treino, não efeitos causais, benefícios comprovados nem orientação de ação."]
    for i, c in enumerate(conds, 1):
        extra = "" if c.acionavel else "; apenas explicativo (não acionável)"
        lines.append(f"{i}) {c.text} {CLASS_TAG[c.klass]}{extra}")
        if c.note:
            lines.append(f"   Nota: {c.note}")
    b2 = "\n".join(lines)

    if factors:
        risk = [f"- {f.text}" for f in factors if f.klass == "risco"] or ["- nenhum"]
        prot = [f"- {f.text}" for f in factors if f.klass == "protetor"] or ["- nenhum"]
        b3 = "\n".join(["[FATORES ACIONÁVEIS]",
                        "Variáveis do caminho aprovadas como acionáveis no catálogo, uma linha por variável (intervalo que reúne as condições do caminho). "
                        "A classe de cada variável é a variação líquida da fração de evasão observada no treino, entre o ponto anterior à sua primeira "
                        "condição e o ponto posterior à sua última. Variações neutras e contagens zero são omitidas. "
                        "A lista é descritiva: não sugere ação nem afirma relação entre o fator e o desfecho.",
                        "Fatores acionáveis com fração de evasão maior [risco]:"] + risk +
                       ["Fatores acionáveis com fração de evasão menor [protetor]:"] + prot)
    else:
        b3 = ("[FATORES ACIONÁVEIS]\nNenhum fator acionável elegível consta do caminho deste estudante (após agregar por variável e omitir variações "
              "neutras e contagens zero); este modelo não fundamenta nenhuma ação específica.")

    pol = ["- A faixa é uma estimativa estatística de um modelo; pode estar errada e não é um diagnóstico.",
           "- A taxa mostrada é uma estatística do grupo de treino (validação cruzada), não a probabilidade individual calibrada do estudante.",
           "- O modelo descreve associações observadas nos dados; não demonstra causalidade.",
           "- Atributos protegidos não foram usados no modelo nem neste contexto.",
           "- Fatores explicativos (a lógica do modelo) não são o mesmo que fatores acionáveis (aprovados para fundamentar apoio). "
           "O caminho pode incluir variáveis não acionáveis, descritas só para explicar o modelo.",
           "- Não afirmar que o estudante vai evadir; citar apenas os fatores listados; não inventar dados nem significados; "
           "não usar a faixa como rótulo estigmatizante da pessoa."]
    if sp.band == "alta":
        pol.append("- Em faixa alta, o apoio deve incluir o encaminhamento a contato humano.")
    b4 = "\n".join(["[LIMITAÇÕES E POLÍTICA]"] + pol)

    ctx = Context(sp.record_id, sp.band, rate, n, conds, tuple(factors), dict(zip(BLOCKS, (b1, b2, b3, b4))))
    validate_context(ctx, sp, catalog_index)
    return ctx
