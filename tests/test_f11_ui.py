"""F11: interface Gradio (replay completo). Duas vistas, nada de fontes na vista do estudante, avaliador com C2 | C4 e C0R n=1. Sem modelo.

Fundamentação: CLAUDE.md §15; docs/DECISIONS.md §3af.
"""
import gradio as gr
import pytest

from src.app import ui
from src.app.__main__ import build_core


@pytest.fixture(scope="module")
def core():
    return build_core("replay")


@pytest.fixture(scope="module")
def demo(core):
    return ui.build_demo(core)


def _tab_of(block):
    p = getattr(block, "parent", None)
    while p is not None and not isinstance(p, gr.Tab):
        p = getattr(p, "parent", None)
    return p.label if p is not None else None


def _texts(demo, tab):
    out = []
    for b in demo.blocks.values():
        if _tab_of(b) == tab:
            out += [str(getattr(b, "label", "") or ""), str(getattr(b, "value", "") or "")]
    return "\n".join(out)


def test_two_views_and_no_live_tab_in_replay(demo):
    tabs = [b.label for b in demo.blocks.values() if isinstance(b, gr.Tab)]
    assert tabs[:2] == ["Estudante", "Avaliador"] and "Novo caso" not in tabs and "Teste do mecanismo" in tabs


def test_student_tab_has_no_rag_c4_or_sources(demo):
    t = _texts(demo, "Estudante")
    assert "Estudante" in t and "Perguntar" in t
    for forbidden in ("C4", "C0R", "fonte", "Fonte", "BM25", "material", "Prompt", "original", "pós-correção"):
        assert forbidden not in t.replace("Estudante (id de demonstração)", ""), forbidden


def test_evaluator_tab_has_versions_c2_c4_c0r_and_probes(demo):
    t = _texts(demo, "Avaliador")
    assert "Versão original (F8; base da avaliação humana)" in t and "Comparação lado a lado" in t and "(C4)" in t and "(C0R)" in t and "Sondas de cobertura" in t
    assert "avaliação humana cega da F8" in t and "pós-correção D8-B" in t and "f9_probe_S1" in t and "f9_probe_S6" in t
    assert t.count("Versão original (F8; base da avaliação humana)") == 5                         # uma por condição


def test_evaluator_handler_output_count_matches_components(core, demo):
    fns = [f for f in demo.fns.values() if getattr(f.fn, "__name__", "") == "on_eval"]
    assert len(fns) == 1
    f = fns[0]
    ok = f.fn("f8_s08", "Q3"); bad = f.fn("desconhecido", "Q3")
    assert len(ok) == len(f.outputs) == len(bad)
    assert ok[0] == "" and bad[0].startswith("⚠️")
    joined = "\n".join(ok)
    assert "resposta única repetida (n=1)" in joined and "Fontes recuperadas" in joined and "pós-correção D8-B" in joined and "original" in joined


def test_student_handler_returns_only_band_answer_and_notice(core, demo):
    f = [f for f in demo.fns.values() if getattr(f.fn, "__name__", "") == "on_student"][0]
    out = f.fn(core.name_of["f8_s08"], "Q1")
    assert len(out) == len(f.outputs) == 3
    assert out[0].startswith("Faixa qualitativa") and "não um diagnóstico" in out[2]
    assert "http" not in "\n".join(out) and "C4" not in "\n".join(out)


def test_launch_replay_serves_and_defaults_closed(core):
    import httpx
    demo = ui.launch(core, share=False, prevent_thread_lock=True)
    try:
        assert demo.share is False and demo.local_url.startswith("http://127.0.0.1")
        assert httpx.get(demo.local_url, timeout=15).status_code == 200
    finally:
        demo.close()
