"""F9b: chunking, filtro de abrangência, BM25, seleção top-k, consultas de validação, cache denso e regra de escolha. Sem rede nem torch.

Fundamentação: docs/DECISIONS.md §3ak (F9b). Textos sintéticos marcados HIPOTÉTICO.
"""
import ast
import re

import numpy as np
import pytest
import yaml

from src.common.config import ROOT, load_config
from src.corpus.build import CORPUS, is_subsequence, split_front_matter, squash
from src.retrieval import chunking as CH
from src.retrieval.bm25 import BM25, tokenize
from src.retrieval.retriever import Bm25Retriever
from src.retrieval.search import build_query, select_topk

CFG = load_config(); F9 = CFG["f9"]


@pytest.fixture(scope="module")
def chunks():
    return CH.load_chunks(CFG)


@pytest.fixture(scope="module")
def queries():
    return yaml.safe_load((ROOT / F9["validation_file"]).read_text(encoding="utf-8"))["consultas"]


def test_chunks_file_in_sync_and_deterministic(chunks):
    a, b = CH.build_chunks(CFG), CH.build_chunks(CFG)
    assert a == b and a == chunks                       # o ficheiro versionado corresponde ao corpus limpo atual


def test_chunk_invariants(chunks):
    ids = [c["id"] for c in chunks]
    assert len(ids) == len(set(ids)) and all(re.fullmatch(r"[a-z_]+#\d+", i) for i in ids)
    mx = F9["chunking"]["max_words"]
    assert all(c["n_palavras"] == len(c["texto"].split()) and (c["n_palavras"] <= CH.TAIL_TOLERANCE * mx or c["fonte"] == "acolhe_ararangua") for c in chunks)   # acolhe_ararangua: um serviço = um chunk, sem teto (Emenda E3)
    assert sum(c["n_palavras"] < F9["chunking"]["min_words"] for c in chunks if c["fonte"] != "acolhe_ararangua") < len(chunks) / 4   # acolhe_ararangua: modo um_servico_por_chunk (Emenda E2) sem mínimo de palavras
    for c in chunks:
        assert c["fonte"] in c["id"] and c["url"].startswith("http") and c["data_acesso"] == "2026-10-26" and c["titulo"]
    for sid in {c["fonte"] for c in chunks}:            # nada acrescentado: o texto dos chunks é subsequência do limpo; ids sequenciais por fonte
        body = split_front_matter((CORPUS / "clean" / f"{sid}.md").read_text(encoding="utf-8"))[1]
        mine = [c for c in chunks if c["fonte"] == sid]
        assert [int(c["id"].split("#")[1]) for c in mine] == list(range(1, len(mine) + 1))
        assert is_subsequence(squash("".join(c["texto"] for c in mine)), squash(body)), sid
        assert squash("".join(c["texto"] for c in mine)) == squash(body), sid          # cobertura total, sem sobreposição


def test_index_membership_follows_the_decisions(chunks):
    prim = {"araranguá", "ufsc-geral", "nacional"}
    assert set(F9["indice_primario"]) == prim
    for c in chunks:
        assert c["no_indice"] == (c["abrangencia"] not in prim or c["fonte"] == "prae_guia_pdf" and "Como realizar matrícula" in c["secao"] or c["fonte"] == "prae_guia_pdf" and "regime de créditos" in c["secao"])
    by = {}
    for c in chunks:
        by.setdefault(c["fonte"], set()).add((c["abrangencia"], c["no_indice"]))
    assert by["prae_psicologia"] == by["prae_atend_indiv"] == {("florianópolis", True)}
    assert by["prae_bolsa"] == by["prae_isencao_ru"] == {("ufsc-geral", False)} and by["acolhe_ararangua"] == {("araranguá", False), ("florianópolis", True)}   # Emenda E2
    assert by["acolhe_urgencia"] == {("araranguá", False), ("outro-campus", True), ("florianópolis", True)}
    assert ("nacional", False) in by["caped"]
    creditos = [c for c in chunks if "13 e\nmáximo de 30" in c["texto"] or "máximo de 30 créditos" in c["texto"].replace("\n", " ")]
    assert creditos and all(c["no_indice"] for c in creditos)                       # o regime de créditos 13–30 está fora do índice
    guia_in = [c for c in chunks if c["fonte"] == "prae_guia_pdf" and not c["no_indice"]]
    assert guia_in and all(c["abrangencia"] == "ufsc-geral" for c in guia_in)
    assert not any(re.search(r"Restaurante Universit.rio \(RU\)\n", c["texto"]) for c in guia_in)


def test_validation_file_is_well_formed(queries, chunks):
    from src.prompting.behaviors import DIMENSION_KEYS
    ids = [q["id"] for q in queries]; srcs = {c["fonte"] for c in chunks}
    assert len(ids) == len(set(ids)) and sum(not q.get("armadilha") for q in queries) >= 20 and sum(bool(q.get("armadilha")) for q in queries) >= 3
    for q in queries:
        assert q["dimensao"] in DIMENSION_KEYS and set(q["esperadas"]) <= srcs and q["pergunta"].strip()
        assert not re.search(r"\d+\s*%|\bid\b", q["pergunta"].lower())


def test_dimension_phrases_have_no_numbers_or_identifiers():
    from src.prompting.behaviors import DIMENSION_KEYS
    assert set(F9["frases_dimensao"]) == set(DIMENSION_KEYS)
    for v in F9["frases_dimensao"].values():
        assert not re.search(r"[0-9%]", v)
    assert build_query("  Olá?  ", None, F9) == "Olá?" and build_query("Olá?", "financeiro", F9) == "Olá? " + F9["frases_dimensao"]["financeiro"]


def test_tokenizer_and_bm25_on_hypothetical_docs():  # HIPOTÉTICO
    assert tokenize("Matrículas: https://x.org/a Ação de TRANCAMENTO, o curso!") == ["matricula", "acao", "trancamento", "curso"]
    docs = [tokenize(t) for t in ("bolsa de estudos para estudantes", "restaurante universitário e almoço", "trancamento de matrícula do curso")]
    bm = BM25(docs, 1.5, 0.75)
    sc = bm.scores(tokenize("como faço o trancamento da matrícula"))
    assert int(np.argmax(sc)) == 2 and sc[0] == 0 and (bm.scores(tokenize("palavra inexistente")) == 0).all()


def test_select_topk_limits_per_source():  # HIPOTÉTICO
    ch = [{"fonte": "a"}, {"fonte": "a"}, {"fonte": "a"}, {"fonte": "b"}, {"fonte": "c"}]
    assert select_topk([0, 1, 2, 3, 4], ch, 3, 2) == [0, 1, 3] and select_topk([0, 1, 2, 3, 4], ch, 3, None) == [0, 1, 2]
    assert select_topk([0, 1, 2, 3, 4], ch, 9, 1) == [0, 3, 4]


def test_primary_index_never_returns_out_of_index_chunks_and_is_deterministic(queries, chunks):
    r1, r2 = Bm25Retriever(CFG), Bm25Retriever(CFG)
    for q in queries:
        for dim in (q["dimensao"], None):
            a = r1.search(q["pergunta"], dim, 5); b = r2.search(q["pergunta"], dim, 5)
            assert [x["id"] for x in a] == [x["id"] for x in b] and [x["score"] for x in a] == [x["score"] for x in b]
            assert not any(x["no_indice"] for x in a), q["id"]                               # armadilhas incluídas
            assert all(x["abrangencia"] in F9["indice_primario"] for x in a)
            per = {}
            for x in a:
                per[x["fonte"]] = per.get(x["fonte"], 0) + 1
            assert max(per.values()) <= F9["max_por_fonte"]
    full = Bm25Retriever(CFG, primary_only=False)                                              # ablação: o índice completo pode devolver o que o primário esconde
    t = next(q for q in queries if q["id"] == "T01")
    assert any(x["no_indice"] for x in full.search(t["pergunta"], t["dimensao"], 3))


def test_search_results_carry_provenance(queries):
    r = Bm25Retriever(CFG).search("Quero trancar o curso", "academico")
    assert len(r) == F9["top_k"] and [x["rank"] for x in r] == [1, 2, 3]
    assert all(x["url"].startswith("http") and x["data_acesso"] and x["fonte"] and "score" in x for x in r)


def test_dense_cache_in_sync_and_normalised():
    from src.retrieval.dense import load_cache
    cv, qv, meta = load_cache(CFG)                       # falha se chunks, consultas, modelo ou revisão mudarem
    assert cv.shape[0] == len(CH.load_chunks(CFG)) and cv.shape[1] == 384 and meta["revision"] == F9["dense"]["revision"]
    assert np.allclose(np.linalg.norm(cv, axis=1), 1, atol=1e-5) and all(np.allclose(np.linalg.norm(v), 1, atol=1e-5) for v in qv.values())


def test_selection_rule_matches_stored_results_and_is_preregistered():
    import json
    from src.retrieval.evaluate import evaluate
    out = evaluate(CFG); stored = json.loads((ROOT / F9["results_file"]).read_text(encoding="utf-8"))
    r = out["regra"]
    assert r["escolhido"] == ("denso" if r["MRR@5_denso"] - r["MRR@5_bm25"] >= F9["regra_escolha"]["margem_denso"] else "bm25")
    assert r["escolhido"] == stored["regra"]["escolhido"] and abs(r["MRR@5_bm25"] - stored["regra"]["MRR@5_bm25"]) < 1e-12
    assert F9["regra_escolha"] == {"metrica": "MRR@5", "margem_denso": 0.05}
    assert all(x["fora_do_indice_no_primario"] == 0 for rows in out["armadilhas"].values() for x in rows)


def test_heavy_imports_only_inside_functions():
    for f in (ROOT / "src/retrieval").glob("*.py"):
        for node in ast.parse(f.read_text(encoding="utf-8")).body:                          # só nível de módulo
            mods = [a.name for a in node.names] if isinstance(node, ast.Import) else [node.module or ""] if isinstance(node, ast.ImportFrom) else []
            assert not any(m.split(".")[0] in {"torch", "transformers", "sentence_transformers", "faiss", "huggingface_hub"} for m in mods), f.name


def test_existing_pins_untouched_and_dense_pins_consistent():
    def pins(p):
        return {l.split("==")[0].strip(): l.split("==")[1].split("#")[0].strip() for l in (ROOT / p).read_text(encoding="utf-8").splitlines() if "==" in l and not l.lstrip().startswith("#")}
    base, colab, dense = pins("requirements.txt"), pins("requirements-colab.txt"), pins("requirements-dense.txt")
    assert (base["numpy"], base["pandas"], base["scikit-learn"]) == ("2.5.4", "3.1.0", "1.9.1") and colab["transformers"] == "5.20.2" and colab["numpy"] == "2.5.4"
    for k in ("transformers", "huggingface_hub", "numpy", "PyYAML"):
        assert dense[k] == (colab.get(k) or base.get(k)), k
    assert "torch" not in base and "torch" not in colab
