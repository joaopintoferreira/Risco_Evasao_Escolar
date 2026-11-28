"""Hold-out estratificado e folds de CV (F1, N1).

Fundamentação: CLAUDE.md §7.4 (teste intocado), §8.1 (N1). Art. §4.3 (partição estratificada e CV).
Regra anti-vazamento: o hold-out só é usado na F2, depois de fixados modelo e limiar. Decisões de modelo,
limiar e atributos usam apenas o treino, via CV. `holdout_indices` exige `final=True` e só abre UMA vez (registo de abertura).
Os índices são posições (0-based) das linhas no CSV original, que não tem coluna de ID.
"""
import datetime
import hashlib
import json
import subprocess

import numpy as np
import pandas as pd
import sklearn
from sklearn.model_selection import StratifiedKFold, train_test_split

from src.common.config import ROOT


def make_split(df: pd.DataFrame, cfg: dict) -> dict:
    s, seed = cfg["split"], cfg["seed"]
    strata = df[s["stratify_on"]].to_numpy()
    idx = np.arange(len(df))
    train, test = train_test_split(idx, test_size=s["holdout_fraction"], stratify=strata, random_state=seed)
    train, test = np.sort(train), np.sort(test)
    skf = StratifiedKFold(n_splits=s["cv_folds"], shuffle=True, random_state=seed)
    folds = [
        {"fold": k, "train": train[tr].tolist(), "val": train[va].tolist()}
        for k, (tr, va) in enumerate(skf.split(train, strata[train]))
    ]
    return {"train": train.tolist(), "test": test.tolist(), "folds": folds}


def save_split(split: dict, cfg: dict, csv_sha256: str) -> None:
    meta = {
        "csv_sha256": csv_sha256,
        "seed": cfg["seed"],
        "holdout_fraction": cfg["split"]["holdout_fraction"],
        "cv_folds": cfg["split"]["cv_folds"],
        "stratify_on": cfg["split"]["stratify_on"],
        "index_base": "posição 0-based da linha no CSV original",
        "scikit_learn": sklearn.__version__,
    }
    with open(ROOT / cfg["paths"]["split_file"], "w", encoding="utf-8") as f:
        json.dump({"meta": meta, **split}, f)


def _read(cfg: dict) -> dict:
    with open(ROOT / cfg["paths"]["split_file"], encoding="utf-8") as f:
        return json.load(f)


def train_indices(cfg: dict) -> list[int]:
    return _read(cfg)["train"]


def cv_folds(cfg: dict) -> list[dict]:
    return _read(cfg)["folds"]


def split_meta(cfg: dict) -> dict:
    return _read(cfg)["meta"]


def verify_split_integrity(cfg: dict, df: pd.DataFrame) -> dict:
    """Verificações de integridade SEM devolver os índices do hold-out (não usa o acesso final nem o regista).
    Usa apenas contagens e proporções de classe por partição, que é o uso permitido na F1 (estratificação e disjunção)."""
    sp = _read(cfg)
    train, test = set(sp["train"]), set(sp["test"])
    t = df[cfg["split"]["stratify_on"]].to_numpy()
    classes = sorted(set(t))
    prop = lambda ix: {c: float((t[sorted(ix)] == c).mean()) for c in classes}
    folds_ok = all(
        not set(f["train"]) & set(f["val"]) and not (set(f["train"]) | set(f["val"])) & test and len(f["train"]) + len(f["val"]) == len(train)
        for f in sp["folds"]
    )
    val_union = sorted(i for f in sp["folds"] for i in f["val"])
    return {
        "n_train": len(train), "n_test": len(test), "overlap": len(train & test), "union_is_all_rows": (train | test) == set(range(len(df))),
        "folds_partition_train_without_test": folds_ok and val_union == sorted(train), "n_folds": len(sp["folds"]),
        "class_prop_all": prop(set(range(len(df)))), "class_prop_train": prop(train), "class_prop_test": prop(test),
        "meta": sp["meta"],
    }


def saved_split_matches(cfg: dict, df: pd.DataFrame) -> bool:
    """Recalcula o split e compara com o ficheiro salvo (reprodutibilidade), sem expor o hold-out."""
    return make_split(df, cfg) == {k: v for k, v in _read(cfg).items() if k != "meta"}


def _registry_path(cfg: dict):
    return ROOT / cfg["paths"]["holdout_registry"]


def holdout_status(cfg: dict) -> dict | None:
    """Devolve o registo de abertura do hold-out, ou None se ainda não foi aberto."""
    p = _registry_path(cfg)
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None


def _git(*args: str) -> str:
    try:
        return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, timeout=20).stdout.strip()
    except Exception:
        return ""


def holdout_indices(cfg: dict, *, final: bool = False) -> list[int]:
    """Índices do hold-out. Só com final=True e UMA ÚNICA vez: grava um registo (data, hash do split, hash do config,
    commit git) com criação exclusiva ('x') ANTES de devolver os índices; uma segunda chamada levanta PermissionError.
    Limitação: o registo é um ficheiro; apagá-lo reabriria o acesso, mas o histórico git mostra a remoção."""
    if not final:
        raise PermissionError("O hold-out só pode ser usado na avaliação final (F2), com modelo e limiar já fixados.")
    prev = holdout_status(cfg)
    if prev is not None:
        raise PermissionError(f"O hold-out já foi aberto em {prev['opened_at_utc']} (commit {prev['git_commit']}). Não pode ser aberto de novo.")
    sp_file, cfg_file = ROOT / cfg["paths"]["split_file"], ROOT / "configs" / "config.yaml"
    record = {
        "opened_at_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
        "git_commit": _git("rev-parse", "HEAD") or "desconhecido",
        "git_working_tree_dirty": bool(_git("status", "--porcelain")),
        "split_file_sha256": hashlib.sha256(sp_file.read_bytes()).hexdigest(),
        "config_sha256": hashlib.sha256(cfg_file.read_bytes()).hexdigest(),
        "csv_sha256": _read(cfg)["meta"]["csv_sha256"],
    }
    with open(_registry_path(cfg), "x", encoding="utf-8") as f:  # falha se já existir
        json.dump(record, f, indent=2)
    return _read(cfg)["test"]
