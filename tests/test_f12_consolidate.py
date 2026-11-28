"""F12: relatório de resultados consolidados. Fundamentação: CLAUDE.md §10 (F12); docs/DECISIONS.md §3an. Sem hold-out, sem gerações novas."""
import json
import re

import pytest

from src.common.config import ROOT
from src.eval import f12_consolidate as C


@pytest.fixture(scope="module")
def text():
    return C.build()


def _norm(t: str) -> str:
    return re.sub(r"commit [0-9a-f]{7}|commit não versionado", "commit X", t)


def test_report_matches_script_ignoring_commit_hashes(text):
    assert _norm((ROOT / C.REPORT).read_text(encoding="utf-8")) == _norm(text)


def test_script_never_opens_the_holdout():
    src = (ROOT / "src/eval/f12_consolidate.py").read_text(encoding="utf-8")
    assert not any(w in src for w in ("holdout_indices", "final=True", "eval_holdout", "load_split", "_read("))


def test_key_numbers_match_their_sources(text):
    h = json.load(open(ROOT / "reports/f2_holdout_results.json"))
    assert f"| {h['n']} | {h['n_dropout']} |" in text and "| 885 | 284 | 0,321 | 0,881 | 0,800 |" in text
    assert "| F2 | 0,147 | 0,523 | 0,905 | 0,663 | 491 |" in text and "| F1 | 0,434 | 0,765 | 0,711 | 0,737 | 264 |" in text
    assert "| **Total** | 2288 | 623 | 628 | 3539 |" in text and "| **Total** | 30 | 12 | 8 | 10 |" in text
    assert "| consistência (0–2) | 0–2 | 97% | 2 | 0,97" in text and "| sem causas inferidas (0/1) | 0–1 | 77% | 17 | 0,44" in text
    assert "| C3 (controlo) | 0,20 |" in text and "| C2 | 1,67 |" in text
    assert "| Eco de títulos ou termos internos | 24/24 | 0/24 |" in text
    assert "diferença = 0,007" in text and "**escolhido: bm25**" in text and "| MRR@5 | 0,496 |" in text
    assert "**após Holm: servico_nomeado, utilidade_acionavel_0_2**" in text and "**após Holm: servico_nomeado**." in text
    assert "| Q3 | C4 | 15 | 15/15 | 6/15 | 6 / 0 | 9/15 |" in text and "| Q2 | C4 | 15 | 15/15 | 3/15 | 3 / 0 | 12/15 |" in text


def test_every_section_has_sources_marks_and_gaps(text):
    for sec in ("## A.", "## B.", "## C.", "## D.", "## E.", "## F. Lacunas", "### F1.", "### F2."):
        assert sec in text, sec
    for sub in re.split(r"\n### ", text.split("## F. Lacunas")[0])[1:]:
        title = sub.split("\n")[0]
        assert "Fonte" in sub and re.search(r"\[V\]|\[R", sub), title                                     # cada tabela: origem e marca
    assert len(re.findall(r"\(commit [0-9a-f]{7}\)", text)) >= 25
    assert "não é representativa" in text and "**não recalculado**" in text
