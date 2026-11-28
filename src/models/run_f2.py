"""F2: comparação de modelos nos cenários S1/S2/S3 e conjuntos M0/M1/M2. Uso: `python -m src.models.run_f2`.

Fundamentação: CLAUDE.md §10 (F2); Art. §4.8. Usa SOMENTE o treino e os folds de N1. O hold-out não é aberto aqui:
só será aberto pela função de acesso final do módulo de split, depois de D3, modelo e limiar estarem aprovados.
Gera tabelas em reports/f2_*.csv e reports/f2_report.md. Nenhuma tabela decide nada sozinha: as propostas vão ao utilizador.
"""
import json
import time

import numpy as np
import pandas as pd

from src.common.config import ROOT, load_config, set_seed
from src.data.catalog import load_catalog, select_columns
from src.data.loader import binary_target, load_raw
from src.data.split import cv_folds, train_indices
from src.models.dimension_probe import case_dimensions, node_fractions
from src.models.evaluate import DEPTHS, leaf_fraction_scores, make_model, metrics, oof_scores, pick_depth_1se, prf

REFS = ("LR", "RF", "XGB")
SETS = ("M0", "M1", "M2")
SCENARIOS = ("S1", "S2", "S3")
EPS = (0.0, 0.02, 0.05)
B = 2000
BAND_CUTS = (0.3, 0.7)  # [P] proposta: coincide com os degraus da taxa observada por faixa de score (ver f2_risk_bins_S2_M2.csv)


def wilson(k, n, z=1.96):
    if n == 0:
        return (np.nan, np.nan)
    p = k / n; d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d; h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (c - h, c + h)


def fold_arrays(y, s, fid, t):
    r, f = [], []
    for k in np.unique(fid):
        m = fid == k
        q = prf(y[m], s[m], t); r.append(q["recall"]); f.append(q["f1"])
    return np.array(r), np.array(f)


def boot_diff(y, s_a, t_a, s_b, t_b, rng):
    n = len(y); d_rec, d_f1 = [], []
    for _ in range(B):
        i = rng.integers(0, n, n)
        a, b = prf(y[i], s_a[i], t_a), prf(y[i], s_b[i], t_b)
        d_rec.append(a["recall"] - b["recall"]); d_f1.append(a["f1"] - b["f1"])
    q = lambda v: [float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))]
    return q(d_rec), q(d_f1)


def md(df: pd.DataFrame, floatfmt="{:.3f}") -> str:
    cols = list(df.columns)
    rows = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    for _, r in df.iterrows():
        rows.append("| " + " | ".join(floatfmt.format(v) if isinstance(v, (float, np.floating)) else str(v) for v in r) + " |")
    return "\n".join(rows)


def main():
    t0 = time.time()
    cfg = load_config(); seed = cfg["seed"]; set_seed(seed)
    df = load_raw(cfg); cat = load_catalog(cfg)
    y_all = binary_target(df, cfg).to_numpy()
    train_pos = np.array(train_indices(cfg)); folds = cv_folds(cfg)
    y = y_all[train_pos]
    rng = np.random.default_rng(seed)
    rows, store = [], {}
    for sc in SCENARIOS:
        for st in SETS:
            cols = select_columns(cat, sc, st)
            X = df.iloc[train_pos][cols].to_numpy(dtype=float)
            for name in ("LR", *[f"DT-{d}" for d in DEPTHS], "RF", "XGB"):
                s, fid = oof_scores(name, seed, X, y, folds, train_pos)
                store[(sc, st, name)] = (s, fid)
                m = metrics(y, s, fid)
                rows.append({"scenario": sc, "feature_set": st, "n_features": len(cols), "model": name, **m})
    res = pd.DataFrame(rows)
    rep = ROOT / cfg["paths"]["reports_dir"]
    res.drop(columns="fold_pr_auc_values").to_csv(rep / "f2_model_comparison.csv", index=False)

    # profundidade por 1 SE e margem (todas as profundidades) contra a melhor referência, em duas convenções de limiar
    chosen, margin_rows = {}, []
    for sc in SCENARIOS:
        for st in SETS:
            sub = res[(res.scenario == sc) & (res.feature_set == st)]
            chosen[(sc, st)] = pick_depth_1se({dd: sub[sub.model == f"DT-{dd}"].iloc[0].fold_pr_auc_values for dd in DEPTHS})
            refs = sub[sub.model.isin(REFS)]
            ref = refs.loc[refs.pr_auc.idxmax()]  # melhor referência = maior PR-AUC (independente do limiar)
            for dd in DEPTHS:
                tr = sub[sub.model == f"DT-{dd}"].iloc[0]
                (s_t, f_t), (s_r, f_r) = store[(sc, st, f"DT-{dd}")], store[(sc, st, ref.model)]
                for conv, key in (("F2 (beta=2)", "threshold_f2"), ("F1", "threshold_f1")):
                    ta, tb = tr[key], ref[key]
                    pa, pb = prf(y, s_t, ta), prf(y, s_r, tb)
                    rt, ft = fold_arrays(y, s_t, f_t, ta); rr, fr = fold_arrays(y, s_r, f_r, tb)
                    ci_rec, ci_f1 = boot_diff(y, s_t, ta, s_r, tb, rng)
                    margin_rows.append({"scenario": sc, "feature_set": st, "tree": f"DT-{dd}", "chosen_1se": dd == chosen[(sc, st)],
                                        "best_ref": ref.model, "threshold_rule": conv,
                                        "recall_tree": pa["recall"], "recall_ref": pb["recall"], "f1_tree": pa["f1"], "f1_ref": pb["f1"],
                                        "d_recall": pa["recall"] - pb["recall"], "d_recall_ci_lo": ci_rec[0], "d_recall_ci_hi": ci_rec[1],
                                        "d_f1": pa["f1"] - pb["f1"], "d_f1_ci_lo": ci_f1[0], "d_f1_ci_hi": ci_f1[1],
                                        "d_auc": tr.auc - ref.auc, "d_pr_auc": tr.pr_auc - ref.pr_auc,
                                        "fold_sd_d_recall": float(np.std(rt - rr, ddof=1)), "fold_sd_d_f1": float(np.std(ft - fr, ddof=1))})
    marg = pd.DataFrame(margin_rows); marg.to_csv(rep / "f2_margin.csv", index=False)
    depth_tab = res[res.model.str.startswith("DT-")][["scenario", "feature_set", "model", "n_features", "auc", "pr_auc", "recall", "precision", "f1", "fold_pr_auc_mean", "fold_pr_auc_sd"]].copy()
    depth_tab["chosen_1se"] = [chosen[(a, b)] == int(m[3:]) for a, b, m in zip(depth_tab.scenario, depth_tab.feature_set, depth_tab.model)]
    depth_tab.to_csv(rep / "f2_tree_depth.csv", index=False)

    # S2/M2: faixas de risco e sonda de dimensão (exploratória) para as profundidades candidatas
    sc, st = "S2", "M2"
    cols = select_columns(cat, sc, st); X = df.iloc[train_pos][cols].to_numpy(dtype=float)
    fdim = [next((f["dimensao"] for f in cat if f["nome"] == c), None) for c in cols]
    fdim = [x if x in ("academica", "financeira") else None for x in fdim]
    where = {p: i for i, p in enumerate(train_pos)}; probe, bins = [], []
    edges = np.round(np.arange(0, 1.0001, 0.1), 1)
    for d in (4, 5, 6):
        name = f"DT-{d}"; s, fid = store[(sc, st, name)]
        t2 = float(res[(res.scenario == sc) & (res.feature_set == st) & (res.model == name)].iloc[0].threshold_f2)
        for lo, hi in zip(edges[:-1], edges[1:]):
            m = (s >= lo) & ((s < hi) if hi < 1 else (s <= hi)); k, n = int(y[m].sum()), int(m.sum()); ci = wilson(k, n)
            bins.append({"depth": d, "score_min": lo, "score_max": hi, "n": n, "n_dropout": k, "obs_rate": k / n if n else np.nan, "ci_lo": ci[0], "ci_hi": ci[1]})
        for eps in EPS:
            lab = np.empty(len(train_pos), dtype=object)
            for f in folds:
                tr = np.array([where[p] for p in f["train"]]); va = np.array([where[p] for p in f["val"]])
                tree = make_model(name, seed, y[tr]).fit(X[tr], y[tr])
                lab[va] = case_dimensions(tree, node_fractions(tree, X[tr], y[tr]), X[va], fdim, eps)
            full = make_model(name, seed, y).fit(X, y)
            lab_full = np.array(case_dimensions(full, node_fractions(full, X, y), X, fdim, eps), dtype=object)
            pos_full = leaf_fraction_scores(full, X, y, X) >= t2
            for src, labels, pos in (("OOF (treino, 5 folds)", lab, s >= t2), ("árvore final no treino (in-sample)", lab_full, pos_full)):
                vc = pd.Series(labels[pos]).value_counts()
                for dim in ("academica", "financeira", "mista", "indefinida"):
                    probe.append({"depth": d, "eps": eps, "origem": src, "n_pred_pos": int(pos.sum()), "dimensao": dim, "n": int(vc.get(dim, 0)), "pct": 100 * vc.get(dim, 0) / pos.sum()})
    pd.DataFrame(bins).to_csv(rep / "f2_risk_bins_S2_M2.csv", index=False)
    pd.DataFrame(probe).to_csv(rep / "f2_dimension_probe_S2_M2.csv", index=False)
    d = chosen[(sc, st)]; name = f"DT-{d}"; t2 = float(res[(res.scenario == sc) & (res.feature_set == st) & (res.model == name)].iloc[0].threshold_f2)

    full = make_model(name, seed, y).fit(X, y); rf = make_model("RF", seed, y).fit(X, y)
    imp = pd.DataFrame({"feature": cols, f"importance_{name}": full.feature_importances_, "importance_RF": rf.feature_importances_}).sort_values(f"importance_{name}", ascending=False)
    imp.to_csv(rep / "f2_importances_S2_M2.csv", index=False)

    # faixas qualitativas propostas (cortes em BAND_CUTS) sobre as predições out-of-fold, para as profundidades candidatas
    band_rows, op_rows = [], []
    for d in (4, 5, 6):
        s, _ = store[("S2", "M2", f"DT-{d}")]
        names = ("baixa", "média", "alta"); lo_hi = [(0.0, BAND_CUTS[0]), (BAND_CUTS[0], BAND_CUTS[1]), (BAND_CUTS[1], 1.0001)]
        for nm, (lo, hi) in zip(names, lo_hi):
            m = (s >= lo) & (s < hi); k, n = int(y[m].sum()), int(m.sum()); ci = wilson(k, n)
            band_rows.append({"depth": d, "faixa": nm, "score_min": lo, "score_max": min(hi, 1.0), "n": n, "n_dropout": k, "obs_rate": k / n, "ci_lo": ci[0], "ci_hi": ci[1]})
        for cut in BAND_CUTS:
            q = prf(y, s, cut); op_rows.append({"depth": d, "cut": cut, "n_pred_pos": q["n_pred_pos"], "precision": q["precision"], "recall": q["recall"]})
    pd.DataFrame(band_rows).to_csv(rep / "f2_bands_S2_M2.csv", index=False)
    pd.DataFrame(op_rows).to_csv(rep / "f2_cut_operating_points_S2_M2.csv", index=False)

    sub = res[(res.scenario == "S2") & (res.feature_set == "M2")]
    onese = {}
    for dd in DEPTHS:
        v = sub[sub.model == f"DT-{dd}"].iloc[0].fold_pr_auc_values; onese[dd] = {"pr_auc_fold_mean": float(np.mean(v)), "pr_auc_fold_sd": float(np.std(v, ddof=1))}
    best = max(onese, key=lambda k: onese[k]["pr_auc_fold_mean"]); se = onese[best]["pr_auc_fold_sd"] / np.sqrt(5)
    summary = {"chosen_depth": {f"{a}/{b}": v for (a, b), v in chosen.items()}, "threshold_f2_S2_M2_tree": t2,
               "onese_S2_M2": {"by_depth": onese, "best_depth": best, "se_of_best": se, "cutoff": onese[best]["pr_auc_fold_mean"] - se},
               "band_cuts": BAND_CUTS, "elapsed_s": round(time.time() - t0, 1)}
    (rep / "f2_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    cols_show = ["model", "n_features", "auc", "pr_auc", "threshold_f2", "precision", "recall", "f1", "n_pred_pos", "f1opt_recall", "f1opt_f1"]
    L = ["# F2: comparação de modelos (treino, CV estratificada de 5 folds)", "",
         "Gerado por `python -m src.models.run_f2`. **O hold-out não foi aberto.** Todas as métricas são out-of-fold agrupadas, no treino.",
         "Limiar: maximiza F2 (beta=2) nas predições out-of-fold, igual para todos os modelos [P]; colunas `f1opt_*` usam o limiar que maximiza F1.",
         "Árvores: min_samples_leaf=20 [P]. RF e XGBoost com hiperparâmetros fixos, sem ajuste (limitação).", ""]
    for sc_ in SCENARIOS:
        for st_ in SETS:
            L += [f"## {sc_} / {st_}", "", md(res[(res.scenario == sc_) & (res.feature_set == st_)][cols_show]), ""]
    L += ["## Margem da árvore contra a melhor referência (S2)", "", md(marg[marg.scenario == "S2"].drop(columns=["scenario"])), "",
          "## Faixas de risco S2/M2 (taxa observada por faixa de score)", "", md(pd.DataFrame(bins)), "",
          "## Faixas propostas", "", md(pd.DataFrame(band_rows)), "", "Pontos de operação nos cortes (positivo = score >= corte):", "", md(pd.DataFrame(op_rows)), "",
          "## Sonda exploratória de dimensão S2/M2", "", md(pd.DataFrame(probe)), "",
          "## Importâncias S2/M2", "", md(imp), ""]
    (rep / "f2_report.md").write_text("\n".join(L), encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
