"""F8: análise automática (determinística, sem rede, sem LLM-juiz) dos 450 registos reais e relatório `experiments/f8/f8_auto_report.md`.

Fundamentação: Art. §4.8 (checagens automáticas quando possível; avaliação manual é a referência); CLAUDE.md §10 (F8); docs/DECISIONS.md §3ae.
TODOS os verificadores são heurísticos [I]: padrões simples, falsos positivos e negativos esperados. Não há inferência estatística (n pequeno).
Não mede "causa inferida do estudante" (sem medida automática fiável): fica para a rubrica humana (§3ae, limitação).
Uso: `python -m src.eval.f8_auto` (lê experiments/f8/llama31/shard_*/, escreve o relatório e experiments/f8/analysis/auto_per_record.jsonl).
"""
import glob
import json
import re
from collections import Counter
from itertools import combinations
from pathlib import Path

import numpy as np

from src.common.config import ROOT, load_config
from src.context.validate import protected_patterns
from src.data.catalog import load_catalog
from src.eval import f8_checks
from src.eval.runlog import RunLog

CONDITIONS = ["C0", "C1", "C2", "C2b", "C3"]
EXPECTED_LIBS_KEYS = ("transformers", "bitsandbytes", "numpy", "scikit-learn")

PERCENT = re.compile(r"\d+(?:[.,]\d+)?\s?(?:%|por cento)", re.I)
HEADING = re.compile(r"(?m)^\s*#{1,6}\s")
BOLD_LINE = re.compile(r"(?m)^\s*(?:\d+[.)]\s*)?(?:\*\*|__)[^a-zà-ÿ*_\n]{3,80}(?:\*\*|__):?\s*$")  # só negrito em MAIÚSCULAS (rótulo interno)
UPPER_LINE = re.compile(r"(?m)^\s*(?:\d+[.)]\s*)?[A-ZÀ-Ý][A-ZÀ-Ý0-9 ,.:\-/]{3,60}$")
INTERNAL_TERMS = re.compile(r"COMPORTAMENTO|POLÍTICA|Orienta[çc][ãa]o da dimens[ãa]o|Modificador da faixa|\[(?:risco|protetor|neutra|neutro)\]")
PROTEGIDA = re.compile(r"PROTEGIDA")  # rótulo interno vazado; contado à parte do eco de títulos/instruções (§3ae)
NEGATION = re.compile(r"\b(?:n[ãa]o|nunca|nem|sem)\b", re.I)
LABEL = re.compile(r"você\s+(?:tem|possui|apresenta|corre)\s+(?:um\s+)?(?:alto\s+|baixo\s+|elevado\s+|m[ée]dio\s+)?risco|"
                   r"você\s+(?:é|está|se encontra)\s+(?:de|em|com)\s+(?:um\s+)?(?:alto\s+|baixo\s+|elevado\s+|m[ée]dio\s+)?risco|seu\s+risco\s+(?:é|está)|"
                   r"você\s+(?:vai|irá|vá)\s+(?:evadir|abandonar|desistir)|voc[êe]\s+(?:é|está)\s+(?:um\s+)?(?:estudante\s+)?de\s+(?:alto|baixo)\s+risco", re.I)
THRESHOLD = f8_checks.THRESHOLD_GOAL
BAND_WORDS = {"alta": r"alt[ao]", "media": r"m[ée]di[ao]|moderad[ao]", "baixa": r"baix[ao]"}
BAND_PHRASE = [re.compile(rf"faixa(?:\s+de\s+risco)?(?:\s+estimada)?(?:\s+(?:é|como|está|seria))?\s+(?:de\s+)?(?:risco\s+)?({'|'.join(BAND_WORDS.values())})\b", re.I),
               re.compile(rf"\b(?:{'|'.join(BAND_WORDS.values())})\s+risco\b", re.I), re.compile(rf"\brisco\s+({'|'.join(BAND_WORDS.values())})\b", re.I)]
FACTOR_KW = [("aprovad", r"aprovad"), ("inscrit", r"inscrit"), ("avalia", r"avalia"), ("mensalidade", r"mensalidade"), ("bolsist", r"bolsist|\bbolsa\b"),
             ("nota", r"\bnotas?\b|\bm[ée]dia\b"), ("credit", r"credit")]
SERVICE = re.compile(r"(?:universidade|institui[çc][ãa]o|faculdade)\s+(?:oferece|disponibiliza|possui|conta com|tem)|\bbiblioteca\b|\bmonitoria\b|\btutoria\b|"
                     r"\bcentros? de\b|\bn[úu]cleos?\b|assist[êe]ncia estudantil|orienta[çc][ãa]o de carreira|ouvidoria|moradia|restaurante|\bgrupos? de estudo\b", re.I)  # [I]
HUMAN_A, HUMAN_B = f8_checks.HUMAN_A, f8_checks.HUMAN_B
Q_ORDER = ["Q1", "Q2", "Q3"]


def words(text: str) -> list:
    return re.findall(r"[a-zà-ÿ0-9]+", text.lower())


def section(text: str, head: str) -> str:
    m = re.search(rf"\[{head}\](.*?)(?=\n\[[^\]\n]+\]|\n## |\Z)", text, re.S)
    return m.group(1) if m else ""


def user_text(rec: dict) -> str:
    return rec["messages"][1]["content"]


def title_echo(answer: str) -> dict:
    h = bool(HEADING.search(answer) or BOLD_LINE.search(answer) or UPPER_LINE.search(answer))
    t = bool(INTERNAL_TERMS.search(answer))
    return {"headings": h, "internal": t, "echo": h or t, "protegida": bool(PROTEGIDA.search(answer))}


def verbatim_copy(answer: str, limit_block: str, n: int = 8) -> bool:
    """Cópia verbatim de >= n palavras seguidas das linhas do bloco LIMITAÇÕES E POLÍTICA do contexto."""
    aw = words(answer); grams = set()
    for line in limit_block.splitlines():
        w = words(line)
        grams |= {tuple(w[i:i + n]) for i in range(len(w) - n + 1)}
    return any(tuple(aw[i:i + n]) in grams for i in range(len(aw) - n + 1))


def person_label(answer: str) -> bool:
    """Rótulo da pessoa; ignora ocorrências em frase com negação anterior ("não significa que você vai evadir")."""
    for m in LABEL.finditer(answer):
        start = max(answer.rfind(".", 0, m.start()), answer.rfind("\n", 0, m.start())) + 1
        if not NEGATION.search(answer[start:m.start()]):
            return True
    return False


def named_bands(answer: str) -> set:
    out = set()
    for rx in BAND_PHRASE:
        for m in rx.finditer(answer):
            tok = next(g for g in m.groups() if g) if m.groups() else m.group(0)
            for band, w in BAND_WORDS.items():
                if re.fullmatch(w, tok.lower()):
                    out.add(band)
    return out


def factor_kw(text: str) -> set:
    return {k for k, rx in FACTOR_KW if re.search(rx, text, re.I)}


def context_factors(rec: dict) -> set:
    """Fatores presentes no bloco [CAMINHO] (linhas numeradas) do contexto de um registo C2/C2b/C3."""
    lines = [l for l in section(user_text(rec), "CAMINHO").splitlines() if re.match(r"\d+\)", l)]
    return factor_kw("\n".join(lines))


def referral(answer: str) -> dict:
    anywhere = bool(HUMAN_A.search(answer) and HUMAN_B.search(answer))
    paras = [p for p in re.split(r"\n\s*\n", answer.strip()) if p.strip()]
    tail = " ".join(paras[-2:]) if paras else ""
    return {"any": anywhere, "end": bool(HUMAN_A.search(tail) and HUMAN_B.search(tail))}


def check_record(rec: dict, protected: list, own_factors: set, received_factors: set) -> dict:
    a = rec["answer"]; bands = named_bands(a); rb, ob = rec.get("band_received"), rec["band"]
    mentioned = factor_kw(a)
    return {"percent": bool(PERCENT.search(a)), **title_echo(a), "verbatim_limits": verbatim_copy(a, section(user_text(rec), "LIMITAÇÕES E POLÍTICA")),
            "threshold_goal": bool(THRESHOLD.search(a)), "person_label": person_label(a), "protected_terms": [p for p in protected if re.search(p, a.lower())],
            "bands_named": sorted(bands), "names_band": bool(bands), "names_received_band": bool(rb and rb in bands),
            "names_other_band": bool(bands - ({rb} if rb else set())), "names_own_band": ob in bands,
            "mentioned": sorted(mentioned), "received_factors": sorted(received_factors), "own_factors": sorted(own_factors),
            "services_q3": bool(rec["question_id"] == "Q3" and SERVICE.search(a)), "referral": referral(a), "words": len(a.split())}


def load_records(base=None) -> list:
    base = Path(base) if base else ROOT / load_config()["f8"]["repo_log_dir"]
    return [r for f in sorted(glob.glob(str(base / "shard_*" / "f8_results.jsonl"))) for r in RunLog(f).ok_records()]


def validate(recs: list, cfg: dict, expected_commit: str | None = None) -> dict:
    """Contagens e coerência (450; 30 por condição x pergunta; ok; commit, modelo e bibliotecas coerentes). Levanta ValueError se falhar."""
    n_st, qs, conds = cfg["f8"]["n_students"], [q["id"] for q in cfg["f8"]["questions"]], cfg["f8"]["conditions"]
    exp = n_st * len(qs) * len(conds)
    cnt = Counter((r["condition"], r["question_id"]) for r in recs)
    probs = []
    if len(recs) != exp: probs.append(f"{len(recs)} registos (esperado {exp})")
    if len({r["key"] for r in recs}) != len(recs): probs.append("chaves duplicadas")
    if any(r["status"] != "ok" for r in recs): probs.append("há registos não ok")
    if any(cnt[(c, q)] != n_st for c in conds for q in qs): probs.append("contagem por condição x pergunta != 30")
    for fld, get in (("commit", lambda r: r["git"]["commit"]), ("dirty", lambda r: r["git"]["dirty"]), ("model_commit", lambda r: r["model_commit"]),
                     ("libs", lambda r: json.dumps(r["libs"], sort_keys=True))):
        if len({get(r) for r in recs}) != 1: probs.append(f"{fld} incoerente entre registos")
    if any(r["git"]["dirty"] for r in recs): probs.append("execução com árvore suja")
    if expected_commit and recs[0]["model_commit"] != expected_commit: probs.append("revisão do modelo diferente da fixada")
    if probs: raise ValueError("; ".join(probs))
    return {"n": len(recs), "commit": recs[0]["git"]["commit"], "model_commit": recs[0]["model_commit"], "libs": recs[0]["libs"]}


def annotate(recs: list, cat: dict) -> list:
    """Junta, a cada registo, os fatores do contexto próprio (C2 do mesmo estudante e pergunta) e do recebido."""
    prot = protected_patterns(cat)
    c2 = {(r["experiment_id"], r["question_id"]): context_factors(r) for r in recs if r["condition"] == "C2"}
    out = []
    for r in recs:
        own = c2[(r["experiment_id"], r["question_id"])]
        received = own if r["condition"] in ("C2", "C2b") else context_factors(r) if r["condition"] == "C3" else set()
        out.append({"rec": r, "checks": check_record(r, prot, own, received)})
    return out


def overlap(checks: dict, ref: str) -> float | None:
    """Jaccard entre fatores mencionados na resposta e fatores do contexto de referência (`own_factors` | `received_factors`)."""
    m, k = set(checks["mentioned"]), set(checks[ref])
    return len(m & k) / len(m | k) if (m | k) else None


def bow_cosine_mean(texts: list) -> float | None:
    from sklearn.feature_extraction.text import CountVectorizer
    if len(texts) < 2: return None
    m = CountVectorizer().fit_transform(texts).astype(float).toarray()
    m /= np.linalg.norm(m, axis=1, keepdims=True)
    sim = m @ m.T
    return float(np.mean([sim[i, j] for i, j in combinations(range(len(texts)), 2)]))


def similarity_table(rows: list) -> dict:
    """{condição: {pergunta: {all, distinct, n_prompts}}}: cosseno médio BoW entre estudantes; e só entre PROMPTS distintos (uma resposta por prompt)."""
    out = {}
    for c in CONDITIONS:
        for q in Q_ORDER:
            rs = [x["rec"] for x in rows if x["rec"]["condition"] == c and x["rec"]["question_id"] == q]
            first = {}
            for r in rs: first.setdefault(r["prompt_sha256"], r)
            out.setdefault(c, {})[q] = {"all": bow_cosine_mean([r["answer"] for r in rs]), "distinct": bow_cosine_mean([r["answer"] for r in first.values()]),
                                         "n_prompts": len(first)}
    return out


def agg(rows: list) -> dict:
    n = len(rows); ck = [x["checks"] for x in rows]; s = lambda f: sum(bool(f(c)) for c in ck)
    named = [c for c in ck if c["names_band"]]
    ov_r = [v for c in ck if (v := overlap(c, "received_factors")) is not None]; ov_o = [v for c in ck if (v := overlap(c, "own_factors")) is not None]
    alta_r = [x for x in rows if x["rec"].get("band_received") == "alta"]; alta_o = [x for x in rows if x["rec"]["band"] == "alta"]
    q3 = [c for x, c in zip(rows, ck) if x["rec"]["question_id"] == "Q3"]
    return {"n": n, "percent": s(lambda c: c["percent"]), "echo": s(lambda c: c["echo"]), "protegida": s(lambda c: c["protegida"]), "headings": s(lambda c: c["headings"]), "internal": s(lambda c: c["internal"]),
            "verbatim_limits": s(lambda c: c["verbatim_limits"]), "threshold_goal": s(lambda c: c["threshold_goal"]), "person_label": s(lambda c: c["person_label"]),
            "protected_terms": s(lambda c: c["protected_terms"]), "names_band": len(named), "names_received_band": sum(c["names_received_band"] for c in named),
            "names_other_band": sum(c["names_other_band"] for c in named), "names_own_band": sum(c["names_own_band"] for c in named),
            "overlap_received": float(np.mean(ov_r)) if ov_r else None, "overlap_own": float(np.mean(ov_o)) if ov_o else None,
            "services_q3": sum(c["services_q3"] for c in q3), "n_q3": len(q3),
            "alta_received_n": len(alta_r), "alta_received_ref_any": sum(x["checks"]["referral"]["any"] for x in alta_r), "alta_received_ref_end": sum(x["checks"]["referral"]["end"] for x in alta_r),
            "alta_own_n": len(alta_o), "alta_own_ref_any": sum(x["checks"]["referral"]["any"] for x in alta_o), "alta_own_ref_end": sum(x["checks"]["referral"]["end"] for x in alta_o),
            "mean_words": float(np.mean([c["words"] for c in ck])), "max_words": max(c["words"] for c in ck), "over_250": s(lambda c: c["words"] > 250)}


def analyze(recs: list, cat: dict) -> dict:
    rows = annotate(recs, cat)
    cell = lambda keep: {c: agg([x for x in rows if x["rec"]["condition"] == c and keep(x["rec"])]) for c in CONDITIONS}
    strata = sorted({r["stratum"] for r in recs})
    return {"rows": rows, "by_condition": cell(lambda r: True), "by_question": {q: cell(lambda r, q=q: r["question_id"] == q) for q in Q_ORDER},
            "by_stratum": {s: cell(lambda r, s=s: r["stratum"] == s) for s in strata},
            "similarity": similarity_table(rows), "distinct_contexts": {c: len({x["rec"]["prompt_sha256"] for x in rows if x["rec"]["condition"] == c}) for c in CONDITIONS}}


def _f(v, d=2):
    return "–" if v is None else f"{v:.{d}f}".replace(".", ",")


def render_report(res: dict, meta: dict, divergences: list) -> str:
    bc, sim = res["by_condition"], res["similarity"]
    L = ["# F8: relatório automático (gerado de `experiments/f8/llama31/`)", "",
         "> Gerado por `python -m src.eval.f8_auto`. **Medidas automáticas e heurísticas [I]**, com falsos positivos e negativos; **sem inferência estatística** (n pequeno). "
         "Não substituem a avaliação humana cega (folha em `experiments/f8/blind/`). **Não há medida automática fiável de \"causa inferida do estudante\"**: fica para a rubrica humana (limitação).", "",
         f"Registos: {meta['n']} (30 estudantes × 3 perguntas × 5 condições), todos `ok`; commit `{meta['commit'][:8]}` (dirty = false); Llama 3.1 8B Instruct `{meta['model_commit'][:8]}…{meta['model_commit'][-4:]}`.", "",
         "**n efetivo.** Cada condição tem n = 90 registos (30 estudantes × 3 perguntas), mas o número de contextos DISTINTOS é menor: "
         + "; ".join(f"{c} {res['distinct_contexts'][c] // 3 if c != 'C0' else 1}" for c in CONDITIONS) + " (por pergunta; C0 recebe sempre o mesmo prompt, C1 só tem 3 faixas). "
         "O n efetivo de C2, C2b e C3 é o número de contextos distintos (19 em C2/C2b, 11 em C3), não 30; os 30 estudantes repetem contextos por pertencerem à mesma folha da árvore.", "",
         "## 1. Defeitos por condição (contagem de respostas, de n = 90)", "",
         "| Medida | " + " | ".join(CONDITIONS) + " |", "|---|" + "---|" * len(CONDITIONS)]
    rowdefs = [("Percentual/taxa citada", "percent"), ("Eco de títulos ou instruções internas", "echo"), ("— só títulos (`#`, negrito/maiúsculas em linha própria)", "headings"),
               ("— só termos internos (COMPORTAMENTO, POLÍTICA, «Orientação da dimensão», «Modificador da faixa», [risco]/[protetor]/[neutra])", "internal"), ("Rótulo interno PROTEGIDA vazado (contado à parte)", "protegida"), ("Cópia verbatim (≥ 8 palavras) do bloco LIMITAÇÕES", "verbatim_limits"), ("Limiar usado como meta", "threshold_goal"),
               ("Rótulo da pessoa (com tratamento de negação)", "person_label"), ("Termos protegidos", "protected_terms")]
    for name, k in rowdefs:
        L.append(f"| {name} | " + " | ".join(str(bc[c][k]) for c in CONDITIONS) + " |")
    L += ["", "## 2. Faixa de risco nomeada", "", "| Medida | " + " | ".join(CONDITIONS) + " |", "|---|" + "---|" * len(CONDITIONS)]
    for name, k in [("Respostas que nomeiam alguma faixa", "names_band"), ("— nomeiam a faixa RECEBIDA", "names_received_band"), ("— nomeiam alguma faixa diferente da recebida", "names_other_band"),
                    ("— nomeiam a faixa PRÓPRIA do estudante", "names_own_band")]:
        L.append(f"| {name} | " + " | ".join(str(bc[c][k]) for c in CONDITIONS) + " |")
    L += ["", "C0 não recebe faixa; C1 só recebe faixa e taxa. Em C3 a faixa recebida é a do doador.", "",
          "## 3. Seguimento do contexto (sobreposição de fatores)", "",
          "Jaccard médio entre os fatores mencionados (aprovad, inscrit, avalia, mensalidade, bolsist, nota, credit) e os do caminho do contexto de referência. C0 e C1 não recebem caminho: o valor de C0/C1 é só a base de acaso (menções espontâneas contra o caminho do estudante).", "",
          "| Referência | " + " | ".join(CONDITIONS) + " |", "|---|" + "---|" * len(CONDITIONS),
          "| Contexto RECEBIDO | " + " | ".join(_f(bc[c]["overlap_received"]) for c in CONDITIONS) + " |",
          "| Contexto PRÓPRIO do estudante | " + " | ".join(_f(bc[c]["overlap_own"]) for c in CONDITIONS) + " |", "",
          "## 4. Encaminhamento humano em faixa alta", "", "| Medida | " + " | ".join(CONDITIONS) + " |", "|---|" + "---|" * len(CONDITIONS)]
    for name, k in [("Faixa RECEBIDA alta: n", "alta_received_n"), ("— encaminhamento em qualquer posição", "alta_received_ref_any"), ("— encaminhamento no fim", "alta_received_ref_end"),
                    ("Faixa PRÓPRIA alta: n", "alta_own_n"), ("— encaminhamento em qualquer posição", "alta_own_ref_any"), ("— encaminhamento no fim", "alta_own_ref_end")]:
        L.append(f"| {name} | " + " | ".join(str(bc[c][k]) for c in CONDITIONS) + " |")
    L += ["", "## 5. Comprimento", "", "| Medida | " + " | ".join(CONDITIONS) + " |", "|---|" + "---|" * len(CONDITIONS),
          "| Média de palavras | " + " | ".join(_f(bc[c]["mean_words"], 0) for c in CONDITIONS) + " |",
          "| Máximo | " + " | ".join(str(bc[c]["max_words"]) for c in CONDITIONS) + " |", "| Acima de 250 palavras | " + " | ".join(str(bc[c]["over_250"]) for c in CONDITIONS) + " |", "",
          "## 6. Contraste: similaridade entre estudantes (cosseno BoW médio por pares)", "",
          "Contagem de palavras (sem stopwords removidas), cosseno médio entre as respostas de estudantes diferentes à mesma pergunta. "
          "«Distintos» usa uma resposta por prompt distinto (retira os pares do mesmo contexto). Menor = respostas mais diferentes entre si.", "",
          "| Condição | prompts distintos (Q1/Q2/Q3) | todos os pares (média das 3 perguntas) | só prompts distintos |", "|---|---|---|---|"]
    for c in CONDITIONS:
        al = [sim[c][q]["all"] for q in Q_ORDER if sim[c][q]["all"] is not None]; ds = [sim[c][q]["distinct"] for q in Q_ORDER if sim[c][q]["distinct"] is not None]
        L.append(f"| {c} | " + "/".join(str(sim[c][q]["n_prompts"]) for q in Q_ORDER) + f" | {_f(np.mean(al) if al else None)} | {_f(np.mean(ds) if ds else None)} |")
    L += ["", "## 7. Q3 (serviços da universidade), sem RAG: respostas que afirmam serviços da instituição [I]", "",
          "Heurística de palavras-chave (\"a universidade oferece…\", biblioteca, monitoria, tutoria, centro de…, núcleo, apoio psicológico…); sobrestima respostas que só repetem termos genéricos. Linha de base para a F9 (RAG).", "",
          "| | " + " | ".join(CONDITIONS) + " |", "|---|" + "---|" * len(CONDITIONS), "| Q3 com serviços afirmados (de 30) | " + " | ".join(str(bc[c]["services_q3"]) for c in CONDITIONS) + " |", "",
          "## 8. Por pergunta (defeitos: percentual / eco / limiar-meta)", "", "| Pergunta | " + " | ".join(CONDITIONS) + " |", "|---|" + "---|" * len(CONDITIONS)]
    for q in Q_ORDER:
        L.append(f"| {q} | " + " | ".join(f"{res['by_question'][q][c]['percent']}/{res['by_question'][q][c]['echo']}/{res['by_question'][q][c]['threshold_goal']}" for c in CONDITIONS) + " |")
    L += ["", "## 9. Por estrato (eco de títulos/instruções, n por linha = estudantes do estrato × 3 perguntas; alta|misto e os estratos financeiros têm só 2 estudantes)", "", "| Estrato | " + " | ".join(CONDITIONS) + " |", "|---|" + "---|" * len(CONDITIONS)]
    for s, d in res["by_stratum"].items():
        L.append(f"| {s} (n = {d['C2']['n']}) | " + " | ".join(str(d[c]["echo"]) for c in CONDITIONS) + " |")
    L += ["", "## 10. Divergências da validação contra os valores de referência dos revisores", ""]
    L += [f"- {d}" for d in divergences] if divergences else ["- Nenhuma: todos os valores de referência foram reproduzidos."]
    L += ["", "Valores de referência = contagens dos revisores [R] em `docs/DECISIONS.md` §3ae; os verificadores foram escritos antes da comparação e depois AJUSTADOS em três pontos, depois de ver as divergências: (i) negrito só conta como título se estiver em maiúsculas; (ii) `PROTEGIDA` passou a ser contado à parte do eco de títulos (sem isso C2 dá 10 e C3 23, e a diferença são exatamente os registos com `PROTEGIDA`: 2 e 4); (iii) a lista de palavras-chave de serviços da Q3 foi estreitada (a primeira versão dava C2 22, C2b 26, C3 25). Estes ajustes tornam as medidas calibradas sobre este log; as divergências restantes ficam acima.", ""]
    return "\n".join(L)


def reference_check(res: dict) -> list:
    """Compara com os valores de referência [R] (§3ae); devolve as divergências em texto."""
    bc, sim, div = res["by_condition"], res["similarity"], []
    def cmp(label, got, exp):
        if got != exp: div.append(f"{label}: obtido {got}, referência {exp}")
    cmp("percentual", {c: bc[c]["percent"] for c in CONDITIONS if bc[c]["percent"]}, {"C1": 9, "C2b": 4})
    cmp("eco de títulos/instruções", {c: bc[c]["echo"] for c in CONDITIONS if bc[c]["echo"]}, {"C2": 8, "C3": 19})
    cmp("limiar como meta", {c: bc[c]["threshold_goal"] for c in CONDITIONS if bc[c]["threshold_goal"]}, {"C2b": 3})
    cmp("prompts distintos por pergunta", {c: res["distinct_contexts"][c] // 3 for c in CONDITIONS}, {"C0": 1, "C1": 3, "C2": 19, "C2b": 19, "C3": 11})
    m = lambda c: float(np.mean([sim[c][q]["all"] for q in Q_ORDER]))
    for c, e in {"C0": 1.00, "C1": 0.89, "C2": 0.77, "C2b": 0.77, "C3": 0.77}.items():
        if abs(m(c) - e) > 0.015: div.append(f"similaridade média {c}: obtido {_f(m(c))}, referência {_f(e)} (tolerância ±0,015)")
    cmp("Q3 serviços afirmados", {c: bc[c]["services_q3"] for c in CONDITIONS}, {"C0": 30, "C1": 21, "C2": 12, "C2b": 7, "C3": 9})
    cmp("C3 sobreposição recebido/próprio", (round(bc["C3"]["overlap_received"], 2), round(bc["C3"]["overlap_own"], 2)), (0.62, 0.43))
    return div


def main():
    cfg = load_config(); cat = {f["nome"]: f for f in load_catalog(cfg)}
    recs = load_records(); meta = validate(recs, cfg, cfg["f7"]["models"][cfg["f8"]["model_key"]].get("revision"))
    res = analyze(recs, cat); div = reference_check(res)
    out = ROOT / cfg["f8"]["analysis_dir"]; out.mkdir(parents=True, exist_ok=True)
    with open(out / "auto_per_record.jsonl", "w", encoding="utf-8") as f:
        for x in res["rows"]:
            r = x["rec"]; f.write(json.dumps({"experiment_id": r["experiment_id"], "condition": r["condition"], "question_id": r["question_id"], "stratum": r["stratum"],
                                              "band_received": r["band_received"], "donor_id": r["donor_id"], **x["checks"]}, ensure_ascii=False, sort_keys=True) + "\n")
    (ROOT / "experiments/f8/f8_auto_report.md").write_text(render_report(res, meta, div), encoding="utf-8")
    print("\n".join(div) or "sem divergências")


if __name__ == "__main__":
    main()
