"""F3: caminho de decisão individual (explicação factual, sem causalidade).

Fundamentação: CLAUDE.md §9.2, §9.5 (separação entre explicação e ação); Transc. T3; Art. §4.5.
Cada condição usa `decision_path` do scikit-learn. Frações e contagens são NÃO ponderadas, calculadas sobre o treino que chega
ao nó. A classificação risco/protetor/neutro descreve a variação da fração observada de Dropout, não um efeito causal.
Faixas: cortes de configs/config.yaml; taxa da faixa vem dos valores OOF aprovados na F2, nunca da fração individual da folha.
"""
import json
from dataclasses import dataclass

import numpy as np

from src.common.config import ROOT
from src.explain.tree import FinalTree


def classify(delta: float, eps: float) -> str:
    """> eps: risco; < -eps: protetor; |delta| <= eps: neutro (fronteiras exatas são neutras)."""
    return "risco" if delta > eps else "protetor" if delta < -eps else "neutro"


def band_of(score: float, cuts: list) -> str:
    return "baixa" if score < cuts[0] else "média" if score < cuts[1] else "alta"


def goes_left(value: float, threshold: float) -> bool:
    """Replica o scikit-learn: o valor é convertido para float32 e comparado em double com o limiar."""
    return float(np.float32(value)) <= threshold


@dataclass(frozen=True)
class Condition:
    parent: int
    child: int
    feature: str
    threshold: float
    op: str            # "<=" (esquerda) ou ">" (direita)
    observed: float    # valor do estudante: SÓ para auditoria interna (não vai ao contexto)
    n_parent: int
    frac_parent: float
    n_child: int
    frac_child: float
    delta: float
    klass: str         # risco | protetor | neutro (com eps de configs/config.yaml)


@dataclass(frozen=True)
class StudentPath:
    record_id: str
    nodes: tuple
    conditions: tuple
    leaf: int
    n_leaf: int
    frac_leaf: float   # interno: nunca mostrado ao estudante
    band: str

    def signature(self) -> str:
        return " & ".join(f"{c.feature} {c.op} {c.threshold:.6g}" for c in self.conditions)


def record_id(csv_position: int) -> str:
    """Identificador técnico anonimizado: posição 0-based do registo no CSV (sem nome nem ID pessoal)."""
    return f"UCI-{int(csv_position):04d}"


def extract_path(ft: FinalTree, x: np.ndarray, rec_id: str, eps: float, cuts: list) -> StudentPath:
    t = ft.model.tree_
    nodes = ft.model.decision_path(np.asarray(x, dtype=float).reshape(1, -1)).indices.tolist()
    conds = []
    for p, c in zip(nodes[:-1], nodes[1:]):
        f = int(t.feature[p]); thr = float(t.threshold[p])
        left = c == t.children_left[p]
        assert left == goes_left(x[f], thr), "decision_path inconsistente com a condição"
        d = float(ft.frac[c] - ft.frac[p])
        conds.append(Condition(p, c, ft.columns[f], thr, "<=" if left else ">", float(x[f]), int(ft.n[p]), float(ft.frac[p]),
                               int(ft.n[c]), float(ft.frac[c]), d, classify(d, eps)))
    leaf = nodes[-1]
    return StudentPath(rec_id, tuple(nodes), tuple(conds), leaf, int(ft.n[leaf]), float(ft.frac[leaf]), band_of(float(ft.frac[leaf]), cuts))


def load_band_rates(cfg: dict) -> dict:
    return json.loads((ROOT / cfg["paths"]["band_rates_file"]).read_text(encoding="utf-8"))["faixas"]
