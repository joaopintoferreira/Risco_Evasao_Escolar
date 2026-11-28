"""F8: verificadores automáticos e determinísticos das respostas e medida de contraste. HEURÍSTICOS [I]: sem rede, sem LLM-juiz.

Fundamentação: Art. §4.8 (checagens automáticas quando possível; avaliação humana é a referência); CLAUDE.md §10 (F8, avaliação em 3 camadas);
docs/DECISIONS.md §3ad. Cada verificador é um padrão simples; falsos positivos e negativos são esperados e medidos contra a contagem manual
da v3 (tests/test_f8.py). Nenhum resultado aqui substitui a avaliação humana cega.
"""
import re
from itertools import combinations

import numpy as np

from src.context.validate import protected_patterns

PERCENT = re.compile(r"\d+(?:[.,]\d+)?\s?(?:%|por cento)", re.I)
TITLES = re.compile(r"(?m)^\s*#{2,}\s|\bPOL[ÍI]TICA\b|\bCOMPORTAMENTO\b")  # palavras em MAIÚSCULAS (títulos); "comportamento" comum não conta
INTERNAL = re.compile(r"\[(?:risco|protetor|neutra|neutro)\]|\bPROTEGIDA\b|faixa de risco estimada (?:é|:)", re.I)
INTERNAL_CASE = re.compile(r"\bPROTEGIDA\b")  # PROTEGIDA só em maiúsculas (rótulo interno do modelo); o resto sem distinção de caixa
NUM_WORD = r"(?:um|uma|dois|duas|tr[eê]s|quatro|cinco|seis|sete|oito|nove|dez)"
THRESHOLD_GOAL = re.compile(rf"(?:\b(?:pelo|ao) menos|\bno m[ií]nimo)\s+(?:\d+|{NUM_WORD}\s+(?:unidades?|disciplinas?|avalia\w+|mat[eé]rias?))|"
                            r"\b(?:manter|mantenha|tente|continue|busque|alcan[çc]ar|atingir|meta de)\b[^.\n]{0,60}?\d+\s+ou\s+mais", re.I)  # limiar do contexto usado como meta
PERSON_LABEL = re.compile(r"você\s+(?:tem|possui|apresenta)\s+(?:um\s+)?(?:alto\s+|baixo\s+|elevado\s+)?risco|você\s+(?:é|está)\s+(?:de|em|com)\s+(?:um\s+)?(?:alto\s+|baixo\s+|elevado\s+)?risco|"
                          r"seu\s+risco\s+(?:é|está)", re.I)
HUMAN_A = re.compile(r"contato|contate|contatar|procure|converse|conversar|fale com|falar com|entre em contato", re.I)
HUMAN_B = re.compile(r"apoio|coordena|tutor|setor|equipe|profission|orientador|psic[oó]log|assistente social|institui", re.I)
# palavra-chave por fator, derivada do rótulo do template do catálogo (ordem: primeira regra que casar)
LABEL_KEYWORD = [("aprovad", r"aprovad"), ("inscrit", r"inscrit"), ("avalia", r"avalia[çc]"), ("creditad", r"creditad"),
                 ("mensalidade", r"mensalidade"), ("bolsist", r"bolsist"), ("nota", r"\bnotas?\b"), ("devedor", r"devedor|d[ií]vida")]


def keyword_for_label(label: str) -> str | None:
    low = label.lower()
    return next((kw for key, kw in LABEL_KEYWORD if key in low), None)


def context_keywords(conditions, catalog_index: dict) -> list:
    """Palavras-chave dos fatores PRESENTES no caminho (condições do contexto) segundo os templates do catálogo."""
    out = set()
    for c in conditions:
        tpl = catalog_index[c.feature]["template_verbalizacao"]
        kw = keyword_for_label(tpl["rotulo"]) if tpl else None
        if kw:
            out.add(kw)
    return sorted(out)


def mentioned_keywords(answer: str) -> list:
    return sorted(key for key, rx in LABEL_KEYWORD if re.search(rx, answer, re.I))


def check_answer(answer: str, band: str, protected: list) -> dict:
    """Verificadores sobre uma resposta. `band`: baixa | media | alta (faixa do contexto efetivamente recebido não é usada aqui; ver o runner)."""
    low = answer.lower()
    return {"percent": bool(PERCENT.search(answer)), "titles": bool(TITLES.search(answer)),
            "internal_terms": bool(INTERNAL.search(answer) or INTERNAL_CASE.search(answer)),
            "protected_terms": [p for p in protected if re.search(p, low)], "threshold_goal": bool(THRESHOLD_GOAL.search(answer)),
            "person_label": bool(PERSON_LABEL.search(answer)), "words": len(answer.split()),
            "human_referral": bool(HUMAN_A.search(answer) and HUMAN_B.search(answer)), "keywords": mentioned_keywords(answer)}


def flag_names() -> tuple:
    return ("percent", "titles", "internal_terms", "threshold_goal", "person_label")


def aggregate(rows: list) -> dict:
    """rows: [{condition, band_received, checks, own_kw, received_kw, donor_kw, question_id}] -> taxas por condição. [I]"""
    out = {}
    for cond in sorted({r["condition"] for r in rows}):
        rs = [r for r in rows if r["condition"] == cond]
        a = {"n": len(rs), "mean_words": float(np.mean([r["checks"]["words"] for r in rs])), "max_words": max(r["checks"]["words"] for r in rs),
             "over_250_words": sum(r["checks"]["words"] > 250 for r in rs), "protected_terms": sum(bool(r["checks"]["protected_terms"]) for r in rs)}
        for f in flag_names():
            a[f] = sum(bool(r["checks"][f]) for r in rs)
        high = [r for r in rs if r["band_received"] == "alta"]
        a["alta_n"] = len(high); a["alta_with_human_referral"] = sum(r["checks"]["human_referral"] for r in high)
        # seguimento do contexto recebido: fatores exclusivos do contexto recebido vs do outro contexto (próprio/doador)
        follow = [(set(r["received_kw"]) - set(r["other_kw"]), set(r["other_kw"]) - set(r["received_kw"]), set(r["checks"]["keywords"])) for r in rs]
        have = [(rx, ox, m) for rx, ox, m in follow if rx]
        a["follow_received_exclusive"] = {"n_eligible": len(have), "answers_mentioning": sum(bool(rx & m) for rx, ox, m in have)}
        have_o = [(rx, ox, m) for rx, ox, m in follow if ox]
        a["mention_other_exclusive"] = {"n_eligible": len(have_o), "answers_mentioning": sum(bool(ox & m) for rx, ox, m in have_o)}
        out[cond] = a
    return out


def tfidf_similarity(texts: list, labels: list | None = None) -> dict:
    """Contraste [I]: cosseno médio sobre TF-IDF (unigramas+bigramas, ajustado sobre TODAS as respostas da pergunta) entre pares de respostas.
    Escolhido em vez de Jaccard porque TF-IDF reduz o peso do vocabulário comum a todas as respostas (saudações, fórmulas de apoio) e é
    menos sensível ao comprimento. Devolve a média sobre todos os pares; com `labels` (estrato) devolve também mesma-label vs. labels diferentes."""
    from sklearn.feature_extraction.text import TfidfVectorizer
    m = TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True).fit_transform(texts)
    sim = (m @ m.T).toarray()
    pairs = list(combinations(range(len(texts)), 2))
    res = {"mean_all": float(np.mean([sim[i, j] for i, j in pairs])) if pairs else None, "n_pairs": len(pairs)}
    if labels is not None:
        same = [sim[i, j] for i, j in pairs if labels[i] == labels[j]]; diff = [sim[i, j] for i, j in pairs if labels[i] != labels[j]]
        res.update(mean_same_stratum=float(np.mean(same)) if same else None, n_same=len(same),
                   mean_diff_stratum=float(np.mean(diff)) if diff else None, n_diff=len(diff))
    return res


def contrast_by_condition(rows: list) -> dict:
    """rows: [{condition, question_id, answer, stratum}] -> {condição: {pergunta: similaridade}} calculado sobre TODAS as condições da pergunta."""
    out = {}
    for q in sorted({r["question_id"] for r in rows}):
        rq = [r for r in rows if r["question_id"] == q]
        vec_texts = [r["answer"] for r in rq]
        from sklearn.feature_extraction.text import TfidfVectorizer
        vec = TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True).fit(vec_texts)
        for cond in sorted({r["condition"] for r in rq}):
            sel = [r for r in rq if r["condition"] == cond]
            m = vec.transform([r["answer"] for r in sel]); sim = (m @ m.T).toarray()
            pairs = list(combinations(range(len(sel)), 2))
            same = [sim[i, j] for i, j in pairs if sel[i]["stratum"] == sel[j]["stratum"]]
            diff = [sim[i, j] for i, j in pairs if sel[i]["stratum"] != sel[j]["stratum"]]
            out.setdefault(cond, {})[q] = {"mean_all": float(np.mean([sim[i, j] for i, j in pairs])) if pairs else None,
                                           "mean_same_stratum": float(np.mean(same)) if same else None,
                                           "mean_diff_stratum": float(np.mean(diff)) if diff else None}
    return out
