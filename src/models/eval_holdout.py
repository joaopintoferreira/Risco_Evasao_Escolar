"""F2: avaliação FINAL e ÚNICA da árvore no hold-out. Uso: `python -m src.models.eval_holdout` (só uma vez).

Fundamentação: CLAUDE.md §7.4 (teste usado uma vez por decisão final), §10 (F2); Art. §4.8; docs/DECISIONS.md (D3, faixas).
Nada é reajustado depois de ver o resultado. Modelo, limiares e faixas vêm de configs/config.yaml (fixados antes e commitados).

Critério declarado ANTES de abrir o hold-out, para dizer se "as faixas se mantêm":
  (i) as taxas observadas no hold-out crescem: baixa < média < alta; e
  (ii) a taxa OOF do treino de cada faixa cai dentro do IC 95% de Wilson da taxa observada no hold-out.
Se falhar, reporta-se como é. Sem limiares arbitrários para "poucos casos": reportam-se n e IC de cada faixa.

A parte que não depende do hold-out (treino da árvore) corre antes da abertura, para que um erro não consuma a abertura única.
"""
import json

import numpy as np
from sklearn.metrics import average_precision_score, roc_auc_score
from sklearn.tree import DecisionTreeClassifier

from src.common.config import ROOT, load_config, set_seed
from src.data.catalog import load_catalog, select_columns
from src.data.loader import binary_target, load_raw
from src.data.split import holdout_indices, holdout_status, train_indices
from src.models.evaluate import leaf_fraction_scores, prf
from src.models.run_f2 import wilson


def fit_final(cfg: dict, X_tr: np.ndarray, y_tr: np.ndarray) -> DecisionTreeClassifier:
    fm = cfg["final_model"]
    return DecisionTreeClassifier(max_depth=fm["max_depth"], min_samples_leaf=fm["min_samples_leaf"],
                                  class_weight=fm["class_weight"], random_state=fm["random_state"]).fit(X_tr, y_tr)


def evaluate(cfg: dict, tree, X_tr, y_tr, X_te, y_te, oof_rates: dict) -> dict:
    s = leaf_fraction_scores(tree, X_tr, y_tr, X_te)
    th = cfg["classification_thresholds"]; cuts = cfg["bands"]["cuts"]
    out = {"n": int(len(y_te)), "n_dropout": int(y_te.sum()), "prevalence": float(y_te.mean()),
           "auc": float(roc_auc_score(y_te, s)), "pr_auc": float(average_precision_score(y_te, s)), "thresholds": {}, "bands": {}}
    for nm, key in (("F2", "value_f2"), ("F1", "value_f1")):
        out["thresholds"][nm] = {"threshold": th[key], **prf(y_te, s, th[key])}
    masks = {"baixa": s < cuts[0], "média": (s >= cuts[0]) & (s < cuts[1]), "alta": s >= cuts[1]}
    for nm, m in masks.items():
        k, n = int(y_te[m].sum()), int(m.sum()); lo, hi = wilson(k, n)
        oof = oof_rates[nm]["taxa_observada"]
        out["bands"][nm] = {"n": n, "n_dropout": k, "taxa_holdout": (k / n if n else None), "ic95": [lo, hi], "ic95_meia_largura": (hi - lo) / 2 if n else None,
                            "taxa_oof_treino": oof, "oof_dentro_do_ic": bool(lo <= oof <= hi) if n else None}
    r = [out["bands"][b]["taxa_holdout"] for b in ("baixa", "média", "alta")]
    out["criterio"] = {"taxas_crescentes": bool(all(v is not None for v in r) and r[0] < r[1] < r[2]),
                       "oof_dentro_do_ic_em_todas": bool(all(out["bands"][b]["oof_dentro_do_ic"] for b in out["bands"]))}
    out["criterio"]["faixas_mantêm-se"] = out["criterio"]["taxas_crescentes"] and out["criterio"]["oof_dentro_do_ic_em_todas"]
    return out


def main():
    cfg = load_config(); set_seed(cfg["seed"])
    if holdout_status(cfg) is not None:
        raise SystemExit("Hold-out já aberto; nada a fazer (ver registo de abertura).")
    df = load_raw(cfg); y = binary_target(df, cfg).to_numpy(); cat = load_catalog(cfg); fm = cfg["final_model"]
    cols = select_columns(cat, fm["scenario"], fm["feature_set"])
    tr = np.array(train_indices(cfg)); X_tr, y_tr = df.iloc[tr][cols].to_numpy(float), y[tr]
    tree = fit_final(cfg, X_tr, y_tr)
    oof = json.loads((ROOT / cfg["paths"]["band_rates_file"]).read_text(encoding="utf-8"))["faixas"]
    te = np.array(holdout_indices(cfg, final=True))  # ÚNICA abertura (registada)
    res = evaluate(cfg, tree, X_tr, y_tr, df.iloc[te][cols].to_numpy(float), y[te], oof)
    (ROOT / cfg["paths"]["reports_dir"] / "f2_holdout_results.json").write_text(json.dumps(res, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(res, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
