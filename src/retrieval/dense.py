"""F9b: recuperador denso (multilingual-e5-small). Calcula e guarda em cache os vetores dos chunks e das consultas; `torch`/`transformers` só são importados em `encode`.

Fundamentação: docs/DECISIONS.md §3ak (F9b). Modelo e revisão em `configs/config.yaml` (f9.dense). Pooling por média sobre a máscara de atenção, normalização L2, prefixos
«query: » / «passage: » (convenção do modelo). Correr com `.venv-dense/bin/python -m src.retrieval.dense` (pilha em requirements-dense.txt; não altera os pins do projeto).
"""
import hashlib
import json
from pathlib import Path

import numpy as np
import yaml

from src.common.config import ROOT, load_config
from src.retrieval.chunking import load_chunks
from src.retrieval.search import build_query, index_text


def query_strings(cfg: dict) -> list:
    f9 = cfg["f9"]; spec = yaml.safe_load((ROOT / f9["validation_file"]).read_text(encoding="utf-8"))
    qs = []
    for q in spec["consultas"]:
        qs += [build_query(q["pergunta"], q["dimensao"], f9), build_query(q["pergunta"], None, f9)]
    return sorted(set(qs))


def cache_key(cfg: dict, chunks: list, queries: list) -> str:
    d = cfg["f9"]["dense"]
    payload = json.dumps({"model": d["model"], "rev": d["revision"], "qp": d["query_prefix"], "pp": d["passage_prefix"], "ml": d["max_length"],
                          "chunks": [index_text(c) for c in chunks], "queries": queries}, ensure_ascii=False, sort_keys=True)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def cache_path(cfg: dict) -> Path:
    return ROOT / cfg["f9"]["dense"]["embeddings_dir"]


def encode(texts: list, cfg: dict, prefix: str, batch: int = 8):
    """(vetores normalizados, nº de textos truncados em max_length)."""
    import torch
    from transformers import AutoModel, AutoTokenizer
    d = cfg["f9"]["dense"]
    tok = AutoTokenizer.from_pretrained(d["model"], revision=d["revision"]); model = AutoModel.from_pretrained(d["model"], revision=d["revision"]).eval()
    out, trunc = [], 0
    for i in range(0, len(texts), batch):
        enc = tok([prefix + t for t in texts[i:i + batch]], max_length=d["max_length"], truncation=True, padding=True, return_tensors="pt")
        full = tok([prefix + t for t in texts[i:i + batch]], truncation=False)["input_ids"]
        trunc += sum(len(x) > d["max_length"] for x in full)
        with torch.no_grad():
            h = model(**enc).last_hidden_state
        m = enc["attention_mask"].unsqueeze(-1).to(h.dtype)
        v = (h * m).sum(1) / m.sum(1)
        out.append(torch.nn.functional.normalize(v, dim=1).numpy())
    return np.concatenate(out), trunc


def build_cache(cfg: dict | None = None) -> dict:
    cfg = cfg or load_config(); chunks = load_chunks(cfg); queries = query_strings(cfg); d = cfg["f9"]["dense"]
    cv, tr = encode([index_text(c) for c in chunks], cfg, d["passage_prefix"]); qv, _ = encode(queries, cfg, d["query_prefix"])
    p = cache_path(cfg); p.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(p / "embeddings.npz", chunks=cv.astype(np.float32), queries=qv.astype(np.float32))
    meta = {"key": cache_key(cfg, chunks, queries), "model": d["model"], "revision": d["revision"], "chunk_ids": [c["id"] for c in chunks], "queries": queries, "chunks_truncados": int(tr)}
    (p / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
    return meta


def load_cache(cfg: dict):
    """(vetores dos chunks, {consulta: vetor}, meta). Erro se o cache não corresponde aos chunks/consultas/modelo atuais."""
    chunks = load_chunks(cfg); queries = query_strings(cfg); p = cache_path(cfg)
    meta = json.loads((p / "meta.json").read_text(encoding="utf-8"))
    if meta["key"] != cache_key(cfg, chunks, queries):
        raise ValueError("cache denso desatualizado: voltar a correr `.venv-dense/bin/python -m src.retrieval.dense`")
    z = np.load(p / "embeddings.npz")
    return z["chunks"].astype(float), {q: z["queries"][i].astype(float) for i, q in enumerate(meta["queries"])}, meta


if __name__ == "__main__":
    m = build_cache(); print("cache escrito:", m["key"][:12], "chunks truncados:", m["chunks_truncados"])
