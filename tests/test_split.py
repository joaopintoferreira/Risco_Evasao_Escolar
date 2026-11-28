import json
import shutil
from pathlib import Path

import numpy as np
import pytest

from src.common.config import ROOT, load_config
from src.data.loader import load_raw
from src.data.split import (cv_folds, holdout_indices, holdout_status, make_split, saved_split_matches, split_meta,
                            train_indices, verify_split_integrity)


@pytest.fixture(scope="module")
def cfg():
    return load_config()


@pytest.fixture(scope="module")
def df(cfg):
    return load_raw(cfg)


@pytest.fixture(scope="module")
def integ(cfg, df):
    # Validação por via que NÃO usa o acesso final nem devolve os índices do hold-out.
    return verify_split_integrity(cfg, df)


def test_sizes_and_no_overlap(integ, df):
    assert integ["overlap"] == 0 and integ["union_is_all_rows"]
    assert integ["n_train"] + integ["n_test"] == len(df)
    assert integ["n_test"] == 885  # 20% de 4424, arredondado para cima pelo scikit-learn
    assert integ["n_train"] == 3539


def test_holdout_is_stratified(integ):
    # tolerância apenas de arredondamento da estratificação
    for label, p_all in integ["class_prop_all"].items():
        assert abs(integ["class_prop_train"][label] - p_all) < 0.005
        assert abs(integ["class_prop_test"][label] - p_all) < 0.005


def test_cv_folds_partition_train_without_touching_holdout(cfg, integ):
    assert integ["folds_partition_train_without_test"] and integ["n_folds"] == 5
    assert len(cv_folds(cfg)) == 5


def test_cv_folds_stratified(cfg, df):
    y = (df["Target"] == "Dropout").to_numpy()
    tr = train_indices(cfg)
    for f in cv_folds(cfg):
        assert abs(y[f["val"]].mean() - y[tr].mean()) < 0.01


def test_saved_split_is_reproducible(cfg, df):
    assert saved_split_matches(cfg, df)


def test_split_metadata(cfg):
    m = split_meta(cfg)
    assert m["seed"] == 42 and m["holdout_fraction"] == 0.2 and m["cv_folds"] == 5
    assert m["csv_sha256"].startswith("3ef126de5cefff26")


def test_holdout_access_requires_final_flag(cfg):
    with pytest.raises(PermissionError):
        holdout_indices(cfg)  # sem final=True: nunca abre nem regista


def test_holdout_opens_only_once_with_temporary_registry(cfg, tmp_path):
    # Usa cópias temporárias: o registo REAL de abertura nunca é tocado pelos testes.
    sp = tmp_path / "split.json"; shutil.copy(ROOT / cfg["paths"]["split_file"], sp)
    cfg2 = {**cfg, "paths": {**cfg["paths"], "split_file": str(sp), "holdout_registry": str(tmp_path / "opened.json")}}
    assert holdout_status(cfg2) is None
    idx = holdout_indices(cfg2, final=True)
    assert len(idx) == 885
    rec = holdout_status(cfg2)
    assert set(rec) >= {"opened_at_utc", "git_commit", "split_file_sha256", "config_sha256", "csv_sha256"}
    assert rec["split_file_sha256"] == __import__("hashlib").sha256(sp.read_bytes()).hexdigest()
    with pytest.raises(PermissionError, match="já foi aberto"):
        holdout_indices(cfg2, final=True)
    assert json.loads(Path(cfg2["paths"]["holdout_registry"]).read_text()) == rec  # a 2ª tentativa não alterou o registo


def test_no_test_calls_the_final_access_on_the_real_registry():
    # Análise por AST: uma chamada holdout_indices(..., final=True) só é aceite com o cfg2 temporário.
    import ast

    for f in (ROOT / "tests").glob("test_*.py"):
        for node in ast.walk(ast.parse(f.read_text(encoding="utf-8"))):
            if isinstance(node, ast.Call) and getattr(node.func, "id", None) == "holdout_indices":
                final = any(k.arg == "final" and getattr(k.value, "value", None) is True for k in node.keywords)
                if final:
                    assert node.args and isinstance(node.args[0], ast.Name) and node.args[0].id == "cfg2", f.name
