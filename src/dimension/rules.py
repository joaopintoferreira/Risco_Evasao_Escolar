"""F5: dimensão de risco determinística por regra, a partir do caminho real da F3. Sem LLM; não escolhe a definição final.

Fórmulas fixadas ANTES do cálculo em docs/DECISIONS.md §3n. Fundamentação: Transc. T2/T4, CLAUDE.md §9.3 e §10 (F5), decisão do utilizador (2026-10-24).
Condição elegível = atributo acionável, não protegido, com dimensão acadêmica ou financeira no catálogo. A dimensão vem do catálogo.
  A : presença de pelo menos uma condição de risco por dimensão.
  B1: S_d = soma dos deltas das condições elegíveis de risco da dimensão d (deltas negativos não compensados); dominância com margem N pp.
  B2: S_d = soma dos deltas líquidos (F4) das variáveis elegíveis com classe agregada de risco (alternativa de sensibilidade).
  B3: S_d = soma dos deltas positivos de todas as condições elegíveis, independente de eps (alternativa de sensibilidade).
"""
from src.explain.aggregate import aggregate_by_variable
from src.explain.path import classify

CATS = ("academica", "financeira", "mista", "sem_fator")
DIMS = ("academica", "financeira")
TOL = 1e-10


def eligible_dim(entry: dict):
    """Dimensão da condição se for elegível; None caso contrário (não acionável, protegido ou fora das duas dimensões)."""
    if entry["protegido"] or not entry["acionavel"] or entry["dimensao"] not in DIMS:
        return None
    return entry["dimensao"]


def classify_A(sp, eps: float, cat: dict, include_nonactionable: bool = False) -> str:
    """Definição A. `include_nonactionable=True` é só o diagnóstico 'estilo F3' (conta credited como acadêmico)."""
    r = {"academica": False, "financeira": False}
    for c in sp.conditions:
        e = cat[c.feature]
        d = (e["dimensao"] if (include_nonactionable and not e["protegido"] and e["dimensao"] in DIMS) else eligible_dim(e))
        if d and classify(c.delta, eps) == "risco":
            r[d] = True
    return "mista" if all(r.values()) else "academica" if r["academica"] else "financeira" if r["financeira"] else "sem_fator"


def contributions(sp, eps: float, cat: dict, mode: str = "B1") -> tuple:
    """(S_acadêmica, S_financeira) segundo B1, B2 ou B3."""
    s = {"academica": 0.0, "financeira": 0.0}
    if mode == "B2":
        for a in aggregate_by_variable(sp, eps):
            d = eligible_dim(cat[a.feature])
            if d and a.klass == "risco":
                s[d] += a.delta_net
    else:
        for c in sp.conditions:
            d = eligible_dim(cat[c.feature])
            if not d:
                continue
            if mode == "B1" and classify(c.delta, eps) == "risco":
                s[d] += c.delta
            elif mode == "B3" and c.delta > 0:
                s[d] += c.delta
    return s["academica"], s["financeira"]


def classify_dominance(s_aca: float, s_fin: float, n_pp: float) -> str:
    """Regra de dominância com margem N (pp). Empate e diferença exatamente N -> mista; sem contribuições -> sem_fator."""
    if s_aca <= TOL and s_fin <= TOL:
        return "sem_fator"
    if s_fin <= TOL:
        return "academica"
    if s_aca <= TOL:
        return "financeira"
    diff, m = round(s_aca - s_fin, 10), n_pp / 100
    return "academica" if diff > m + TOL else "financeira" if -diff > m + TOL else "mista"


def classify_B(sp, eps: float, n_pp: float, cat: dict, mode: str = "B1") -> str:
    return classify_dominance(*contributions(sp, eps, cat, mode), n_pp)
