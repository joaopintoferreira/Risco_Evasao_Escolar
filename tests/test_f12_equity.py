import re

import pytest

from src.common.config import ROOT
from src.eval import f12_equity as Q


@pytest.fixture(scope="module")
def report():
    return Q.render()


def test_report_matches_script(report):
    assert (ROOT / Q.REPORT).read_text(encoding="utf-8").strip() == report.strip()


def test_never_opens_holdout_nor_imports_model_or_ui():
    src = (ROOT / "src/eval/f12_equity.py").read_text(encoding="utf-8")
    assert not any(w in src for w in ("holdout_indices", "final=True", "eval_holdout", "load_split", "_read(", "src.app", "src.service"))


def test_protected_not_in_model_and_all_catalog_protected_audited(report):
    R = Q.compute()
    assert set(R["protected"]) == {"Marital status", "Nacionality", "Gender", "International", "Educational special needs", "Age at enrollment"}
    assert not set(R["protected"]) & set(R["cols"])
    for a in R["protected"]:
        assert f"`{a}`" in report


def test_only_groups_with_min_n(report):
    for m in re.finditer(r"^\| (?!Grupo)[^|]+\| (\d+) \|", report, re.M):
        assert int(m.group(1)) >= Q.MIN_N


def test_reference_totals_and_sections(report):
    assert "(1137/3539)" in report and "(993/1137)" in report and "(829/1137)" in report
    for w in ("Wilson", "Interseccionalidade", "Proxies", "hold-out não foi aberto", "largos"):
        assert w in report


def test_no_hypothesis_tests(report):
    assert not re.search(r"p-valor|p =|qui-quadrado|significativ", report, re.I)
