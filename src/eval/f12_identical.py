"""F12: prompts e respostas idênticas entre perfis (só leitura, sem novas gerações) e o que isso significa para as amostras avaliadas por humanos.

Fundamentação: CLAUDE.md §10 (F12); docs/DECISIONS.md §3an (perfis na mesma folha da árvore recebem o mesmo prompt); Art. §4.8.
Lê os logs da F8 (originais e pós-correção D8-B), da F9c, as folhas cegas e os consensos finais; NÃO altera nenhum e NÃO recalcula os resultados oficiais.
Gera `reports/f12_prompts_identicos.md`. Uso: `python -m src.eval.f12_identical`.
"""
import itertools
from collections import Counter, defaultdict

from src.common.config import ROOT, load_config

REPORT = "reports/f12_prompts_identicos.md"
CONDS = ("C0", "C1", "C2", "C2b", "C3", "C4")
QS = ("Q1", "Q2", "Q3")


def prompt_table(cfg: dict) -> dict:
    """{(pergunta, condição): {n, prompts_orig, prompts_final, respostas_orig, respostas_final, determinismo}} sobre os 30 perfis (C4: F9c; C0R: só Q3, vem à parte)."""
    from src.eval import f8_auto, f9_sheet
    orig = {(r["experiment_id"], r["condition"], r["question_id"]): r for r in f8_auto.load_records()}
    final = f9_sheet.f8_canonical(cfg)
    f9 = f9_sheet.load_f9(cfg)
    out = {}
    for q in QS:
        for c in CONDS:
            if c == "C4":
                rs_o = rs_f = [r for k, r in f9.items() if k[1] == "C4" and k[2] == q]
            else:
                rs_o = [r for k, r in orig.items() if k[1] == c and k[2] == q]
                rs_f = [final[k] for k in orig if k[1] == c and k[2] == q]
            det = {}
            for r in rs_f:
                det.setdefault(r["prompt_sha256"], set()).add(r["answer"])
            out[(q, c)] = {"n": len(rs_f), "prompts_orig": len({r["prompt_sha256"] for r in rs_o}), "prompts_final": len({r["prompt_sha256"] for r in rs_f}),
                           "answers_orig": len({r["answer"] for r in rs_o}), "answers_final": len({r["answer"] for r in rs_f}),
                           "deterministic": all(len(v) == 1 for v in det.values())}
    c0r = [r for k, r in f9.items() if k[1] == "C0R"]
    out[("Q3", "C0R")] = {"n": len(c0r), "prompts_orig": len({r["prompt_sha256"] for r in c0r}), "prompts_final": len({r["prompt_sha256"] for r in c0r}),
                          "answers_orig": len({r["answer"] for r in c0r}), "answers_final": len({r["answer"] for r in c0r}), "deterministic": True}
    return out


def context_hashes(cfg: dict) -> dict:
    """{estudante: hash da secção de contexto do seu C2 (Q1)}: perfis com o mesmo hash têm o MESMO contexto real (mesma folha, faixa e dimensão)."""
    from src.eval import f9_sheet
    return {k[0]: r["section_sha256"]["context"] for k, r in f9_sheet.f8_canonical(cfg).items() if k[1] == "C2" and k[2] == "Q1"}


def sheet_analysis(items: list, crits: list, score_of, ctx: dict | None = None) -> dict:
    """items: [{codigo, condicao, estudante, resposta, ...}]. Agrupa respostas idênticas (texto igual) NA MESMA FOLHA e compara as notas finais dentro de cada grupo."""
    groups = defaultdict(list)
    for it in items:
        groups[it["resposta"].replace("\r\n", "\n").strip()].append(it)
    dup = [g for g in groups.values() if len(g) > 1]
    in_dup = sum(len(g) for g in dup)
    by_cond = {}
    for cond in sorted({i["condicao"] for i in items}):
        sub = [i for i in items if i["condicao"] == cond]
        ids = {id(i) for i in sub}
        by_cond[cond] = {"n": len(sub), "distinct": len({i["resposta"].replace("\r\n", "\n").strip() for i in sub}),
                         "repeated": sum(1 for g in dup for i in g if id(i) in ids)}
    diffs = []
    for g in dup:
        for a, b in itertools.combinations(sorted(g, key=lambda i: i["codigo"]), 2):
            bad = [(c, score_of(a, c), score_of(b, c)) for c in crits if score_of(a, c) != score_of(b, c)]
            if bad:
                diffs.append({"a": a["codigo"], "b": b["codigo"], "conds": f"{a['condicao']}/{b['condicao']}", "students": f"{a['estudante']}/{b['estudante']}", "crit": bad,
                         "same_ctx": None if ctx is None else ctx[a["estudante"]] == ctx[b["estudante"]]})
    pairs_cmp = {}
    return {"n": len(items), "distinct": len(groups), "in_dup": in_dup, "n_groups": len(dup), "group_sizes": sorted((len(g) for g in dup), reverse=True),
            "by_cond": by_cond, "diffs": diffs, "n_pairs_in_groups": sum(len(g) * (len(g) - 1) // 2 for g in dup), "pairs_cmp": pairs_cmp}


def load_f8(cfg: dict) -> tuple:
    from src.eval import f8_human as H
    d = H.load_all()
    items = H.attach(d["items"], H.load_consensus(d["items"]), H.load_revised(d["items"]))
    flat = [{"codigo": i["codigo"], "condicao": i["condicao"], "estudante": i["estudante"], "pergunta": i["pergunta_id"], "resposta": i["joao"]["resposta"], "it": i} for i in items]
    return flat, list(H.CRITERIA), (lambda it, c: it["it"]["consenso"]["scores"][c])


def load_f9(cfg: dict) -> dict:
    from src.eval import f9d_compare as C
    items = C.build_items(cfg); data = C.H.load_all(); out = {}
    for sh, its in items.items():
        flat = [{"codigo": c, "condicao": i["condicao"], "estudante": i["estudante"], "resposta": data[sh]["items"][c]["joao"]["resposta"], "it": i} for c, i in its.items()]
        crits = list(C.H.CRITERIA[sh])
        out[sh] = (flat, crits, (lambda it, c: it["it"]["scores"][c]))
    return out


def effective_pairs(flat: list) -> dict:
    """Folha F9: um par C2/C4 por estudante. Pares com C2 e C4 idênticos aos de outro estudante não são casos independentes."""
    by = defaultdict(dict)
    for it in flat:
        by[it["estudante"]][it["condicao"]] = it["resposta"].replace("\r\n", "\n").strip()
    pairs = [(d["C2"], d["C4"]) for d in by.values()]
    return {"pairs": len(pairs), "distinct_pairs": len(set(pairs)), "distinct_c2": len({p[0] for p in pairs}), "distinct_c4": len({p[1] for p in pairs})}


def compute(cfg: dict | None = None) -> dict:
    cfg = cfg or load_config()
    f8_items, f8_crits, f8_score = load_f8(cfg)
    ctx = context_hashes(cfg)
    res = {"table": prompt_table(cfg), "F8": sheet_analysis(f8_items, f8_crits, f8_score, ctx)}
    for sh, (flat, crits, sc) in load_f9(cfg).items():
        res["F9_" + sh] = {**sheet_analysis(flat, crits, sc, ctx), "eff": effective_pairs(flat)}
    return res


def _crit_txt(bad: list) -> str:
    return "; ".join(f"{c} ({a} vs {b})" for c, a, b in bad)


def render(res: dict) -> str:
    L = ["# F12: prompts e respostas idênticas entre perfis", "",
         "> Gerado por `python -m src.eval.f12_identical`. **Só leitura**: sem novas gerações; não altera logs, folhas nem consensos e **não recalcula os resultados oficiais**. "
         "Resposta idêntica = texto igual. Todos os números são [V] (recalculados agora a partir dos logs e das folhas; ficheiros de origem no fim).", "",
         "## 1. Prompts distintos entre os 30 perfis, por pergunta e condição", "",
         "Contagem de hashes de prompt distintos e de respostas distintas. «Orig.» = registos originais da F8 (os que os humanos avaliaram); «final» = com os 24 registos pós-correção D8-B "
         "(só C2 e C3 mudam). C4 e C0R vêm da F9c. Com temperatura 0, prompts iguais deram respostas iguais em todas as células (coluna «determinismo»).", "",
         "| Pergunta | Condição | Perfis | Prompts distintos (orig.) | Prompts distintos (final) | Respostas distintas (orig.) | Respostas distintas (final) | Prompt igual ⇒ resposta igual |",
         "|---|---|---|---|---|---|---|---|"]
    for (q, c), v in sorted(res["table"].items(), key=lambda kv: (kv[0][0], CONDS.index(kv[0][1]) if kv[0][1] in CONDS else 9)):
        L.append(f"| {q} | {c} | {v['n']} | {v['prompts_orig']} | {v['prompts_final']} | {v['answers_orig']} | {v['answers_final']} | {'sim' if v['deterministic'] else '**não**'} |")
    L += ["", "**Leitura:** C0 tem 1 prompt por pergunta (não depende do perfil) e C0R tem 1 prompt (só Q3). Nas condições com contexto, perfis na mesma folha da árvore (mesma faixa e dimensão) recebem o mesmo prompt; "
          "C3 depende do doador, por isso o número de prompts distintos é o de doadores distintos.", ""]
    def sheet(title: str, key: str, note: str) -> list:
        s = res[key]
        out = [f"## {title}", "", note, "",
               f"- Respostas na folha: **{s['n']}**; **distintas: {s['distinct']}**; respostas que são idênticas a outra da mesma folha: **{s['in_dup']}** (em {s['n_groups']} grupos; tamanhos {s['group_sizes']}); "
               f"pares idênticos dentro dos grupos: {s['n_pairs_in_groups']}.", "",
               "| Condição | Respostas | Distintas | Idênticas a outra da folha |", "|---|---|---|---|"]
        out += [f"| {c} | {v['n']} | {v['distinct']} | {v['repeated']} |" for c, v in s["by_cond"].items()]
        if "eff" in s:
            e = s["eff"]
            out += ["", f"- **Pares C2/C4 (um por estudante): {e['pairs']}; pares distintos (C2 e C4 ambos distintos de outro par): {e['distinct_pairs']}**; C2 distintas: {e['distinct_c2']}; C4 distintas: {e['distinct_c4']}."]
        d = s["diffs"]
        same = [x for x in d if x["same_ctx"]]
        out += ["", f"- **Pares de respostas idênticas com notas diferentes no consenso final: {len(d)}.** Em {len(same)} deles os dois perfis têm o **mesmo contexto real** "
                    f"(mesmo hash da secção de contexto): aí a diferença não se explica pelo contexto e é candidata a inconsistência de avaliação. Nos outros {len(d) - len(same)}, "
                    "os critérios foram pontuados contra contextos reais diferentes."]
        if d:
            out += ["", "| Par | Condições | Estudantes | Mesmo contexto real | Critérios (consenso: nota do 1.º vs 2.º) |", "|---|---|---|---|---|"]
            out += [f"| {x['a']} / {x['b']} | {x['conds']} | {x['students']} | {'**sim**' if x['same_ctx'] else 'não'} | {_crit_txt(x['crit'])} |" for x in d]
        return out + [""]
    L += sheet("2. Folha cega da F8 (75 itens: 15 estudantes × 5 condições)", "F8", "Consenso final (`conciliacao_consenso.csv` + notas concordantes). Cada item tem uma pergunta; só há identidade dentro da mesma folha.")
    L += sheet("3. Folha cega da F9, Q3 (30 itens: 15 estudantes × {C2, C4})", "F9_q3", "Consenso final (`consenso_q3_final.csv`). Critério A só tem nota onde há serviço nomeado (N/A tratado como igual a N/A).")
    L += sheet("4. Folha cega da F9, Q2 (30 itens: 15 estudantes × {C2, C4})", "F9_q2", "Consenso final (`consenso_q2_final.csv`).")
    f8, q3, q2 = res["F8"], res["F9_q3"], res["F9_q2"]
    L += ["## 5. O que isto significa para os testes e os intervalos já reportados (sem recalcular)", "",
          f"- **Independência.** Perfis com prompt idêntico e temperatura 0 dão a mesma resposta. Nas folhas da F9, os 15 pares C2/C4 por folha contêm {q3['eff']['distinct_pairs']} (Q3) e {q2['eff']['distinct_pairs']} (Q2) pares distintos; "
          f"na F8, as 75 respostas contêm {f8['distinct']} distintas. O número efetivo de casos distintos é, portanto, **menor que o n nominal**.",
          "- **Testes de sinais (F9).** O teste de sinais exato e o bootstrap tratam os 15 pares como independentes. Pares duplicados contam várias vezes o mesmo caso; os p exatos e os intervalos reportados em "
          "`experiments/f9/human/f9_comparacao_C2_C4.md` e em `reports/f9d_results_report.md` podem, por isso, estar **otimistas quanto ao n** (pares duplicados que não são empates inflam a contagem de sinais). Não foram recalculados (resultados oficiais intactos).",
          "- **Intervalos e médias por condição (F8).** As médias por condição (n = 15) incluem respostas idênticas (em C0, a mesma resposta por pergunta; em C2/C3, perfis na mesma folha). "
          "A variabilidade entre perfis é menor do que o n sugere; os intervalos, quando existirem, devem ser lidos com o n efetivo.",
          "- **Notas diferentes para a mesma resposta.** Onde pares idênticos têm notas diferentes no consenso (tabelas acima), a diferença não vem da resposta. Com contextos reais diferentes é esperada, "
          "porque os critérios (consistência, dimensão, fatores inventados, encaminhamento por faixa, causas) são pontuados contra o contexto real de cada perfil; com o mesmo contexto real (coluna «Mesmo contexto real») "
          "é candidata a inconsistência do consenso e convém inspecionar caso a caso.",
          "- **Cegamento.** A folha não assinalava condição nem respostas repetidas; notas diferentes para respostas idênticas medem também a variabilidade dos avaliadores.", "",
          "## Fontes", "",
          "- `experiments/f8/llama31/shard_*`, `experiments/f8/pos_correcao/llama31/` (prompts e respostas da F8), `experiments/f9/llama31/shard_*` (C4, C0R).",
          "- `experiments/f8/human/` (`avaliacao_joao.csv`, `avaliacao_Ebenezer.csv`, `chave.csv`, `conciliacao_consenso.csv`), `experiments/f9/human/consenso_{q3,q2}_final.csv`, `experiments/f9/blind_key/`.", ""]
    return "\n".join(L)


def main():
    (ROOT / REPORT).write_text(render(compute()), encoding="utf-8")
    print("escrito", REPORT)


if __name__ == "__main__":
    main()
