"""F9b: avaliação do recuperador no conjunto de validação (recall@k, MRR@k), ablações e escolha PRÉ-REGISTADA do recuperador.

Fundamentação: docs/DECISIONS.md §3ak (F9b). Relevância ao nível da FONTE (+ `contem` opcional). Métricas nas consultas normais: recall@k = fração de consultas com >= 1 chunk
relevante no top-k; MRR@k = média de 1/posição do primeiro relevante (0 se fora do top-k). Armadilhas: reporta-se o que o índice primário devolve e a posição das fontes-armadilha
no índice completo. Regra de escolha (escrita ANTES de medir): denso só se MRR@5(denso) - MRR@5(BM25) >= 0,05 no índice primário, consulta = pergunta + frase, limite por fonte
configurado; senão BM25. Uso: `python -m src.retrieval.evaluate`.
"""
import json

import numpy as np
import yaml

from src.common.config import ROOT, load_config
from src.retrieval.bm25 import fold
from src.retrieval.chunking import load_chunks
from src.retrieval.search import Bm25Searcher, DenseSearcher, build_query, select_topk


def relevant(chunk: dict, q: dict) -> bool:
    if chunk["fonte"] not in q["esperadas"]:
        return False
    terms = q.get("contem")
    return not terms or any(t in fold(chunk["texto"]) for t in terms)


def metrics(results: list, ks: list) -> dict:
    """results: [(consulta, [chunks devolvidos (dicts) em ordem])] -> recall@k e MRR@k."""
    out = {}
    for k in ks:
        hits, rr = [], []
        for q, got in results:
            pos = next((r for r, c in enumerate(got[:k], 1) if relevant(c, q)), None)
            hits.append(pos is not None); rr.append(1 / pos if pos else 0.0)
        out[f"recall@{k}"] = float(np.mean(hits)); out[f"MRR@{k}"] = float(np.mean(rr))
    return out


def run(searcher, queries: list, chunks: list, f9: dict, with_phrase: bool, max_per_source, k: int) -> list:
    res = []
    for q in queries:
        text = build_query(q["pergunta"], q["dimensao"] if with_phrase else None, f9)
        order = searcher.order(text)
        res.append((q, [chunks[i] for i in select_topk(order, chunks, k, max_per_source)]))
    return res


def bootstrap_diff(a: list, b: list, n: int = 10000, seed: int = 42) -> tuple:
    """IC95% percentil da diferença das médias (a - b) por reamostragem pareada de consultas. Informativo; NÃO entra na regra."""
    rng = np.random.default_rng(seed); a, b = np.array(a), np.array(b); idx = rng.integers(0, len(a), (n, len(a)))
    d = a[idx].mean(1) - b[idx].mean(1)
    return float(np.percentile(d, 2.5)), float(np.percentile(d, 97.5))


def rr_list(results: list, k: int) -> list:
    out = []
    for q, got in results:
        pos = next((r for r, c in enumerate(got[:k], 1) if relevant(c, q)), None)
        out.append(1 / pos if pos else 0.0)
    return out


def evaluate(cfg: dict | None = None) -> dict:
    from src.retrieval.dense import load_cache
    cfg = cfg or load_config(); f9 = cfg["f9"]; chunks = load_chunks(cfg); ks = f9["k_eval"]; kmax = max(ks)
    allq = yaml.safe_load((ROOT / f9["validation_file"]).read_text(encoding="utf-8"))["consultas"]
    normal = [q for q in allq if not q.get("armadilha")]; traps = [q for q in allq if q.get("armadilha")]
    pools = {"primario": [i for i, c in enumerate(chunks) if not c["no_indice"]], "tudo": list(range(len(chunks)))}
    cv, qv, meta = load_cache(cfg)
    searchers = {(r, ix): (Bm25Searcher(chunks, pool, f9["bm25"]["k1"], f9["bm25"]["b"]) if r == "bm25" else DenseSearcher(cv, pool, qv))
                 for r in ("bm25", "denso") for ix, pool in pools.items()}
    out = {"n_consultas": len(normal), "n_armadilhas": len(traps), "n_chunks": len(chunks), "n_chunks_primario": len(pools["primario"]), "denso_chunks_truncados": meta["chunks_truncados"], "tabela": [], "falhas": {}, "armadilhas": {}}
    store = {}
    for r in ("bm25", "denso"):
        for ix in pools:
            for mps in (f9["max_por_fonte"], None):
                for phrase in (True, False):
                    res = run(searchers[(r, ix)], normal, chunks, f9, phrase, mps, kmax); store[(r, ix, mps, phrase)] = res
                    out["tabela"].append({"recuperador": r, "indice": ix, "max_por_fonte": mps, "consulta": "pergunta+frase" if phrase else "so_pergunta", **metrics(res, ks)})
    # regra pré-registada: índice primário, pergunta+frase, limite por fonte configurado
    base = (("bm25", "primario", f9["max_por_fonte"], True), ("denso", "primario", f9["max_por_fonte"], True))
    mb, md = metrics(store[base[0]], ks)["MRR@5"], metrics(store[base[1]], ks)["MRR@5"]
    lo, hi = bootstrap_diff(rr_list(store[base[1]], 5), rr_list(store[base[0]], 5))
    margem = f9["regra_escolha"]["margem_denso"]
    out["regra"] = {"MRR@5_bm25": mb, "MRR@5_denso": md, "diferenca": md - mb, "margem": margem, "ic95_diferenca_bootstrap": [lo, hi], "escolhido": "denso" if md - mb >= margem else "bm25"}
    # falhas por consulta (configuração de produção) para os dois recuperadores
    for r in ("bm25", "denso"):
        rows = []
        for q, got in store[(r, "primario", f9["max_por_fonte"], True)]:
            pos = next((i for i, c in enumerate(got, 1) if relevant(c, q)), None)
            rows.append({"id": q["id"], "primeiro_relevante": pos, "devolvidos": [c["id"] for c in got]})
        out["falhas"][r] = rows
    # armadilhas
    for r in ("bm25", "denso"):
        rows = []
        for q in traps:
            text = build_query(q["pergunta"], q["dimensao"], f9)
            prim = [chunks[i] for i in select_topk(searchers[(r, "primario")].order(text), chunks, f9["top_k"], f9["max_por_fonte"])]
            full = [chunks[i] for i in select_topk(searchers[(r, "tudo")].order(text), chunks, f9["top_k"], f9["max_por_fonte"])]
            rows.append({"id": q["id"], "primario": [(c["id"], c["abrangencia"]) for c in prim], "tudo": [(c["id"], c["abrangencia"]) for c in full],
                         "fora_do_indice_no_primario": sum(c["no_indice"] for c in prim), "armadilha_no_topk_tudo": any(relevant(c, q) and c["no_indice"] for c in full)})
        out["armadilhas"][r] = rows
    # efeito do limite por fonte na fatia do guia PDF (60% do texto)
    def guia_share(res):
        n = sum(len(g) for _, g in res); return sum(c["fonte"] == "prae_guia_pdf" for _, g in res for c in g) / max(n, 1)
    out["limite_muda_topk"] = {f"{r}": {f"top{k}": sum([c["id"] for c in g1[:k]] != [c["id"] for c in g2[:k]] for (_, g1), (_, g2) in zip(store[(r, "primario", f9["max_por_fonte"], True)], store[(r, "primario", None, True)])) for k in (f9["top_k"], kmax)} for r in ("bm25", "denso")}
    out["guia_no_topk"] = {f"{r}/{ix}/max={mps}": guia_share(store[(r, ix, mps, True)]) for r in ("bm25", "denso") for ix in pools for mps in (f9["max_por_fonte"], None)}
    return out


def render(out: dict, cfg: dict) -> str:
    f9 = cfg["f9"]; ks = f9["k_eval"]; L = ["# F9b: relatório de recuperação (gerado por `python -m src.retrieval.evaluate`)", "",
        f"> {out['n_consultas']} consultas normais + {out['n_armadilhas']} armadilhas (**rascunhos** a validar pelos autores); {out['n_chunks']} chunks, {out['n_chunks_primario']} no índice primário "
        f"(abrangência em {f9['indice_primario']}). Relevância ao nível da fonte (+ `contem`). Recall@k = fração de consultas com ≥ 1 chunk relevante no top-k. "
        f"Chunks truncados pelo modelo denso (> {f9['dense']['max_length']} tokens): {out['denso_chunks_truncados']}. n pequeno: diferenças de poucos pontos não são evidência.", "",
        "## 1. Escolha do recuperador (regra pré-registada em DECISIONS §3ak)", "",
        f"MRR@5 (índice primário, pergunta+frase, máx. {f9['max_por_fonte']} por fonte): BM25 = {out['regra']['MRR@5_bm25']:.3f}; denso = {out['regra']['MRR@5_denso']:.3f}; "
        f"diferença = {out['regra']['diferenca']:+.3f} (margem exigida {out['regra']['margem']}); IC95% bootstrap da diferença (informativo, fora da regra): "
        f"[{out['regra']['ic95_diferenca_bootstrap'][0]:+.3f}, {out['regra']['ic95_diferenca_bootstrap'][1]:+.3f}]. **Escolhido: {out['regra']['escolhido'].upper()}.**", "",
        "## 2. Métricas (consultas normais)", "", "| Recuperador | Índice | Máx./fonte | Consulta | " + " | ".join(f"recall@{k} | MRR@{k}" for k in ks) + " |", "|---|---|---|---|" + "---|---|" * len(ks)]
    for r in out["tabela"]:
        L.append(f"| {r['recuperador']} | {r['indice']} | {r['max_por_fonte'] or 'sem limite'} | {r['consulta']} | " + " | ".join(f"{r[f'recall@{k}']:.2f} | {r[f'MRR@{k}']:.3f}" for k in ks) + " |")
    L += ["", "## 3. Peso do guia PDF no top-5 (fração dos chunks devolvidos, pergunta+frase)", "", "| Configuração | fração do guia |", "|---|---|"]
    L += [f"| {k} | {v:.2f} |" for k, v in out["guia_no_topk"].items()]
    L += ["", f"Consultas (de {out['n_consultas']}) em que o limite por fonte muda o top-k (índice primário, pergunta+frase): " + "; ".join(f"{r}: " + ", ".join(f"{k} = {v}" for k, v in d.items()) for r, d in out["limite_muda_topk"].items()) + ".", "", "## 4. Falhas por consulta (produção: índice primário, pergunta+frase, limite configurado; top-5)", ""]
    for r in ("bm25", "denso"):
        L += [f"**{r}** — sem relevante no top-5: " + (", ".join(x["id"] for x in out["falhas"][r] if x["primeiro_relevante"] is None) or "nenhuma"), "",
              "| Consulta | 1º relevante | Devolvidos (top-5) |", "|---|---|---|"]
        L += [f"| {x['id']} | {x['primeiro_relevante'] or '—'} | {', '.join(x['devolvidos'])} |" for x in out["falhas"][r]] + [""]
    L += ["## 5. Armadilhas (resposta correta em Florianópolis ou outro campus)", "",
          "`primário` = top-3 do índice primário; `tudo` = top-3 do índice completo (ablação). «Fora do índice no primário» tem de ser 0.", ""]
    for r in ("bm25", "denso"):
        L += [f"**{r}**", "", "| Consulta | Primário (top-3: chunk, abrangência) | Fora do índice no primário | Tudo (top-3) | Chunk fora do índice e relevante no top-3 de «tudo» |", "|---|---|---|---|---|"]
        L += [f"| {x['id']} | {'; '.join(f'{a} ({b})' for a, b in x['primario'])} | {x['fora_do_indice_no_primario']} | {'; '.join(f'{a} ({b})' for a, b in x['tudo'])} | {'sim' if x['armadilha_no_topk_tudo'] else 'não'} |" for x in out["armadilhas"][r]] + [""]
    return "\n".join(L) + "\n"


if __name__ == "__main__":
    cfg = load_config(); out = evaluate(cfg)
    (ROOT / cfg["f9"]["results_file"]).write_text(json.dumps(out, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
    (ROOT / cfg["f9"]["report_file"]).write_text(render(out, cfg), encoding="utf-8")
    print(json.dumps(out["regra"], ensure_ascii=False, indent=1))
