"""F9d: complementos descritivos à comparação humana (Wilson, comparações múltiplas, encaminhamento, sondas) e rascunho §3al.

Fundamentação: Art. §4.8; docs/DECISIONS.md §3ak/§3al. Casos sintéticos marcados HIPOTÉTICO.
"""
import math

import pytest

from src.common.config import ROOT
from src.eval import f9d_complements as X
from src.eval import f9d_compare as K

MD = ROOT / "experiments/f9/human/f9_comparacao_C2_C4.md"


@pytest.fixture(scope="module")
def res():
    return K.compute()


def test_wilson_interval():  # HIPOTÉTICO
    lo, hi = X.wilson(0, 15)
    assert lo == 0.0 and hi == pytest.approx(0.2039, abs=1e-3)
    lo, hi = X.wilson(15, 15)
    assert hi == 1.0 and lo == pytest.approx(0.7961, abs=1e-3)
    lo, hi = X.wilson(6, 15)
    assert 0.19 < lo < 0.21 and 0.63 < hi < 0.65 and lo < 6 / 15 < hi
    assert X.wilson(0, 0) == (None, None)


def test_holm_adjustment():  # HIPOTÉTICO
    adj = X.holm({"a": 0.001, "b": 0.02, "c": 0.04, "d": 0.5})
    assert adj["a"] == pytest.approx(0.004) and adj["b"] == pytest.approx(0.06) and adj["c"] == pytest.approx(0.08) and adj["d"] == pytest.approx(0.5)
    assert X.holm({}) == {} and X.holm({"x": 0.9}) == {"x": 0.9}


def test_service_error_table_and_rates(res):
    for sh in ("q3", "q2"):
        t = X.service_error_table(res["items"][sh])
        assert t["C2"] == {"n": 15, "named": 0, "error": 0, "clean": 15, "named_error": 0, "A0": 0, "B0": 0}
        assert t["C4"]["n"] == t["C4"]["named"] == 15 and t["C4"]["error"] + t["C4"]["clean"] == 15 and t["C4"]["B0"] == 0
    assert X.service_error_table(res["items"]["q3"])["C4"]["A0"] == 6 and X.service_error_table(res["items"]["q2"])["C4"]["A0"] == 3
    assert "6/15 = 40% [20%; 64%]" in MD.read_text(encoding="utf-8") and "3/15 = 20% [7%; 45%]" in MD.read_text(encoding="utf-8")


def test_multiple_comparisons_count(res):
    mp = X.multiplicity(res)
    assert mp["q3"]["principal"]["calculados"] == 7 and mp["q2"]["principal"]["calculados"] == 9
    assert mp["q3"]["todos"]["calculados"] == 35 and mp["q2"]["todos"]["calculados"] == 45
    assert sum(mp[s]["todos"]["calculados"] for s in mp) == 80 and sum(mp[s]["todos"]["com_p"] for s in mp) == 48
    assert mp["q3"]["principal"]["holm<0,05"] == ["principal | servico_nomeado", "principal | utilidade_acionavel_0_2"]
    assert mp["q2"]["principal"]["holm<0,05"] == ["principal | servico_nomeado"] and "principal | sem_causas_inferidas_0_1" in mp["q2"]["principal"]["p<0,05"]
    raw = X.sign_tests(res)
    for sh in mp:                                                                             # Holm nunca baixa um p
        for fam, x in mp[sh].items():
            assert all(x["holm"][k] >= raw[sh][fam][k] - 1e-12 for k in x["holm"])


def test_encaminhamento_table(res):
    en = X.encaminhamento(res)
    q3, q2 = en["q3"]["rows"], en["q2"]["rows"]
    assert q3["consenso final"]["diff"] == 0 and q2["consenso final"]["diff"] == 0 and q3["Ebenézer (original)"]["diff"] == 0
    assert q3["João (original)"]["diff"] == pytest.approx(0.8) and q3["João (original)"]["zeros_C2"] == 12 and q3["João (original)"]["zeros_C4"] == 0
    assert q2["João (original)"]["diff"] == pytest.approx(7 / 15) and q2["João (original)"]["zeros_C2"] == 8
    m3, m2 = en["q3"]["mech"], en["q2"]["mech"]
    assert (m3["divergentes"], m3["bloco2"], m3["manual"], m3["por_condicao"]) == (12, 9, 3, {"C2": 12, "C4": 0})
    assert (m2["divergentes"], m2["bloco2"], m2["manual"], m2["por_condicao"]) == (9, 9, 0, {"C2": 8, "C4": 1})


def test_probes_summary_reports_what_is_missing():
    pr = X.probes_summary()
    assert [p["id"] for p in pr] == ["S1", "S2", "S3", "S4", "S5", "S6"] and sum(p["truncada"] for p in pr) == 1 and all(len(p["chunks"]) == 3 for p in pr)
    md = MD.read_text(encoding="utf-8")
    assert md.count("| não registado |") == 6 and "Rótulo de calibração (A / B)" in md and "passa a chamar-se **«rótulo de calibração»**" in md and "perfil esperado" in md   # coluna renomeada; observações por sonda continuam por registar
    assert "Continua a faltar" in md and "S3 passou de A=0 para A=1" in md


def test_calibration_labels_file_and_report():
    import csv
    rows = list(csv.DictReader(open(X.CAL_FILE, encoding="utf-8", newline="")))
    assert list(rows[0]) == ["sonda", "A", "B", "origem", "nota"] and [r["sonda"] for r in rows] == ["S1", "S2", "S3", "S4", "S5", "S6"]
    assert [(r["A"], r["B"]) for r in rows] == [("1", "1"), ("0", "1"), ("1", "1"), ("1", "1"), ("1", "1"), ("0", "0")]
    assert {r["origem"] for r in rows} == {"calibracao_autores"} and {r["nota"] for r in rows} == {X.CAL_NOTE}
    assert X.CAL_NOTE == "rótulo de calibração dos autores, usado para afinar as regras A/B antes da avaliação cega; não é perfil esperado"
    md = MD.read_text(encoding="utf-8")
    for sid, (a, b) in X.CAL.items():
        line = next(l for l in md.splitlines() if l.startswith(f"| {sid} | "))
        assert f"| A={a} / B={b} | não registado |" in line
    assert "(era A=0, alterado pela reformulação da regra A)" in md


def test_existing_report_is_unchanged_and_block_is_unique(res):
    md = MD.read_text(encoding="utf-8")
    assert md.count(X.START) == 1 and md.count(X.END) == 1
    assert md[:md.index(X.START)].rstrip("\n") == K.render(res).rstrip("\n")                   # os resultados anteriores (secções 1–7) não foram alterados
    for h in ("## 8. Métrica descritiva", "## 9. Nota sobre comparações múltiplas", "## 10. Encaminhamento", "## 11. Sondas", "posteriores à abertura da chave"):
        assert h in md


def test_draft_3al_in_decisions():
    t = (ROOT / "docs/DECISIONS.md").read_text(encoding="utf-8")
    i = t.index("## 3al."); sec = t[i:t.index("## 4. Pendências", i)]
    assert "RASCUNHO PARA VALIDAÇÃO DOS AUTORES" in sec
    for frag in ("127", "35 células na Q3 e 28 na Q2", "20 (Q3) + 44 (Q2) = 64", "Assistência do Claude Code", "só existe em C4", "Ausência de critério pré-registado", "Cegamento parcial", "n = 15 por folha",
                 "Estilos dos avaliadores", "afinadas depois de ver casos", "Mesmos estudantes", "C0 e C0R têm n = 1", "sobreposição de fatores", "consistência humana",
                 "as regras A e B foram afinadas nas 6 sondas antes da avaliação cega, e a regra A foi reformulada durante a calibração (S3), pelo que as sondas não são um teste independente das regras"):
        assert frag.lower() in sec.lower(), frag
