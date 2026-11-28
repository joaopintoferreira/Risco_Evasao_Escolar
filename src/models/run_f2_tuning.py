"""F2b: ajuste de RF/XGBoost na CV do treino e margem D3 recalculada. Uso: `python -m src.models.run_f2_tuning`.

Fundamentação: CLAUDE.md §10 (F2), §8.1 (D3); Art. §4.2. Só treino e folds; o hold-out não é referenciado.
Regra de comparação (declarada antes): melhor referência = maior PR-AUC OOF agrupado entre LR, RF ajustada e XGBoost ajustado,
no mesmo cenário (S2) e conjunto (M2). Mostram-se também as margens contra cada referência, para não esconder nenhuma.
A árvore (profundidade 5, decisão do utilizador) cumpre D3 se, nas duas convenções de limiar, delta_recall >= -X e delta_f1 >= -X
(estimativa pontual; os IC por bootstrap são informativos). X=5 é a margem; X=3 é só sensibilidade.
"""
import json
import time

import numpy as np
import pandas as pd

from src.common.config import ROOT, load_config, set_seed
from src.data.catalog import load_catalog, select_columns
from src.data.loader import binary_target, load_raw
from src.data.split import cv_folds, train_indices
from src.models.evaluate import metrics, oof_scores, prf
from src.models.run_f2 import boot_diff, fold_arrays, md
from src.models.tune import TIME_BUDGET_S, search

DEPTH = 5
CONV = (("F2 (beta=2)", "threshold_f2"), ("F1", "threshold_f1"))


def main():
    t0 = time.time()
    cfg = load_config(); seed = cfg["seed"]; set_seed(seed)
    df = load_raw(cfg); cat = load_catalog(cfg)
    y = binary_target(df, cfg).to_numpy()
    train_pos = np.array(train_indices(cfg)); folds = cv_folds(cfg); y = y[train_pos]
    cols = select_columns(cat, "S2", "M2"); X = df.iloc[train_pos][cols].to_numpy(dtype=float)
    rep = ROOT / cfg["paths"]["reports_dir"]; rng = np.random.default_rng(seed)
    deadline = t0 + TIME_BUDGET_S

    scores, search_rows, best_cfg = {}, [], {}
    for kind in ("RF", "XGB"):
        rows, bi, bp, s, fid = search(kind, seed, X, y, folds, train_pos, deadline)
        search_rows += rows; best_cfg[kind] = {"config_id": bi, "params": bp, "selected_is_previous": bi == 0}; scores[kind + "_tuned"] = (s, fid)
    pd.DataFrame(search_rows).to_csv(rep / "f2_tuning_search.csv", index=False)
    # antes do ajuste (configuração fixa anterior), LR e árvore de profundidade 5 com os mesmos folds
    for name, key in (("RF", "RF_before"), ("XGB", "XGB_before"), ("LR", "LR"), (f"DT-{DEPTH}", "TREE")):
        scores[key] = oof_scores(name, seed, X, y, folds, train_pos)
    res = {k: metrics(y, s, f) for k, (s, f) in scores.items()}
    tab = pd.DataFrame([{"model": k, **{c: v[c] for c in ("auc", "pr_auc", "threshold_f2", "recall", "f1", "threshold_f1", "f1opt_recall", "f1opt_f1", "fold_pr_auc_mean", "fold_pr_auc_sd", "fold_recall_sd", "fold_f1_sd")}} for k, v in res.items()])
    tab.to_csv(rep / "f2_tuning_oof_before_after.csv", index=False)

    refs = ["LR", "RF_tuned", "XGB_tuned"]
    best_ref = max(refs, key=lambda k: res[k]["pr_auc"])
    tree = res["TREE"]; s_t, f_t = scores["TREE"]; m_rows = []
    for ref in refs:
        s_r, f_r = scores[ref]
        for conv, key in CONV:
            ta, tb = tree[key], res[ref][key]; pa, pb = prf(y, s_t, ta), prf(y, s_r, tb)
            rt, ft = fold_arrays(y, s_t, f_t, ta); rr, fr = fold_arrays(y, s_r, f_r, tb)
            ci_rec, ci_f1 = boot_diff(y, s_t, ta, s_r, tb, rng)
            m_rows.append({"reference": ref, "is_best_ref": ref == best_ref, "convention": conv,
                           "recall_tree": pa["recall"], "recall_ref": pb["recall"], "d_recall": pa["recall"] - pb["recall"],
                           "d_recall_ci_lo": ci_rec[0], "d_recall_ci_hi": ci_rec[1], "fold_sd_d_recall": float(np.std(rt - rr, ddof=1)),
                           "f1_tree": pa["f1"], "f1_ref": pb["f1"], "d_f1": pa["f1"] - pb["f1"],
                           "d_f1_ci_lo": ci_f1[0], "d_f1_ci_hi": ci_f1[1], "fold_sd_d_f1": float(np.std(ft - fr, ddof=1)),
                           "d_auc": tree["auc"] - res[ref]["auc"], "d_pr_auc": tree["pr_auc"] - res[ref]["pr_auc"]})
    marg = pd.DataFrame(m_rows); marg.to_csv(rep / "f2_margin_tuned_S2_M2_DT5.csv", index=False)

    sens = []
    b = marg[marg.is_best_ref]
    for X_ in (5, 3):
        for _, r in b.iterrows():
            sens.append({"X_pp": X_, "convention": r.convention, "d_recall_pp": 100 * r.d_recall, "recall_ok": bool(100 * r.d_recall >= -X_),
                         "d_f1_pp": 100 * r.d_f1, "f1_ok": bool(100 * r.d_f1 >= -X_)})
        sens.append({"X_pp": X_, "convention": "TODAS (as 4 verificações)", "d_recall_pp": np.nan, "recall_ok": bool(all(x["recall_ok"] and x["f1_ok"] for x in sens[-2:])), "d_f1_pp": np.nan, "f1_ok": np.nan})
    pd.DataFrame(sens).to_csv(rep / "f2_margin_sensitivity.csv", index=False)

    out = {"best_config": best_cfg, "best_reference": best_ref, "n_configs_evaluated": int(sum(1 for r in search_rows if r["params"].startswith("{"))),
           "elapsed_s": round(time.time() - t0, 1), "tree_depth": DEPTH,
           "tree_thresholds": {"f2": tree["threshold_f2"], "f1": tree["threshold_f1"]}}
    (rep / "f2_tuning_summary.json").write_text(json.dumps(out, indent=2, default=str), encoding="utf-8")
    (rep / "f2_tuning_report.md").write_text("\n".join([
        "# F2b: ajuste de RF/XGBoost e margem D3 (S2/M2, árvore de profundidade 5)", "",
        "Só treino e CV de 5 folds. O hold-out não foi aberto.", "",
        "## Busca", "", md(pd.DataFrame(search_rows).drop(columns=["is_previous"], errors="ignore").sort_values(["model", "pr_auc_fold_mean"], ascending=[True, False])), "",
        "## OOF antes e depois do ajuste", "", md(tab), "",
        "## Margem da árvore (prof. 5)", "", md(marg), "", "## Sensibilidade (referência = melhor)", "", md(pd.DataFrame(sens))]), encoding="utf-8")
    print(json.dumps(out, indent=2, default=str))


if __name__ == "__main__":
    main()
