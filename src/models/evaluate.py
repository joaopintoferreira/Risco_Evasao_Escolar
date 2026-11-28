"""F2: modelos, CV estratificada (só no treino), limiar calibrado igual para todos e métricas.

Fundamentação: CLAUDE.md §10 (F2), §6 (cuidado: limiar igual para todos), §7.4; Art. §3.2 e §4.2 (precisão, recall,
F1, AUC; limiar conforme o custo de falsos negativos), §4.8 (comparar LR, árvore, RF e XGBoost).
Anti-vazamento: este módulo só lê índices de treino e folds. O hold-out não é referenciado.
Escolhas [P] (registadas em DECISIONS.md): min_samples_leaf=20 nas árvores; limiar que maximiza F2 (beta=2) nas
predições out-of-fold agrupadas; hiperparâmetros de RF/XGBoost fixos, sem ajuste.
"""
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, precision_recall_curve, roc_auc_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier
from xgboost import XGBClassifier

DEPTHS = (2, 3, 4, 5, 6)
MIN_LEAF = 20
BETA = 2.0


def make_model(name: str, seed: int, y_train: np.ndarray):
    if name == "LR":
        return make_pipeline(StandardScaler(), LogisticRegression(class_weight="balanced", max_iter=2000, random_state=seed))
    if name.startswith("DT-"):
        return DecisionTreeClassifier(max_depth=int(name[3:]), min_samples_leaf=MIN_LEAF, class_weight="balanced", random_state=seed)
    if name == "RF":
        return RandomForestClassifier(n_estimators=300, class_weight="balanced_subsample", n_jobs=-1, random_state=seed)
    if name == "XGB":
        spw = float((y_train == 0).sum() / (y_train == 1).sum())
        return XGBClassifier(n_estimators=300, max_depth=4, learning_rate=0.05, subsample=0.8, colsample_bytree=0.8,
                             scale_pos_weight=spw, tree_method="hist", eval_metric="logloss", n_jobs=-1, random_state=seed)
    raise ValueError(name)


def leaf_fraction_scores(tree: DecisionTreeClassifier, X_fit, y_fit, X_new) -> np.ndarray:
    """Score da árvore = fração NÃO ponderada de Dropout dos estudantes de treino na folha (CLAUDE.md §9.2).
    É monotónica em relação ao predict_proba ponderado (pesos constantes por classe), logo não altera o ranking."""
    leaf_fit, leaf_new = tree.apply(X_fit), tree.apply(X_new)
    n = np.bincount(leaf_fit, minlength=tree.tree_.node_count)
    pos = np.bincount(leaf_fit, weights=y_fit, minlength=tree.tree_.node_count)
    frac = np.divide(pos, n, out=np.zeros(len(n)), where=n > 0)
    return frac[leaf_new]


def fit_score(name: str, seed: int, X_fit, y_fit, X_new) -> np.ndarray:
    m = make_model(name, seed, y_fit).fit(X_fit, y_fit)
    if name.startswith("DT-"):
        return leaf_fraction_scores(m, X_fit, y_fit, X_new)
    return m.predict_proba(X_new)[:, 1]


def oof_scores(name: str, seed: int, X: np.ndarray, y: np.ndarray, folds: list[dict], train_pos: np.ndarray):
    """Predições out-of-fold para as linhas de treino. `folds` usa posições do CSV; `train_pos` mapeia para X/y."""
    where = {p: i for i, p in enumerate(train_pos)}
    s = np.full(len(train_pos), np.nan)
    fold_id = np.full(len(train_pos), -1)
    for f in folds:
        tr = np.array([where[p] for p in f["train"]]); va = np.array([where[p] for p in f["val"]])
        s[va] = fit_score(name, seed, X[tr], y[tr], X[va])
        fold_id[va] = f["fold"]
    assert not np.isnan(s).any()
    return s, fold_id


def choose_threshold(y: np.ndarray, s: np.ndarray, beta: float = BETA) -> float:
    """Limiar que maximiza F-beta nas predições; em empate, o maior limiar. Mesma regra para todos os modelos."""
    p, r, thr = precision_recall_curve(y, s)
    p, r = p[:-1], r[:-1]
    with np.errstate(divide="ignore", invalid="ignore"):
        fb = np.where(p + r > 0, (1 + beta**2) * p * r / (beta**2 * p + r), 0.0)
    best = fb.max()
    return float(thr[np.flatnonzero(np.isclose(fb, best))[-1]])


def prf(y: np.ndarray, s: np.ndarray, t: float) -> dict:
    pred = s >= t
    tp = int((pred & (y == 1)).sum()); fp = int((pred & (y == 0)).sum()); fn = int((~pred & (y == 1)).sum())
    prec = tp / (tp + fp) if tp + fp else 0.0
    rec = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * prec * rec / (prec + rec) if prec + rec else 0.0
    return {"precision": prec, "recall": rec, "f1": f1, "n_pred_pos": int(pred.sum())}


def metrics(y: np.ndarray, s: np.ndarray, fold_id: np.ndarray) -> dict:
    t2, t1 = choose_threshold(y, s, 2.0), choose_threshold(y, s, 1.0)
    out = {"threshold_f2": t2, "threshold_f1": t1, "auc": roc_auc_score(y, s), "pr_auc": average_precision_score(y, s)}
    out.update({f"{k}": v for k, v in prf(y, s, t2).items()})
    out.update({f"f1opt_{k}": v for k, v in prf(y, s, t1).items() if k != "n_pred_pos"})
    per = {"auc": [], "pr_auc": [], "recall": [], "f1": [], "precision": []}
    for k in np.unique(fold_id):
        m = fold_id == k
        per["auc"].append(roc_auc_score(y[m], s[m])); per["pr_auc"].append(average_precision_score(y[m], s[m]))
        r = prf(y[m], s[m], t2)
        for key in ("recall", "f1", "precision"):
            per[key].append(r[key])
    for key, v in per.items():
        out[f"fold_{key}_mean"], out[f"fold_{key}_sd"] = float(np.mean(v)), float(np.std(v, ddof=1))
    out["fold_pr_auc_values"] = per["pr_auc"]
    return out


def pick_depth_1se(pr_auc_by_depth: dict[int, list[float]]) -> int:
    """Regra de 1 erro-padrão sobre o PR-AUC por fold: menor profundidade cuja média fica a 1 SE da melhor."""
    mean = {d: np.mean(v) for d, v in pr_auc_by_depth.items()}
    best = max(mean, key=mean.get)
    se = np.std(pr_auc_by_depth[best], ddof=1) / np.sqrt(len(pr_auc_by_depth[best]))
    return min(d for d in mean if mean[d] >= mean[best] - se)
