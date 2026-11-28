import re
from pathlib import Path

import numpy as np
import pytest
from sklearn.tree import DecisionTreeClassifier

from src.models.dimension_probe import case_dimensions, node_fractions
from src.models.evaluate import choose_threshold, leaf_fraction_scores, oof_scores, pick_depth_1se, prf

ROOT = Path(__file__).resolve().parents[1]


def test_only_the_final_evaluation_module_can_open_the_holdout():
    # Anti-vazamento (N1): só eval_holdout.py (avaliação final e única) pode referenciar o acesso ao hold-out.
    for f in (ROOT / "src" / "models").glob("*.py"):
        src = f.read_text(encoding="utf-8")
        if f.name == "eval_holdout.py":
            assert src.count("holdout_indices(cfg, final=True)") == 1  # uma única chamada, dentro de main()
            continue
        assert "holdout_indices" not in src, f.name
        assert not re.search(r"\[\s*[\"']test[\"']\s*\]", src), f.name
        assert "_read" not in src and "load_split" not in src, f.name


def test_choose_threshold_hand_computed():
    # HIPOTÉTICO: y=[0,0,1,1], s=[.1,.4,.35,.8]. Com t=.35: pred=[0,1,1,1] -> P=2/3, R=1, F2 = 5*(2/3)/(4*2/3+1)=0.909 (máximo).
    y = np.array([0, 0, 1, 1]); s = np.array([0.1, 0.4, 0.35, 0.8])
    assert choose_threshold(y, s, 2.0) == pytest.approx(0.35)
    q = prf(y, s, 0.35)
    assert q["recall"] == 1.0 and q["precision"] == pytest.approx(2 / 3) and q["n_pred_pos"] == 3


def test_prf_edge_no_positive_predictions():
    q = prf(np.array([1, 0]), np.array([0.1, 0.2]), 0.9)
    assert q["precision"] == 0.0 and q["recall"] == 0.0 and q["f1"] == 0.0


def test_leaf_fraction_is_unweighted_and_matches_counts():
    # HIPOTÉTICO: uma feature binária; folha x=0 tem 1/4 de positivos, folha x=1 tem 3/4.
    X = np.array([[0]] * 4 + [[1]] * 4, dtype=float); y = np.array([1, 0, 0, 0, 1, 1, 1, 0])
    tree = DecisionTreeClassifier(max_depth=1, class_weight="balanced", random_state=0).fit(X, y)
    sc = leaf_fraction_scores(tree, X, y, np.array([[0.0], [1.0]]))
    assert sc.tolist() == [0.25, 0.75]  # fração observada, não o valor ponderado de predict_proba


def test_oof_covers_each_training_row_exactly_once():
    # HIPOTÉTICO: dados aleatórios; verifica o mapeamento posição-CSV -> posição-treino.
    rng = np.random.default_rng(0); n = 60
    X = rng.random((n, 3)); y = rng.integers(0, 2, n); train_pos = np.arange(n) * 2  # posições "do CSV" não contíguas
    folds = []
    for k in range(3):
        va = train_pos[k::3]; tr = np.setdiff1d(train_pos, va)
        folds.append({"fold": k, "train": tr.tolist(), "val": va.tolist()})
    s, fid = oof_scores("DT-2", 0, X, y, folds, train_pos)
    assert len(s) == n and sorted(set(fid)) == [0, 1, 2] and not np.isnan(s).any()


def test_pick_depth_1se_rule():
    # HIPOTÉTICO: melhor profundidade 4 (média .80, SE ~.0032, corte ~.7968); a 3 (.798) está dentro de 1 SE; a 2 (.70) não.
    v = {2: [0.70] * 5, 3: [0.798] * 5, 4: [0.80, 0.81, 0.79, 0.80, 0.80]}
    assert pick_depth_1se(v) == 3


def test_dimension_probe_marks_risk_nodes_by_attribute_dimension():
    # HIPOTÉTICO: x0 = "acadêmico" (1 = ruim), x1 = "financeiro" (1 = ruim). Só x0 explica o desfecho.
    rng = np.random.default_rng(1); n = 600
    X = rng.integers(0, 2, (n, 2)).astype(float); y = (X[:, 0] == 1).astype(int)
    tree = DecisionTreeClassifier(max_depth=2, random_state=0).fit(X, y)
    dims = case_dimensions(tree, node_fractions(tree, X, y), X, ["academica", "financeira"], 0.02)
    for xi, d in zip(X, dims):
        assert d == ("academica" if xi[0] == 1 else "indefinida")


def test_eval_holdout_function_on_a_training_fold_only():
    # Valida a lógica de avaliação SEM abrir o hold-out: usa um fold de validação do treino como "teste".
    from src.common.config import load_config
    from src.data.catalog import load_catalog, select_columns
    from src.data.loader import binary_target, load_raw
    from src.data.split import cv_folds
    from src.models.eval_holdout import evaluate, fit_final

    cfg = load_config(); df = load_raw(cfg); y = binary_target(df, cfg).to_numpy()
    cols = select_columns(load_catalog(cfg), "S2", "M2"); f = cv_folds(cfg)[0]
    X_tr, y_tr = df.iloc[f["train"]][cols].to_numpy(float), y[f["train"]]
    X_va, y_va = df.iloc[f["val"]][cols].to_numpy(float), y[f["val"]]
    oof = {b: {"taxa_observada": r} for b, r in (("baixa", 0.115), ("média", 0.47), ("alta", 0.907))}
    r = evaluate(cfg, fit_final(cfg, X_tr, y_tr), X_tr, y_tr, X_va, y_va, oof)
    assert r["n"] == len(f["val"]) and sum(b["n"] for b in r["bands"].values()) == r["n"]
    assert sum(b["n_dropout"] for b in r["bands"].values()) == r["n_dropout"]
    assert set(r["thresholds"]) == {"F2", "F1"} and 0.5 < r["auc"] < 1
    assert "faixas_mantêm-se" in r["criterio"]
