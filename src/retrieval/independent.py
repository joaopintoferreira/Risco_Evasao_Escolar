"""F9b (pós-congelamento, EXPLORATÓRIO): consultas independentes dos autores, relatadas à parte.

Fundamentação: docs/DECISIONS.md §3ak (F9b/F9c). NÃO altera o recuperador (BM25), top_k, limite por fonte, frases por dimensão, regras nem artefactos congelados.
Consulta = só o texto da pergunta (estas consultas não têm dimensão do estudante; desvio justificado da regra pré-registada, que presume um estudante).
Uso: `python -m src.retrieval.independent`.
"""
import csv
import json

import numpy as np
import yaml

from src.common.config import ROOT, load_config
from src.retrieval.chunking import load_chunks
from src.retrieval.search import Bm25Searcher, select_topk

QUERIES_FILE = "data/corpus/f9_independent_queries.yaml"
REPORT = "reports/f9b_independent_report.md"
RESULTS = "reports/f9b_independent_results.json"
RESULTS_POS_E2 = "reports/f9b_independent_results_pos_e2.json"   # corrida após E1/E2 e antes de E3
RESULTS_PRE = "reports/f9b_independent_results_pre_emenda.json"   # corrida anterior à Emenda E1/E2 (índice antigo), preservada para comparação lado a lado
AUTHORS = {"joao", "ebenezer"}
KS = (1, 3, 5)
THIRD_PERSON = tuple(f"IND{i:02d}" for i in range(1, 11))  # as 10 originais (3.ª pessoa); IND11–16 em 1.ª pessoa


def corpus_ids() -> set:
    with open(ROOT / "data/corpus/corpus_index.csv", encoding="utf-8") as f:
        return {r["id"] for r in csv.DictReader(f)}


def validate(queries: list, valid_ids: set) -> tuple:
    """-> (válidas, [(id, motivo)] excluídas). Entrada incoerente é EXCLUÍDA, nunca falha. IDs duplicados/autor/texto inválidos também excluem."""
    ok, bad, seen = [], [], set()
    for q in queries:
        why = []
        qid = str(q.get("id"))
        if qid in seen: why.append("id duplicado")
        seen.add(qid)
        if q.get("autor") not in AUTHORS: why.append(f"autor inválido ({q.get('autor')!r})")
        if not str(q.get("texto") or "").strip(): why.append("texto vazio")
        fe, fora = list(q.get("fontes_esperadas") or []), q.get("fora_do_corpus")
        if not isinstance(fora, bool): why.append("fora_do_corpus não booleano")
        unknown = [s for s in fe if s not in valid_ids]
        if unknown: why.append(f"fontes inexistentes: {unknown}")
        if isinstance(fora, bool) and fora != (not fe): why.append("incoerente: fora_do_corpus <=> fontes_esperadas=[]")
        (bad.append((qid, "; ".join(why))) if why else ok.append(q))
    return ok, bad


def eligible(sources: list, chunks: list, pool: list) -> list:
    have = {chunks[i]["fonte"] for i in pool}
    return [s for s in sources if s in have]


def first_rank(got: list, sources: list):
    return next((r for r, c in enumerate(got, 1) if c["fonte"] in sources), None)


def summarize(ranks: list, boot: int = 10000, seed: int = 42) -> dict:
    """ranks: posição (1-based) do 1.º relevante no top-5 ou None. Contagens absolutas + IC95% bootstrap percentil (sem testes de significância)."""
    n = len(ranks); out = {"n": n}
    if n == 0: return out
    rng = np.random.default_rng(seed); idx = rng.integers(0, n, (boot, n))
    for k in KS:
        h = np.array([1.0 if r and r <= k else 0.0 for r in ranks])
        lo, hi = np.percentile(h[idx].mean(1), [2.5, 97.5])
        out[f"recall@{k}"] = {"hits": int(h.sum()), "n": n, "valor": float(h.mean()), "ic95": [float(lo), float(hi)]}
    rr = np.array([1 / r if r and r <= 5 else 0.0 for r in ranks]); lo, hi = np.percentile(rr[idx].mean(1), [2.5, 97.5])
    out["MRR@5"] = {"valor": float(rr.mean()), "ic95": [float(lo), float(hi)]}
    return out


def retrieve(searcher, chunks, text, k, mps):
    ids = select_topk(searcher.order(text), chunks, k, mps)
    return [chunks[i] for i in ids], searcher


def top_scores(searcher, text, got_ids) -> list:
    sc = searcher.bm.scores(__import__("src.retrieval.bm25", fromlist=["tokenize"]).tokenize(text))
    pos = {c: j for j, c in enumerate(searcher.pool)}
    return [float(sc[pos[i]]) for i in got_ids]


def run_set(items: list, text_of, esp_of, chunks, pools, f9) -> dict:
    """Para cada consulta e índice: top-5 (limite por fonte), 1.º relevante entre as fontes esperadas ELEGÍVEIS. Inalcançáveis ficam à parte."""
    res = {}
    for ix, pool in pools.items():
        s = Bm25Searcher(chunks, pool, f9["bm25"]["k1"], f9["bm25"]["b"]); rows = []
        for q in items:
            exp = esp_of(q); el = eligible(exp, chunks, pool)
            ids = select_topk(s.order(text_of(q)), chunks, 5, f9["max_por_fonte"]); got = [chunks[i] for i in ids]
            rows.append({"id": q["id"], "esperadas": exp, "elegiveis": el, "inalcancavel": not el, "rank": first_rank(got, el) if el else None,
                         "devolvidos": [c["id"] for c in got], "fontes_devolvidas": [c["fonte"] for c in got], "abrangencia": [c["abrangencia"] for c in got]})
        res[ix] = rows
    return res


def agg(rows: list, pick=lambda r: True) -> dict:
    return summarize([r["rank"] for r in rows if not r["inalcancavel"] and pick(r)])


def evaluate(cfg: dict | None = None) -> dict:
    cfg = cfg or load_config(); f9 = cfg["f9"]; chunks = load_chunks(cfg)
    raw = yaml.safe_load((ROOT / QUERIES_FILE).read_text(encoding="utf-8"))["consultas"]
    ok, excluded = validate(raw, corpus_ids())
    pools = {"primario": [i for i, c in enumerate(chunks) if not c["no_indice"]], "tudo": list(range(len(chunks)))}
    by_id = {q["id"]: q for q in ok}
    ans = [q for q in ok if not q["fora_do_corpus"]]; off = [q for q in ok if q["fora_do_corpus"]]
    res = run_set(ans, lambda q: q["texto"], lambda q: q["fontes_esperadas"], chunks, pools, f9)
    out = {"n_total": len(raw), "n_validas": len(ok), "excluidas": excluded, "n_respondiveis": len(ans), "n_fora_do_corpus": len(off),
           "config": {"recuperador": "bm25", "top_k": f9["top_k"], "max_por_fonte": f9["max_por_fonte"], "consulta": "so_pergunta", "denso": "omitido"}}
    out["por_consulta"] = res
    for ix in pools:
        rows = res[ix]
        out[f"agregado_{ix}"] = agg(rows)
        out[f"inalcancaveis_{ix}"] = [{"id": r["id"], "esperadas": r["esperadas"]} for r in rows if r["inalcancavel"]]
        out[f"por_autor_{ix}"] = {a: agg(rows, lambda r, a=a: by_id[r["id"]]["autor"] == a) for a in sorted(AUTHORS)}
        out[f"por_grupo_{ix}"] = {"3a_pessoa_IND01-10": agg(rows, lambda r: r["id"] in THIRD_PERSON), "1a_pessoa_IND11-16": agg(rows, lambda r: r["id"] not in THIRD_PERSON)}
    # fora do corpus: top-3 com scores (índice primário), descritivo
    s = Bm25Searcher(chunks, pools["primario"], f9["bm25"]["k1"], f9["bm25"]["b"]); from src.retrieval.bm25 import tokenize
    def best_and_top(text):
        sc = s.bm.scores(tokenize(text)); pos = {c: j for j, c in enumerate(s.pool)}
        ids = select_topk(s.order(text), chunks, f9["top_k"], f9["max_por_fonte"])
        return ids, [float(sc[pos[i]]) for i in ids]
    out["fora_do_corpus"] = []
    for q in off:
        ids, scs = best_and_top(q["texto"])
        out["fora_do_corpus"].append({"id": q["id"], "top3": [{"chunk": chunks[i]["id"], "abrangencia": chunks[i]["abrangencia"], "score": sc} for i, sc in zip(ids, scs)]})
    out["melhor_score_fora"] = [t["top3"][0]["score"] for t in out["fora_do_corpus"] if t["top3"]]
    out["melhor_score_respondiveis"] = [best_and_top(q["texto"])[1][0] for q in ans if best_and_top(q["texto"])[1]]
    # comparação com as 29 de validação (mesma regra: só pergunta e também pergunta+frase; elegibilidade idem)
    val = yaml.safe_load((ROOT / f9["validation_file"]).read_text(encoding="utf-8"))["consultas"]
    vnorm = [q for q in val if not q.get("armadilha")]
    from src.retrieval.search import build_query
    out["validacao"] = {}
    for tag, fn in (("so_pergunta", lambda q: q["pergunta"]), ("pergunta+frase", lambda q: build_query(q["pergunta"], q["dimensao"], f9))):
        vr = run_set(vnorm, fn, lambda q: q["esperadas"], chunks, pools, f9)
        out["validacao"][tag] = {ix: {"agregado": agg(vr[ix]), "inalcancaveis": [r["id"] for r in vr[ix] if r["inalcancavel"]], "linhas": vr[ix]} for ix in pools}
    out["n_validacao"] = len(vnorm)
    return out


def _fmt(d: dict) -> str:
    if d.get("n", 0) == 0: return "n=0"
    cell = lambda k: f"{d[k]['hits']}/{d[k]['n']} [{d[k]['ic95'][0]:.2f}–{d[k]['ic95'][1]:.2f}]"
    return " | ".join([str(d["n"])] + [cell(f"recall@{k}") for k in KS] + [f"{d['MRR@5']['valor']:.3f} [{d['MRR@5']['ic95'][0]:.2f}–{d['MRR@5']['ic95'][1]:.2f}]"])


HDR = "| Subconjunto | n | recall@1 | recall@3 | recall@5 | MRR@5 |\n|---|---|---|---|---|---|"


def render(o: dict, texts: dict, chunks_by_id: dict) -> str:
    L = ["# F9b: consultas independentes — relatório exploratório (pós-congelamento)", "",
         f"> Gerado por `python -m src.retrieval.independent`. {o['n_total']} consultas dos autores; {o['n_validas']} válidas; {o['n_respondiveis']} respondíveis; {o['n_fora_do_corpus']} fora do corpus. "
         "**Exploratório e à parte**: não altera o recuperador (BM25), `top_k`, limite por fonte, frases por dimensão, regras nem artefactos congelados. Consulta de recuperação = **só o texto da pergunta** "
         "(sem frase de dimensão; desvio justificado da regra pré-registada). Denso omitido (ambiente não preparado). Sem testes de significância; IC95% por bootstrap percentil (10 000 reamostragens, seed 42) com n muito pequeno — indicativos.", ""]
    L += ["## 1. Validação do ficheiro", "", "Excluídas das métricas: " + ("; ".join(f"**{i}** ({m})" for i, m in o["excluidas"]) if o["excluidas"] else "nenhuma (esquema e coerência verificados)."), ""]
    L += ["## 2. Recuperação (BM25, top-5 com limite de 2 por fonte; relevante = chunk de fonte esperada ELEGÍVEL)", "",
          "Contagens: acertos/n [IC95%]. Elegível = a fonte tem chunks no índice considerado.", "", HDR]
    for ix, nm in (("primario", "índice primário (produção)"), ("tudo", "ablação: índice completo")):
        L.append(f"| **{nm}** — todas | {_fmt(o[f'agregado_{ix}'])} |")
        for a, d in o[f"por_autor_{ix}"].items(): L.append(f"| {nm} — autor {a} | {_fmt(d)} |")
        for g, d in o[f"por_grupo_{ix}"].items(): L.append(f"| {nm} — {g} | {_fmt(d)} |")
    L += ["", "### Inalcançáveis por construção (nenhuma fonte esperada com chunks no índice; fora das médias)", ""]
    for ix in ("primario", "tudo"):
        L.append(f"- {ix}: " + (", ".join(f"{x['id']} (esperadas: {', '.join(x['esperadas'])})" for x in o[f"inalcancaveis_{ix}"]) or "nenhuma"))
    prim = {r["id"]: r for r in o["por_consulta"]["primario"]}
    L += ["", "Elegibilidade no índice primário das consultas que os autores esperavam inalcançáveis (IND04, IND05, IND13, IND16):", ""]
    for i in ("IND04", "IND05", "IND13", "IND16"):
        r = prim.get(i)
        if r: L.append(f"- {i}: esperadas {r['esperadas']}; elegíveis {r['elegiveis']} → " + ("inalcançável" if r["inalcancavel"] else f"avaliada (1.º relevante na posição {r['rank'] or 'fora do top-5'})"))
    L += ["", "### Por consulta (índice primário)", "", "| Id | Esperadas | Elegíveis | 1.º relevante | Top-5 (chunk, abrangência) |", "|---|---|---|---|---|"]
    for r in o["por_consulta"]["primario"]:
        L.append(f"| {r['id']} | {', '.join(r['esperadas'])} | {', '.join(r['elegiveis']) or '—'} | {'inalcançável' if r['inalcancavel'] else (r['rank'] or 'fora do top-5')} | " + "; ".join(f"{c} ({a})" for c, a in zip(r['devolvidos'], r['abrangencia'])) + " |")
    from collections import Counter
    cnt = Counter(c for r in o["por_consulta"]["primario"] for c in r["devolvidos"][:3])
    n_all = len(o["por_consulta"]["primario"])
    L += ["", f"Chunks mais frequentes no top-3 das {n_all} respondíveis (índice primário): " + ", ".join(f"{c} ({n}/{n_all})" for c, n in cnt.most_common(4)) + " — indício de dominância de chunks genéricos [I].", "", "## 3. Consultas fora do corpus (descritivo; sem limiar de score)", "", "| Id | Top-3 (chunk, abrangência, score BM25) |", "|---|---|"]
    for x in o["fora_do_corpus"]:
        L.append(f"| {x['id']} | " + "; ".join(f"{t['chunk']} ({t['abrangencia']}, {t['score']:.2f})" for t in x["top3"]) + " |")
    f, a = np.array(o["melhor_score_fora"]), np.array(o["melhor_score_respondiveis"])
    q = lambda v: f"mín {v.min():.2f}, mediana {np.median(v):.2f}, máx {v.max():.2f}" if len(v) else "n=0"
    L += ["", f"Melhor score do top-3: fora do corpus (n={len(f)}) → {q(f)}; respondíveis (n={len(a)}) → {q(a)}. "
          "Com n tão pequeno e scores BM25 não normalizados entre consultas, a distribuição apenas ilustra se existe separação; não sustenta um limiar.", ""]
    L += ["## 4. Comparação com as consultas de validação", "", f"{o['n_validacao']} consultas normais de validação (armadilhas excluídas), mesma regra de elegibilidade, BM25, índice primário.", "", HDR]
    for tag in ("so_pergunta", "pergunta+frase"):
        for ix in ("primario", "tudo"):
            L.append(f"| validação, {tag}, {ix} | {_fmt(o['validacao'][tag][ix]['agregado'])} |")
    L.append(f"| independentes (só pergunta), primario | {_fmt(o['agregado_primario'])} |")
    L += ["", "## 5. Falhas (fonte esperada elegível ausente do top-3) e hipóteses", "", "Hipóteses são [I]: a coluna «hipótese» é gerada por regra (ver `hipotese` no código) e deve ser confirmada lendo os chunks.", "",
          "| Conjunto | Id | Esperadas elegíveis | Top-3 devolvido | Hipótese |", "|---|---|---|---|---|"]
    def rows_fail(tag, rows, text):
        for r in rows:
            top3 = r["devolvidos"][:3]; fs = r["fontes_devolvidas"][:3]
            if r["inalcancavel"] or any(s in r["elegiveis"] for s in fs): continue
            L.append(f"| {tag} | {r['id']} | {', '.join(r['elegiveis'])} | {', '.join(top3)} | {hipotese(r, o)} |")
    rows_fail("independentes", o["por_consulta"]["primario"], None)
    rows_fail("validação (só pergunta)", o["validacao"]["so_pergunta"]["primario"]["linhas"], None)
    L += compare_pre(o)
    return "\n".join(L) + "\n"


def compare_pre(o: dict) -> list:
    """Lado a lado com as corridas anteriores (mesmo método): original (antes da Emenda E1/E2), pós-E2 (antes da E3) e final. Declaração: NÃO foi usado para tuning."""
    prevs = [("original (antes de E1/E2)", RESULTS_PRE), ("pós-E2 (antes de E3)", RESULTS_POS_E2)]
    loaded = [(n, json.loads((ROOT / f).read_text(encoding="utf-8"))) for n, f in prevs if (ROOT / f).exists()]
    if not loaded:
        return []
    L = ["", "## 6. Antes e depois das emendas E1/E2/E3 (mesmo método, índice primário)", "",
         "**Declaração:** este conjunto NÃO foi usado para decidir nem afinar nenhuma emenda (E2 resulta da inspeção das recuperações reais do C4 e da regra textual aprovada; E1 da inspeção do bloco de regras; "
         "E3 do PIAPE partido em dois chunks). Os números abaixo só mostram o efeito sobre estas consultas e não motivam nenhuma alteração. Versões anteriores preservadas em `reports/f9b_independent_*_pre_emenda.*` e `*_pos_e2.*`.", "", HDR]
    for n, d in loaded:
        L.append(f"| {n} — todas | {_fmt(d['agregado_primario'])} |")
    L.append(f"| **final (E1+E2+E3)** — todas | {_fmt(o['agregado_primario'])} |")
    for n, d in loaded:
        L.append(f"| {n} — ablação índice completo | {_fmt(d['agregado_tudo'])} |")
    L.append(f"| **final** — ablação índice completo | {_fmt(o['agregado_tudo'])} |")
    L += ["", "| Id | " + " | ".join(f"1.º relevante {n}" for n, _ in loaded) + " | 1.º relevante final | Top-3 final |", "|---|" + "---|" * (len(loaded) + 2)]
    maps = [{r["id"]: r for r in d["por_consulta"]["primario"]} for _, d in loaded]
    show = lambda r: "inalcançável" if r["inalcancavel"] else str(r["rank"] or "fora do top-5")
    for r in o["por_consulta"]["primario"]:
        L.append(f"| {r['id']} | " + " | ".join(show(m[r["id"]]) if r["id"] in m else "—" for m in maps) + f" | {show(r)} | {', '.join(r['devolvidos'][:3])} |")
    L += ["", "**Ressalva da regra textual (E2):** é conservadora. Serviços que declaram atender todos os campi, a comunidade ou grupos online (SEAVis, COEMA, CDGEN, CAE, PMIQ, MONI, LPCog) também saíram do índice primário porque o texto os situa em Florianópolis e não menciona Araranguá. O campo `alcance_declarado` de `data/corpus/f9_service_names.yaml` (informativo, fora da regra do verificador (f)) regista o que cada um declara; assim, uma recuperação que não os devolve não significa que o serviço não atenda estudantes de Araranguá."]
    return L


def hipotese(r: dict, o: dict) -> str:
    out = [s for s in r["esperadas"] if s not in r["elegiveis"]]
    h = []
    if out: h.append(f"parte das esperadas fora do índice primário ({', '.join(out)})")
    h.append("vocabulário da pergunta diferente do do corpus ou dominância de outras fontes (verificar lendo os chunks)")
    return "; ".join(h)


if __name__ == "__main__":
    cfg = load_config(); o = evaluate(cfg)
    (ROOT / RESULTS).write_text(json.dumps(o, ensure_ascii=False, indent=1), encoding="utf-8")
    (ROOT / REPORT).write_text(render(o, {}, {}), encoding="utf-8")
    print(o["n_validas"], len(o["excluidas"]))
