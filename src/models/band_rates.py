"""Taxas de evasão observadas por faixa qualitativa (baixa/média/alta), a partir das predições OUT-OF-FOLD no treino.

Fundamentação: decisão do utilizador (DECISIONS.md, faixas) e CLAUDE.md §9.5. O rótulo mostrado no contexto é a faixa
acompanhada desta taxa observada. NÃO é probabilidade individual calibrada. Limitação: as folds usam árvores ligeiramente
diferentes da árvore final; a taxa descreve o desempenho observado do procedimento, não uma garantia por estudante.
Uso: `python -m src.models.band_rates`. Só treino e folds; o hold-out não é referenciado.
"""
import json

import numpy as np

from src.common.config import ROOT, load_config, set_seed
from src.data.catalog import load_catalog, select_columns
from src.data.loader import binary_target, load_raw
from src.data.split import cv_folds, train_indices
from src.models.evaluate import oof_scores
from src.models.run_f2 import wilson


def band_of(score: float, cuts: list[float]) -> str:
    return "baixa" if score < cuts[0] else "média" if score < cuts[1] else "alta"


def main():
    cfg = load_config(); seed = cfg["seed"]; set_seed(seed)
    fm, cuts = cfg["final_model"], cfg["bands"]["cuts"]
    df = load_raw(cfg); y = binary_target(df, cfg).to_numpy()
    train_pos = np.array(train_indices(cfg)); y = y[train_pos]
    cols = select_columns(load_catalog(cfg), fm["scenario"], fm["feature_set"])
    X = df.iloc[train_pos][cols].to_numpy(dtype=float)
    s, _ = oof_scores(f"DT-{fm['max_depth']}", seed, X, y, cv_folds(cfg), train_pos)
    out = {"origem": "predições out-of-fold no treino (5 folds); não é probabilidade individual calibrada", "cuts": cuts, "faixas": {}}
    for nm, m in (("baixa", s < cuts[0]), ("média", (s >= cuts[0]) & (s < cuts[1])), ("alta", s >= cuts[1])):
        k, n = int(y[m].sum()), int(m.sum()); lo, hi = wilson(k, n)
        out["faixas"][nm] = {"n": n, "n_dropout": k, "taxa_observada": k / n, "ic95": [lo, hi]}
    (ROOT / cfg["paths"]["band_rates_file"]).write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(out, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
