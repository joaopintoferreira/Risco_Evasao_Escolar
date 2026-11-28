"""F9d: comparação humana C2 vs C4 (chave aberta só para juntar código → condição/estudante): emparelhamento, taxa de serviço nomeado, estatística exploratória, imutabilidade dos dados.

Fundamentação: Art. §4.8; docs/DECISIONS.md §3ak (F9d). Usa os ficheiros reais; casos sintéticos marcados HIPOTÉTICO.
"""
import hashlib
import math

import pytest

from src.common.config import ROOT
from src.eval import f9d_compare as K
from src.eval import f9d_final as F
from src.eval import f9d_human as H
from tests.test_f9d_final import PINNED

HUMAN = ROOT / "experiments/f9/human"
FINAL_PINNED = {"consenso_q3_final.csv": "9c1db710d5f8de6af4f42545e0aa805c39194efaa092c7f11a2bacaf90c1bf3e", "consenso_q2_final.csv": "1cdc92fcef9f7936c7f4e962e1a0e4ab6565645c31927194c3d199c682d8a204"}


@pytest.fixture(scope="module")
def res():
    return K.compute()


def test_inputs_and_final_consensus_unchanged():
    got = {n: hashlib.sha256((HUMAN / n).read_bytes()).hexdigest() for n in {**PINNED, **FINAL_PINNED}}
    assert got == {**PINNED, **FINAL_PINNED}


def test_each_c4_response_has_its_c2_pair(res):
    keys = K.load_keys()
    for sh, q in K.SHEETS.items():
        items = res["items"][sh]; prs = res["pairs"][sh]
        assert len(items) == 30 and len(prs) == 15 and set(items) == set(keys[sh])
        for c2, c4 in prs:
            assert c2["condicao"] == "C2" and c4["condicao"] == "C4" and c2["estudante"] == c4["estudante"]
            assert keys[sh][c2["codigo"]]["estudante"] == keys[sh][c4["codigo"]]["estudante"] and keys[sh][c4["codigo"]]["pergunta_id"] == q == keys[sh][c2["codigo"]]["pergunta_id"]
        assert [p[0]["estudante"] for p in prs] == sorted({i["estudante"] for i in items.values()})
    from src.eval import f9d_report as R
    assert {p[0]["estudante"] for p in res["pairs"]["q3"]} == set(R.blind_students(R.Data(K.load_config()))) == {p[0]["estudante"] for p in res["pairs"]["q2"]}


def test_pairs_rejects_a_student_without_a_partner():  # HIPOTÉTICO
    items = {"X1": {"estudante": "s1", "condicao": "C2"}, "X2": {"estudante": "s2", "condicao": "C4"}, "X3": {"estudante": "s2", "condicao": "C2"}}
    with pytest.raises(ValueError):
        K.pairs(items)


@pytest.mark.parametrize("sheet", ["q3", "q2"])
def test_named_service_rate_matches_na_cells(res, sheet):
    items = res["items"][sheet]
    rate = {c: sum(i["named"] for i in items.values() if i["condicao"] == c) for c in ("C2", "C4")}
    assert rate == {"C2": 0, "C4": 15}                                                    # a deteção heurística separa as condições por completo
    final = {r["codigo"]: r for r in F.read_rows(HUMAN / f"consenso_{sheet}_final.csv") if r["criterio"] == K.A}
    na = {k for k, r in final.items() if r["nota_consensual"] == "N/A"}
    assert na == {k for k, i in items.items() if not i["named"]} and len(na) == 15
    assert all(items[k]["scores"][K.A] is None for k in na) and all(i["scores"][K.A] in (0, 1) for i in items.values() if i["named"])
    st = res["stats"][sheet]
    assert st["servico_nomeado"]["C2"]["mean"] == 0 and st["servico_nomeado"]["C4"]["mean"] == 1
    assert st[K.A]["C2"]["n"] == 0 and st[K.A]["C4"]["n"] == 15 and res["paired"][sheet][K.A]["n"] == 0


def test_final_consensus_scores_are_used(res):
    final = {(r["codigo"], r["criterio"]): r for r in F.read_rows(HUMAN / "consenso_q2_final.csv")}
    for (code, crit), r in final.items():
        v = res["items"]["q2"][code]["scores"][crit]
        assert (v is None and r["nota_consensual"] == "N/A") or v == int(r["nota_consensual"])
    # onde os avaliadores concordaram desde o início, a nota é a deles
    it = next(iter(res["items"]["q3"].values()))
    for c, v in it["scores"].items():
        if (it["codigo"], c) not in {(r["codigo"], r["criterio"]) for r in F.read_rows(HUMAN / "consenso_q3_final.csv")}:
            assert v == it["joao"][c] == it["ebenezer"][c]


def test_sign_test_exact_values():  # HIPOTÉTICO
    assert K.sign_test([1] * 15)["p"] == pytest.approx(2 / 2 ** 15)
    assert K.sign_test([1, 1, 1, 1, 1, 1, 1, 0, 0])["p"] == pytest.approx(2 / 2 ** 7)
    assert K.sign_test([1, -1, 1, -1])["p"] == 1.0
    assert K.sign_test([0, 0])["p"] is None and K.sign_test([0, 0])["ties"] == 2
    assert K.sign_test([1, 1, 1, 1, -1, 0])["p"] == pytest.approx(min(1, 2 * (1 + 5) / 2 ** 5))
    assert K.sign_test([1, 1, 1, 1, -1, 0]) == {"pos": 4, "neg": 1, "ties": 1, "p": pytest.approx(0.375)}


def test_bootstrap_ci_is_deterministic_and_brackets_the_mean():  # HIPOTÉTICO
    d = [1, 0, 0, 1, 1, 0, 0, 0, 1, 0]
    a, b = K.bootstrap_ci(d), K.bootstrap_ci(d)
    assert a == b and a[0] <= sum(d) / len(d) <= a[1] and a[0] >= 0 and a[1] <= 1
    assert K.bootstrap_ci([0.0] * 5) == (0.0, 0.0) and K.bootstrap_ci([]) == (None, None)
    p = K.paired([0, 0, 1, 1], [1, 1, 1, 0])
    assert p["n"] == 4 and p["mean"] == pytest.approx(0.25) and (p["sign"]["pos"], p["sign"]["neg"], p["sign"]["ties"]) == (2, 1, 1)


def test_exclusions_and_sensitivity_pairs(res):
    ex = res["exclusions"]
    assert ex["q3"]["a_codes"] == ["Q5912", "Q6590"] and ex["q3"]["b_codes"] == ["Q4291", "Q5912", "Q5976", "Q6590"] and ex["q3"]["loop_codes"] == ["Q6590"]
    assert ex["q2"]["a_codes"] == ["P4967"] == ex["q2"]["b_codes"] == ex["q2"]["loop_codes"]
    assert (len(res["sens"]["q3"]["a"]["pairs"]), len(res["sens"]["q3"]["b"]["pairs"]), len(res["sens"]["q2"]["a"]["pairs"])) == (13, 11, 14)
    for sh in K.SHEETS:                                                                    # exclui-se o par inteiro: cada estudante restante mantém C2 e C4
        for key in ("a", "b"):
            for c2, c4 in res["sens"][sh][key]["pairs"]:
                assert c2["estudante"] == c4["estudante"] and c2["estudante"] not in ex[sh][key]


def test_headline_numbers_and_report(res):
    q3, q2 = res["paired"]["q3"], res["paired"]["q2"]
    assert q3["utilidade_acionavel_0_2"]["mean"] == 1.0 and q3["utilidade_acionavel_0_2"]["sign"]["pos"] == 15
    assert q3["sem_causas_inferidas_0_1"]["sign"] == {"pos": 5, "neg": 0, "ties": 10, "p": pytest.approx(0.0625)}
    assert q2["sem_causas_inferidas_0_1"]["sign"]["p"] == pytest.approx(2 * sum(math.comb(7, i) for i in range(1)) / 2 ** 7)
    md = (HUMAN / "f9_comparacao_C2_C4.md").read_text(encoding="utf-8")
    assert "**Não existe.**" in md and "não fixa nenhum limiar" in md and "**Sem conclusões causais.**" in md
    assert "Limitações" in md and "Perguntas em aberto" in md and "não há diferença C4−C2 em A" in md
    assert K.compute() is not None and K.to_json(res)["seed"] == 42
