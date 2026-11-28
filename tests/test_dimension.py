import re

import numpy as np
import pandas as pd
import pytest

from src.common.config import ROOT, load_config
from src.data.catalog import load_catalog
from src.dimension.build_f5 import BANDS, REF_FIN_PURE, cell, classify_with, compute_all, variant_specs
from src.dimension.rules import CATS, classify_A, classify_B, classify_dominance, contributions, eligible_dim
from src.explain.path import Condition, StudentPath, classify

APP = "Curricular units 1st sem (approved)"
CRED = "Curricular units 1st sem (credited)"
GRD = "Curricular units 1st sem (grade)"
TUI = "Tuition fees up to date"
SCH = "Scholarship holder"


@pytest.fixture(scope="module")
def res():
    return compute_all(load_config())


@pytest.fixture(scope="module")
def cat():
    return {f["nome"]: f for f in load_catalog(load_config())}


def _c(feature, delta, eps=0.05, op="<="):
    # HIPOTÉTICO: condição sintética com o delta indicado
    return Condition(0, 1, feature, 0.5, op, 0.0, 100, 0.30, 50, 0.30 + delta, delta, classify(delta, eps))


def _sp(conds):
    # HIPOTÉTICO
    return StudentPath("UCI-9999", tuple(range(len(conds) + 1)), tuple(conds), len(conds), 50, 0.5, "média")


def test_1_determinism_and_reproducibility(res):
    again = compute_all(load_config())
    pd.testing.assert_frame_equal(res["students"], again["students"])
    pd.testing.assert_frame_equal(res["long"], again["long"])


def test_2_uses_only_real_f3_path_and_leaf_is_the_counting_unit(res):
    assert all(res["constant_within_leaf"].values())  # mesma classe para todos os estudantes de uma folha
    stu, ft = res["students"], res["ft"]
    assert len(stu) == 3539 == len(ft.train_pos) and set(stu.leaf) == set(ft.model.apply(ft.X_train))
    assert set(stu.record_id) == {f"UCI-{p:04d}" for p in ft.train_pos}  # só estudantes de treino


def test_3_respects_catalog_dimension_column(cat):
    sp = _sp([_c(TUI, 0.20)])
    assert classify_A(sp, 0.05, cat) == "financeira"
    changed = {**cat, TUI: {**cat[TUI], "dimensao": "academica"}}  # a dimensão vem do catálogo, não do nome
    assert classify_A(sp, 0.05, changed) == "academica"


def test_4_non_actionable_and_protected_never_count(res, cat):
    for name in (CRED, "Course", "Application mode", "Gender", "Age at enrollment"):
        assert eligible_dim(cat[name]) is None
    assert classify_A(_sp([_c(CRED, 0.30)]), 0.05, cat) == "sem_fator"
    assert classify_A(_sp([_c(CRED, 0.30)]), 0.05, cat, include_nonactionable=True) == "academica"  # só o diagnóstico "estilo F3"
    assert contributions(_sp([_c(CRED, 0.30)]), 0.05, cat) == (0.0, 0.0)
    # HIPOTÉTICO: um atributo protegido com delta de risco continua a não contar
    fake = {**cat, "Gender": {**cat["Gender"], "dimensao": "academica", "acionavel": True}}
    assert eligible_dim(fake["Gender"]) is None  # protegido prevalece
    cols = set(res["ft"].columns)
    assert all(eligible_dim(cat[c]) is not None for c in cols if cat[c]["acionavel"])


def test_5_four_exclusive_categories_cover_everyone(res):
    stu, long, leaf = res["students"], res["long"], res["leaves"]
    for v in res["specs"]:
        assert set(stu[v]) <= set(CATS) and stu[v].notna().all()
        q = long[long.variant == v]
        assert q.n_students.sum() == 3539 and q.n_leaves.sum() == 26
        assert set(leaf[v]) <= set(CATS) and len(leaf) == 26


def test_6_counts_students_and_leaves(res):
    stu, leaf = res["students"], res["leaves"]
    pt = pd.read_csv(ROOT / load_config()["f3"]["path_types_file"]).set_index("leaf_id")
    assert (leaf.set_index("leaf").n_train == pt.n_train).all()  # contagens por folha iguais às da F3
    assert leaf.n_train.sum() == 3539
    for v in ("A_eps05", "B1_eps05_N5"):
        for d in CATS:
            for b in BANDS:
                m = (stu[v] == d) & (stu.band == b)
                assert cell(res["long"], v, d, b) == (int(m.sum()), int(stu[m].leaf.nunique()))


def test_7_eps_sensitivity_changes_classification():
    cat = {f["nome"]: f for f in load_catalog(load_config())}
    sp = _sp([_c(APP, 0.03, eps=0.02)])  # delta 0,03: risco com eps 0,02, neutro com 0,05
    assert classify_A(sp, 0.02, cat) == "academica" and classify_A(sp, 0.05, cat) == "sem_fator"


def test_8_N5_and_N10_variants(res, cat):
    # HIPOTÉTICO: S_acad = 0,30 e S_fin = 0,22 (diferença 0,08)
    assert classify_dominance(0.30, 0.22, 5) == "academica" and classify_dominance(0.30, 0.22, 10) == "mista"
    assert classify_dominance(0.22, 0.30, 5) == "financeira" and classify_dominance(0.22, 0.30, 10) == "mista"
    assert set(variant_specs(load_config())) >= {"B1_eps05_N5", "B1_eps05_N10", "B1_eps02_N5", "B1_eps02_N10"}
    assert (res["students"]["B1_eps05_N5"] != res["students"]["B1_eps05_N10"]).any()  # N muda resultados reais


def test_9_edge_cases_ties_zero_and_single_dimension(cat):
    assert classify_dominance(0.30, 0.30, 5) == "mista"            # empate
    assert classify_dominance(0.35, 0.30, 5) == "mista"            # diferença exatamente N: mista
    assert classify_dominance(0.3500001, 0.30, 5) == "academica"   # estritamente acima de N
    assert classify_dominance(0.0, 0.0, 5) == "sem_fator"
    assert classify_dominance(0.06, 0.0, 10) == "academica" and classify_dominance(0.0, 0.06, 10) == "financeira"  # só uma dimensão
    # deltas negativos não compensam os positivos: protetor grande + risco pequeno ainda conta o risco
    sp = _sp([_c(APP, 0.10), _c(APP, -0.50), _c(TUI, 0.08)])
    assert contributions(sp, 0.05, cat) == (pytest.approx(0.10), pytest.approx(0.08))
    # neutros não contam em B1 (delta positivo pequeno) mas contam em B3
    sp2 = _sp([_c(APP, 0.03)])
    assert contributions(sp2, 0.05, cat, "B1") == (0.0, 0.0) and contributions(sp2, 0.05, cat, "B3") == (pytest.approx(0.03), 0.0)
    assert classify_B(sp2, 0.05, 5, cat, "B1") == "sem_fator" and classify_B(sp2, 0.05, 5, cat, "B3") == "academica"


def test_10_financial_pure_reference_is_reported_not_imposed(res):
    n, leaves = cell(res["long"], "A_eps05", "financeira")
    stu = res["students"]
    assert n == int((stu["A_eps05"] == "financeira").sum()) and leaves == stu[stu["A_eps05"] == "financeira"].leaf.nunique()
    report = (ROOT / load_config()["f5"]["report_file"]).read_text(encoding="utf-8")
    expected = "coincide" if (n, leaves) == (REF_FIN_PURE["students"], REF_FIN_PURE["leaves"]) else "NÃO coincide"
    assert f"**{expected}**" in report  # o relatório reflete o resultado calculado, seja qual for


def test_11_low_band_with_risk_factors(res):
    stu, leaf = res["students"], res["leaves"]
    m = (stu.band == "baixa") & (stu["A_eps05"] != "sem_fator")
    assert int(m.sum()) > 0
    low = leaf[(leaf.band == "baixa") & (leaf["A_eps05"] != "sem_fator")]
    assert low.n_train.sum() == int(m.sum()) and len(low) == stu[m].leaf.nunique()
    assert 7 in set(low.leaf)  # o caso do exemplo 1 da F4 (faixa baixa com condições de risco)
    assert (ROOT / load_config()["f5"]["low_band_file"]).exists()


def test_12_protected_never_in_f5_artifacts(res):
    protected = ("Marital status", "Nacionality", "Gender", "International", "Educational special needs", "Age at enrollment")
    for f in (ROOT / "reports").glob("f5_*"):
        txt = f.read_text(encoding="utf-8")
        assert not any(p in txt for p in protected), f.name
    assert not any(p in " ".join(res["ft"].columns) for p in protected)


def test_13_no_holdout_access_and_registry_untouched():
    cfg = load_config()
    for f in (ROOT / "src" / "dimension").glob("*.py"):
        src = f.read_text(encoding="utf-8")
        assert not any(w in src for w in ("holdout_indices", "load_split", "_read(", "final=True", "eval_holdout")), f.name
        assert not re.search(r"\[\s*[\"']test[\"']\s*\]", src), f.name
    reg = ROOT / cfg["paths"]["holdout_registry"]
    before = reg.read_text(encoding="utf-8")
    compute_all(cfg)
    assert reg.read_text(encoding="utf-8") == before
