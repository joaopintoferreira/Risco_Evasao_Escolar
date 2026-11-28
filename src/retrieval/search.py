"""F9b: consulta de recuperação, filtro do índice e seleção top-k com limite por fonte.

Fundamentação: docs/DECISIONS.md §3ak (F9b); Art. §3.6. A consulta = pergunta do estudante + frase fixa da dimensão (config f9.frases_dimensao); nunca percentagens nem
identificadores. O índice primário contém só chunks com `no_indice = False`. A seleção percorre o ranking e salta um chunk se a sua fonte já tem `max_por_fonte` chunks.
"""
import numpy as np

from src.retrieval.bm25 import BM25, tokenize


def build_query(question: str, dimension: str | None, f9: dict) -> str:
    if dimension is None:
        return question.strip()
    return question.strip() + " " + f9["frases_dimensao"][dimension]


def index_text(chunk: dict) -> str:
    """Texto indexado: título do chunk + texto. (O texto MOSTRADO ao LLM é só `texto`.)"""
    return chunk["titulo"] + "\n" + chunk["texto"]


def select_topk(order: list, chunks: list, k: int, max_per_source: int | None) -> list:
    out, per = [], {}
    for i in order:
        s = chunks[i]["fonte"]
        if max_per_source is not None and per.get(s, 0) >= max_per_source:
            continue
        per[s] = per.get(s, 0) + 1
        out.append(i)
        if len(out) == k:
            break
    return out


def rank(scores: np.ndarray, pool: list) -> list:
    """Índices (de `pool`) por pontuação decrescente; empate: ordem do corpus (determinístico)."""
    return [pool[j] for j in sorted(range(len(pool)), key=lambda j: (-scores[j], j))]


class Bm25Searcher:
    def __init__(self, chunks: list, pool: list, k1: float, b: float):
        self.pool = pool
        self.bm = BM25([tokenize(index_text(chunks[i])) for i in pool], k1, b)

    def order(self, query: str) -> list:
        return rank(self.bm.scores(tokenize(query)), self.pool)


class DenseSearcher:
    """Pontuação = produto interno de vetores normalizados (já calculados em cache; ver dense.py)."""
    def __init__(self, chunk_vecs: np.ndarray, pool: list, query_vecs: dict):
        self.pool, self.cv, self.qv = pool, chunk_vecs, query_vecs

    def order(self, query: str) -> list:
        sc = self.cv[self.pool] @ self.qv[query]
        return rank(sc, self.pool)
