"""F11: o que NUNCA aparece na interface (atributos protegidos, hold-out, fontes/materiais fora da vista do avaliador, avaliação humana).

Fundamentação: CLAUDE.md §7.6, §15; docs/DECISIONS.md §3af. Textos marcados HIPOTÉTICO são sintéticos.
"""
import json
import re
from pathlib import Path

import pytest

from src.app import core as C
from src.app import ui
from src.app.__main__ import build_core
from src.common.config import ROOT


@pytest.fixture(scope="module")
def core():
    return build_core("replay")


def _student_text(v: dict) -> str:
    return "\n".join(str(x) for x in (v["answer"], v["band"], v["band_text"], v["notice"], v["source_note"]))


def test_student_view_shows_no_source_material_condition_or_number(core):
    ids, urls, names = set(), set(), set()
    for sid in core.students:
        for q in core.questions:
            rag = core.rag_block(sid, core.resolve_question(q))
            for p in rag["passages"]:
                ids.add(str(p["chunk_id"])); urls.add(str(p["url"])); names.add(str(p["source"]))
    assert ids and urls
    for sid in core.students:
        for q in core.questions:
            t = _student_text(core.student_view(sid, q))
            assert not any(i in t for i in ids) and not any(u in t for u in urls) and "http" not in t.lower()
            assert not any(len(n) > 12 and n in t for n in names)                                    # nome de fonte do índice nunca na vista do estudante
            assert not re.search(r"\bC(0R|[0-4])b?\b", t) and "BM25" not in t and "materiais recuperados" not in t.lower()
            assert not re.search(r"\d\s?%|por cento|(probabilidade|taxa|chance)s?[^.\n]{0,40}\d", t.lower())   # nenhuma probabilidade/taxa exata (limiares de nota do caminho, como 12,25, são permitidos)


def test_no_protected_attribute_in_any_view_or_prompt(core):
    pats = core.protected
    assert pats
    for sid in core.students:
        for q in core.questions:
            sv = _student_text(core.student_view(sid, q)).lower()
            assert not any(re.search(p, sv) for p in pats), (sid, q)
            v = core.evaluator_view(sid, q)
            for x in v["inputs"]:
                assert not core.cat[x["atributo"]]["protegido"]
            shown = "\n".join([ui.render_summary(v), ui.render_c2_side(v["rag"]), ui.render_c0r(v["c0r"])]).lower()
            prompts = "\n".join(m["content"] for col in v["conditions"].values() for m in col["generated"].messages if col["generated"].condition != "C0").lower()
            for text in (shown, prompts):
                assert not any(re.search(p, text) for p in pats), (sid, q)
    # os rótulos das colunas do catálogo marcadas protegido nunca estão entre as entradas do modelo
    assert not [c for c in core.columns if core.cat[c]["protegido"]]


def test_holdout_is_unreachable_and_still_single_open(core):
    split = json.loads((ROOT / "data/processed/split_indices.json").read_text(encoding="utf-8"))
    train, hold = set(split["train"]), split["holdout"] if "holdout" in split else split.get("test")
    assert all(int(s["csv_position"]) in train for s in core.students.values())
    assert hold and not (set(hold) & {int(s["csv_position"]) for s in core.students.values()})
    with pytest.raises(ValueError):
        core.provider.path_for(hold[0])
    import hashlib
    assert hashlib.sha256((ROOT / "data/processed/holdout_opened.json").read_bytes()).hexdigest() == "ec3c4e174f5e51e19425a838c4e8ab9d1352c6a612e57f99fb4417df43aa518d"


def test_app_code_never_reads_human_evaluation_files():
    for f in ("core.py", "ui.py", "__main__.py"):
        src = (ROOT / "src/app" / f).read_text(encoding="utf-8").lower()
        assert not any(w in src for w in ("experiments/f9/human", "consenso", "blind_key", "avaliacao_", "experiments/f8/human", "holdout_opened")), f


def test_live_only_features_are_closed_in_replay(core):
    with pytest.raises(C.AppError):
        core.resolve_question("Q1", "pergunta livre")
    with pytest.raises(C.AppError):
        core.new_case({}, "Q1")
    assert core.eval_log is None                                                                  # log de interações desligado por omissão


def test_rendered_evaluator_text_labels_versions_and_c0r(core):
    v = core.evaluator_view("f8_s08", "Q3")
    orig = ui.render_original(v["conditions"]["C2"])
    assert "original" in orig and "avaliação humana cega da F8" in orig and v["conditions"]["C2"]["original"]["generated"].prompt_sha256[:16] in orig
    assert "pós-correção D8-B" in ui.render_condition("C2", v["conditions"]["C2"], None)[0]
    assert "resposta única repetida (n=1)" in ui.render_c0r(v["c0r"]) and "Fontes recuperadas" in ui.render_rag(v["rag"])[1]
    assert "não foi substituída" in ui.render_original(core.evaluator_view("f8_s01", "Q3")["conditions"]["C2"])


def test_secret_redaction_in_error_text():  # HIPOTÉTICO: valor fictício, não é um token real
    assert "hf_" not in ui.fmt_error(C.AppError("falha hf_" + "A" * 30))
