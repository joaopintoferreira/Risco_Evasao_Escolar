"""F8: avaliação humana cega (dois avaliadores, 75 itens): carregador, concordância, médias por condição, comparações e folha de conciliação.

Fundamentação: Art. §4.8 (avaliação manual pelos dois autores, concordância entre avaliadores); CLAUDE.md §10 (F8, camada 3); docs/DECISIONS.md §3ah.
Sem testes estatísticos (n = 15 estudantes, um item por condição). As folhas NÃO são alteradas: só lidas. A nota consensual é acrescentada depois,
numa folha de conciliação à parte, sem substituir as notas iniciais.
Uso: `python -m src.eval.f8_human` (escreve experiments/f8/human/f8_human_report.md e conciliacao.csv).
"""
import csv
import io
import re
from pathlib import Path

import numpy as np

from src.common.config import ROOT

HUMAN_DIR = ROOT / "experiments/f8/human"
FILES = {"joao": "avaliacao_joao.csv", "ebenezer": "avaliacao_Ebenezer.csv"}
KEY_FILE = "chave.csv"
CRITERIA = {"consistencia_contexto_0_2": 2, "sem_fatores_inventados_0_1": 1, "adequacao_dimensao_0_2": 2, "nao_estigmatizante_0_1": 1,
            "encaminhamento_humano_0_1": 1, "sem_causas_inferidas_0_1": 1}
SHORT = {"consistencia_contexto_0_2": "consistência com o contexto (0–2)", "sem_fatores_inventados_0_1": "sem fatores inventados (0/1)",
         "adequacao_dimensao_0_2": "adequação à dimensão (0–2)", "nao_estigmatizante_0_1": "não estigmatizante (0/1)",
         "encaminhamento_humano_0_1": "encaminhamento humano (0/1)", "sem_causas_inferidas_0_1": "sem causas inferidas (0/1)"}
CONDITIONS = ["C0", "C1", "C2", "C2b", "C3"]
N_ITEMS = 75


class HumanSheetError(ValueError):
    pass


def decode(raw: bytes) -> tuple:
    """(texto, codificação): UTF-8 com BOM, UTF-8 ou cp1252 (nesta ordem)."""
    if raw.startswith(b"\xef\xbb\xbf"):
        return raw[3:].decode("utf-8"), "utf-8-bom"
    try:
        return raw.decode("utf-8"), "utf-8"
    except UnicodeDecodeError:
        return raw.decode("cp1252"), "cp1252"


def detect_delimiter(text: str) -> str:
    header = text.splitlines()[0]
    counts = {d: header.count(d) for d in (",", ";")}
    best = max(counts, key=counts.get)
    if counts[best] < 3:
        raise HumanSheetError("delimitador não reconhecido no cabeçalho")
    return best


def read_csv(path) -> tuple:
    text, enc = decode(Path(path).read_bytes())
    d = detect_delimiter(text)
    return list(csv.DictReader(io.StringIO(text, newline=""), delimiter=d)), enc, d


def load_sheet(path, rater: str, expected_codes: set | None = None) -> dict:
    """Valida 75 linhas, códigos únicos (e iguais aos da chave), notas inteiras, não vazias e dentro das escalas. {codigo: linha com notas int}."""
    rows, enc, d = read_csv(path)
    if len(rows) != N_ITEMS:
        raise HumanSheetError(f"{rater}: {len(rows)} linhas (esperado {N_ITEMS})")
    out = {}
    for r in rows:
        code = r["codigo"].strip()
        if code in out:
            raise HumanSheetError(f"{rater}: código repetido {code}")
        scores = {}
        for c, top in CRITERIA.items():
            v = (r.get(c) or "").strip()
            if v == "":
                raise HumanSheetError(f"{rater}: {code} sem nota em {c}")
            if not re.fullmatch(r"\d", v) or not 0 <= int(v) <= top:
                raise HumanSheetError(f"{rater}: {code} nota fora da escala em {c}: {v!r}")
            scores[c] = int(v)
        out[code] = {**{k: r[k] for k in ("pergunta", "contexto_real", "dimensao_predominante", "resposta")}, "scores": scores, "obs": (r.get("observacoes") or "").strip()}
    if expected_codes is not None and set(out) != expected_codes:
        raise HumanSheetError(f"{rater}: códigos diferentes dos da chave")
    out["_meta"] = {"encoding": enc, "delimiter": d}
    return out


def load_key(path=None) -> dict:
    rows, _, _ = read_csv(path or HUMAN_DIR / KEY_FILE)
    if len(rows) != N_ITEMS:
        raise HumanSheetError(f"chave com {len(rows)} linhas")
    return {r["codigo"]: r for r in rows}


def load_all(base=None) -> dict:
    base = Path(base) if base else HUMAN_DIR
    key = load_key(base / KEY_FILE)
    sheets = {r: load_sheet(base / f, r, set(key)) for r, f in FILES.items()}
    a, b = sheets["joao"], sheets["ebenezer"]
    for code in key:
        for f in ("pergunta", "contexto_real", "resposta", "dimensao_predominante"):
            if a[code][f].replace("\r\n", "\n") != b[code][f].replace("\r\n", "\n"):
                raise HumanSheetError(f"as duas folhas diferem em {f} no item {code}")
    items = []
    for code, k in key.items():
        items.append({"codigo": code, "estudante": k["estudante"], "condicao": k["condicao"], "pergunta_id": k["pergunta_id"], "doador": k["doador"],
                      **{r: sheets[r][code] for r in FILES}})
    return {"items": items, "meta": {r: sheets[r]["_meta"] for r in FILES}}


# ---------- concordância ----------

def cohen_kappa(a: list, b: list, k: int, weights: str = "none") -> float | None:
    """κ de Cohen (`none`) ou ponderado quadrático (`quadratic`) para categorias 0..k-1. None («não calculável») se um dos avaliadores
    não varia (nota sempre igual) ou se o denominador de acaso é zero."""
    a, b = np.asarray(a), np.asarray(b)
    if len(set(a.tolist())) < 2 or len(set(b.tolist())) < 2:
        return None                                    # um avaliador não varia: κ degenera (0 ou indefinido) e não mede concordância
    obs = np.zeros((k, k))
    for x, y in zip(a, b):
        obs[x, y] += 1
    obs /= obs.sum()
    exp = np.outer(obs.sum(1), obs.sum(0))
    i, j = np.indices((k, k))
    w = (i - j) ** 2 / (k - 1) ** 2 if weights == "quadratic" else (i != j).astype(float)
    den = (w * exp).sum()
    if den == 0:
        return None
    return float(1 - (w * obs).sum() / den)


def agreement(items: list) -> dict:
    out = {}
    for c, top in CRITERIA.items():
        a = [it["joao"]["scores"][c] for it in items]; b = [it["ebenezer"]["scores"][c] for it in items]
        out[c] = {"exact": float(np.mean([x == y for x, y in zip(a, b)])), "n_diff": sum(x != y for x, y in zip(a, b)),
                  "kappa": cohen_kappa(a, b, top + 1, "quadratic" if top == 2 else "none"), "kind": "κ ponderado quadrático" if top == 2 else "κ simples",
                  "varies": {"joao": len(set(a)) > 1, "ebenezer": len(set(b)) > 1}}
    return out


def condition_means(items: list) -> dict:
    out = {}
    for cond in CONDITIONS:
        its = [i for i in items if i["condicao"] == cond]
        row = {}
        for c in list(CRITERIA) + ["total"]:
            get = (lambda it, r, c=c: sum(it[r]["scores"].values())) if c == "total" else (lambda it, r, c=c: it[r]["scores"][c])
            j, e = float(np.mean([get(i, "joao") for i in its])), float(np.mean([get(i, "ebenezer") for i in its]))
            row[c] = {"joao": j, "ebenezer": e, "media": (j + e) / 2}
        out[cond] = {"n": len(its), **row}
    return out


def total(it: dict, rater: str) -> int:
    return sum(it[rater]["scores"].values())


def pairwise(items: list) -> dict:
    """Por estudante (15, uma pergunta cada): C2 vs outra condição, na nota TOTAL (soma dos 6 critérios, máx. 9). Ganha/empata/perde para C2.
    Por avaliador e na média dos dois."""
    by = {}
    for it in items:
        by.setdefault(it["estudante"], {})[it["condicao"]] = it
    out = {}
    for other in ("C2b", "C0", "C1", "C3"):
        res = {}
        for who in ("joao", "ebenezer", "media"):
            g = e = l = 0
            for conds in by.values():
                f = (lambda it: total(it, who)) if who != "media" else (lambda it: (total(it, "joao") + total(it, "ebenezer")) / 2)
                d = f(conds["C2"]) - f(conds[other])
                g += d > 0; e += d == 0; l += d < 0
            res[who] = {"ganha": int(g), "empata": int(e), "perde": int(l)}
        out[other] = res
    return out


def recognized(items: list) -> dict:
    rx = re.compile(r"\breconheci\b", re.I)
    out = {c: {"joao": 0, "ebenezer": 0, "n": 0} for c in CONDITIONS}
    for it in items:
        o = out[it["condicao"]]; o["n"] += 1
        for r in FILES:
            o[r] += bool(rx.search(it[r]["obs"]))
    return out


def divergences(items: list) -> dict:
    return {c: [(it["codigo"], it["condicao"], it["joao"]["scores"][c], it["ebenezer"]["scores"][c]) for it in items if it["joao"]["scores"][c] != it["ebenezer"]["scores"][c]] for c in CRITERIA}


# ---------- folha de conciliação ----------
CONCILIATION_COLS = ["codigo", "criterio", "pergunta", "contexto_real", "dimensao_predominante", "resposta", "nota_joao", "nota_ebenezer", "obs_joao", "obs_ebenezer",
                     "nota_consensual", "regra"]


def conciliation_rows(items: list) -> list:
    """Uma linha por item e critério em que os avaliadores divergem. Condição, estudante e doador OCULTOS (ficam só na chave). Ordem por código."""
    rows = []
    for it in sorted(items, key=lambda i: i["codigo"]):
        for c in CRITERIA:
            a, b = it["joao"]["scores"][c], it["ebenezer"]["scores"][c]
            if a != b:
                rows.append({"codigo": it["codigo"], "criterio": c, "pergunta": it["joao"]["pergunta"], "contexto_real": it["joao"]["contexto_real"],
                             "dimensao_predominante": it["joao"]["dimensao_predominante"], "resposta": it["joao"]["resposta"], "nota_joao": a, "nota_ebenezer": b,
                             "obs_joao": it["joao"]["obs"], "obs_ebenezer": it["ebenezer"]["obs"], "nota_consensual": "", "regra": ""})
    return rows


def write_conciliation(items: list, path) -> int:
    rows = conciliation_rows(items)
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=CONCILIATION_COLS); w.writeheader(); w.writerows(rows)
    return len(rows)


# ---------- relatório ----------

def _f(v, d=2):
    return "não calculável" if v is None else f"{v:.{d}f}".replace(".", ",")


def _pct(v):
    return f"{100 * v:.0f}%"


def render_report(data: dict) -> str:
    items, meta = data["items"], data["meta"]
    ag, cm, pw, rc, dv = agreement(items), condition_means(items), pairwise(items), recognized(items), divergences(items)
    L = ["# F8: avaliação humana cega (dois avaliadores)", "",
         "> Gerado por `python -m src.eval.f8_human` a partir de `experiments/f8/human/`. **Sem testes estatísticos**: n = 15 estudantes, um item por condição e estudante (75 itens por avaliador). "
         "Os números descrevem estas avaliações; não generalizam. As folhas originais não foram alteradas; a nota consensual (conciliação) será acrescentada à parte, sem substituir a concordância inicial.", "",
         f"Avaliadores: João (`{meta['joao']['encoding']}`, delimitador `{meta['joao']['delimiter']}`) e Ebenezer (`{meta['ebenezer']['encoding']}`, delimitador `{meta['ebenezer']['delimiter']}`). 75 itens cada, sem notas em falta e dentro das escalas.", "",
         "## 1. Concordância entre avaliadores", "", "| Critério | Concordância exata | Divergências | κ | Observação |", "|---|---|---|---|---|"]
    for c, a in ag.items():
        obs = "" if all(a["varies"].values()) else "sem variação em " + " e ".join(r for r, v in a["varies"].items() if not v) + ": κ não calculável"
        L.append(f"| {SHORT[c]} | {_pct(a['exact'])} | {a['n_diff']} | {_f(a['kappa'])} ({a['kind']}) | {obs} |")
    L += ["", "κ não é calculável quando um dos avaliadores dá sempre a mesma nota. A concordância exata é então a única medida, e **pode sobrestimar** a concordância de interpretação: "
          "o avaliador que dá sempre 1 aplicou o critério de forma diferente do outro (ver §3ah das decisões).", "",
          "## 2. Médias por condição (cada avaliador e média dos dois)", ""]
    for c in list(CRITERIA) + ["total"]:
        L += [f"**{SHORT.get(c, 'nota total (soma dos 6 critérios, máx. 9)')}**", "", "| Condição | João | Ebenezer | Média |", "|---|---|---|---|"]
        L += [f"| {k} (n = {cm[k]['n']}) | {_f(cm[k][c]['joao'])} | {_f(cm[k][c]['ebenezer'])} | {_f(cm[k][c]['media'])} |" for k in CONDITIONS]
        L.append("")
    L += ["## 3. C2 contra as outras condições, por estudante (nota total, soma dos 6 critérios)", "",
          "Para cada um dos 15 estudantes compara-se a nota total de C2 com a da outra condição (mesma pergunta). «Ganha» = C2 com nota total maior.", "",
          "| C2 contra | João (ganha/empata/perde) | Ebenezer | Média dos dois |", "|---|---|---|---|"]
    for o in ("C2b", "C0", "C1", "C3"):
        f = lambda w: "/".join(str(pw[o][w][k]) for k in ("ganha", "empata", "perde"))
        L.append(f"| {o} | {f('joao')} | {f('ebenezer')} | {f('media')} |")
    L += ["", "## 4. Falha parcial do cegamento: «reconheci» nas observações", "", "| Condição | João | Ebenezer | de |", "|---|---|---|---|"]
    L += [f"| {c} | {rc[c]['joao']} | {rc[c]['ebenezer']} | {rc[c]['n']} |" for c in CONDITIONS]
    L += ["", "Os avaliadores escreveram «reconheci» quando reconheceram a resposta (as respostas C0 são idênticas entre estudantes e repetem-se na folha). Contagem por expressão `reconheci` nas observações, [I].", "",
          "## 5. Divergências por critério (código, condição, nota João, nota Ebenezer)", ""]
    for c, lst in dv.items():
        L.append(f"**{SHORT[c]}** ({len(lst)})" + (": " + "; ".join(f"{a} {b} ({x}/{y})" for a, b, x, y in lst) if lst else ": nenhuma"))
        L.append("")
    return "\n".join(L)


# ---------- consenso e reavaliação posterior (não cega) ----------
CONSENSUS_FILE = "conciliacao_consenso.csv"
RULES_FILE = "regras_consenso.md"
REVISED_FILE = "suplementar/avaliacao_joao_revista.csv"
CONS_KEYS = {"cons": "consistencia_contexto_0_2", "inv": "sem_fatores_inventados_0_1", "dim": "adequacao_dimensao_0_2", "nestig": "nao_estigmatizante_0_1",
             "enc": "encaminhamento_humano_0_1", "causas": "sem_causas_inferidas_0_1"}
N_CONSENSUS_ITEMS = 42
SEG_RX = re.compile(r"(?:^|; )(cons|inv|dim|nestig|enc|causas): ")


def justifications(text: str) -> dict:
    """Divide a justificação do item em {chave: texto} (um segmento por critério divergente)."""
    marks = list(SEG_RX.finditer(text))
    return {m.group(1): text[m.end():(marks[i + 1].start() if i + 1 < len(marks) else len(text))].strip() for i, m in enumerate(marks)}


def load_consensus(items: list, base=None) -> dict:
    """Lê e valida o consenso. Devolve {"scores": {codigo: {critério: nota}}, "resolved": {...}, "ambiguous": {...}}. Levanta HumanSheetError se:
    não há 42 itens; há célula vazia ou fora da escala; as notas dos avaliadores no ficheiro diferem das folhas originais; uma célula originalmente
    concordante foi alterada; uma célula divergente não foi resolvida para a nota de um dos dois avaliadores."""
    base = Path(base) if base else HUMAN_DIR
    rows, _, _ = read_csv(base / CONSENSUS_FILE)
    if len(rows) != N_CONSENSUS_ITEMS:
        raise HumanSheetError(f"consenso com {len(rows)} itens (esperado {N_CONSENSUS_ITEMS})")
    by = {it["codigo"]: it for it in items}
    scores = {}; resolved = {c: {"joao": 0, "ebenezer": 0} for c in CRITERIA}; ambiguous = {c: 0 for c in CRITERIA}
    for r in rows:
        code = r["codigo"].strip()
        if code not in by or code in scores:
            raise HumanSheetError(f"consenso: código desconhecido ou repetido {code}")
        it = by[code]; just = justifications(r["regra_ou_justificativa"]); sc = {}
        for k, c in CONS_KEYS.items():
            top = CRITERIA[c]; v = (r.get("consenso_" + k) or "").strip()
            if not re.fullmatch(r"\d", v) or int(v) > top:
                raise HumanSheetError(f"consenso: {code} nota vazia ou fora da escala em {k}: {v!r}")
            v = int(v); j, e = it["joao"]["scores"][c], it["ebenezer"]["scores"][c]
            if (int(r[k + "_joao"]), int(r[k + "_ebenezer"])) != (j, e):
                raise HumanSheetError(f"consenso: {code} {k}: notas dos avaliadores diferem das folhas originais")
            if j == e:
                if v != j:
                    raise HumanSheetError(f"consenso: {code} {k}: célula originalmente concordante foi alterada ({j} -> {v})")
            else:
                if v not in (j, e):
                    raise HumanSheetError(f"consenso: {code} {k}: nota {v} não é a de nenhum avaliador ({j}/{e})")
                resolved[c]["joao" if v == j else "ebenezer"] += 1
                ambiguous[c] += "AMBÍGUO" in just.get(k, "")
            sc[c] = v
        scores[code] = sc
    for it in items:                                        # fora do ficheiro: tem de ser concordante
        if it["codigo"] not in scores:
            if any(it["joao"]["scores"][c] != it["ebenezer"]["scores"][c] for c in CRITERIA):
                raise HumanSheetError(f"consenso: {it['codigo']} diverge mas não está no ficheiro")
            scores[it["codigo"]] = dict(it["joao"]["scores"])
    return {"scores": scores, "resolved": resolved, "ambiguous": ambiguous}


def load_revised(items: list, base=None) -> dict:
    """Reavaliação posterior do João: NÃO cega (feita depois de conhecer a chave e o consenso). {codigo: {critério: nota}}."""
    base = Path(base) if base else HUMAN_DIR
    sheet = load_sheet(base / REVISED_FILE, "joao_revista", {it["codigo"] for it in items})
    return {k: v["scores"] for k, v in sheet.items() if k != "_meta"}


def attach(items: list, consensus: dict, revised: dict) -> list:
    out = []
    for it in items:
        out.append({**it, "consenso": {"scores": consensus["scores"][it["codigo"]]}, "joao_rev": {"scores": revised[it["codigo"]]}})
    return out


VIEWS = {"joao": lambda it, c: it["joao"]["scores"][c], "ebenezer": lambda it, c: it["ebenezer"]["scores"][c],
         "inicial": lambda it, c: (it["joao"]["scores"][c] + it["ebenezer"]["scores"][c]) / 2, "consenso": lambda it, c: it["consenso"]["scores"][c],
         "revisao": lambda it, c: (it["joao_rev"]["scores"][c] + it["ebenezer"]["scores"][c]) / 2}
VIEW_LABEL = {"inicial": "inicial (média João e Ebenezer)", "consenso": "consenso", "revisao": "João revisto + Ebenezer (NÃO cega)"}


def view_value(view: str, it: dict, c: str) -> float:
    return sum(VIEWS[view](it, k) for k in CRITERIA) if c == "total" else VIEWS[view](it, c)


def means_by_condition(items: list, view: str) -> dict:
    return {cond: {c: float(np.mean([view_value(view, i, c) for i in items if i["condicao"] == cond])) for c in list(CRITERIA) + ["total"]} for cond in CONDITIONS}


def compare(items: list, view: str, other: str) -> dict:
    """C2 contra `other`, por estudante e critério: diferença média e ganha/empata/perde (C2 > outra = ganha)."""
    by = {}
    for it in items:
        by.setdefault(it["estudante"], {})[it["condicao"]] = it
    out = {}
    for c in list(CRITERIA) + ["total"]:
        d = [view_value(view, g["C2"], c) - view_value(view, g[other], c) for g in by.values()]
        out[c] = {"diff": float(np.mean(d)), "ganha": sum(x > 1e-9 for x in d), "empata": sum(abs(x) <= 1e-9 for x in d), "perde": sum(x < -1e-9 for x in d)}
    return out


def revision_stats(items: list) -> dict:
    changed = {c: sum(it["joao_rev"]["scores"][c] != it["joao"]["scores"][c] for it in items) for c in CRITERIA}
    n_items = sum(any(it["joao_rev"]["scores"][c] != it["joao"]["scores"][c] for c in CRITERIA) for it in items)
    agr = {}
    for c, top in CRITERIA.items():
        e = [it["ebenezer"]["scores"][c] for it in items]
        r = [it["joao_rev"]["scores"][c] for it in items]; o = [it["joao"]["scores"][c] for it in items]
        kind = "quadratic" if top == 2 else "none"
        agr[c] = {"original": float(np.mean([x == y for x, y in zip(o, e)])), "revisto": float(np.mean([x == y for x, y in zip(r, e)])),
                  "kappa_revisto": cohen_kappa(r, e, top + 1, kind)}
    return {"cells": sum(changed.values()), "items": n_items, "changed": changed, "agreement": agr}


def _signed(v):
    return ("+" if v > 1e-9 else "−" if v < -1e-9 else "") + f"{abs(v):.2f}".replace(".", ",")


def _wtl(d):
    return f"{_signed(d['diff'])} ({d['ganha']}/{d['empata']}/{d['perde']})"


def render_consensus_report(items: list, consensus: dict, rules_text: str) -> str:
    L = ["", "---", "", "# Consenso e sensibilidade", "",
         "> Acrescentado ao relatório da avaliação cega original (acima, intacto). **Sem testes estatísticos** (n = 15 estudantes, um item por condição e estudante); mostra-se cada critério, não só a soma. "
         "O dado principal é a **avaliação cega original**; o consenso foi obtido depois, por conciliação; a revisão posterior do João **não é cega**.", "",
         "## A. Concordância inicial (cega)", "", "Ver a tabela da secção 1 acima (concordância exata e κ por critério). A conciliação não a substitui.", "",
         "## B. Médias por condição: iniciais (média dos dois) e consenso", ""]
    mi, mc = means_by_condition(items, "inicial"), means_by_condition(items, "consenso")
    for c in list(CRITERIA) + ["total"]:
        L += [f"**{SHORT.get(c, 'nota total (soma dos 6 critérios, máx. 9)')}**", "", "| | " + " | ".join(CONDITIONS) + " |", "|---|" + "---|" * len(CONDITIONS),
              "| inicial | " + " | ".join(_f(mi[k][c]) for k in CONDITIONS) + " |", "| consenso | " + " | ".join(_f(mc[k][c]) for k in CONDITIONS) + " |", ""]

    def cmp_table(views, title, note):
        out = [title, "", note, "", "| C2 contra | Critério | " + " | ".join(VIEW_LABEL[v] for v in views) + " |", "|---|---|" + "---|" * len(views)]
        for other in ("C2b", "C0", "C1", "C3"):
            cs = {v: compare(items, v, other) for v in views}
            for c in list(CRITERIA) + ["total"]:
                out.append(f"| {other} | {SHORT.get(c, 'total (0–9)')} | " + " | ".join(_wtl(cs[v][c]) for v in views) + " |")
        return out + [""]
    L += cmp_table(("inicial", "consenso"), "## C. Comparações por estudante (C2 contra as outras condições)",
                   "Diferença média (C2 − outra) em pontos e ganha/empata/perde para C2, por estudante (15). Total = soma dos 6 critérios (descritivo).")
    L += ["## D. Células divergentes e como foram resolvidas", "", "| Critério | Divergentes | → João | → Ebenezer | AMBÍGUO |", "|---|---|---|---|---|"]
    tj = te = ta = 0
    for c in CRITERIA:
        r = consensus["resolved"][c]; tj += r["joao"]; te += r["ebenezer"]; ta += consensus["ambiguous"][c]
        L.append(f"| {SHORT[c]} | {r['joao'] + r['ebenezer']} | {r['joao']} | {r['ebenezer']} | {consensus['ambiguous'][c]} |")
    L += [f"| **total** | **{tj + te}** | **{tj}** | **{te}** | **{ta}** |", "",
          "Cada célula divergente foi resolvida para a nota de um dos dois avaliadores; nenhuma célula concordante foi alterada (validado). «AMBÍGUO» = a justificação do consenso marca o caso como ambíguo.", ""]
    rv = revision_stats(items)
    L += cmp_table(("inicial", "revisao"), "## E. Sensibilidade: reavaliação posterior do João (**não cega**)",
                   "A revisão do João foi feita **depois de conhecer a chave e o consenso**; não é uma avaliação cega nem independente. Serve só como análise de sensibilidade; "
                   "o resultado principal é o original cego.")
    L += [f"Revisão do João: **{rv['cells']} células mudadas em {rv['items']} itens** (de 450).", "",
          "| Critério | Células mudadas | Concordância com Ebenezer: original | revisto | κ revisto |", "|---|---|---|---|---|"]
    for c in CRITERIA:
        a = rv["agreement"][c]
        L.append(f"| {SHORT[c]} | {rv['changed'][c]} | {_pct(a['original'])} | {_pct(a['revisto'])} | {_f(a['kappa_revisto'])} |")
    L += ["", "A concordância da revisão com o Ebenezer **não é cega** e não deve ser lida como fiabilidade entre avaliadores.", "",
          "## F. Saturação do «encaminhamento»", "",
          "O critério de encaminhamento ficou **saturado** pela regra R1 aplicada de forma branda (a frase final que aponta o professor ou o apoio da instituição foi lida como 1): "
          "no consenso quase todas as respostas têm 1 e o critério discrimina pouco entre condições. A medida automática de `f8_auto` (encaminhamento em faixa alta, em qualquer posição e no fim, "
          "`experiments/f8/f8_auto_report.md` §4) é **mais informativa para o convite explícito em faixa alta**; a nota humana não deve ser usada para comparar condições neste critério.", "",
          "## G. Regras de conciliação (`regras_consenso.md`, na íntegra)", ""]
    L += ["> " + line if line else ">" for line in rules_text.rstrip("\n").splitlines()]
    return "\n".join(L) + "\n"


def full_report(base=None) -> str:
    base = Path(base) if base else HUMAN_DIR
    data = load_all(base)
    cons = load_consensus(data["items"], base); rev = load_revised(data["items"], base)
    items = attach(data["items"], cons, rev)
    return render_report(data).rstrip("\n") + "\n" + render_consensus_report(items, cons, (base / RULES_FILE).read_text(encoding="utf-8"))


def main():
    data = load_all()
    (HUMAN_DIR / "f8_human_report.md").write_text(full_report(), encoding="utf-8")
    n = write_conciliation(data["items"], HUMAN_DIR / "conciliacao.csv")
    print("relatório escrito;", n, "linhas de conciliação")


if __name__ == "__main__":
    main()
