import hashlib
import json

from src.common.config import ROOT, load_config

# Hashes dos artefactos congelados, registados antes das correções da F4 e da F5 (2026-10-24). Qualquer diferença tem de ser investigada.
FROZEN = {
    "data/processed/band_rates_oof.json": "bdc075daf083a58654b78960e23fa609376f01a9ddd9425620b03ec2550dc43e",
    "data/processed/f3_tree_nodes.json": "e5afc320f5ff9962cad531b5d040361ec9be6feaf4dc2af11edd372ce8599791",
    "data/processed/holdout_opened.json": "ec3c4e174f5e51e19425a838c4e8ab9d1352c6a612e57f99fb4417df43aa518d",
    "data/processed/split_indices.json": "c63132aa020cf5d8d25ba08ac79d423257b4bacc7532556a35ef35a6d2795cfa",
    "data/raw/student_dropout_academic_success.csv.csv": "3ef126de5cefff26eb11fbb4237f1a1401cb64b488e2f1d598c23cedeb4c45ae",
    "reports/f2_holdout_results.json": "292c43be7d192371693ea3ab2b6d7aec8e6cb155100a1d74ffb196537902bd4a",
}
CONFIG_FROZEN_SECTIONS = "52a6a2a7c7766f8a37f0fa420f532730b8fda23f5f7bdfc593c98414bef9997b"


def test_frozen_artifacts_unchanged():
    for path, expected in FROZEN.items():
        assert hashlib.sha256((ROOT / path).read_bytes()).hexdigest() == expected, path


def test_frozen_config_sections_unchanged():
    # só as secções já aprovadas; o config pode ganhar blocos novos (f3, f4, f5) sem tocar nestas
    c = load_config()
    frozen = {k: c[k] for k in ("seed", "split", "decisions", "d3", "final_model", "classification_thresholds", "bands", "holdout")}
    assert hashlib.sha256(json.dumps(frozen, sort_keys=True, ensure_ascii=False).encode()).hexdigest() == CONFIG_FROZEN_SECTIONS


def test_holdout_registry_exists_and_is_single_open():
    reg = json.loads((ROOT / "data" / "processed" / "holdout_opened.json").read_text(encoding="utf-8"))
    assert reg["git_commit"].startswith("e3a1bd2")  # aberto uma vez, no commit que fixou o modelo
