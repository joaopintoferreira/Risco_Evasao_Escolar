"""F9b: recuperador de produção (BM25, índice primário, limite por fonte). A integração com `AssistantService` (`Passage`, bloco MATERIAIS) pertence à F9c.

Fundamentação: docs/DECISIONS.md §3ak (F9b). O recuperador denso só substitui este se a regra pré-registada o escolher (resultado: ver reports/f9b_retrieval_report.md).
"""
from src.common.config import load_config
from src.retrieval.chunking import load_chunks
from src.retrieval.search import Bm25Searcher, build_query, select_topk


class Bm25Retriever:
    def __init__(self, cfg: dict | None = None, primary_only: bool = True):
        cfg = cfg or load_config(); self.f9 = cfg["f9"]; self.chunks = load_chunks(cfg)
        pool = [i for i, c in enumerate(self.chunks) if not (primary_only and c["no_indice"])]
        self.searcher = Bm25Searcher(self.chunks, pool, self.f9["bm25"]["k1"], self.f9["bm25"]["b"])

    def search(self, question: str, dimension: str | None, k: int | None = None) -> list:
        """[{chunk..., score, rank}] em ordem; consulta = pergunta + frase fixa da dimensão."""
        q = build_query(question, dimension, self.f9); k = k or self.f9["top_k"]
        order = self.searcher.order(q)
        from src.retrieval.bm25 import tokenize
        sc = dict(zip(self.searcher.pool, self.searcher.bm.scores(tokenize(q))))
        return [{**self.chunks[i], "score": float(sc[i]), "rank": r} for r, i in enumerate(select_topk(order, self.chunks, k, self.f9["max_por_fonte"]), 1)]


# ---------------------------------------------------------------------------------------------------------------------------------
# F9c: recuperador de produção ligado ao AssistantService (contrato `Retriever`). Devolve `Passage` com proveniência; hashes do corpus e do índice.
import csv
import hashlib
import json

from src.common.config import ROOT, sha256_of
from src.rag.retriever import Retriever
from src.service.schemas import Passage


def corpus_sha256(cfg: dict) -> str:
    """sha256 do corpus limpo: junção ordenada de `id:sha256_limpo` de data/corpus/corpus_index.csv."""
    rows = list(csv.DictReader(open(ROOT / cfg["f9"]["corpus_dir"] / "corpus_index.csv", encoding="utf-8", newline="")))
    return hashlib.sha256("\n".join(f"{r['id']}:{r['sha256_limpo']}" for r in sorted(rows, key=lambda r: r["id"])).encode("utf-8")).hexdigest()


def index_sha256(cfg: dict, chunks: list) -> str:
    """sha256 do índice de produção: ficheiro de chunks, ids do índice primário, parâmetros do BM25 e da seleção, frases por dimensão e o CÓDIGO que define
    tokenização, pontuação e seleção (bm25.py, search.py)."""
    f9 = cfg["f9"]
    spec = {"chunks_sha256": sha256_of(ROOT / f9["chunks_file"]), "pool": [c["id"] for c in chunks if not c["no_indice"]], "bm25": f9["bm25"], "top_k": f9["top_k"],
            "max_por_fonte": f9["max_por_fonte"], "frases": f9["frases_dimensao"], "indice_primario": f9["indice_primario"],
            "code": {n: sha256_of(ROOT / "src/retrieval" / n) for n in ("bm25.py", "search.py")}}
    return hashlib.sha256(json.dumps(spec, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()


class RagRetriever(Retriever):
    """BM25 sobre o índice primário (decisão pré-registada da F9b), no máximo `max_por_fonte` por fonte, `top_k` passagens. Chunks com pontuação 0 são descartados
    (sem termos em comum). A consulta é a pergunta + frase fixa da dimensão (`dimension`), ou só a pergunta (`dimension=None`, usado em C0R)."""

    def __init__(self, cfg: dict | None = None):
        cfg = cfg or load_config(); self.cfg = cfg; self.inner = Bm25Retriever(cfg)
        titles = {r["id"]: r["titulo"] for r in csv.DictReader(open(ROOT / cfg["f9"]["corpus_dir"] / "corpus_index.csv", encoding="utf-8", newline=""))}
        self.titles = titles
        self.meta = {"retriever": "bm25", "corpus_sha256": corpus_sha256(cfg), "index_sha256": index_sha256(cfg, self.inner.chunks), "top_k": cfg["f9"]["top_k"],
                     "max_por_fonte": cfg["f9"]["max_por_fonte"], "n_chunks_indice": sum(not c["no_indice"] for c in self.inner.chunks)}

    def retrieve(self, question, context=None, dimension: str | None = None) -> list:
        text = question.text if hasattr(question, "text") else str(question)
        out = []
        for h in self.inner.search(text, dimension):
            if h["score"] <= 0:
                continue
            out.append(Passage(text=h["texto"], source=self.titles[h["fonte"]], url=h["url"], date=h["data_acesso"],
                               meta={"chunk_id": h["id"], "fonte_id": h["fonte"], "secao": h["secao"], "abrangencia": h["abrangencia"], "rank": h["rank"], "score": h["score"],
                                     "n_palavras": h["n_palavras"], "query_dimension": dimension}))
        return out
