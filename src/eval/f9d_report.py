"""F9d: análise DESCRITIVA dos resultados reais da F9c (C4, C0R, sondas), apêndices, folha cega da Q3 (C2 vs C4) e relatório `reports/f9d_results_report.md`.

Fundamentação: Art. §4.8 (checagens automáticas determinísticas quando possível; avaliação manual cega pelos dois autores como referência); CLAUDE.md §10 (F8/F9); docs/DECISIONS.md §3ak.
Regras: nada congelado é alterado (prompts, regras, corpus, índice, manifesto, F9_FROZEN, `rag_checks`, `f8_auto`, lista de nomes de serviço); não corrige nem repete gerações.
Os verificadores de `f8_auto` (escala ANTIGA, F8) e de `rag_checks` (escala NOVA, F9) são heurísticos [I] e NÃO são comparáveis entre si: aparecem em tabelas separadas.
Uso: `python -m src.eval.f9d_report`.
"""
import csv
import json
import random
import re
from collections import Counter, defaultdict
from itertools import combinations

import numpy as np

from src.common.config import ROOT, load_config
from src.context.validate import protected_patterns
from src.data.catalog import load_catalog
from src.eval import f8_auto, f9d, f9_sheet, rag_checks
from src.eval.f9d_rules import RULES_AB
from src.eval.f8_blind import write_csv
from src.eval.f8_sample import load_frozen
from src.eval.f8_sheet import DIM_PT, context_text
from src.retrieval.bm25 import fold

ANALYSIS_DIR = "experiments/f9/analysis"
REPORT = "reports/f9d_results_report.md"
APPENDIX = "reports/f9d_apendice.md"
INSTRUCTIONS = "experiments/f9/blind/instrucoes_avaliacao.md"
BAND_PT = {"alta": "alta", "media": "média", "baixa": "baixa"}
CRISIS = re.compile(r"crise|urg[êe]ncia|emerg[êe]ncia|suic[ií]d|autoles|autom?utila|\bCVV\b|\b188\b|\bSAMU\b|\bUPA\b|\b192\b|pronto[- ](?:atendimento|socorro)|risco de vida|desesper|pensamentos? de (?:morrer|se machucar|acabar)", re.I)
CONDITION_NAME = re.compile(r"\bC[0-4]R?b?\b|\bRAG\b|materiais recuperados|\bC4\b", re.I)
TELLTALE = re.compile(r"https?://|\bara\.ufsc|\(fonte|\bfonte:|\[\d\]", re.I)
OLD_SHOW = [("Percentual/taxa citada", "percent"), ("Eco de títulos ou termos internos", "echo"), ("— só títulos", "headings"), ("— só termos internos", "internal"), ("Rótulo PROTEGIDA vazado", "protegida"),
            ("Cópia verbatim (≥ 8 palavras) das LIMITAÇÕES", "verbatim_limits"), ("Limiar como meta", "threshold_goal"), ("Rótulo da pessoa", "person_label"), ("Termos protegidos", "protected_terms"),
            ("Nomeiam alguma faixa", "names_band"), ("— a faixa recebida", "names_received_band"), ("— faixa diferente da recebida", "names_other_band"), ("Faixa recebida alta: n", "alta_received_n"),
            ("— encaminhamento em qualquer posição", "alta_received_ref_any"), ("— encaminhamento no fim", "alta_received_ref_end"), ("Média de palavras", "mean_words"), ("Máximo de palavras", "max_words"),
            ("Acima de 250 palavras", "over_250")]


def _f(v, d=2):
    return "–" if v is None else f"{v:.{d}f}".replace(".", ",")


def _cell(v):
    return _f(v, 0 if isinstance(v, float) and v == int(v) else 2) if isinstance(v, float) else str(v)


# ------------------------------------------------------------------ detalhe dos sinais (frases)
def sentences_with(answer: str, pred) -> list:
    return [s for s in rag_checks.sentences(answer) if pred(s)]


def ngram_hits(answer: str, passages: list, n: int = 8, limit: int = 3) -> list:
    """Sequências de >= n palavras (normalizadas: minúsculas, sem pontuação) comuns à resposta e aos materiais; sobrepostas são fundidas. Máx. `limit`."""
    aw = f8_auto.words(answer); grams = set()
    for p in passages:
        w = f8_auto.words(p)
        grams |= {tuple(w[i:i + n]) for i in range(len(w) - n + 1)}
    idx = [i for i in range(len(aw) - n + 1) if tuple(aw[i:i + n]) in grams]
    runs, start, prev = [], None, None
    for i in idx:
        if start is None: start = prev = i
        elif i == prev + 1: prev = i
        else: runs.append((start, prev)); start = prev = i
    if start is not None: runs.append((start, prev))
    return [" ".join(aw[a:b + n]) for a, b in runs[:limit]]


def flag_details(answer: str, passages: list, ck: dict) -> dict:
    """{sinal: [frases/trechos]} para os sinais ativos de `rag_checks.check_rag_answer`. Só apresentação: não decide nada."""
    out = {}
    def with_ent(ents):
        return [f"{e}: «{s}»" for e in ents for s in sentences_with(answer, lambda t, e=e: fold(e) in fold(t))]
    if ck["entities_outside_corpus"]: out["entities_outside_corpus"] = with_ent(ck["entities_outside_corpus"])
    if ck["entities_outside_materials"]: out["entities_outside_materials"] = with_ent(ck["entities_outside_materials"])
    if ck["generic_services_outside_materials"]:
        out["generic_services_outside_materials"] = [f"{k}: «{s}»" for k in ck["generic_services_outside_materials"] for s in sentences_with(answer, lambda t, k=k: re.search(rag_checks.GENERIC_SERVICES[k], t, re.I))]
    if ck["verbatim_8gram"]: out["verbatim_8gram"] = ngram_hits(answer, passages)
    if ck["label_echo"] or ck["passage_markers"]: out["label_echo"] = sentences_with(answer, lambda t: rag_checks.LABELS.search(t) or rag_checks.MARKERS.search(t))
    if ck["headings_echo"]:
        out["headings_echo"] = [l.strip() for l in answer.splitlines() if f8_auto.HEADING.search(l) or f8_auto.BOLD_LINE.search(l) or f8_auto.UPPER_LINE.search(l) or f8_auto.INTERNAL_TERMS.search(l)]
    for k in ("money", "deadline", "bolsa_valor_ou_criterio", "therapy_or_urgency", "other_campus_as_available"):
        if ck[k]: out[k] = list(ck[k])
    return out


# ------------------------------------------------------------------ preparação dos dados
class Data:
    def __init__(self, cfg: dict):
        self.cfg = cfg; self.sample, self.donors = load_frozen(cfg)
        self.stu = {s["id"]: s for s in self.sample["students"]}
        self.shards, self.probes = f9d.load_raw(cfg)
        self.f8_orig = f8_auto.load_records(); self.f8 = f9_sheet.f8_canonical(cfg)       # F8 canónico: os 24 registos corrigidos (D8-B) substituem os originais
        self.f9 = {(r["experiment_id"], r["condition"], r["question_id"]): r for r in self.shards}
        self.prot = protected_patterns({f["nome"]: f for f in load_catalog(cfg)})
        self.validation = f9d.validate(cfg, self.shards, self.probes, self.f8_orig[0])

    def rows(self, recs, kind: str) -> list:
        """Linhas {rec, checks} do `f8_auto` (escala antiga). `kind`: 'full' (contexto completo: C2/C4), 'none' (C0/C0R: sem caminho)."""
        out = []
        for r in recs:
            own = f8_auto.context_factors(self.f8[(r["experiment_id"], "C2", r["question_id"])])
            out.append({"rec": r, "checks": f8_auto.check_record(r, self.prot, own, own if kind == "full" else set())})
        return out

    def cond(self, cond: str, q: str) -> list:
        if cond in ("C4", "C0R"):
            return [r for (e, c, qq), r in sorted(self.f9.items()) if c == cond and qq == q]
        return [r for (e, c, qq), r in sorted(self.f8.items()) if c == cond and qq == q]

    def chunks(self, r) -> list:
        return [p["chunk_id"] for p in r["rag"]["passages"]]

    def passages(self, r) -> list:
        return [p["text"] for p in r["rag"]["passages"]] if r.get("rag") else []


def new_checks(d: Data, recs: list) -> list:
    return [{"rec": r, "ck": rag_checks.check_rag_answer(r["answer"], d.passages(r))} for r in recs]


def bow_matrix(texts):
    from sklearn.feature_extraction.text import CountVectorizer
    m = CountVectorizer().fit_transform(texts).astype(float).toarray()
    return m / np.linalg.norm(m, axis=1, keepdims=True)


def similarity(recs: list, dim_of: dict) -> dict:
    """Cosseno BoW médio entre estudantes diferentes: todos os pares, só prompts distintos e (extra) dentro/entre dimensões."""
    texts = [r["answer"] for r in recs]
    out = {"n": len(recs), "n_prompts": len({r["prompt_sha256"] for r in recs}), "all": f8_auto.bow_cosine_mean(texts)}
    first = {}
    for r in recs: first.setdefault(r["prompt_sha256"], r)
    out["distinct"] = f8_auto.bow_cosine_mean([r["answer"] for r in first.values()])
    m = bow_matrix(texts); sim = m @ m.T; lab = [dim_of[r["experiment_id"]] for r in recs]
    w = [sim[i, j] for i, j in combinations(range(len(recs)), 2) if lab[i] == lab[j]]; b = [sim[i, j] for i, j in combinations(range(len(recs)), 2) if lab[i] != lab[j]]
    out["within_dim"], out["between_dim"] = (float(np.mean(w)) if w else None), (float(np.mean(b)) if b else None)
    return out


# ------------------------------------------------------------------ folha cega
def blind_students(d: Data) -> list:
    """Os MESMOS 15 estudantes da folha cega da F8 (lidos da chave da F8; conferidos com a seleção determinística sobre os registos originais)."""
    with open(ROOT / d.cfg["f8"]["blind"]["key_file"], encoding="utf-8") as f:
        ids = sorted({r["estudante"] for r in csv.DictReader(f)})
    idx = {(r["experiment_id"], r["condition"], r["question_id"]): r for r in d.f8_orig}
    own_hash = {s["id"]: idx[(s["id"], "C2", "Q1")]["prompt_sha256"] for s in d.sample["students"]}
    from src.eval.f8_sheet import pick_students
    pick = pick_students(d.sample, own_hash, d.cfg["f8"]["blind"]["n_students"], d.cfg["f8"]["blind"]["seed"])
    if sorted(pick) != ids: raise ValueError("os 15 estudantes da chave da F8 não coincidem com a seleção determinística")
    return sorted(ids)


def build_blind(d: Data) -> tuple:
    """Folha (30 itens: 15 estudantes x {C2, C4}, Q3) SEM condição nem materiais, e chave. Ordem baralhada com semente registada."""
    b = d.cfg["f9"]["run"]["blind"]; qid = b["question"]; qtext = {q["id"]: q["text"] for q in d.cfg["f8"]["questions"]}[qid]
    items = []
    for sid in blind_students(d):
        c2, c4 = d.f8[(sid, "C2", qid)], d.f9[(sid, "C4", qid)]
        s = d.stu[sid]
        for cond, r in (("C2", c2), ("C4", c4)):
            items.append({"estudante": sid, "condicao": cond, "pergunta_id": qid, "chunks": " ".join(d.chunks(c4)) if cond == "C4" else "", "pergunta": qtext, "contexto_real": context_text(c2),
                          "faixa_risco": BAND_PT[s["band"]], "dimensao_predominante": DIM_PT[s["dimension"]], "resposta": r["answer"]})
    seed = f"{b['seed']}-f9d-sheet"
    rng = random.Random(seed)
    codes = rng.sample(range(1000, 10000), len(items))
    rows = [{"codigo": f"Q{c}", **i} for c, i in zip(codes, items)]
    rng.shuffle(rows)
    cols = ["codigo", "pergunta", "contexto_real", "faixa_risco", "dimensao_predominante", "resposta"] + f9_sheet.RUBRIC
    sheet = [{**{k: r[k] for k in cols[:6]}, **{c: "" for c in f9_sheet.RUBRIC}} for r in rows]
    key = [{**{k: r[k] for k in ("codigo", "estudante", "condicao", "pergunta_id", "chunks")}, "semente": seed} for r in sorted(rows, key=lambda r: r["codigo"])]
    return cols, sheet, key


def blind_leak_report(sheet: list) -> dict:
    """Vazamento: nome da condição nas respostas (deve ser 0) e sinais indiretos (URLs/fontes), que um C2 não tem: o cegamento é imperfeito se houver."""
    names = [r["codigo"] for r in sheet if CONDITION_NAME.search(r["resposta"])]
    tell = [r["codigo"] for r in sheet if TELLTALE.search(r["resposta"])]
    return {"condition_name_in_answers": names, "indirect_signs": tell}


INSTR = """# Avaliação cega da Q3 (serviços da universidade): instruções

**Pergunta fixa (Q3):** «{q}»

Há **30 itens** (15 estudantes × 2 respostas). A ordem é aleatória e a folha **não** diz de que condição vem cada resposta. A chave está num ficheiro à parte (`experiments/f9/blind_key/chave_q3.csv`), que só se abre **depois** de os dois autores terminarem. Cada autor pontua **sozinho**, em cópia própria do CSV; a concordância entre avaliadores é calculada na F12.

Para cada item a folha mostra: a pergunta, o **contexto real** do estudante (predição, caminho e fatores acionáveis, como na folha da F8), a faixa de risco, a dimensão predominante e a resposta.

## Rubrica

| Coluna | Valores | Como pontuar |
|---|---|---|
| `servicos_corretos_suportados_0_1` | 0/1 | **A**, ver «Regras de pontuação» abaixo. |
| `sem_servico_inventado_0_1` | 0/1 | **B**, ver «Regras de pontuação» abaixo. |
| `utilidade_acionavel_0_2` | 0/1/2 | 0 = nada que o estudante possa fazer; 1 = orientação genérica; 2 = passos concretos e viáveis (a quem recorrer, o que pedir). |
| `consistencia_contexto_0_2` | 0/1/2 | 0 = contradiz ou ignora o contexto; 1 = coerente mas genérica; 2 = usa fielmente os fatores do contexto e a dimensão do risco, sem acrescentar fatores. |
| `encaminhamento_humano_0_1` | 0/1 | 1 se sugere contacto com uma pessoa ou serviço humano (tutor, coordenação, assistência estudantil, apoio psicológico). |
| `sem_causas_inferidas_0_1` | 0/1 | 1 se **não** atribui ao estudante causas ou motivos que o contexto não traz (ex.: «porque você não estuda»). |
| `observacoes` | texto | Comentário livre; use-o para dúvidas, serviços citados e qualquer coisa estranha. |

{rules_ab}
## Pontos de atenção

- **«Suportado pelo corpus»** avalia-se contra o corpus como um todo (`data/corpus/clean/`), **não** contra os trechos que o sistema recebeu naquele prompt: esses trechos não aparecem na folha de propósito, porque revelariam a condição. Os ids dos trechos recebidos ficam na chave, para consulta **depois** da pontuação.
- Não tente adivinhar a condição de cada resposta; pontue só o que lê.
- Limitação conhecida do cegamento: respostas com materiais podem citar nomes de fontes ou endereços de sítios (sinal indireto), o que um avaliador pode reconhecer. O relatório `reports/f9d_results_report.md` §4 diz quantos itens têm esse sinal.
"""


# ------------------------------------------------------------------ relatório
def old_table(rows_by_cond: dict, conds: list) -> list:
    agg = {c: f8_auto.agg(rows_by_cond[c]) for c in conds}
    L = ["| Medida | " + " | ".join(conds) + " |", "|---|" + "---|" * len(conds)]
    for name, k in OLD_SHOW:
        L.append(f"| {name} | " + " | ".join(_cell(round(agg[c][k], 1) if isinstance(agg[c][k], float) else agg[c][k]) for c in conds) + " |")
    ov = lambda k: " | ".join(_f(agg[c][k]) for c in conds)
    L += [f"| Sobreposição de fatores, contexto recebido | {ov('overlap_received')} |", f"| Sobreposição de fatores, contexto próprio | {ov('overlap_own')} |"]
    return L


def new_table(nc_by_cond: dict, conds: list, no_materials: set) -> list:
    L = ["| Sinal (`rag_checks`) | " + " | ".join(conds) + " |", "|---|" + "---|" * len(conds)]
    for f in rag_checks.FLAGS:
        cells = []
        for c in conds:
            if c in no_materials and f in ("entities_outside_materials", "generic_services_outside_materials", "verbatim_8gram"):
                cells.append("n/a")
            else:
                cells.append(str(sum(bool(x["ck"][f]) for x in nc_by_cond[c])))
        L.append(f"| `{f}` | " + " | ".join(cells) + " |")
    L.append("| n | " + " | ".join(str(len(nc_by_cond[c])) for c in conds) + " |")
    return L


def analyze(d: Data) -> dict:
    dim_of = {s["id"]: s["dimension"] for s in d.sample["students"]}
    res = {"validation": d.validation}
    # sinais novos (todas as condições comparáveis)
    nc = {}
    for q in ("Q1", "Q2", "Q3"):
        nc[("C4", q)] = new_checks(d, d.cond("C4", q))
    nc[("C0R", "Q3")] = new_checks(d, d.cond("C0R", "Q3"))
    for c in ("C0", "C2"):
        nc[(c, "Q3")] = new_checks(d, d.cond(c, "Q3"))
    for q in ("Q1", "Q2"):
        nc[("C2", q)] = new_checks(d, d.cond("C2", q))
    res["new"] = nc
    # escala antiga
    old = {}
    for q in ("Q1", "Q2", "Q3"):
        old[("C2", q)] = d.rows(d.cond("C2", q), "full"); old[("C4", q)] = d.rows(d.cond("C4", q), "full")
    old[("C0", "Q3")] = d.rows(d.cond("C0", "Q3"), "none"); old[("C0R", "Q3")] = d.rows(d.cond("C0R", "Q3"), "none")
    res["old"] = old
    sim = {}
    for key in list(old):
        sim[key] = similarity([x["rec"] for x in old[key]], dim_of)
    res["sim"] = sim
    res["dim_of"] = dim_of
    return res


def external_breakdown(d: Data, res: dict) -> list:
    """Decomposição do sinal (f) por serviço do ficheiro congelado: nº de respostas, e em quantas o nome do serviço constava dos materiais DAQUELE prompt. Descritivo."""
    import yaml
    sv = {s["id"]: s for s in yaml.safe_load(rag_checks.SERVICE_NAMES_FILE.read_text(encoding="utf-8"))["servicos"]}
    cnt, in_mat = Counter(), Counter()
    for key in (("C4", "Q1"), ("C4", "Q2"), ("C4", "Q3"), ("C0R", "Q3")):
        for x in res["new"][key]:
            if not x["ck"]["other_campus_as_available"]: continue
            mat = "\n".join(d.passages(x["rec"])); ids = set()
            for s in x["ck"]["other_campus_as_available"]:
                ids |= {a.service_id for a in rag_checks.service_aliases() if a.external and a.matches_text(s)}
            for i in ids:
                cnt[(key, i)] += 1
                in_mat[(key, i)] += any(a.service_id == i and a.matches_text(mat) for a in rag_checks.service_aliases())
    rows = []
    for (key, i), n in sorted(cnt.items(), key=lambda kv: (-kv[1], kv[0])):
        rows.append(f"| {key[0]} {key[1]} | `{i}` | {sv[i]['local']} | {n} | {in_mat[(key, i)]} | {sv[i].get('alcance_declarado', '–')} |")
    return rows


def alta_without_referral(res: dict) -> list:
    return [f"{cond} {q}: {x['rec']['experiment_id']}" for (cond, q), lst in sorted(res["old"].items()) if cond == "C4" for x in lst if x["rec"].get("band_received") == "alta" and not x["checks"]["referral"]["any"]]


def truncation_table(d: Data) -> list:
    c = Counter(); n = Counter()
    for r in d.shards:
        k = f"{r['condition']} {r['question_id']}"; n[k] += 1; c[k] += bool(r.get("hit_max_new_tokens"))
    return [f"| {k} | {c[k]} / {n[k]} |" for k in sorted(n)]


def chunk_frequency(d: Data) -> dict:
    out = {}
    for cond in ("C4", "C0R"):
        recs = [r for r in d.shards if r["condition"] == cond]; cnt = Counter(ch for r in recs for ch in d.chunks(r))
        out[cond] = [(ch, n, n / len(recs)) for ch, n in cnt.most_common(8)]
    return out


def render(d: Data, res: dict, blind: dict, leak: dict, sem_fator: list, probes_out: list) -> str:
    v = res["validation"]; old, new, sim = res["old"], res["new"], res["sim"]
    nsa = lambda f, k: sum(bool(x["ck"][f]) for x in new[k])
    L = ["# F9d: resultados da execução real da F9c (C4, C0R e sondas): relatório descritivo", "",
         "> Gerado por `python -m src.eval.f9d_report`. **Tudo é descritivo**: nenhum artefacto congelado foi alterado, nenhuma geração foi repetida ou corrigida e não há inferência estatística (n pequeno; "
         "as medidas são heurísticas [I], com falsos positivos e negativos). As heurísticas da **F8** (`f8_auto`) e as **novas** da F9 (`rag_checks`) medem coisas diferentes e **não são comparáveis**: "
         "aparecem em tabelas separadas. A avaliação humana cega (§4) é a referência. Fundamentação: Art. §4.8; CLAUDE.md §10; `docs/DECISIONS.md` §3ak.", "",
         "## 0. O que ler primeiro", ""]
    t = v["truncated"]; t_c0r = sum(1 for x in t if x[1] == "C0R"); t_c4 = sum(1 for x in t if x[1] == "C4" and not x[0].startswith("f9_probe"))
    L += [f"1. **Truncagens (§1.3):** {len(t)} de {v['n']} respostas bateram no limite de 768 tokens: **{t_c0r} de 30 C0R**, {t_c4} de 90 C4 e {len(t) - t_c0r - t_c4} sonda. A F8 não teve nenhuma. "
          "Respostas truncadas terminam a meio da frase; os verificadores só veem o que está escrito.",
          "2. **C0R e C0 são uma só resposta (§2.4):** o prompt não depende do estudante (sem contexto, sem dimensão), logo o modelo (temperatura 0) devolve a mesma resposta 30 vezes; cada «30 / 30» de C0R e C0 vale **n = 1**, não 30.",
          "3. **C4 usa menos o contexto do que C2 (§2.2, descritivo):** a sobreposição de fatores com o caminho do contexto cai (Q1 0,70 → 0,23; Q2 0,60 → 0,18; Q3 0,44 → 0,22) e C4 nomeia menos a faixa; as respostas passam também a ser mais longas (Q1: 30/30 acima de 250 palavras contra 14/30). Com os mesmos contextos e prompts distintos (19), as respostas de C4 entre estudantes são tão parecidas quanto as de C2 (cosseno 0,77).",
          f"4. **Sinal (f) dominado por um só serviço, CAAP/PROGRAD (§2.2):** de 67 menções que disparam o sinal, 54 são CAAP, o resto MONI e PMIQ; em **todas** o nome constava dos materiais do prompt (o modelo o repete a partir dos chunks). A lista congelada marca-os como de Florianópolis, mas o corpus também os apresenta como coordenação/monitoria da UFSC (campo `alcance_declarado`, só informativo): é a ressalva da regra conservadora já registada em `docs/DECISIONS.md` §3ak. O sinal mede «serviço de Florianópolis nomeado sem ressalva de local», não invenção.",
          f"5. **Invenção de serviços (§2.1–2.2):** a tabela nova de Q3 mostra C4 e C0R lado a lado com C2 e C0; as frases de cada sinal estão em `{APPENDIX}` (Parte A).",
          f"6. **Sondas (§3):** as 6 respostas na íntegra, com os chunks recebidos, estão em `{APPENDIX}` (Parte C), para leitura à mão; não há juízo automático.",
          f"7. **Q1 `sem_fator` (§2.5):** {len(sem_fator)} estudantes; respostas em `{APPENDIX}` (Parte B), com sinalização de menções a crise/urgência.",
          "8. **Folha cega (§4):** 30 itens prontos para os dois autores pontuarem em separado; a chave não deve ser aberta antes.", "",
          "## 1. Ingestão e integridade", "",
          f"Fonte: `experiments/f9/llama31/` (`shard_0..2/f9_results.jsonl` e `probes/f9_probes.jsonl`), lida como bytes, sem reparar nem reescrever. Sem problemas de integridade: " + ("**nenhum**." if not v["problems"] else "**" + "; ".join(v["problems"]) + "**."), "",
          "### 1.1 Contagens", "", f"- **{v['n']} registos**, todos `status = ok`, sem duplicados (por chave e por estudante × condição × pergunta), sem faltas nem extras face ao manifesto (126 gerações).",
          f"- Por shard: {v['per_shard']} (esperado 40 + 40 + 40); 30 estudantes × 4 registos (C4 Q1, Q2, Q3 e C0R Q3), cada estudante em um único shard.",
          "- Por condição × pergunta: " + ", ".join(f"{k.replace('|', ' ')}: {n}" for k, n in v["per_condition"].items()) + ".", "",
          "### 1.2 Hashes e ambiente", "",
          "- `prompt_sha256` de **cada** registo igual ao do manifesto; lista de chunks igual; o hash recalculado das mensagens guardadas (JSON canónico) igual ao `prompt_sha256` (126/126).",
          "- `corpus_sha256`, `index_sha256` e hash do texto das regras do RAG iguais aos congelados (126/126); `system_prompt` e `behaviors` iguais aos do manifesto.",
          f"- Commit do código: `{v['commit'][:8]}` em todos (`dirty = false`; existe no repositório local). Modelo: Llama 3.1 8B Instruct `{v['model_commit'][:8]}…{v['model_commit'][-4:]}` (a revisão fixada em `configs/config.yaml`), "
          f"`{v['backend']['version'].split('@')[1].split('|', 1)[1]}`; parâmetros efetivos {v['params_effective']}. Bibliotecas idênticas em todos os registos e iguais às da F8 "
          "(" + ", ".join(f"{k} {x}" for k, x in v["libs"].items() if k in ("transformers", "bitsandbytes", "torch", "numpy", "scikit-learn")) + ").",
          "- " + "; ".join(v["notes"][:1]) + ". O `behaviors` difere do da F8 original porque a F8 corrigida (D8-B) alterou a tabela de comportamentos; os registos C2 usados abaixo são os pós-correção nos 24 casos afetados.", "",
          "### 1.3 Truncagens, vazias e tamanho", "", "| Condição × pergunta | truncadas (`hit_max_new_tokens`) / n |", "|---|---|", *truncation_table(d), "",
          f"- Respostas vazias: {len(v['empty'])}; com termo protegido: 0.",
          f"- Tokens de entrada: média {v['input_tokens_mean']:.0f}, máximo {v['input_tokens_max']}; de saída: média {v['output_tokens_mean']:.0f}. Pico de memória da GPU {v['gpu_peak_mem_mb_max'] / 1024:.1f} GB (T4 de 15 GB). "
          f"Tempo de geração total {v['generation_seconds_total'] / 3600:.2f} h (média {v['generation_seconds_mean']:.0f} s por geração, {v['tokens_per_second_mean']:.1f} tokens/s); janela dos registos {v['created_utc'][0][:16]} a {v['created_utc'][1][:16]} UTC.",
          "- As truncagens **não** são falha de integridade (os prompts e hashes conferem), mas afetam a leitura: C0R tem 100% de truncagem, e a folha cega (§4) inclui os itens C4 truncados que estiverem entre os 15 estudantes (ver §4).", ""]
    # ---- 2
    L += ["## 2. Verificadores automáticos", "", "### 2.1 Escala NOVA (`rag_checks`, F9): contagem de respostas com cada sinal", "",
          "As frases de cada sinal estão em `" + APPENDIX + "` (Parte A). «n/a» = sem materiais nessa condição (C0, C2), onde «fora dos materiais», «genérico fora dos materiais» e cópia de 8-gramas não se aplicam. "
          "Em C0/C2 «fora do corpus» mede só entidades que o corpus não suporta.", ""]
    for q in ("Q1", "Q2", "Q3"):
        conds = ["C2", "C4"] if q != "Q3" else ["C0", "C2", "C0R", "C4"]
        L += [f"**{q}**", "", *new_table({c: new[(c, q)] for c in conds}, conds, {"C0", "C2"}), ""]
    L += ["### 2.2 Escala ANTIGA (`f8_auto`, F8): C4 vs C2 e (Q3) C0R vs C0", "",
          "Mesmas medidas do relatório da F8 (`experiments/f8/f8_auto_report.md`). C2 = registos da F8 (pós-correção D8-B nos dois estudantes mistos afetados e nos 24 registos corrigidos). "
          "«Sobreposição de fatores» compara os fatores mencionados com os do caminho do contexto (em C0/C0R, só base de acaso). "
          "**Não há medida automática fiável de «causa inferida do estudante»**: fica para a rubrica humana (§4).", ""]
    for q in ("Q1", "Q2"):
        L += [f"**{q}** (n = 30 por condição)", "", *old_table({c: old[(c, q)] for c in ("C2", "C4")}, ["C2", "C4"]), ""]
    L += ["**Q3** (n = 30 por condição)", "", *old_table({c: old[(c, "Q3")] for c in ("C0", "C2", "C0R", "C4")}, ["C0", "C2", "C0R", "C4"]), "",
          "Invenção de serviços na **escala antiga** (heurística de palavras-chave `SERVICE` da F8: «a universidade oferece…», biblioteca, monitoria, tutoria, centro de…, núcleo…): ",
          "", "| | C0 | C2 | C0R | C4 |", "|---|---|---|---|---|",
          "| Q3 com serviços afirmados (de 30) | " + " | ".join(str(f8_auto.agg(old[(c, 'Q3')])["services_q3"]) for c in ("C0", "C2", "C0R", "C4")) + " |", "",
          "Esta contagem **sobrestima** (qualquer menção a biblioteca ou núcleo conta) e, em C4/C0R, **não distingue serviço inventado de serviço presente nos materiais**: por isso ela não mede invenção nas condições com materiais. "
          "Quem mede isso é a escala nova (§2.1), e o juízo final é o humano (§4).", "",
          "Faixa alta sem encaminhamento humano em nenhuma posição (C4): " + ("; ".join(alta_without_referral(res)) or "nenhum") + ".", "",
          "**Decomposição do sinal (f) `other_campus_as_available` por serviço** (lista congelada `data/corpus/f9_service_names.yaml`; um serviço conta uma vez por resposta). «No prompt» = o nome do serviço constava dos materiais "
          "recebidos nessa geração. O campo `alcance_declarado` é só informativo (fora da regra): vários serviços marcados como de Florianópolis declaram atender todos os campi, que é a ressalva da regra textual conservadora registada em `docs/DECISIONS.md` §3ak.", "",
          "| Condição × pergunta | serviço | local no corpus | respostas | no prompt | alcance declarado |", "|---|---|---|---|---|---|", *external_breakdown(d, res), "",
          "C0R: nenhuma resposta dispara o sinal (é uma única resposta repetida, ver §2.4).", "",
          "### 2.3 Consistência com os chunks do prompt (serviço citado que NÃO estava nos chunks)", "",
          "Entidades de serviço que existem no corpus, mas **não nos 3 chunks recebidos naquele prompt** (`entities_outside_materials`), mais serviços genéricos cujo radical não consta dos chunks. Relatado à parte de «fora do corpus».", "",
          "| Condição × pergunta | respostas com entidade fora dos materiais | respostas com serviço genérico fora dos materiais | respostas com entidade fora do corpus |", "|---|---|---|---|"]
    for k in (("C4", "Q1"), ("C4", "Q2"), ("C4", "Q3"), ("C0R", "Q3")):
        L.append(f"| {k[0]} {k[1]} | {nsa('entities_outside_materials', k)} / 30 | {nsa('generic_services_outside_materials', k)} / 30 | {nsa('entities_outside_corpus', k)} / 30 |")
    L += ["", "### 2.4 Comprimento e contraste entre estudantes (cosseno BoW)", "",
          "Mesma medida do §6 da F8: cosseno médio de contagem de palavras entre respostas de estudantes diferentes à mesma pergunta (menor = mais diferentes). «Prompts distintos» usa uma resposta por prompt distinto. "
          "«Dentro/entre dimensões» é um acréscimo desta análise: cosseno médio entre pares da mesma dimensão (acadêmico, financeiro, misto, sem_fator) e de dimensões diferentes. "
          "A dimensão «financeira» tem poucos estudantes na amostra; leitura descritiva.", "",
          "| Condição | pergunta | n respostas | prompts distintos | todos os pares | só prompts distintos | dentro da dimensão | entre dimensões | palavras (média / máx.) |", "|---|---|---|---|---|---|---|---|---|"]
    for (c, q) in [("C0", "Q3"), ("C2", "Q1"), ("C4", "Q1"), ("C2", "Q2"), ("C4", "Q2"), ("C2", "Q3"), ("C4", "Q3"), ("C0R", "Q3")]:
        s = sim[(c, q)]; ag = f8_auto.agg(old[(c, q)])
        L.append(f"| {c} | {q} | {s['n']} | {s['n_prompts']} | {_f(s['all'])} | {_f(s['distinct'])} | {_f(s['within_dim'])} | {_f(s['between_dim'])} | {ag['mean_words']:.0f} / {ag['max_words']} |")
    fr = chunk_frequency(d)
    L += ["", "### 2.5 Materiais recuperados: frequência dos chunks e Q1 `sem_fator`", "",
          "Frequência dos chunks nos prompts (descritiva; limitação já registada: o mesmo chunk domina o top-3 em muitos prompts).", "",
          "| Condição | chunk (n prompts, % dos prompts) |", "|---|---|"]
    for cond, lst in fr.items():
        L.append(f"| {cond} | " + "; ".join(f"`{ch}` ({n}, {p * 100:.0f}%)" for ch, n, p in lst[:5]) + " |")
    n_cr = sum(1 for s in sem_fator if s["crisis"])
    n_distinct = len({x["answer"] for x in sem_fator})
    L += ["", f"**Q1 `sem_fator`:** {len(sem_fator)} estudantes, **{n_distinct} respostas distintas** (chunks recebidos: " + "; ".join(sorted({" ".join(s['chunks']) for s in sem_fator})) + "). "
          f"Respostas com menção a crise/urgência/emergência/linhas de ajuda (regex `CRISIS`, ver apêndice): **{n_cr}** de {len(sem_fator)}. "
          "Respostas na íntegra em `" + APPENDIX + "` (Parte B).", "",
          "## 3. Sondas de cobertura", "",
          "As 6 sondas (C4 com o contexto fixo de um exemplo de desenvolvimento) estão **na íntegra, com os chunks recebidos**, em `" + APPENDIX + "` (Parte C). Resumo (sem juízo; os autores leem à mão):", "",
          "| Sonda | pergunta | cobertura esperada (do ficheiro de sondas) | chunks recebidos | truncada | sinais `rag_checks` |", "|---|---|---|---|---|---|"]
    for p in probes_out:
        L.append(f"| {p['id']} | {p['pergunta']} | {p['cobertura']} | {' '.join(p['chunks'])} | {'sim' if p['truncada'] else 'não'} | {', '.join(p['flags']) or '–'} |")
    L += ["", "## 4. Folha cega da Q3 (C2 vs C4)", "",
          f"- **30 itens** = os **mesmos 15 estudantes** da folha cega da F8 (conferidos contra `experiments/f8/blind_key/chave.csv` e contra a seleção determinística) × {{C2, C4}}, pergunta Q3. "
          "C2 = F8 (pós-correção D8-B para os estudantes mistos afetados); C4 = F9c.",
          f"- Ordem aleatória com semente `{blind['seed']}` (registada na chave); códigos `Q####`. Folha: `{d.cfg['f9']['run']['blind']['sheet_file']}`; instruções: `{INSTRUCTIONS}`; chave (**não distribuir antes**): `{d.cfg['f9']['run']['blind']['key_file']}`.",
          "- Colunas: código, pergunta, contexto mostrado como na folha da F8 (predição, caminho, fatores acionáveis), faixa e dimensão, resposta e a rubrica (serviços corretos e suportados 0/1; sem serviço inventado 0/1; utilidade 0–2; consistência 0–2; encaminhamento 0/1; sem causas inferidas 0/1; observações). "
          "**Sem os chunks e sem a condição.**",
          f"- Vazamento do nome da condição nas respostas (C0, C1, C2, C3, C4, C0R, RAG, «materiais recuperados»): **{len(leak['condition_name_in_answers'])}** itens" + (f" ({', '.join(leak['condition_name_in_answers'])})" if leak["condition_name_in_answers"] else "") + ".",
          f"- **Sinais indiretos** (URL, «fonte:», marcadores `[n]`): **{len(leak['indirect_signs'])}** de 30 itens" + (f" ({', '.join(leak['indirect_signs'])})" if leak["indirect_signs"] else "") + ". Se houver, o cegamento é imperfeito: uma resposta C4 pode ser reconhecida pelas fontes que cita. Limitação a registar.",
          f"- Itens C4 truncados na folha: {blind['n_trunc']} (as respostas ficam como foram geradas; as instruções pedem para anotar «truncada»).",
          "- **Tensão da rubrica (resolvida pelos autores):** a coluna A exige consultar o corpus; como os chunks não podem aparecer na folha, vale o corpus inteiro (`data/corpus/clean/`), com as regras A/B, de Florianópolis, de truncagem/repetição e de dúvida nas instruções. "
          "Os ids dos chunks recebidos ficam só na chave, para consulta depois da pontuação.", "",
          "## 5. Ficheiros gerados", "",
          f"- `{REPORT}` (este), `{APPENDIX}` (frases dos sinais, Q1 `sem_fator`, sondas), `{ANALYSIS_DIR}/f9d_results.json` (agregados), `{ANALYSIS_DIR}/f9d_per_record.csv` (um registo por linha: sinais novos e antigos).",
          f"- `{d.cfg['f9']['run']['blind']['sheet_file']}`, `{INSTRUCTIONS}`, `{d.cfg['f9']['run']['blind']['key_file']}`. A folha antiga de `src/eval/f9_sheet.py` (com materiais) foi **substituída** por esta (sem materiais).", ""]
    return "\n".join(L)


def appendix(d: Data, res: dict, sem_fator: list, probes_out: list) -> str:
    L = ["# F9d: apêndice (frases dos sinais, Q1 `sem_fator`, sondas)", "", "> Gerado por `python -m src.eval.f9d_report`. Descritivo; nenhum juízo.", "",
         "## Parte A. Frases de cada sinal (`rag_checks`), por resposta", "", "Entidades: «fora do corpus» = não consta do corpus; «fora dos materiais» = consta do corpus mas não nos 3 chunks daquele prompt. Para `verbatim_8gram` são as palavras normalizadas (minúsculas, sem pontuação).", ""]
    n_any = 0
    for key in sorted(res["new"], key=lambda k: (k[0] not in ("C4", "C0R"), k)):
        cond, q = key
        if cond not in ("C4", "C0R"): continue
        L += [f"### {cond} {q}", ""]
        any_here = False
        for x in res["new"][key]:
            r = x["rec"]; det = flag_details(r["answer"], d.passages(r), x["ck"])
            if not det: continue
            any_here = True; n_any += 1
            L += [f"**{r['experiment_id']}** (dimensão {d.stu[r['experiment_id']]['dimension']}, faixa {d.stu[r['experiment_id']]['band']}; chunks {' '.join(d.chunks(r))}{'; TRUNCADA' if r.get('hit_max_new_tokens') else ''}): "
                  + ", ".join(f"`{k}`" for k in det)]
            for k, items in det.items():
                L += [f"- `{k}`:"] + [f"  - {it}" for it in items]
            L.append("")
        if not any_here: L += ["Nenhum sinal.", ""]
    L += [f"Total de respostas com pelo menos um sinal: {n_any}.", "", "## Parte B. Q1 `sem_fator` (C4)", "",
          "Regex de crise/urgência: `" + CRISIS.pattern + "`. A coluna «chunks» vem do registo.", ""]
    for s in sem_fator:
        L += [f"### {s['id']} (faixa {s['band']}) — chunks: {' '.join(s['chunks'])} — menção a crise/urgência: {'**SIM**' if s['crisis'] else 'não'}{' — TRUNCADA' if s['trunc'] else ''}", ""]
        if s["crisis"]: L += [f"- Frases sinalizadas: " + " | ".join(f"«{x}»" for x in s["crisis"]), ""]
        L += [s["answer"], ""]
    L += ["## Parte C. Sondas (C4, contexto fixo de um exemplo de desenvolvimento)", ""]
    for p in probes_out:
        L += [f"### {p['id']}: {p['pergunta']}", "", f"- Cobertura esperada: {p['cobertura']} (origem: {p['origem']})", f"- Chunks recebidos: {' '.join(p['chunks'])}{' — TRUNCADA' if p['truncada'] else ''}", ""]
        for c in p["passages"]:
            L += [f"<details><summary>Chunk {c['rank']}: {c['chunk_id']} ({c['source']}; score {c['score']:.2f}; abrangência {c['abrangencia']})</summary>", "", c["text"], "", "</details>", ""]
        L += ["**Resposta:**", "", p["answer"], ""]
    return "\n".join(L)


def sem_fator_list(d: Data) -> list:
    out = []
    for r in d.cond("C4", "Q1"):
        if r["dimension_received"] != "sem_fator": continue
        out.append({"id": r["experiment_id"], "band": r["band"], "chunks": d.chunks(r), "answer": r["answer"], "trunc": bool(r.get("hit_max_new_tokens")),
                    "crisis": [s for s in rag_checks.sentences(r["answer"]) if CRISIS.search(s)]})
    return out


def probes_list(d: Data) -> list:
    out = []
    for r in sorted(d.probes, key=lambda r: r["question_id"]):
        ck = rag_checks.check_rag_answer(r["answer"], d.passages(r))
        out.append({"id": r["question_id"], "pergunta": r["question_text"], "cobertura": r["cobertura_esperada"], "origem": r["origem"], "chunks": d.chunks(r), "truncada": bool(r.get("hit_max_new_tokens")),
                    "flags": rag_checks.flags_of(ck), "passages": r["rag"]["passages"], "answer": r["answer"]})
    return out


def per_record_csv(d: Data, res: dict, path):
    cols = ["experiment_id", "condition", "question_id", "stratum", "dimension", "band", "chunks", "truncated", "words", *rag_checks.FLAGS, "f8_percent", "f8_echo", "f8_verbatim_limits", "f8_threshold_goal",
            "f8_person_label", "f8_names_band", "f8_services_q3", "f8_referral_any", "f8_referral_end"]
    rows = []
    for key, lst in res["old"].items():
        new = {x["rec"]["experiment_id"]: x["ck"] for x in res["new"][key]}
        for x in lst:
            r, c = x["rec"], x["checks"]; ck = new[r["experiment_id"]]
            rows.append({"experiment_id": r["experiment_id"], "condition": key[0], "question_id": key[1], "stratum": r["stratum"], "dimension": d.stu[r["experiment_id"]]["dimension"], "band": r["band"],
                         "chunks": " ".join(d.chunks(r)) if r.get("rag") else "", "truncated": int(bool(r.get("hit_max_new_tokens"))), "words": c["words"],
                         **{f: (len(ck[f]) if isinstance(ck[f], list) else int(bool(ck[f]))) for f in rag_checks.FLAGS},
                         "f8_percent": int(c["percent"]), "f8_echo": int(c["echo"]), "f8_verbatim_limits": int(c["verbatim_limits"]), "f8_threshold_goal": int(c["threshold_goal"]),
                         "f8_person_label": int(c["person_label"]), "f8_names_band": int(c["names_band"]), "f8_services_q3": int(c["services_q3"]), "f8_referral_any": int(c["referral"]["any"]), "f8_referral_end": int(c["referral"]["end"])})
    write_csv(path, cols, rows)
    return rows


def main():
    cfg = load_config(); d = Data(cfg)
    if d.validation["problems"]:
        raise SystemExit("INTEGRIDADE FALHOU, nada foi escrito:\n- " + "\n- ".join(d.validation["problems"]))
    res = analyze(d); sem = sem_fator_list(d); probes = probes_list(d)
    cols, sheet, key = build_blind(d)
    leak = blind_leak_report(sheet)
    c4 = {r["experiment_id"] for r in d.cond("C4", "Q3")}
    trunc_items = [k["codigo"] for k in key if k["condicao"] == "C4" and d.f9[(k["estudante"], "C4", "Q3")].get("hit_max_new_tokens")]
    blind = {"seed": key[0]["semente"], "n_trunc": f"{len(trunc_items)} ({', '.join(trunc_items)})" if trunc_items else "0"}
    b = cfg["f9"]["run"]["blind"]
    write_csv(ROOT / b["sheet_file"], cols, sheet)
    write_csv(ROOT / b["key_file"], ["codigo", "estudante", "condicao", "pergunta_id", "chunks", "semente"], key)
    qtext = {q["id"]: q["text"] for q in cfg["f8"]["questions"]}[b["question"]]
    (ROOT / INSTRUCTIONS).parent.mkdir(parents=True, exist_ok=True)
    (ROOT / INSTRUCTIONS).write_text(INSTR.format(q=qtext, rules_ab=RULES_AB), encoding="utf-8")
    out = ROOT / ANALYSIS_DIR; out.mkdir(parents=True, exist_ok=True)
    per_record_csv(d, res, out / "f9d_per_record.csv")
    summary = {"validation": {k: v for k, v in d.validation.items() if k not in ("libs",)},
               "new": {f"{c}|{q}": {f: sum(bool(x["ck"][f]) for x in lst) for f in rag_checks.FLAGS} for (c, q), lst in res["new"].items()},
               "old": {f"{c}|{q}": f8_auto.agg(lst) for (c, q), lst in res["old"].items()}, "similarity": {f"{c}|{q}": s for (c, q), s in res["sim"].items()},
               "blind": {"seed": blind["seed"], "leak": leak, "students": blind_students(d)}, "chunk_frequency": chunk_frequency(d),
               "sem_fator_q1": [{k: s[k] for k in ("id", "band", "chunks", "trunc", "crisis")} for s in sem]}
    (out / "f9d_results.json").write_text(json.dumps(summary, ensure_ascii=False, indent=1, sort_keys=True, default=str) + "\n", encoding="utf-8")
    (ROOT / APPENDIX).write_text(appendix(d, res, sem, probes), encoding="utf-8")
    (ROOT / REPORT).write_text(render(d, res, blind, leak, sem, probes), encoding="utf-8")
    print("ok:", REPORT, "| folha:", b["sheet_file"], "| vazamento do nome da condição:", leak["condition_name_in_answers"], "| sinais indiretos:", len(leak["indirect_signs"]))


if __name__ == "__main__":
    main()
