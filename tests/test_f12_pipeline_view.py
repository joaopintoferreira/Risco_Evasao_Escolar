"""F12: «vista pipeline» (vista inicial do avaliador): 4 passos numerados, sem desfecho real, sem código interno e sem hashes por defeito; o resto fica em «Avançado».

Fundamentação: docs/DECISIONS.md §3an (replay é o modo final); CLAUDE.md §15 (nenhum atributo protegido em nenhuma vista).
"""
import re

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


def _handler(demo):
    return [f for f in demo.fns.values() if getattr(f.fn, "__name__", "") == "on_eval"][0]


def test_four_numbered_steps_in_simple_language(core):
    v = core.evaluator_view("f8_s08", "Q1")
    p = ui.render_pipeline(v)
    assert len(p) == 4
    for i, t in enumerate(("### 1. Registro", "### 2. Predição e caminho de decisão", "### 3. Contexto enviado ao LLM", "### 4. Resposta: Resposta completa do sistema (C2), versão final")):
        assert p[i].startswith(t) and p[i].split("\n")[1].startswith("_")      # uma frase de explicação em cada passo
    assert core.name_of["f8_s08"] in p[0] and "Faixa de risco estimada: alta" in p[1] and "mista" in p[2]
    assert p[3].endswith(v["conditions"]["C2"]["generated"].answer)


def test_default_steps_hide_outcome_internal_code_and_hashes(core):
    for sid in core.students:
        for q in core.questions:
            txt = "\n".join(ui.render_pipeline(core.evaluator_view(sid, q)))
            assert not re.search(r"f8_s\d+", txt) and "sha256" not in txt.lower() and not re.search(r"\b[0-9a-f]{16,}\b", txt)
            assert "Desfecho real" not in txt and "desfecho real:" not in txt.lower() and "Dropout" not in txt and "Graduate" not in txt
            assert not re.search(r"\[(risco|protetor|neutra)\]", txt.split("### 3.")[0]), "marcas internas no passo 2"


def test_no_protected_attribute_in_pipeline(core):
    protected = [n for n in core.protected]
    for sid in core.students:
        txt = "\n".join(ui.render_pipeline(core.evaluator_view(sid, "Q1"))).lower()
        for term in protected:
            assert term.lower() not in txt, term


def test_pipeline_is_first_and_everything_else_is_in_collapsed_advanced(demo):
    accs = [b for b in demo.blocks.values() if isinstance(b, gr.Accordion) and str(b.label).startswith("Avançado")]
    assert len(accs) == 1 and accs[0].open is False
    adv = accs[0]

    def inside(b):
        p = getattr(b, "parent", None)
        while p is not None and p is not adv:
            p = getattr(p, "parent", None)
        return p is adv
    labels = adv.label + " " + " ".join(str(getattr(b, "label", "") or "") + str(getattr(b, "value", "") or "") for b in demo.blocks.values() if inside(b))
    for need in ("Versão original (F8; base da avaliação humana)", "Comparação lado a lado", "Sondas de cobertura", "Prompt completo", "desfecho real"):
        assert need in labels, need


def test_handler_outputs_keep_everything_and_add_four_steps(core, demo):
    f = _handler(demo)
    ok = f.fn("f8_s08", "Q3"); bad = f.fn("desconhecido", "Q3")
    assert len(ok) == len(f.outputs) == len(bad)
    assert ok[0] == "" and bad[0].startswith("⚠️") and ok[1].startswith("### 1.") and ok[4].startswith("### 4.")
    joined = "\n".join(ok)
    assert "Desfecho real" in joined and "Fontes recuperadas" in joined and "resposta única repetida (n=1)" in joined      # nada se perdeu: só no Avançado


# ---------- nomes visíveis e painéis recolhíveis ----------
def test_names_dictionary_is_single_source_and_codes_stay_internal(core):
    from src.app.core import COND_NAMES, CONDITIONS, cond_label
    assert COND_NAMES == {"C0": "Sem contexto (só a pergunta)", "C1": "Só a faixa de risco", "C2": "Resposta completa do sistema", "C2b": "Contexto completo, sem texto de comportamento",
                          "C3": "Contexto trocado (controle: de outro estudante)", "C4": "Resposta completa + materiais da UFSC", "C0R": "Sem contexto, com materiais",
                          "T6a": "Tom: educado ou arrogante", "T6b": "Estilo: formal ou informal"}
    assert cond_label("C2") == "Resposta completa do sistema (C2)" and cond_label("X9") == "X9"
    assert CONDITIONS == ("C0", "C1", "C2", "C2b", "C3")                                   # identificadores internos inalterados
    v = core.evaluator_view("f8_s08", "Q3")
    assert set(v["conditions"]) == set(CONDITIONS)                                        # as chaves dos dados continuam a ser os códigos


def test_all_panels_exist_and_start_closed(demo):
    from src.app.core import cond_label
    accs = [b for b in demo.blocks.values() if isinstance(b, gr.Accordion)]
    labels = [str(b.label) for b in accs]
    assert all(b.open is False for b in accs), [str(b.label) for b in accs if b.open]
    for need in ("Avançado", "Mostrar as 5 condições", "Parte A", "Parte B", cond_label("T6a"), cond_label("T6b"), "Comparação lado a lado", "Sondas de cobertura") + tuple(cond_label(c) for c in ("C0", "C1", "C2", "C2b", "C3")):
        assert any(need in lab for lab in labels), need
    five = [lab for lab in labels if lab.endswith(("(C0)", "(C1)", "(C2)", "(C2b)", "(C3)")) and "Comparação" not in lab and "retidas" not in lab]
    assert len(five) == 5


def test_mechanism_t6_split_in_two_panels_and_student_tab_unchanged(core, demo):
    f = [f for f in demo.fns.values() if getattr(f.fn, "__name__", "") == "on_t6"][0]
    a, b = f.fn()
    assert len(f.outputs) == 2 and "educado" in a and "formal" in b and "arrogante" in a and "informal" in b
    from src.app.core import COND_NAMES
    st = []
    for blk in demo.blocks.values():
        p = getattr(blk, "parent", None)
        while p is not None and not isinstance(p, gr.Tab):
            p = getattr(p, "parent", None)
        if p is not None and p.label == "Estudante":
            st += [str(getattr(blk, "label", "") or ""), str(getattr(blk, "value", "") or "")]
    txt = "\n".join(st)
    assert not any(n in txt for n in COND_NAMES.values()) and not any(f"({c})" in txt for c in COND_NAMES)
