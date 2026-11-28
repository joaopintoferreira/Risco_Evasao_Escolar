"""F9d: validação das decisões manuais, junção no consenso final e verificação cruzada (só leitura; sem abrir a chave).

Fundamentação: Art. §4.8; docs/DECISIONS.md §3ak (F9d). Usa os ficheiros reais de `experiments/f9/human/`; casos adulterados marcados HIPOTÉTICO.
"""
import builtins
import collections
import copy
import csv
import hashlib
import pathlib

import pytest

from src.common.config import ROOT
from src.eval import f9d_final as F
from src.eval import f9d_human as H

HUMAN = ROOT / "experiments/f9/human"
PINNED = {  # SHA-256 dos ficheiros de entrada (fixados ao juntar as decisões; mudar qualquer um exige decisão dos autores)
    "avaliacao_joao_q3.csv": "4fc985e6bd075e89e78fac32163fb8f5274e2bdc04914b342e4eaaa91570bea8", "avaliacao_ebenezer_q3.csv": "3142dec59df3601c2992245b55d8391db0fccecef7c76bb7d20e8a9fb349f1bb",
    "avaliacao_joao_q2.csv": "2f14384b007598faf644f639ff80878aca194d61074b0e4849fb534283efe2f7", "avaliacao_ebenezer_q2.csv": "1f19ec3d8dea039f4d9ab641357b9fa9c261e577047bdc2912a2dc4fe99dcffa",
    "conciliacao_q3.csv": "c683b360e3c2b26b52582001dea94a98fc5e778dcc1d390f3f5e9d0125a0642f", "conciliacao_q2.csv": "80186883cfdc8fd699b3a0ba1aef7e7d5e796f32fad59a2749b1d36a813f70ba",
    "consenso_q3.csv": "8b4863cb063468e26bc79cfe8e86b4d953bee577b984b0f02745b2a0fdf0f488", "consenso_q2.csv": "ed6f1e0e00f8e3492b02fda20bf7edac4c800169e28aacfb959b87ce48dfd5c9",
    "pendentes_q3.csv": "7143e60c8f3aa6564869cac0c5bc35a46ae52105538515d20f06a0914eb3fa07", "pendentes_q2.csv": "13ca156e85050efbd83b9bad3269e274b817c5946030c61052be230bf64f6725",
    "pendentes_q3_decidido.csv": "97265c60b97543b5370053c1c61ec37cdb80caccd281bd35d0c56ce8c79f03d8", "pendentes_q2_decidido.csv": "d2eefb0466587f86636c8ce81b4bb378fc971a6e86f67427639c9abc5563d8c1"}


def _sha(n):
    return hashlib.sha256((HUMAN / n).read_bytes()).hexdigest()


def _rows(n):
    return F.read_rows(HUMAN / n)


def test_inputs_are_byte_identical_to_the_pinned_hashes():
    assert {n: _sha(n) for n in PINNED} == PINNED


@pytest.mark.parametrize("sheet", ["q3", "q2"])
def test_decisions_validate(sheet):
    dec, pend = _rows(f"pendentes_{sheet}_decidido.csv"), _rows(f"pendentes_{sheet}.csv")
    assert len(dec) == F.EXPECTED[sheet] == len(pend) and F.validate(sheet, dec, pend) == []
    assert not any("ambig" in (r["Nota Consensual"] + r["Justificativa"]).lower() for r in dec)             # nenhum AMBIGUO
    assert all(r["Justificativa"].strip() for r in dec)


def test_validation_detects_problems():  # HIPOTÉTICO: decisões adulteradas
    dec, pend = _rows("pendentes_q3_decidido.csv"), _rows("pendentes_q3.csv")
    d = copy.deepcopy(dec); d[0]["Nota Consensual"] = "3"
    assert any("fora da escala" in p for p in F.validate("q3", d, pend))
    d = copy.deepcopy(dec); d[1]["Justificativa"] = " "
    assert any("justificativa vazia" in p for p in F.validate("q3", d, pend))
    d = copy.deepcopy(dec); d[2]["Justificativa"] += " AMBIGUO"
    assert any("AMBIGUO" in p for p in F.validate("q3", d, pend))
    d = copy.deepcopy(dec); d[3]["Código"] = "Q0000"
    assert any("pares diferentes" in p for p in F.validate("q3", d, pend))
    assert any("linhas" in p for p in F.validate("q3", dec[:-1], pend))
    d = copy.deepcopy(dec); d[4]["Nota Consensual"] = ""
    assert any("fora da escala" in p for p in F.validate("q3", d, pend))
    d = copy.deepcopy(dec); d[5]["Critério"] = "criterio_inexistente"
    assert any("critério desconhecido" in p for p in F.validate("q3", d, pend))


@pytest.mark.parametrize("sheet,blocks,manual", [("q3", 35, 20), ("q2", 28, 44)])
def test_final_consensus_has_no_divergent_cell_without_a_note(sheet, blocks, manual):
    final, conc = _rows(f"consenso_{sheet}_final.csv"), _rows(f"conciliacao_{sheet}.csv")
    assert len(final) == len(conc) and list(final[0]) == F.FINAL_COLS
    assert all(r["nota_consensual"] != "" and r["origem"] in (F.BLOCK_ORIGIN, F.ORIGIN) and r["regra_ou_justificativa"] for r in final)
    assert collections.Counter(r["origem"] for r in final) == {F.BLOCK_ORIGIN: blocks, F.ORIGIN: manual}
    assert not any("ambig" in (r["nota_consensual"] + r["regra_ou_justificativa"]).lower() for r in final)
    prev = {(r["codigo"], r["criterio"]): r for r in _rows(f"consenso_{sheet}.csv")}
    for r in final:                                                                      # as células já resolvidas por bloco mantêm-se; as pendentes ganham a decisão dos autores
        p = prev[(r["codigo"], r["criterio"])]
        if p["nota_consensual"]:
            assert {k: r[k] for k in p} == p
        else:
            assert r["origem"] == F.ORIGIN and r["bloco_aceite"] == ""
    dec = {(r["Código"], r["Critério"]): r for r in _rows(f"pendentes_{sheet}_decidido.csv")}
    for r in final:
        d = dec.get((r["codigo"], r["criterio"]))
        if d:
            assert r["nota_consensual"] == d["Nota Consensual"] and r["regra_ou_justificativa"] == d["Justificativa"] and r["decisao"] == r["nota_consensual"]
    top = H.CRITERIA[sheet]
    assert all(r["nota_consensual"] == "N/A" or (r["nota_consensual"].isdigit() and int(r["nota_consensual"]) <= top[r["criterio"]]) for r in final)
    assert all(r["nota_consensual"] in (r["nota_joao"], r["nota_ebenezer"], "N/A") for r in final)  # o consenso é sempre a nota de um dos avaliadores (ou N/A)


def test_merge_is_deterministic_and_rejects_unmatched_decisions():  # HIPOTÉTICO no segundo caso
    cons, dec = _rows("consenso_q3.csv"), _rows("pendentes_q3_decidido.csv")
    assert F.merge("q3", cons, dec) == F.merge("q3", cons, dec)
    with pytest.raises(Exception):
        F.merge("q3", cons, dec + [{"Código": "Q0000", "Critério": "consistencia_contexto_0_2", "Nota Consensual": "2", "Justificativa": "x"}])


def test_cross_check_cases_and_report():
    data = H.load_all()
    final = {sh: {(r["codigo"], r["criterio"]): r for r in _rows(f"consenso_{sh}_final.csv")} for sh in ("q3", "q2")}
    res = F.cross_check(final, data)
    assert len(res["casos"]) == len(F.CASES) == 19 and len(res["boa_frequencia"]) == 3
    assert all(c["punido"] for c in res["casos"]) and all(b["punido"] for b in res["boa_frequencia"])        # nenhum defeito ficou por punir
    vals = {b["codigo"]: (b["valores"][F.R4][0], b["valores"][F.R2][0]) for b in res["boa_frequencia"]}
    assert vals == {"P2395": ("0", "1"), "P7825": ("0", "1"), "P6676": ("1", "0")}
    txt = (HUMAN / "f9_verificacao_cruzada.md").read_text(encoding="utf-8")
    assert "- nenhum" in txt and "**válido**" in txt and txt.count("| sim |") >= 19


def test_cross_check_flags_an_unpunished_defect():  # HIPOTÉTICO: força R2 = 1 em P3438 no consenso final
    data = H.load_all()
    final = {sh: {(r["codigo"], r["criterio"]): dict(r) for r in _rows(f"consenso_{sh}_final.csv")} for sh in ("q3", "q2")}
    final["q2"][("P2334", F.R2)]["nota_consensual"] = "1"
    res = F.cross_check(final, data)
    assert [c["codigo"] for c in res["casos"] if not c["punido"]] == ["P2334"]


def test_never_opens_the_key_and_does_not_modify_inputs(monkeypatch):
    before = {n: _sha(n) for n in PINNED}
    real_open, real_rb, real_rt = builtins.open, pathlib.Path.read_bytes, pathlib.Path.read_text

    def guard(p):
        assert "blind_key" not in str(p), f"a chave foi aberta: {p}"
    monkeypatch.setattr(builtins, "open", lambda f, *a, **k: (guard(f), real_open(f, *a, **k))[1])
    monkeypatch.setattr(pathlib.Path, "read_bytes", lambda self: (guard(self), real_rb(self))[1])
    monkeypatch.setattr(pathlib.Path, "read_text", lambda self, *a, **k: (guard(self), real_rt(self, *a, **k))[1])
    data = H.load_all()
    for sh in ("q3", "q2"):
        F.merge(sh, _rows(f"consenso_{sh}.csv"), _rows(f"pendentes_{sh}_decidido.csv"))
    F.cross_check({sh: {(r["codigo"], r["criterio"]): r for r in _rows(f"consenso_{sh}_final.csv")} for sh in ("q3", "q2")}, data)
    assert {n: _sha(n) for n in PINNED} == before
