"""F2b: busca aleatória pequena de hiperparâmetros para RF e XGBoost, DENTRO da CV do treino.

Fundamentação: CLAUDE.md §7.4 (hiperparâmetros só com CV no treino), §10 (F2); Art. §4.2 (comparação com modelos de referência).
Definido ANTES de correr (docs/DECISIONS.md, §3c):
  - Escopo: S2 / M2 (cenário e conjunto da comparação D3). LR não é ajustada (referência fixa).
  - Espaço: ver RF_SPACE e XGB_SPACE. Amostragem: ParameterSampler com seed fixa.
  - Orçamento: no máximo N_RF=15 e N_XGB=25 configurações sorteadas (+ a configuração fixa anterior de cada modelo como candidata),
    5 folds cada, e tempo limite TIME_BUDGET_S (se excedido, a busca para e reporta o que avaliou).
  - Critério de seleção: PR-AUC médio por fold (independente do limiar). Empate: a primeira configuração avaliada.
  - Limitação: a seleção e a avaliação usam os mesmos folds, o que torna as referências ligeiramente otimistas.
    Isso é conservador para a árvore: favorece as referências na margem D3.
Anti-vazamento: só lê índices de treino e folds; não referencia o hold-out.
"""
import time

import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import ParameterSampler
from xgboost import XGBClassifier

N_RF, N_XGB, TIME_BUDGET_S = 15, 25, 900

RF_SPACE = {"n_estimators": [200, 300, 500], "max_depth": [None, 6, 8, 12, 16], "min_samples_leaf": [1, 2, 5, 10, 20],
            "max_features": ["sqrt", 0.3, 0.5, 0.7]}
XGB_SPACE = {"n_estimators": [100, 200, 300, 500], "max_depth": [2, 3, 4, 5, 6], "learning_rate": [0.02, 0.05, 0.1],
             "subsample": [0.6, 0.8, 1.0], "colsample_bytree": [0.5, 0.8, 1.0], "min_child_weight": [1, 3, 5, 10],
             "reg_lambda": [0.5, 1.0, 5.0, 10.0]}
# Configurações fixas usadas antes do ajuste (src/models/evaluate.py), incluídas como candidatas.
RF_PREVIOUS = {"n_estimators": 300, "max_depth": None, "min_samples_leaf": 1, "max_features": "sqrt"}
XGB_PREVIOUS = {"n_estimators": 300, "max_depth": 4, "learning_rate": 0.05, "subsample": 0.8, "colsample_bytree": 0.8,
                "min_child_weight": 1, "reg_lambda": 1.0}


def candidates(kind: str, seed: int) -> list[dict]:
    space, prev, n = (RF_SPACE, RF_PREVIOUS, N_RF) if kind == "RF" else (XGB_SPACE, XGB_PREVIOUS, N_XGB)
    out = [dict(prev)]
    for p in ParameterSampler(space, n_iter=n, random_state=seed):
        if p != prev:
            out.append(dict(p))
    return out


def build(kind: str, params: dict, seed: int, y_train: np.ndarray):
    if kind == "RF":
        return RandomForestClassifier(class_weight="balanced_subsample", n_jobs=-1, random_state=seed, **params)
    spw = float((y_train == 0).sum() / (y_train == 1).sum())
    return XGBClassifier(scale_pos_weight=spw, tree_method="hist", eval_metric="logloss", n_jobs=-1, random_state=seed, **params)


def search(kind: str, seed: int, X: np.ndarray, y: np.ndarray, folds: list[dict], train_pos: np.ndarray, deadline: float):
    """Devolve (linhas de resultado, índice da melhor, scores OOF da melhor, fold_id)."""
    from sklearn.metrics import average_precision_score
    where = {p: i for i, p in enumerate(train_pos)}
    rows, best, best_s, fid_best = [], -1.0, None, None
    for i, params in enumerate(candidates(kind, seed)):
        if time.time() > deadline:
            rows.append({"model": kind, "config_id": i, "params": "NÃO AVALIADA (orçamento de tempo esgotado)", "pr_auc_fold_mean": np.nan})
            continue
        s = np.full(len(train_pos), np.nan); fid = np.full(len(train_pos), -1); per = []
        for f in folds:
            tr = np.array([where[p] for p in f["train"]]); va = np.array([where[p] for p in f["val"]])
            m = build(kind, params, seed, y[tr]).fit(X[tr], y[tr])
            s[va] = m.predict_proba(X[va])[:, 1]; fid[va] = f["fold"]
            per.append(average_precision_score(y[va], s[va]))
        mean = float(np.mean(per))
        rows.append({"model": kind, "config_id": i, "is_previous": i == 0, "params": str(params), "pr_auc_fold_mean": mean, "pr_auc_fold_sd": float(np.std(per, ddof=1))})
        if mean > best:
            best, best_s, fid_best, best_i, best_params = mean, s.copy(), fid.copy(), i, params
    return rows, best_i, best_params, best_s, fid_best
