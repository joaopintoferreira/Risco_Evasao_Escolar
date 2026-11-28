"""F3: árvore final fixada na F2 e contagens NÃO ponderadas por nó (só treino).

Fundamentação: CLAUDE.md §9.2 (decision_path, delta por nó, fração observada não ponderada), §10 (F3); Transc. T3;
docs/DECISIONS.md (modelo final, §3d). Anti-vazamento: usa SOMENTE `train_indices`; o hold-out não é referenciado.
Identidade: não existe artefacto serializado da árvore da F2 (foi treinada em memória em eval_holdout.py). A árvore é
reconstruída com os mesmos dados, hiperparâmetros e seed (determinístico); a identidade é verificada contra o código
usado no hold-out (tests/test_explain.py) e fixada por um hash estrutural em data/processed/f3_tree_nodes.json.
"""
import hashlib
import json
from dataclasses import dataclass

import numpy as np
from sklearn.tree import DecisionTreeClassifier

from src.common.config import ROOT
from src.data.catalog import load_catalog, select_columns
from src.data.loader import binary_target, load_raw
from src.data.split import train_indices


@dataclass
class FinalTree:
    model: DecisionTreeClassifier
    columns: list
    n: np.ndarray       # observações de treino que chegam a cada nó
    pos: np.ndarray     # Dropout (não ponderado) entre elas
    frac: np.ndarray    # pos / n
    train_pos: np.ndarray
    X_train: np.ndarray
    y_train: np.ndarray
    sha256: str


def tree_hash(model: DecisionTreeClassifier) -> str:
    t, h = model.tree_, hashlib.sha256()
    for a in (t.children_left, t.children_right, t.feature, t.threshold, t.n_node_samples, t.value.reshape(t.node_count, -1)):
        h.update(np.ascontiguousarray(a).tobytes())
    return h.hexdigest()


def build_final_tree(cfg: dict, df=None) -> FinalTree:
    fm = cfg["final_model"]
    df = load_raw(cfg) if df is None else df
    cols = select_columns(load_catalog(cfg), fm["scenario"], fm["feature_set"])
    tr = np.array(train_indices(cfg))
    X, y = df.iloc[tr][cols].to_numpy(dtype=float), binary_target(df, cfg).to_numpy()[tr]
    model = DecisionTreeClassifier(max_depth=fm["max_depth"], min_samples_leaf=fm["min_samples_leaf"],
                                   class_weight=fm["class_weight"], random_state=fm["random_state"]).fit(X, y)
    ind = model.decision_path(X)
    n = np.asarray(ind.sum(axis=0)).ravel()
    pos = np.asarray(ind[np.flatnonzero(y == 1)].sum(axis=0)).ravel()
    return FinalTree(model, cols, n, pos, pos / n, tr, X, y, tree_hash(model))


def node_table(ft: FinalTree) -> list[dict]:
    t, rows = ft.model.tree_, []
    depth = np.zeros(t.node_count, dtype=int)
    for p in range(t.node_count):
        for c in (t.children_left[p], t.children_right[p]):
            if c != -1:
                depth[c] = depth[p] + 1
    for i in range(t.node_count):
        leaf = t.children_left[i] == -1
        rows.append({"id": i, "depth": int(depth[i]), "is_leaf": bool(leaf), "feature": None if leaf else ft.columns[t.feature[i]],
                     "threshold": None if leaf else float(t.threshold[i]), "left": int(t.children_left[i]), "right": int(t.children_right[i]),
                     "n_train": int(ft.n[i]), "n_dropout_train": int(ft.pos[i]), "frac_dropout_train": float(ft.frac[i])})
    return rows


def artifact_path(cfg: dict):
    return ROOT / cfg["f3"]["tree_artifact"]


def verify_identity(ft: FinalTree, cfg: dict) -> str:
    """Compara o hash estrutural com o artefacto fixado. Levanta ValueError se divergir."""
    stored = json.loads(artifact_path(cfg).read_text(encoding="utf-8"))["tree_sha256"]
    if stored != ft.sha256:
        raise ValueError(f"A árvore reconstruída diverge do artefacto fixado: {ft.sha256} != {stored}")
    return stored
