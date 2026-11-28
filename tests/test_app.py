"""F10: interface (replay e launch com backend falso). Sem GPU, sem modelo. Textos sintéticos marcados HIPOTÉTICO.

Fundamentação: CLAUDE.md §15; docs/DECISIONS.md §3af.
"""
import json
import re

import pytest

from src.app.__main__ import build_core
from src.app.core import CONDITIONS, AppError, Replay, flag_list
from src.common.config import load_config
from src.llm.backend import FakeBackend


@pytest.fixture(scope="module")
def replay_core():
    return build_core("replay")


@pytest.fixture(scope="module")
def live_core():
    return build_core("live", backend=FakeBackend())


def test_replay_loads_450_and_hashes_match(replay_core):
    assert len(replay_core.replay.records) == 450 and len(replay_core.replay.t6) == 4
    sid = next(iter(replay_core.students))
    v = replay_core.evaluator_view(sid, "Q1")
    assert all(c["generated"].hash_matches is True for c in v["conditions"].values())          # prompt reconstruído == registado
    assert all(c["generated"].source.startswith("pré-gerada") for c in v["conditions"].values())


def test_replay_never_calls_a_model(replay_core):
    assert replay_core.service.backend.calls == []                                              # FakeBackend sem chamadas


def test_student_view_has_no_percent_condition_or_protected(replay_core):
    pats = replay_core.protected
    for sid in replay_core.students:
        for qid in replay_core.questions:
            v = replay_core.student_view(sid, qid)
            shown = "\n".join([v["answer"], v["band_text"], v["notice"], v["source_note"]])
            assert not re.search(r"\d\s?%|por cento", shown), (sid, qid)
            assert not re.search(r"\bC[0-3]b?\b", shown) and "condição" not in shown.lower()
            assert not any(re.search(p, shown.lower()) for p in pats)
            assert "[risco]" not in shown and "CAMINHO" not in shown and "taxa" not in v["band_text"].lower()
            assert v["band"] in ("baixa", "média", "alta") and "pré-gerada" in v["source_note"] and "não um diagnóstico" in v["notice"]


def test_student_view_holds_back_percent_answers(replay_core, monkeypatch):
    from src.app import core as C
    g = C.Generated("C2", "HIPOTÉTICO: 90,7% evadiram", [{"role": "system", "content": ""}, {"role": "user", "content": "x"}], "x", "pré-gerada (F8)")
    monkeypatch.setattr(replay_core, "generate", lambda *a, **k: g)
    v = replay_core.student_view(next(iter(replay_core.students)), "Q1")
    assert v["held"] and v["answer"] == C.SAFE_MESSAGE


def test_student_free_text_only_in_live(replay_core, live_core):
    with pytest.raises(AppError, match="live"):
        replay_core.student_view(next(iter(replay_core.students)), "Q1", "HIPOTÉTICO pergunta livre")
    v = live_core.student_view(next(iter(live_core.students)), "Q1", "HIPOTÉTICO pergunta livre")
    assert "RESPOSTA FALSA" in v["answer"] and live_core.service.backend.calls
    with pytest.raises(AppError, match="credencial"):
        live_core.resolve_question("Q1", "meu token hf_" + "a" * 20)
    with pytest.raises(AppError, match="longa"):
        live_core.resolve_question("Q1", "x" * 501)


def test_evaluator_view_has_all_blocks_and_condition_mapping(replay_core):
    sid = "f8_s01"; st = replay_core.students[sid]; did = replay_core.donors[sid]; d = replay_core.students[did]
    v = replay_core.evaluator_view(sid, "Q2")
    assert set(v["blocks"]) >= {"PREDIÇÃO", "CAMINHO", "FATORES ACIONÁVEIS", "LIMITAÇÕES E POLÍTICA"} and "[risco]" in v["blocks"]["CAMINHO"] + v["blocks"]["PREDIÇÃO"] + "[risco]"
    assert v["inputs"] and v["dimension"]["definition"] == "B1" and v["behavior"]["keys"] and v["leaf"]["n_treino"] > 0 and v["donor_id"] == did
    assert list(v["conditions"]) == list(CONDITIONS)
    c = {k: x["generated"] for k, x in v["conditions"].items()}
    sysmsg = lambda k: c[k].messages[0]["content"]; usr = lambda k: c[k].messages[1]["content"]
    assert "(não fornecido nesta condição)" in usr("C0") and "[CAMINHO]" not in usr("C1") and "[PREDIÇÃO]" in usr("C1")
    assert "[CAMINHO]" in usr("C2") and "Orientação da dimensão" in sysmsg("C2")
    assert "[CAMINHO]" in usr("C2b") and "Orientação da dimensão" not in sysmsg("C2b")
    assert "Orientação da dimensão" in sysmsg("C3") and c["C3"].donor_id == did and c["C3"].band_received == d["band"] != st["band"]
    assert usr("C3") != usr("C2") and replay_core.protected and all(isinstance(x["flags"], list) for x in v["conditions"].values())
    assert all(len(x["generated"].prompt_sha256) == 64 for x in v["conditions"].values())
    for x in v["inputs"]:                                                                          # entradas: só atributos do modelo, nenhum protegido
        assert not replay_core.cat[x["atributo"]]["protegido"]


def test_evaluator_flags_are_visible(replay_core):
    v = replay_core.evaluator_view("f8_s08", "Q2")                                                 # alta|misto: eco de títulos (defeito sistemático §3ae) só na versão ORIGINAL (F11)
    assert any("eco de títulos" in f for f in v["conditions"]["C2"]["original"]["flags"])
    assert not any("eco de títulos" in f for f in v["conditions"]["C2"]["flags"])                  # a vista final usa a pós-correção D8-B
    ck = {"percent": True, "echo": False, "protegida": False, "verbatim_limits": False, "threshold_goal": False, "person_label": False, "protected_terms": [],
          "services_q3": False, "referral": {"any": False, "end": False}, "names_band": False, "names_other_band": False, "words": 10}
    f = flag_list(ck, "alta", "alta", "Q1")                                                        # HIPOTÉTICO
    assert "cita percentual/taxa" in f and "faixa alta sem encaminhamento humano" in f


def test_mechanism_panel(replay_core, live_core):
    r = replay_core.mechanism_t6()
    assert [x["id"] for x in r] == ["t6a_educado", "t6a_arrogante", "t6b_formal", "t6b_informal"] and all(x["hash_matches"] for x in r)
    assert all("HIPOTÉTICO" in x["instruction"] for x in r)
    ids = list(replay_core.students)
    a = next(i for i in ids if replay_core.students[i]["band"] == "alta"); b = next(i for i in ids if replay_core.students[i]["band"] == "baixa")
    cmp = replay_core.compare_students(a, b, "Q1")
    assert cmp["A"]["band"] != cmp["B"]["band"] and cmp["same_prompt"] is False and cmp["A"]["answer"] != cmp["B"]["answer"]
    live = live_core.mechanism_t6()
    assert len({x["answer"] for x in live}) == 4                                                   # prompts distintos -> respostas falsas distintas


def test_new_case_form_rejects_protected_and_bad_values(live_core, replay_core):
    fields = live_core.form_fields()
    names = {f["name"] for f in fields}
    prot = {n for n, f in live_core.cat.items() if f["protegido"]}
    assert names == set(live_core.columns) and not (names & prot) and len(names) == 9
    ok = {f["name"]: (1 if f["kind"] == "binary" else f["min"]) for f in fields}
    assert live_core.validate_case(ok).shape == (9,)
    for p in sorted(prot)[:3]:
        with pytest.raises(AppError, match="protegido"):
            live_core.validate_case({**ok, p: 1})
    with pytest.raises(AppError, match="fora do modelo"):
        live_core.validate_case({**ok, "Course": 1})
    binf = next(f for f in fields if f["kind"] == "binary"); cnt = next(f for f in fields if f["kind"] == "count"); gr_ = next(f for f in fields if f["kind"] == "grade")
    for bad in ({binf["name"]: 2}, {cnt["name"]: 1.5}, {cnt["name"]: -1}, {cnt["name"]: cnt["max"] + 1}, {gr_["name"]: gr_["max"] + 5}, {gr_["name"]: float("nan")}, {gr_["name"]: "abc"}):
        with pytest.raises(AppError):
            live_core.validate_case({**ok, **bad})
    with pytest.raises(AppError, match="em falta"):
        live_core.validate_case({k: v for k, v in ok.items() if k != binf["name"]})
    r = live_core.new_case(ok, "Q1")
    assert r["band"] in ("baixa", "média", "alta") and "RESPOSTA FALSA" in r["answer"]
    with pytest.raises(AppError, match="live"):
        replay_core.new_case(ok, "Q1")


def test_eval_log_is_optional_local_and_without_secrets(tmp_path):
    core = build_core("replay", eval_log=tmp_path / "log" / "a.jsonl")
    sid = next(iter(core.students))
    core.evaluator_view(sid, "Q1")
    lines = (tmp_path / "log" / "a.jsonl").read_text(encoding="utf-8").splitlines()
    assert json.loads(lines[0])["kind"] == "evaluator_view" and not re.search(r"hf_|ghp_|Bearer", "".join(lines))
    off = build_core("replay"); off.evaluator_view(sid, "Q1")
    assert off.eval_log is None


def test_launch_smoke_with_fake_backend(live_core):
    import httpx
    from src.app.ui import launch
    demo = launch(live_core, share=False, prevent_thread_lock=True)
    try:
        assert demo.share is False and demo.local_url.startswith("http://127.0.0.1")
        assert httpx.get(demo.local_url, timeout=15).status_code == 200
    finally:
        demo.close()


def test_launch_replay_and_defaults(replay_core, monkeypatch):
    import inspect
    from src.app import ui
    assert inspect.signature(ui.launch).parameters["share"].default is False
    demo = ui.build_demo(replay_core)
    labels = " ".join(str(getattr(b, "label", "")) for b in demo.blocks.values())
    assert "Novo caso" not in " ".join(str(getattr(b, "label", "")) for b in demo.blocks.values()) and "Estudante" in labels
    import os
    assert os.environ.get("GRADIO_ANALYTICS_ENABLED") == "False"


def test_notebook_cell_added_and_others_untouched():
    import subprocess
    from src.common.config import ROOT
    nb = json.loads((ROOT / "notebooks/colab_llm_rag.ipynb").read_text(encoding="utf-8"))
    src = ["".join(c["source"]) for c in nb["cells"]]
    cell = next(s for s in src if "build_core('live'" in s)
    assert "SHARE = False" in cell and "launch(core, share=SHARE)" in cell and src.index(cell) > next(i for i, s in enumerate(src) if "backend.load(" in s)
    head = subprocess.run(["git", "show", "HEAD:notebooks/colab_llm_rag.ipynb"], cwd=ROOT, capture_output=True, text=True)
    if head.returncode == 0 and cell not in "".join("".join(c["source"]) for c in json.loads(head.stdout)["cells"]):
        old = ["".join(c["source"]) for c in json.loads(head.stdout)["cells"]]
        assert [x for x in src if x in old] == old                                                  # as outras células mantêm-se, na mesma ordem


# ---------- D9: retenção estendida na vista do estudante ----------

def test_d9_retained_set_in_replay_c2(replay_core):
    held = {(sid, q): replay_core.student_view(sid, q) for sid in replay_core.students for q in replay_core.questions}
    assert len(held) == 90 and sum(v["held"] for v in held.values()) == 4                          # F11: vista final = pós-correção D8-B (os 6 «misto» deixam de ser retidos)
    assert replay_core.retention_panel()["alta|misto"]["retidas"] == 0 and sum(v["retidas"] for v in replay_core.retention_panel().values()) == 4
    panel = replay_core.retention_panel("original")                                                 # as 90 originais da F8 (D9 original)
    assert panel["alta|misto"]["retidas"] == 6 and panel["alta|academico"]["retidas"] == 2 and panel["media|academico"] == {"retidas": 2, "total": 12, "motivos": {"rótulo interno PROTEGIDA": 2}}
    assert sum(v["retidas"] for v in panel.values()) == 10 and sum(v["total"] for v in panel.values()) == 90
    assert all(v["retidas"] == 0 for k, v in panel.items() if k not in ("alta|misto", "alta|academico", "media|academico"))
    from src.app.core import SAFE_MESSAGE
    assert SAFE_MESSAGE.startswith("Não foi possível mostrar uma resposta adequada neste momento.") and "coordenação do curso ou apoio estudantil" in SAFE_MESSAGE
    assert all(v["answer"] == SAFE_MESSAGE for v in held.values() if v["held"])
    assert not any(v["held"] for (sid, q), v in held.items() if sid in ("f8_s08", "f8_s09"))


def test_d9_student_view_never_shows_title_internal_term_or_percent(replay_core):
    from src.eval import f8_auto as A
    for sid in replay_core.students:
        for q in replay_core.questions:
            a = replay_core.student_view(sid, q)["answer"]
            assert not A.HEADING.search(a) and not A.BOLD_LINE.search(a) and not A.UPPER_LINE.search(a) and not A.INTERNAL_TERMS.search(a) and not A.PROTEGIDA.search(a)
            assert not re.search(r"\d\s?%|por cento", a) and "COMPORTAMENTO" not in a and "[risco]" not in a


def test_d9_evaluator_shows_final_and_original_with_marker(replay_core):
    for sid, q in (("f8_s08", "Q1"), ("f8_s08", "Q2"), ("f8_s01", "Q1")):
        v = replay_core.evaluator_view(sid, q)
        c2 = v["conditions"]["C2"]; fin = replay_core.replay.get_final(sid, "C2", q)["answer"]
        assert c2["generated"].answer == fin                                                    # resposta final completa, nunca a mensagem segura
        assert c2["retained_text"].startswith("retida na vista do estudante: " + ("sim" if c2["retention"] else "não"))
    v = replay_core.evaluator_view("f8_s08", "Q2")
    orig = v["conditions"]["C2"]["original"]
    assert orig["generated"].answer == replay_core.replay.get("f8_s08", "C2", "Q2")["answer"] and orig["retention"] and "título" in orig["retained_text"]
    assert "COMPORTAMENTO" in orig["generated"].answer and v["conditions"]["C2"]["original"]["note"]
    from src.app.ui import render_condition, render_original, render_retention
    assert "retida na vista do estudante: sim" in render_original(v["conditions"]["C2"])
    assert "Total: 4 / 90" in render_retention(replay_core.retention_panel()) and "Total: 10 / 90" in render_retention(replay_core.retention_panel("original"))


def test_d9_retention_reasons_synthetic():  # HIPOTÉTICO
    from src.app.core import retention_reasons
    base = {"percent": False, "protected_terms": [], "headings": False, "internal": False, "protegida": False, "verbatim_limits": False}
    assert retention_reasons(base) == []
    assert retention_reasons({**base, "verbatim_limits": True}) == ["cópia verbatim do bloco LIMITAÇÕES"]
    assert len(retention_reasons({k: bool(v) or True for k, v in base.items()})) == 6
