"""F12: relatório de exemplos de adaptação (reports/f12_adaptacao_exemplos.md). Fundamentação: Transc. 03:16, 12:13; docs/DECISIONS.md §3an."""
import re

import pytest

from src.app.__main__ import build_core
from src.common.config import ROOT
from src.eval import f12_adaptation as A


@pytest.fixture(scope="module")
def core():
    return build_core("replay")


def test_picks_are_seeded_2_to_3_per_dimension_and_misto_has_the_two_available(core):
    st = list(core.students.values())
    p = A.pick_profiles(st)
    assert p == A.pick_profiles(st)                                                              # determinístico
    assert {k: len(v) for k, v in p.items()} == {"academico": 3, "financeiro": 3, "misto": 2, "sem_fator": 3}
    assert set(p["misto"]) == {s["id"] for s in st if s["dimension"] == "misto"} == {"f8_s08", "f8_s09"}
    assert all(core.students[i]["dimension"] == d for d, ids in p.items() for i in ids)
    assert A.pick_profiles(st, seed=7) != p                                                      # a semente conta


def test_report_matches_script_and_is_complete(core):
    text = A.build_report(core, "Q1")
    assert (ROOT / A.REPORT).read_text(encoding="utf-8") == text
    q = core.questions["Q1"]
    assert text.count(q) == 1 and "a mesma em todos os exemplos" in text                           # a pergunta aparece uma vez, no cabeçalho
    assert text.count("**Resposta C2 (final):**") == 11
    for must in ("O LLM nunca vê o desfecho real", "não são acurácia", "escolhida por estratos", "ainda matriculado, desfecho final desconhecido",
                 "**2 perfis**", "Limitação", "pós-correção D8-B", "Perfis com prompt idêntico", "| **Total** | **12** | **8** | **10** |"):
        assert must in text, must
    for sid in A.pick_profiles(list(core.students.values()))["misto"]:
        g = core.generate(sid, core.resolve_question("Q1"), "C2")
        assert g.answer.strip().splitlines()[0] in text and core.outcomes[sid] == "Dropout"


def test_report_has_each_profile_with_final_answer_band_dimension_and_outcome(core):
    text = A.build_report(core, "Q1")
    for ids in A.pick_profiles(list(core.students.values())).values():
        for sid in ids:
            block = text.split(f"### {core.name_of[sid]} (código interno `{sid}`)")[1].split("\n### ")[0].split("\n## ")[0]
            assert f"**Desfecho real no conjunto de dados:** {core.outcome(sid)['label']}" in block and "**Faixa estimada:**" in block and "**Dimensão (B1):**" in block
            assert core.generate(sid, core.resolve_question("Q1"), "C2").answer.strip().splitlines()[0] in block


def test_report_has_no_protected_term_outside_model_answers(core):
    text = A.build_report(core, "Q1")
    header = text.split("## Dimensão acadêmica")[0] + text.split("## Apêndice")[1]
    low = header.lower()
    assert not any(re.search(p, low) for p in core.protected)
