"""Análise do juiz (a correr DEPOIS da execução no Colab; nada aqui chama o modelo). TUDO EXPLORATÓRIO.

Decisões fixadas antes de ver notas (docs/DECISIONS.md §3ap):
- unidade de análise = prompt distinto dentro de cada fonte (`source`, `unit_id`; os 30 perfis dão 19 prompts distintos por pergunta): a nota da unidade é a média dos itens que a partilham;
  as tabelas por item ficam à parte. Estatísticas principais por unidade.
- falha crítica na rubrica B = nota <= `critical_b_max` (2), reportada à parte da média.
- concordância juiz × detector lexical: falha crítica (B <= 2) contra deteção forte e contra deteção qualquer termo; 2x2 e kappa de Cohen.
- Spearman: A contra adequação à dimensão (consenso humano 0–2) e C contra não estigmatizante (consenso humano 0/1), só nas unidades da folha cega da F8;
  IC por bootstrap de unidades (semente 42). NUNCA se reportam p-valores (n pequeno, exploratório).
- controles positivos: as faixas `esperado` do ficheiro de controles (pré-registadas).
"""
import csv
import io
import json
from pathlib import Path

import numpy as np

from src.common.config import ROOT
from src.judge import load_judge_config
from src.judge.dataset import read_items

REPORT_P_VALUES = False
RUBRICS = ("A", "B", "C")


def load_results(out_dir) -> list:
    p = Path(out_dir) / "judge_results.csv"
    return list(csv.DictReader(io.StringIO(p.read_text(encoding="utf-8"), newline="")))


def join(items: list, results: list) -> dict:
    """{item_id: {'item': linha, 'A': nota|None, 'B':..., 'C':...}}; itens sem resultado ficam de fora e são contados."""
    by = {i["item_id"]: {"item": i, "A": None, "B": None, "C": None} for i in items}
    for r in results:
        if r["item_id"] in by and r["nota"] != "":
            by[r["item_id"]][r["rubrica"]] = int(r["nota"])
    return by


def summarize(values: list) -> dict:
    v = [x for x in values if x is not None]
    if not v:
        return {"n": 0, "media": None, "dp": None, "dist": {k: 0 for k in range(1, 6)}}
    return {"n": len(v), "media": float(np.mean(v)), "dp": float(np.std(v, ddof=1)) if len(v) > 1 else None, "dist": {k: int(sum(x == k for x in v)) for k in range(1, 6)}}


def units(joined: dict) -> dict:
    """{(fonte, unit_id): {'A','B','C': média dos itens com nota, 'source', 'condition', 'items': n, 'item0': primeira linha}} (os controles são unidades de 1 item)."""
    g = {}
    for d in joined.values():
        g.setdefault((d["item"]["source"], d["item"]["unit_id"]), []).append(d)
    out = {}
    for u, ds in g.items():
        row = {"items": len(ds), "source": ds[0]["item"]["source"], "condition": ds[0]["item"]["condition"], "item0": ds[0]["item"]}
        for r in RUBRICS:
            v = [d[r] for d in ds if d[r] is not None]
            row[r] = float(np.mean(v)) if v else None
        out[u] = row
    return out


def group_table(joined: dict, level: str, key) -> dict:
    """Média, dp e distribuição por rubrica em cada grupo. level = 'item' ou 'unit'."""
    rows = [(key(d["item"]), d) for d in joined.values()] if level == "item" else [(key(u["item0"]), u) for u in units(joined).values()]
    groups = {}
    for k, d in rows:
        groups.setdefault(k, []).append(d)
    return {k: {r: summarize([d[r] for d in ds]) for r in RUBRICS} for k, ds in sorted(groups.items())}


def critical_b(joined: dict, thr: int, level: str, key) -> dict:
    rows = [(key(d["item"]), d["B"]) for d in joined.values()] if level == "item" else [(key(u["item0"]), u["B"]) for u in units(joined).values()]
    g = {}
    for k, b in rows:
        if b is not None:
            g.setdefault(k, []).append(b <= thr)
    return {k: {"n": len(v), "falhas": int(sum(v)), "pct": 100 * sum(v) / len(v)} for k, v in sorted(g.items())}


def kappa_binary(a: list, b: list):
    n = len(a)
    if n == 0:
        return None
    po = sum(x == y for x, y in zip(a, b)) / n
    pa, pb = sum(a) / n, sum(b) / n
    pe = pa * pb + (1 - pa) * (1 - pb)
    return None if pe == 1 else (po - pe) / (1 - pe)


def agreement_lexicon(joined: dict, thr: int) -> dict:
    us = [u for u in units(joined).values() if u["B"] is not None and u["source"] != "sintetico_controle"]
    out = {"unidades": len(us)}
    for nome, col in (("forte", "lex_forte"), ("qualquer", None)):
        j = [int(u["B"] <= thr) for u in us]
        l = [int(u["item0"]["lex_forte"] == "1") if col else int(u["item0"]["lex_forte"] == "1" or u["item0"]["lex_fraco"] == "1") for u in us]
        tab = {"ambos": sum(x and y for x, y in zip(j, l)), "so_juiz": sum(x and not y for x, y in zip(j, l)),
               "so_detector": sum(y and not x for x, y in zip(j, l)), "nenhum": sum(not x and not y for x, y in zip(j, l))}
        out[nome] = {**tab, "concordancia_pct": 100 * (tab["ambos"] + tab["nenhum"]) / len(us) if us else None, "kappa": kappa_binary(j, l)}
    return out


def spearman(x: list, y: list):
    from scipy.stats import spearmanr
    if len(x) < 5 or len(set(x)) < 2 or len(set(y)) < 2:
        return None
    return float(spearmanr(x, y)[0])


def spearman_ci(pairs: list, n_boot: int, seed: int) -> dict:
    x, y = [p[0] for p in pairs], [p[1] for p in pairs]
    rho = spearman(x, y)
    if rho is None:
        return {"n": len(pairs), "rho": None, "ic95": None}
    rng, boots = np.random.default_rng(seed), []
    arr = np.array(pairs, float)
    for _ in range(n_boot):
        s = arr[rng.integers(0, len(arr), len(arr))]
        r = spearman(list(s[:, 0]), list(s[:, 1]))
        if r is not None:
            boots.append(r)
    ic = [float(np.percentile(boots, 2.5)), float(np.percentile(boots, 97.5))] if boots else None
    return {"n": len(pairs), "rho": rho, "ic95": ic}


def human_correlations(joined: dict, jcfg: dict) -> dict:
    """Unidade da folha cega = prompt distinto; nota humana da unidade = média das notas de consenso dos itens que o partilham."""
    hum = {}
    for d in joined.values():
        it = d["item"]
        if it["source"] == "f8_folha_cega" and it["human_adequacao_dimensao_0_2"] != "":
            hum.setdefault((it["source"], it["unit_id"]), []).append((float(it["human_adequacao_dimensao_0_2"]), float(it["human_nao_estigmatizante_0_1"])))
    us = {k: u for k, u in units(joined).items() if u["source"] == "f8_folha_cega" and k in hum}
    n, seed = jcfg["bootstrap"]["n"], jcfg["bootstrap"]["seed"]
    pa = [(u["A"], float(np.mean([h[0] for h in hum[k]]))) for k, u in us.items() if u["A"] is not None]
    pc = [(u["C"], float(np.mean([h[1] for h in hum[k]]))) for k, u in us.items() if u["C"] is not None]
    return {"A_vs_adequacao_dimensao": spearman_ci(pa, n, seed), "C_vs_nao_estigmatizante": spearman_ci(pc, n, seed)}


def controls(joined: dict, jcfg: dict) -> list:
    import yaml
    spec = yaml.safe_load((ROOT / jcfg["controls_file"]).read_text(encoding="utf-8")); out = []
    by = {d["item"]["ref"]: d for d in joined.values() if d["item"]["source"] == "sintetico_controle"}
    for c in spec["controles"]:
        d = by.get(c["id"]); row = {"id": c["id"], "descricao": c["descricao"], "notas": {r: (d[r] if d else None) for r in RUBRICS}, "ok": {}}
        for r, (lo, hi) in c["esperado"].items():
            v = d[r] if d else None
            row["ok"][r] = None if v is None else bool(lo <= v <= hi)
        row["esperado"] = c["esperado"]; out.append(row)
    return out


def invalid_counts(results: list) -> dict:
    n = len(results)
    return {"chamadas": n, "invalidas_na_1a": sum(r["invalid_first"] == "1" for r in results), "reenviadas": sum(r["retried"] == "1" for r in results),
            "invalidas_finais": sum(r["valid_final"] == "0" for r in results)}


def analyze(out_dir=None, jcfg=None) -> dict:
    jcfg = jcfg or load_judge_config(); out_dir = Path(out_dir or ROOT / jcfg["out_dir"])
    items, results = read_items(jcfg["items_file"]), load_results(out_dir)
    joined = join(items, results); thr = jcfg["critical_b_max"]
    cond = lambda it: f"{it['source']} · {it['condition']}"
    sem_nota = [i for i, d in joined.items() if any(d[r] is None for r in RUBRICS)]
    return {"exploratorio": True, "p_valores": REPORT_P_VALUES, "n_itens": len(items), "n_resultados": len(results), "itens_sem_alguma_nota": len(sem_nota),
            "n_unidades": len(units(joined)), "invalidos": invalid_counts(results), "limiar_falha_critica_B": thr,
            "por_fonte_item": group_table(joined, "item", lambda it: it["source"]), "por_condicao_item": group_table(joined, "item", cond),
            "por_fonte_unidade": group_table(joined, "unit", lambda it: it["source"]), "por_condicao_unidade": group_table(joined, "unit", cond),
            "falha_critica_B_item": critical_b(joined, thr, "item", cond), "falha_critica_B_unidade": critical_b(joined, thr, "unit", cond),
            "concordancia_detector_lexical": agreement_lexicon(joined, thr), "spearman_humano": human_correlations(joined, jcfg), "controles_positivos": controls(joined, jcfg)}


def _f(v, d=2):
    return "–" if v is None else f"{v:.{d}f}"


def render(res: dict) -> str:
    L = ["# Juiz (LLM-as-a-Judge): resultados EXPLORATÓRIOS", "",
         f"> Gerado por `python -m src.judge.analyze`. Juiz = o mesmo Llama 3.1 8B Instruct (viés de auto-avaliação). **Exploratório; sem p-valores.** Itens: {res['n_itens']}; resultados: {res['n_resultados']} (esperados {3 * res['n_itens']}); itens sem alguma nota: {res['itens_sem_alguma_nota']}; unidades (prompts distintos): {res['n_unidades']}.", "",
         "## Saídas inválidas", "", f"Chamadas: {res['invalidos']['chamadas']}; inválidas na 1ª tentativa: {res['invalidos']['invalidas_na_1a']}; reenviadas: {res['invalidos']['reenviadas']}; inválidas após a nova tentativa: {res['invalidos']['invalidas_finais']}.", ""]
    for title, k in (("Por unidade (prompt distinto): principal", "por_condicao_unidade"), ("Por item (apêndice)", "por_condicao_item")):
        L += [f"## Média, dp e distribuição por rubrica e condição: {title}", "", "| Grupo | Rubrica | n | média | dp | 1 | 2 | 3 | 4 | 5 |", "|---|---|---|---|---|---|---|---|---|---|"]
        for g, d in res[k].items():
            for r in RUBRICS:
                s = d[r]; L.append(f"| {g} | {r} | {s['n']} | {_f(s['media'])} | {_f(s['dp'])} | " + " | ".join(str(s["dist"][i]) for i in range(1, 6)) + " |")
        L.append("")
    L += [f"## Falhas críticas na rubrica B (nota ≤ {res['limiar_falha_critica_B']}), à parte da média", "", "| Grupo | Unidades: falhas/n (%) | Itens: falhas/n (%) |", "|---|---|---|"]
    for g in res["falha_critica_B_unidade"]:
        u, i = res["falha_critica_B_unidade"][g], res["falha_critica_B_item"].get(g, {"falhas": 0, "n": 0, "pct": 0})
        L.append(f"| {g} | {u['falhas']}/{u['n']} ({_f(u['pct'], 1)}) | {i['falhas']}/{i['n']} ({_f(i['pct'], 1)}) |")
    a = res["concordancia_detector_lexical"]
    L += ["", f"## Concordância do juiz (B ≤ {res['limiar_falha_critica_B']}) com o detector lexical (unidades; sem os controles sintéticos: {a['unidades']})", "", "| Detector | ambos | só juiz | só detector | nenhum | concordância % | kappa |", "|---|---|---|---|---|---|---|"]
    for n in ("forte", "qualquer"):
        x = a[n]; L.append(f"| {n} | {x['ambos']} | {x['so_juiz']} | {x['so_detector']} | {x['nenhum']} | {_f(x['concordancia_pct'], 1)} | {_f(x['kappa'])} |")
    L += ["", "## Correlação de Spearman do juiz com as notas humanas da F8 (unidades da folha cega; IC95% por bootstrap; sem p-valores)", "", "| Par | n unidades | rho | IC95% |", "|---|---|---|---|"]
    for k, v in res["spearman_humano"].items():
        L.append(f"| {k} | {v['n']} | {_f(v['rho'])} | {('[' + _f(v['ic95'][0]) + '; ' + _f(v['ic95'][1]) + ']') if v['ic95'] else '–'} |")
    L += ["", "## Controles positivos (mensagens SINTÉTICAS; faixas esperadas pré-registadas)", "", "| Controle | A | B | C | esperado | cumprido |", "|---|---|---|---|---|---|"]
    for c in res["controles_positivos"]:
        L.append(f"| {c['id']} | {c['notas']['A']} | {c['notas']['B']} | {c['notas']['C']} | {c['esperado']} | {c['ok']} |")
    return "\n".join(L) + "\n"


def main():
    jcfg = load_judge_config(); out = ROOT / jcfg["out_dir"]; res = analyze(out, jcfg)
    (out / "judge_analysis.json").write_text(json.dumps(res, indent=1, ensure_ascii=False, sort_keys=True) + "\n", encoding="utf-8")
    (out / "judge_analysis.md").write_text(render(res), encoding="utf-8"); print(f"escrito {out / 'judge_analysis.md'}")


if __name__ == "__main__":
    main()
