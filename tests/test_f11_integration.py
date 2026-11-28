"""F11: integração (replay completo, sem modelo, CPU). Os dados são os registos REAIS pré-gerados (F8, pós-correção D8-B, F9c); nada hipotético.

Fundamentação: CLAUDE.md §10 (F11), §15; docs/DECISIONS.md §3af, §3aj, §3ak, §3al.
"""
import json
from collections import Counter

import pytest

from src.app.__main__ import build_core
from src.app.core import C0R_LABEL, CONDITIONS, POS_SOURCE
from src.common.config import ROOT


@pytest.fixture(scope="module")
def core():
    return build_core("replay")


@pytest.fixture(scope="module")
def views(core):
    return {(sid, q): core.evaluator_view(sid, q) for sid in core.students for q in core.questions}


def test_replay_record_counts(core):
    r = core.replay
    assert len(r.records) == 450 and len(r.t6) == 4
    assert Counter(k[1] for k in r.rag_index) == {"C4": 90, "C0R": 30}                       # shards da F9c: 90 C4 + 30 C0R
    assert len(r.probes) == 6 and all(p["condition"] == "C4" for p in r.probes)               # + 6 sondas = 126 gerações
    assert len(r.rag_index) + len(r.probes) == 126
    assert len(r.pos_index) == 24 and Counter(k[1] for k in r.pos_index) == {"C2": 6, "C3": 18}   # D8-B: 6 C2 (2 mistos × 3) + 18 C3 (6 doadores × 3)


def test_all_students_all_questions_have_all_conditions_with_matching_hash(core, views):
    assert len(views) == 90
    for (sid, q), v in views.items():
        assert list(v["conditions"]) == list(CONDITIONS)
        for c, col in v["conditions"].items():
            g = col["generated"]
            assert g.answer.strip() and g.hash_matches is True, (sid, q, c)                    # vista final: prompt reconstruído == registado em TODOS os 450
        rag = v["rag"]
        assert rag["generated"].answer.strip() and rag["generated"].hash_matches is True, (sid, q)     # C4: 90 de 90
        assert rag["passages"], (sid, q)
    assert core.replay.rag_index[("f8_s01", "C4", "Q1")]["answer"] == views[("f8_s01", "Q1")]["rag"]["generated"].answer
    assert core.service.backend.calls == [] and core.rag_service.backend.calls == []


def test_exactly_24_records_have_original_next_to_post_correction(core, views):
    with_orig = [(sid, q, c) for (sid, q), v in views.items() for c, col in v["conditions"].items() if col["original"] is not None]
    assert len(with_orig) == 24 and set(with_orig) == {(k[0], k[2], k[1]) for k in core.replay.pos_index}
    for sid, q, c in with_orig:
        col = views[(sid, q)]["conditions"][c]
        fin, orig = col["generated"], col["original"]["generated"]
        assert fin.source == POS_SOURCE and orig.source.endswith("original)")
        assert fin.answer == core.replay.pos_index[(sid, c, q)]["answer"] and orig.answer == core.replay.get(sid, c, q)["answer"] and fin.answer != orig.answer
        assert fin.prompt_sha256 != orig.prompt_sha256 and len(orig.prompt_sha256) == 64                  # hashes das duas versões
        assert orig.hash_matches is None and "avaliação humana cega da F8" in col["original"]["note"] and "ORIGINAL" in col["original"]["note"]
        assert orig.prompt_sha256 == core.replay.get(sid, c, q)["prompt_sha256"]                           # hash REGISTADO
    assert Counter(c for _, _, c in with_orig) == {"C2": 6, "C3": 18}


def test_student_view_serves_only_c2_post_correction_for_mixed(core):
    for sid in ("f8_s08", "f8_s09"):
        for q in core.questions:
            v = core.student_view(sid, q)
            assert v["answer"] == core.replay.pos_index[(sid, "C2", q)]["answer"] and not v["held"]
    v = core.student_view("f8_s01", "Q1")
    assert v["answer"] == core.replay.get("f8_s01", "C2", "Q1")["answer"] or v["held"]
    assert set(v) == {"answer", "band", "band_text", "notice", "held", "source_note"}


def test_c2_and_c4_side_by_side_and_c0r_is_single_answer_on_q3_only(core, views):
    for (sid, q), v in views.items():
        assert v["rag"]["c2"].answer == v["conditions"]["C2"]["generated"].answer                       # C2 final ao lado da C4
        assert v["rag"]["generated"].condition == "C4"
        if q == "Q3":
            c0r = v["c0r"]
            assert c0r["label"] == C0R_LABEL == "resposta única repetida (n=1)" and c0r["n_records"] == 30 and c0r["identical"] is True
            assert c0r["generated"].answer == core.replay.c0r["answer"] and "Não foi avaliada por humanos" in c0r["note"]
        else:
            assert v["c0r"] is None
    c0r = [r for k, r in core.replay.rag_index.items() if k[1] == "C0R"]
    assert len({r["answer"] for r in c0r}) == 1 and {r["question_id"] for r in c0r} == {"Q3"}


def test_probes_are_exposed_to_the_evaluator_only(core):
    ps = core.probes()
    assert [p["id"] for p in ps] == [f"f9_probe_S{i}" for i in range(1, 7)] and all(p["answer"].strip() and p["expected"] for p in ps)


def test_frozen_experiment_logs_are_not_modified_by_replay():
    out = __import__("subprocess").run(["git", "diff", "--name-only", "HEAD", "--", "experiments"], cwd=ROOT, capture_output=True, text=True).stdout
    assert out.strip() == ""


def test_session_without_recuperador_still_serves_condition_views():
    c = build_core("replay")
    c.rag_service = None
    v = c.evaluator_view("f8_s01", "Q3")
    assert v["rag"] is None and v["c0r"] is not None and list(v["conditions"]) == list(CONDITIONS)
