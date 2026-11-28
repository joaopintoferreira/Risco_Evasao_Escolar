import pytest

from src.common.config import load_config, set_seed, verify_csv_hash


def test_config_loads_with_seed():
    cfg = load_config()
    assert cfg["seed"] == 42


def test_only_d6_remains_null():
    # Só D6 (modelo LLM) segue aberta. D3 foi decidida em 2026-10-23 (docs/DECISIONS.md).
    cfg = load_config()["decisions"]
    assert {k for k, v in cfg.items() if v is None} == {"llm_model"}


def test_approved_decisions_values():
    cfg = load_config()
    d = cfg["decisions"]
    assert d["scenario"] == "S2"
    assert d["secondary_scenarios"] == ["S1", "S3"]
    assert d["target"] == "binary"
    assert d["sensitivity_exclude_enrolled"] is True
    assert d["feature_set"] == "M2"
    assert d["feature_set_conditional_on_d3"] is False  # D3 cumprida
    assert d["threshold_margin_pp"] == 5
    assert cfg["split"]["holdout_fraction"] == 0.20
    assert cfg["split"]["cv_folds"] == 5
    assert cfg["seed"] == 42


def test_d3_and_final_model_are_recorded_before_holdout():
    cfg = load_config()
    assert cfg["d3"]["margin_pp"] == 5 and cfg["d3"]["sensitivity_margin_pp"] == 3
    assert cfg["d3"]["threshold_conventions"] == ["F2_beta2", "F1"]
    fm = cfg["final_model"]
    assert (fm["scenario"], fm["feature_set"], fm["max_depth"], fm["min_samples_leaf"]) == ("S2", "M2", 5, 20)
    assert cfg["bands"]["cuts"] == [0.3, 0.7]
    assert cfg["holdout"]["status"] in ("closed", "opened")  # o registo real está em paths.holdout_registry


def test_thresholds_in_config_match_the_oof_run():
    import json

    from src.common.config import ROOT

    cfg = load_config()
    s = json.loads((ROOT / "reports" / "f2_tuning_summary.json").read_text())["tree_thresholds"]
    th = cfg["classification_thresholds"]
    assert th["value_f2"] == pytest.approx(s["f2"]) and th["value_f1"] == pytest.approx(s["f1"])


def test_csv_hash_matches():
    cfg = load_config()
    assert verify_csv_hash(cfg).startswith("3ef126de5cefff26")


def test_set_seed_is_reproducible():
    import numpy as np

    set_seed(42)
    a = np.random.rand(3)
    set_seed(42)
    b = np.random.rand(3)
    assert (a == b).all()
