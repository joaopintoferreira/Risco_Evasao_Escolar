"""F9b: tokenizador e BM25 (implementação própria, sem dependências novas; determinística).

Fundamentação: docs/DECISIONS.md §3ak (F9b). Desenho FIXADO antes de qualquer medição (sem ajuste posterior): minúsculas, remoção de acentos, tokens `[a-z0-9]+`
de 2+ caracteres, URLs removidas, lista curta de palavras vazias do português, e remoção de um «s» final em tokens com mais de 3 letras (plural simples).
BM25 Okapi com IDF não negativo (variante Lucene): idf = ln(1 + (N - n + 0,5)/(n + 0,5)); k1 e b em `configs/config.yaml` (f9.bm25).
"""
import math
import re
import unicodedata
from collections import Counter

import numpy as np

URL = re.compile(r"https?://\S+|www\.\S+")
TOKEN = re.compile(r"[a-z0-9]+")
STOP = frozenset("""a o as os um uma uns umas de do da dos das em no na nos nas por para com sem sob sobre entre ate ao aos a as e ou mas que se como quando onde qual quais
quem cujo ja nao mais muito muita muitos muitas tambem so ser sao foi era eh sua seu suas seus meu minha meus minhas me te lhe nos eu voce voces ele ela eles elas isso isto esse essa
esses essas este esta estes estas aquele aquela ha ter tem tinha estou esta estao estar vai vou posso pode podem poderia fazer faco faz""".split())


def fold(s: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFKD", s.lower()) if not unicodedata.combining(c))


def tokenize(text: str) -> list:
    out = []
    for t in TOKEN.findall(fold(URL.sub(" ", text))):
        if len(t) < 2 or t in STOP:
            continue
        if len(t) > 3 and t.endswith("s"):
            t = t[:-1]
        out.append(t)
    return out


class BM25:
    def __init__(self, docs: list, k1: float = 1.5, b: float = 0.75):
        self.k1, self.b = k1, b
        self.tf = [Counter(d) for d in docs]
        self.len = np.array([len(d) for d in docs], dtype=float)
        self.avg = float(self.len.mean()) if len(docs) else 0.0
        df = Counter(t for c in self.tf for t in c)
        n = len(docs)
        self.idf = {t: math.log(1 + (n - f + 0.5) / (f + 0.5)) for t, f in df.items()}

    def scores(self, query_tokens: list) -> np.ndarray:
        s = np.zeros(len(self.tf))
        for t in set(query_tokens):
            if t not in self.idf:
                continue
            for i, c in enumerate(self.tf):
                f = c.get(t, 0)
                if f:
                    s[i] += self.idf[t] * f * (self.k1 + 1) / (f + self.k1 * (1 - self.b + self.b * self.len[i] / self.avg))
        return s
