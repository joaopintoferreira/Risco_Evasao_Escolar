import pytest

from src.common.config import ROOT
from src.eval import f12_sensibilidade_f9 as S
from src.eval import f9d_compare as K


@pytest.fixture(scope="module")
def res():
    return S.compute()


def test_report_matches_script(res):
    assert (ROOT / S.REPORT).read_text(encoding="utf-8").strip() == S.render(res).strip()


def test_distinct_counts_match_identical_analysis(res):
    assert (res["q3"]["n"], res["q3"]["n_distinct"]) == (15, 13)
    assert (res["q2"]["n"], res["q2"]["n_distinct"]) == (15, 14)


def test_groups_partition_students(res):
    for sh in ("q3", "q2"):
        flat = [s for g in res[sh]["groups"] for s in g]
        assert len(flat) == len(set(flat)) == 15


def test_official_variant_reproduces_official_numbers(res):
    off = K.compute()
    for sh in ("q3", "q2"):
        for c in K.crit_list(sh):
            a, b = res[sh]["variants"]["oficial"]["stats"][c], off["paired"][sh][c]
            assert a["mean"] == b["mean"] and a["sign"] == b["sign"]


def test_survivors_documented(res):
    s3 = sorted(c for c, a in res["q3"]["variants"]["média"]["holm"].items() if a < 0.05)
    assert s3 == ["servico_nomeado", "utilidade_acionavel_0_2"]
    assert sorted(c for c, a in res["q2"]["variants"]["média"]["holm"].items() if a < 0.05) == ["servico_nomeado"]


def test_script_does_not_write_consensus_or_open_holdout():
    src = (ROOT / "src/eval/f12_sensibilidade_f9.py").read_text(encoding="utf-8")
    assert "write_text(render" in src and src.count("write_text") == 1
    assert not any(w in src for w in ("holdout_indices", "final=True", "eval_holdout"))


def test_correction_file_is_new_and_original_consensus_untouched(res):
    import csv
    rows = S.read_corrections()
    assert {(r["codigo"], r["criterio"], r["nota_corrigida"]) for r in rows} == {("P2395", "adequacao_dimensao_0_2", "2"), ("P7825", "adequacao_dimensao_0_2", "2")}
    src = (ROOT / "src/eval/f12_sensibilidade_f9.py").read_text(encoding="utf-8")
    assert src.count("write_text(") == 1 and "write_text(render()" in src  # só escreve o relatório
    orig = list(csv.DictReader(open(ROOT / "experiments/f9/human/consenso_q2_final.csv", encoding="utf-8")))
    assert any(r["codigo"] == "P7825" and r["criterio"] == "adequacao_dimensao_0_2" for r in orig)  # consenso original presente


def test_correction_effect_documented(res):
    q = res["_corr"]["q2"]["stats"]["adequacao_dimensao_0_2"]
    assert abs(q["mean"] - 1 / 15) < 1e-9
    assert sorted(c for c, a in res["_corr"]["q2"]["holm"].items() if a < 0.05) == ["servico_nomeado"]
