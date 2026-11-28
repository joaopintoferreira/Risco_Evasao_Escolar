"""F12: prompts e respostas idênticas (só leitura). Fundamentação: docs/DECISIONS.md §3an; CLAUDE.md §10 (F12)."""
import hashlib
import subprocess

import pytest

from src.common.config import ROOT, load_config
from src.eval import f12_identical as I

CFG = load_config()


@pytest.fixture(scope="module")
def res():
    return I.compute(CFG)


def test_prompt_counts_known_structure(res):
    t = res["table"]
    for q in I.QS:
        assert t[(q, "C0")]["prompts_orig"] == 1 and t[(q, "C1")]["prompts_orig"] == 3                  # C0 não depende do perfil; C1 só da faixa
        assert t[(q, "C2")]["prompts_final"] == 19 and t[(q, "C2b")]["prompts_final"] == 19 and t[(q, "C4")]["prompts_final"] == 19 and t[(q, "C3")]["prompts_final"] == 11
        assert all(t[(q, c)]["n"] == 30 and t[(q, c)]["deterministic"] for c in I.CONDS)                   # prompt igual => resposta igual (T = 0)
    assert t[("Q3", "C0R")]["prompts_orig"] == 1 and t[("Q3", "C0R")]["n"] == 30 and ("Q1", "C0R") not in t


def test_human_sheet_counts(res):
    f8 = res["F8"]
    assert f8["n"] == 75 and f8["distinct"] == 51 and f8["in_dup"] == 38 and f8["by_cond"]["C0"] == {"n": 15, "distinct": 3, "repeated": 15}
    assert res["F9_q3"]["n"] == 30 and res["F9_q3"]["distinct"] == 25 and res["F9_q3"]["eff"]["distinct_pairs"] == 13
    assert res["F9_q2"]["n"] == 30 and res["F9_q2"]["distinct"] == 28 and res["F9_q2"]["eff"]["distinct_pairs"] == 14
    assert len(res["F8"]["diffs"]) == 28 and len(res["F9_q3"]["diffs"]) == 0 and len(res["F9_q2"]["diffs"]) == 1
    assert [x for x in res["F9_q2"]["diffs"] if x["same_ctx"]][0]["a"] == "P2395"                       # único par com o mesmo contexto real e notas diferentes
    assert not any(x["same_ctx"] for x in res["F8"]["diffs"])


def test_report_matches_script_and_inputs_untouched():
    assert (ROOT / I.REPORT).read_text(encoding="utf-8") == I.render(I.compute(CFG))
    out = subprocess.run(["git", "diff", "--name-only", "HEAD", "--", "experiments"], cwd=ROOT, capture_output=True, text=True).stdout
    assert out.strip() == ""
