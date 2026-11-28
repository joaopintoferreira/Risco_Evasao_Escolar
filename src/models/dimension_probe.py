"""SONDA EXPLORATÓRIA (não é a F3 nem a F5): dimensão de risco por caminho da árvore.

Serve só para antecipar o que a D8 vai encontrar (pedido do utilizador no fim da F2). Fundamentação: Transc. T2/T4,
CLAUDE.md §6-c e §9.3. Para cada nó do caminho: delta = fração (não ponderada) de Dropout no filho − no pai, calculada
sobre o treino que ajustou a árvore. Nó de risco: delta > eps. Dimensão do caso = dimensões dos atributos dos nós de
risco: academica, financeira, mista (ambas) ou indefinida (nenhum nó de risco). eps é parâmetro (CLAUDE.md §6-c).
A F3 (caminho) e a F5 (classificador) refarão isto com os seus próprios testes.
"""
import numpy as np


def node_fractions(tree, X_fit, y_fit) -> np.ndarray:
    ind = tree.decision_path(X_fit)
    n = np.asarray(ind.sum(axis=0)).ravel()
    pos = np.asarray(ind[np.flatnonzero(y_fit == 1)].sum(axis=0)).ravel()
    return np.divide(pos, n, out=np.zeros(len(n)), where=n > 0)


def case_dimensions(tree, frac, X_new, feature_dim: list[str | None], eps: float) -> list[str]:
    t = tree.tree_
    parent = np.full(t.node_count, -1)
    for p in range(t.node_count):
        for c in (t.children_left[p], t.children_right[p]):
            if c != -1:
                parent[c] = p
    ind = tree.decision_path(X_new).tocsr()
    out = []
    for i in range(X_new.shape[0]):
        dims = set()
        for node in ind.indices[ind.indptr[i]:ind.indptr[i + 1]]:
            p = parent[node]
            if p != -1 and frac[node] - frac[p] > eps:
                dims.add(feature_dim[t.feature[p]])
        dims.discard(None)
        out.append("mista" if len(dims) > 1 else next(iter(dims)) if dims else "indefinida")
    return out
