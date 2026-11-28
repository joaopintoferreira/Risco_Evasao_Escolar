"""F11/F12 (§3an): nomes fictícios, desfecho real, contraste Dropout vs Graduate, e o que sai do âmbito (live, texto livre, «Novo caso»).

Os dados são os registos REAIS pré-gerados; textos marcados HIPOTÉTICO são sintéticos.
Fundamentação: Transc. 02:57, 11:21, 12:45–14:37; docs/DECISIONS.md §3an.
"""
import inspect
import json
import re
import subprocess
import sys
from collections import Counter

import gradio as gr
import pytest

from src.app import profiles, ui
from src.app.__main__ import build_core
from src.app.core import AppError
from src.common.config import ROOT, load_config
from src.eval.f8_sample import load_frozen

SAMPLE = load_frozen(load_config())[0]["students"]
OUTCOME_WORDS = re.compile(r"Dropout|Graduate|Enrolled|desfecho real|matriculado \(desfecho", re.I)


@pytest.fixture(scope="module")
def core():
    return build_core("replay")


# ---------- 2a: nomes ----------

def test_names_file_is_versioned_deterministic_and_matches_the_frozen_sample():
    d = json.loads((ROOT / profiles.NAMES_FILE).read_text(encoding="utf-8"))
    names = profiles.load_names(SAMPLE)
    assert len(names) == 30 and set(names.values()) == {s["id"] for s in SAMPLE} and set(names) <= set(profiles.NAME_POOL) and len(profiles.NAME_POOL) == 36
    assert d["seed"] == 42 and len(d["unused"]) == 6 and set(d["unused"]).isdisjoint(names) and set(d["unused"]) | set(names) == set(profiles.NAME_POOL)
    assert not ({"João", "Ebenézer", "Ebenezer"} & set(profiles.NAME_POOL))
    assert profiles.assign_names(SAMPLE) == d                                                       # o ficheiro é o sorteio determinístico, não editado à mão


def test_name_draw_uses_no_record_attribute():
    src = inspect.getsource(profiles.assign_names)
    assert not re.search(r"Gender|sexo|csv_position|band|dimension|load_raw|\bdf\b", src)
    changed = [{**s, "csv_position": 0, "band": "x", "dimension": "y", "stratum": "z", "leaf": -1} for s in SAMPLE]    # HIPOTÉTICO: outros campos não mudam o sorteio
    assert profiles.assign_names(changed)["assignment"] == profiles.assign_names(SAMPLE)["assignment"]


def test_write_names_refuses_to_overwrite_a_different_file(tmp_path):
    p = tmp_path / "n.json"
    p.write_text("{}", encoding="utf-8")
    with pytest.raises(ValueError):
        profiles.write_names(SAMPLE, path=p)                                                       # caminho absoluto sobrepõe ROOT


def test_name_never_enters_any_prompt(core):
    names = set(core.names)
    for sid in core.students:
        for q in core.questions:
            v = core.evaluator_view(sid, q)
            for c, col in v["conditions"].items():
                g = col["generated"]
                assert g.hash_matches is True                                                      # prompt == o registado ANTES de os nomes existirem
                assert not any(re.search(rf"\b{n}\b", m["content"]) for n in names for m in g.messages), (sid, q, c)
            assert v["rag"]["generated"].hash_matches is True


def test_student_dropdown_has_only_names_and_no_internal_code(core):
    demo = ui.build_demo(core)
    drops = [b for b in demo.blocks.values() if isinstance(b, gr.Dropdown)]
    stud = [b for b in drops if str(b.label).startswith("Estudante (nome fictício")]
    assert len(stud) == 1 and sorted(c[1] for c in stud[0].choices) == sorted(core.names)
    assert not any("f8_s" in str(c) for c in stud[0].choices)
    pipe = [b for b in drops if str(b.label).startswith("Perfil (nome fictício")]                          # vista pipeline do avaliador: só nomes visíveis
    assert len(pipe) == 1 and not any("f8_s" in str(c[0]) for c in pipe[0].choices) and sorted(c[0] for c in pipe[0].choices) == sorted(core.names)
    ev = [b for b in drops if str(b.label) in ("Perfil A", "Perfil B")]
    assert ev and all("f8_s" in str(b.choices) for b in ev)                                                 # código interno só no avaliador
    f = [f for f in demo.fns.values() if f.fn.__name__ == "on_student"][0]
    out = f.fn("Carlos", "Q1")
    assert "f8_s" not in "\n".join(out) and f.fn("f8_s01", "Q1")[1].startswith("⚠️")                # o código não é aceite como nome


# ---------- 2b: desfecho real ----------

def test_outcomes_counts_and_only_training_rows(core):
    out = core.outcomes
    assert Counter(out.values()) == {"Dropout": 12, "Graduate": 8, "Enrolled": 10}
    strata = Counter((core.students[i]["stratum"], o) for i, o in out.items())
    assert strata[("alta|academico", "Dropout")] == 4 and strata[("baixa|sem_fator", "Graduate")] == 6 and strata[("baixa|sem_fator", "Enrolled")] == 4
    split = json.loads((ROOT / "data/processed/split_indices.json").read_text(encoding="utf-8"))
    hold = split["holdout"] if "holdout" in split else split["test"]
    fake = [{"id": "x", "csv_position": hold[0]}]                                                   # HIPOTÉTICO: posição do hold-out
    with pytest.raises(ValueError):
        profiles.load_outcomes(load_config(), fake, core.provider.ft.train_pos)


def test_student_view_never_shows_outcome_or_internal_code(core):
    for sid in core.students:
        for q in core.questions:
            v = core.student_view(sid, q)
            shown = "\n".join(str(x) for x in v.values())
            assert not OUTCOME_WORDS.search(shown) and "f8_s" not in shown and set(v) == {"answer", "band", "band_text", "notice", "held", "source_note"}, (sid, q)


def test_evaluator_view_shows_three_class_outcome_name_code_and_notes(core):
    enrolled = next(i for i, o in core.outcomes.items() if o == "Enrolled")
    dropout = next(i for i, o in core.outcomes.items() if o == "Dropout")
    ve = core.evaluator_view(enrolled, "Q1"); vd = core.evaluator_view(dropout, "Q1")
    assert ve["outcome"]["label"] == "ainda matriculado (desfecho final desconhecido)" and vd["outcome"]["label"] == "evadiu (Dropout)"
    text = ui.render_summary(ve)
    assert core.name_of[enrolled] in text and f"`{enrolled}`" in text and "ainda matriculado (desfecho final desconhecido)" in text
    assert "O LLM nunca vê este desfecho" in text and "não são acurácia" in text and "estratos" in text


# ---------- 2c: parte B ----------

def test_contrast_choices_and_compare_by_outcome(core):
    cc = core.contrast_choices()
    assert len(cc["Dropout"]) == 12 and len(cc["Graduate"]) == 8 and all(core.outcomes[i] == "Dropout" for _, i in cc["Dropout"])
    a, b = cc["Dropout"][0][1], cc["Graduate"][0][1]
    r = core.compare_students(a, b, "Q1", "desfecho")
    assert r["mode"] == "desfecho" and r["A"]["outcome"]["key"] == "Dropout" and r["B"]["outcome"]["key"] == "Graduate" and r["A"]["name"] == core.name_of[a]
    assert r["A"]["prompt_sha256"] != r["B"]["prompt_sha256"] and r["A"]["answer"] != r["B"]["answer"]
    enrolled = next(i for i, o in core.outcomes.items() if o == "Enrolled")
    for bad in ((a, enrolled), (a, cc["Dropout"][1][1]), (cc["Graduate"][0][1], cc["Graduate"][1][1])):
        with pytest.raises(AppError):
            core.compare_students(*bad, "Q1", "desfecho")
    assert core.compare_students(a, enrolled, "Q1")["mode"] == "faixa"                              # opção por faixa continua a aceitar qualquer par
    with pytest.raises(AppError):
        core.compare_students(a, b, "Q1", "outro")


def test_ui_part_b_has_mode_switch_and_renders_outcome(core):
    demo = ui.build_demo(core)
    radios = [b for b in demo.blocks.values() if isinstance(b, gr.Radio)]
    assert any("contraste de desfecho real" in str(c) for r in radios for c in r.choices)
    f = [f for f in demo.fns.values() if f.fn.__name__ == "on_cmp"][0]
    cc = core.contrast_choices()
    ma, mb = f.fn(cc["Dropout"][0][1], cc["Graduate"][0][1], "Q1", "desfecho")
    assert "desfecho real: evadiu (Dropout)" in ma and "desfecho real: formou-se (Graduate)" in mb and core.name_of[cc["Dropout"][0][1]] in ma
    assert f.fn(cc["Dropout"][0][1], cc["Dropout"][1][1], "Q1", "desfecho")[0].startswith("⚠️")
    sw = [f for f in demo.fns.values() if f.fn.__name__ == "on_mode"][0]
    up = sw.fn("desfecho")
    assert all(core.outcomes[c[1]] == "Dropout" for c in up[0]["choices"]) and all(core.outcomes[c[1]] == "Graduate" for c in up[1]["choices"])


# ---------- fora do âmbito: live, texto livre, «Novo caso» ----------

def test_no_novo_caso_tab_or_free_text_even_with_a_live_core():
    from src.llm.backend import FakeBackend
    live = build_core("live", backend=FakeBackend())                                                # o código continua a existir e é testado em tests/test_app.py
    demo = ui.build_demo(live)
    tabs = [b.label for b in demo.blocks.values() if isinstance(b, gr.Tab)]
    assert "Novo caso" not in tabs and tabs == ["Estudante", "Avaliador", "Teste do mecanismo"]
    assert not any("Pergunta livre" in str(getattr(b, "label", "")) for b in demo.blocks.values())
    assert not any(isinstance(b, gr.Textbox) and getattr(b, "interactive", True) and "prompt" not in str(b.label).lower() for b in demo.blocks.values())


def test_cli_offers_only_replay():
    r = subprocess.run([sys.executable, "-m", "src.app", "--mode", "live"], cwd=ROOT, capture_output=True, text=True)
    assert r.returncode == 2 and "invalid choice" in r.stderr
    h = subprocess.run([sys.executable, "-m", "src.app", "--help"], cwd=ROOT, capture_output=True, text=True).stdout
    assert "{replay}" in h and "{replay,live}" not in h


def test_default_pairs_come_from_different_strata_and_part_b_labels_are_accented(core):
    """Fecho (A1, A2): o par inicial da parte B é fixo e vem de estratos diferentes (faixa E dimensão); a dimensão aparece com acentos."""
    def stratum(sid):
        return core._student(sid)["band"], core.prepare(sid, core.resolve_question("Q1"), "C2")[0].dimension.key
    for mode in ("faixa", "desfecho"):
        a, b = core.default_pair(mode)
        assert a and b and (a, b) == core.default_pair(mode)                                      # determinístico
        (ba, da), (bb, db) = stratum(a), stratum(b)
        assert ba != bb and da != db
        if mode == "desfecho":
            assert core.outcomes[a] == "Dropout" and core.outcomes[b] == "Graduate"
    a, b = core.default_pair("desfecho")
    r = core.compare_students(a, b, "Q1", "desfecho")
    txt = ui.render_profile(r["A"]) + ui.render_profile(r["B"])
    assert not re.search(r"dimensão (academico|financeiro|sem_fator|misto)\b", txt) and re.search(r"dimensão (acadêmica|financeira|mista|sem fator)", txt)
