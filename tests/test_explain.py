import json
import re
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from sklearn.tree import export_text

from src.common.config import ROOT, load_config
from src.data.catalog import load_catalog
from src.data.loader import load_raw
from src.data.split import train_indices
from src.explain.path import band_of, classify, extract_path, goes_left, load_band_rates, record_id
from src.explain.tree import artifact_path, build_final_tree, node_table, tree_hash, verify_identity
from src.models.band_rates import band_of as band_of_f2

PROTECTED = {"Marital status", "Nacionality", "Gender", "International", "Educational special needs", "Age at enrollment"}


@pytest.fixture(scope="module")
def cfg():
    return load_config()


@pytest.fixture(scope="module")
def ft(cfg):
    return build_final_tree(cfg, load_raw(cfg))


@pytest.fixture(scope="module")
def leaf_paths(cfg, ft):
    eps, cuts = cfg["f3"]["eps"], cfg["bands"]["cuts"]
    leaves = ft.model.apply(ft.X_train)
    return {int(lf): extract_path(ft, ft.X_train[int(np.flatnonzero(leaves == lf)[0])], "x", eps, cuts) for lf in set(leaves.tolist())}


def _mask(ft, conds):
    m = np.ones(len(ft.X_train), dtype=bool)
    for c in conds:
        col = ft.columns.index(c.feature)
        left = ft.X_train[:, col].astype(np.float32).astype(np.float64) <= c.threshold
        m &= left if c.op == "<=" else ~left
    return m


def test_1_conditions_reconstruct_leaf_and_prediction(ft, leaf_paths):
    leaves = ft.model.apply(ft.X_train); pred = ft.model.predict(ft.X_train)
    for lf, sp in leaf_paths.items():
        m = _mask(ft, sp.conditions)
        assert (m == (leaves == lf)).all()  # a conjunção das condições identifica exatamente a folha
        cls = int(np.argmax(ft.model.tree_.value[lf][0]))
        assert (pred[m] == ft.model.classes_[cls]).all()  # predição reconstruída = predição do modelo original


def test_1b_every_sampled_student_satisfies_own_conditions(cfg, ft):
    eps, cuts = cfg["f3"]["eps"], cfg["bands"]["cuts"]
    for i in range(0, len(ft.X_train), 25):
        sp = extract_path(ft, ft.X_train[i], record_id(ft.train_pos[i]), eps, cuts)
        assert sp.leaf == int(ft.model.apply(ft.X_train[i:i + 1])[0])
        assert all(goes_left(ft.X_train[i][ft.columns.index(c.feature)], c.threshold) == (c.op == "<=") for c in sp.conditions)


def _parse_export_text(text):
    leaves, stack = [], []
    for line in text.splitlines():
        depth = line.count("|   "); body = line.split("|--- ", 1)[1]
        stack = stack[:depth]
        if body.startswith("class:"):
            leaves.append((list(stack), int(body.split(":")[1])))
        else:
            m = re.match(r"(.+?) (<=|>)\s+(-?\d+\.\d+)$", body)
            stack.append((m.group(1), m.group(2), m.group(3)))
    return leaves


def test_2_agrees_with_export_text(ft, leaf_paths):
    parsed = _parse_export_text(export_text(ft.model, feature_names=ft.columns, decimals=2))
    assert len(parsed) == len(leaf_paths) == ft.model.get_n_leaves()
    for (conds, cls), lf in zip(parsed, sorted(leaf_paths)):  # export_text e os ids dos nós seguem a mesma ordem
        mine = [(c.feature, c.op, f"{c.threshold:.2f}") for c in leaf_paths[lf].conditions]
        assert conds == mine
        assert cls == int(ft.model.classes_[np.argmax(ft.model.tree_.value[lf][0])])


def test_3_no_protected_attribute_in_paths_or_artifacts(cfg, ft, leaf_paths):
    cat = {f["nome"]: f for f in load_catalog(cfg)}
    for sp in leaf_paths.values():
        for c in sp.conditions:
            assert c.feature not in PROTECTED and cat[c.feature]["entra_no_caminho_explicativo"] and not cat[c.feature]["protegido"]
    art = json.loads(artifact_path(cfg).read_text(encoding="utf-8"))
    txt = json.dumps(art, ensure_ascii=False)
    assert not any(p in txt for p in PROTECTED)
    assert set(ft.columns).isdisjoint(PROTECTED)


def test_4_nodes_come_from_decision_path(cfg, ft):
    eps, cuts = cfg["f3"]["eps"], cfg["bands"]["cuts"]; t = ft.model.tree_
    for i in range(0, len(ft.X_train), 40):
        sp = extract_path(ft, ft.X_train[i], "x", eps, cuts)
        assert list(sp.nodes) == ft.model.decision_path(ft.X_train[i:i + 1]).indices.tolist()
        assert sp.nodes[0] == 0 and t.children_left[sp.nodes[-1]] == -1
        assert [(c.parent, c.child) for c in sp.conditions] == list(zip(sp.nodes[:-1], sp.nodes[1:]))
        assert all(c.child in (t.children_left[c.parent], t.children_right[c.parent]) for c in sp.conditions)


def test_5_counts_are_unweighted_and_match_training_set(cfg, ft):
    t = ft.model.tree_; y = ft.y_train

    def walk(node, mask):
        assert int(mask.sum()) == ft.n[node] and int(y[mask].sum()) == ft.pos[node]
        if t.children_left[node] != -1:
            left = ft.X_train[:, t.feature[node]].astype(np.float32).astype(np.float64) <= t.threshold[node]
            walk(t.children_left[node], mask & left); walk(t.children_right[node], mask & ~left)

    walk(0, np.ones(len(y), dtype=bool))
    leaves = [i for i in range(t.node_count) if t.children_left[i] == -1]
    assert ft.n[0] == len(y) == 3539 and ft.frac[0] == pytest.approx(y.mean())
    assert ft.n[leaves].sum() == 3539 and (ft.n[leaves] >= cfg["final_model"]["min_samples_leaf"]).all()
    # com class_weight='balanced', predict_proba ponderado NÃO coincide com a fração observada: não pode ser usado como tal
    proba = ft.model.predict_proba(ft.X_train)[:, 1]; obs = ft.frac[ft.model.apply(ft.X_train)]
    assert not np.allclose(proba, obs)


def test_6_delta_and_classification_use_eps_0_05(cfg, ft, leaf_paths):
    assert cfg["f3"]["eps"] == 0.05 and cfg["f3"]["eps_alt"] == 0.02
    eps = cfg["f3"]["eps"]
    assert classify(0.05, eps) == "neutro" and classify(0.0501, eps) == "risco"
    assert classify(-0.05, eps) == "neutro" and classify(-0.0501, eps) == "protetor" and classify(0.0, eps) == "neutro"
    for sp in leaf_paths.values():
        for c in sp.conditions:
            assert c.delta == pytest.approx(ft.frac[c.child] - ft.frac[c.parent])
            assert c.klass == classify(c.delta, eps)
            assert c.n_child == ft.n[c.child] and c.n_parent == ft.n[c.parent]


def test_7_band_boundaries(cfg, leaf_paths):
    cuts = cfg["bands"]["cuts"]; assert cuts == [0.3, 0.7]
    assert band_of(0.2999, cuts) == "baixa" and band_of(0.3, cuts) == "média"
    assert band_of(0.6999, cuts) == "média" and band_of(0.7, cuts) == "alta" and band_of(0.0, cuts) == "baixa" and band_of(1.0, cuts) == "alta"
    for s in np.linspace(0, 1, 101):
        assert band_of(s, cuts) == band_of_f2(s, cuts)  # mesma regra que a F2
    for sp in leaf_paths.values():
        assert sp.band == band_of(sp.frac_leaf, cuts)
    assert set(load_band_rates(cfg)) == {"baixa", "média", "alta"}


def test_8_holdout_untouched(cfg, ft):
    forbidden = ("holdout_indices", "_read(", "load_split", "final=True")
    for pkg in ("explain", "context"):
        for f in (ROOT / "src" / pkg).glob("*.py"):
            src = f.read_text(encoding="utf-8")
            assert not any(w in src for w in forbidden), f.name
            assert not re.search(r"\[\s*[\"']test[\"']\s*\]", src), f.name
    assert set(ft.train_pos.tolist()) == set(train_indices(cfg))  # só treino
    reg = ROOT / cfg["paths"]["holdout_registry"]
    before = reg.read_text(encoding="utf-8")
    build_final_tree(cfg)
    assert reg.read_text(encoding="utf-8") == before  # construir a árvore não toca no registo


def test_9_tree_identity(cfg, ft):
    verify_identity(ft, cfg)  # contra o hash fixado no artefacto
    from src.models.eval_holdout import fit_final  # o código usado no hold-out (apenas a função de treino)
    assert tree_hash(fit_final(cfg, ft.X_train, ft.y_train)) == ft.sha256
    assert tree_hash(build_final_tree(cfg).model) == ft.sha256  # determinístico
    art = json.loads(artifact_path(cfg).read_text(encoding="utf-8"))
    assert art["n_train"] == 3539 and art["final_model"] == cfg["final_model"]
    assert len(art["nodes"]) == ft.model.tree_.node_count == len(node_table(ft))


def test_path_types_file_matches_training_set(cfg, ft):
    pt = pd.read_csv(ROOT / cfg["f3"]["path_types_file"])
    assert pt.n_train.sum() == 3539 and len(pt) == ft.model.get_n_leaves()
    assert pt.path.is_unique  # caminhos canónicos distintos = folhas distintas
    assert not pt.path.str.contains("|".join(PROTECTED)).any()
