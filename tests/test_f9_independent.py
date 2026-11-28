"""F9b independentes: esquema, coerência e métricas num caso sintético conhecido. Dados HIPOTÉTICOS nos casos sintéticos.

Fundamentação: docs/DECISIONS.md §3ak (consultas independentes, pós-congelamento).
"""
import yaml

from src.common.config import ROOT
from src.retrieval import independent as I

IDS = I.corpus_ids()


def test_real_file_schema_and_coherence():
    raw = yaml.safe_load((ROOT / I.QUERIES_FILE).read_text(encoding="utf-8"))["consultas"]
    assert [q["id"] for q in raw] == [f"IND{i:02d}" for i in range(1, 17)]
    ok, bad = I.validate(raw, IDS)
    assert not bad and len(ok) == 16


def test_incoherent_entry_is_excluded_not_fatal():  # HIPOTÉTICO
    qs = [{"id": "X1", "autor": "joao", "texto": "a", "fontes_esperadas": ["caped"], "fora_do_corpus": False},
          {"id": "X2", "autor": "joao", "texto": "b", "fontes_esperadas": ["caped"], "fora_do_corpus": True},
          {"id": "X3", "autor": "outro", "texto": " ", "fontes_esperadas": ["nao_existe"], "fora_do_corpus": False},
          {"id": "X1", "autor": "joao", "texto": "c", "fontes_esperadas": [], "fora_do_corpus": True}]
    ok, bad = I.validate(qs, IDS)
    assert [q["id"] for q in ok] == ["X1"] and [b[0] for b in bad] == ["X2", "X3", "X1"]
    assert "incoerente" in bad[0][1] and "inexistentes" in bad[1][1] and "duplicado" in bad[2][1]


def test_eligibility_and_unreachable():  # HIPOTÉTICO
    chunks = [{"fonte": "a"}, {"fonte": "b"}]
    assert I.eligible(["a", "c"], chunks, [0]) == ["a"] and I.eligible(["b"], chunks, [0]) == []


def test_summarize_known_case():  # HIPOTÉTICO: ranks 1, 3, None, 5 -> recall@1=1/4, @3=2/4, @5=3/4; MRR@5=(1+1/3+0+1/5)/4
    d = I.summarize([1, 3, None, 5])
    assert (d["recall@1"]["hits"], d["recall@3"]["hits"], d["recall@5"]["hits"], d["n"]) == (1, 2, 3, 4)
    assert abs(d["MRR@5"]["valor"] - (1 + 1 / 3 + 0.2) / 4) < 1e-12
    assert I.summarize([])["n"] == 0


def test_first_rank():  # HIPOTÉTICO
    assert I.first_rank([{"fonte": "x"}, {"fonte": "a"}], ["a"]) == 2 and I.first_rank([{"fonte": "x"}], ["a"]) is None
