"""Agregação por variável do caminho real (apresentação; não altera a árvore, os caminhos nem os deltas por nó da F3).

Fundamentação: decisão do utilizador (2026-10-24, DECISIONS.md §3m). Para cada variável com uma ou mais condições no caminho:
  - intervalo = interseção efetiva das condições (limite inferior exclusivo = maior limiar de ">"; superior inclusivo = menor de "<=");
  - delta líquido = fração não ponderada no ponto FINAL (filho da última condição da variável) menos a fração no ponto INICIAL
    (pai da primeira condição da variável). Não é a soma dos deltas intermédios;
  - classe com o mesmo eps. Limitação: se houver condições de outras variáveis entre a primeira e a última condição da variável,
    o delta líquido inclui o efeito dessas condições intermédias (é a fórmula pedida; fica documentado).
"""
from dataclasses import dataclass

from src.explain.path import StudentPath, classify


@dataclass(frozen=True)
class VariableAggregate:
    feature: str
    n_conditions: int
    first_parent: int
    last_child: int
    frac_start: float
    frac_end: float
    delta_net: float
    klass: str
    lower: float | None   # exclusivo
    upper: float | None   # inclusivo
    contiguous: bool      # False se há condições de outras variáveis entre a primeira e a última


def aggregate_by_variable(sp: StudentPath, eps: float) -> list:
    order, groups = [], {}
    for i, c in enumerate(sp.conditions):
        if c.feature not in groups:
            order.append(c.feature); groups[c.feature] = []
        groups[c.feature].append((i, c))
    out = []
    for f in order:
        idx = [i for i, _ in groups[f]]; cs = [c for _, c in groups[f]]
        lows = [c.threshold for c in cs if c.op == ">"]; ups = [c.threshold for c in cs if c.op == "<="]
        first, last = cs[0], cs[-1]
        d = last.frac_child - first.frac_parent
        out.append(VariableAggregate(f, len(cs), first.parent, last.child, first.frac_parent, last.frac_child, d, classify(d, eps),
                                     max(lows) if lows else None, min(ups) if ups else None, idx == list(range(idx[0], idx[-1] + 1))))
    return out
