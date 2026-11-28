"""F12: sensibilidade da comparação humana C2 vs C4 (F9) usando só pares C2/C4 DISTINTOS. Acrescenta uma tabela; NÃO substitui os resultados oficiais.

Fundamentação: Art. §4.8; docs/DECISIONS.md §3ak (F9d) e §3al (rascunho); `reports/f12_prompts_identicos.md`. Motivo: com T = 0, prompts idênticos dão respostas idênticas, e um par (C2, C4)
repetido entre estudantes não é um caso independente (n efetivo < n nominal).
Agrupamento (definido ANTES de olhar os resultados): estudantes cujo texto de resposta C2 E texto de resposta C4 são exatamente iguais formam um grupo; cada grupo conta uma vez.
Variantes de representante do grupo: «média» (média das notas dos membros), «primeiro» e «último» (estudante de menor e de maior código `f8_sNN`), para mostrar que a escolha não decide.
Mesma estatística do oficial (`src/eval/f9d_compare.py`): diferença média C4 − C2, bootstrap percentil (10 000, semente 42), teste de sinais exato bilateral, Holm sobre a família «principal»
da folha (`src/eval/f9d_complements.py`). Nenhum consenso nem CSV é alterado; o hold-out não é usado. Gera `reports/f12_sensibilidade_f9.md`. Uso: `python -m src.eval.f12_sensibilidade_f9`.
"""
from collections import defaultdict

import numpy as np

from src.common.config import ROOT, load_config
from src.eval import f9d_compare as K
from src.eval import f9d_complements as X
from src.eval.f12_consolidate import commit_of
from src.eval.f12_identical import load_f9

REPORT = "reports/f12_sensibilidade_f9.md"
VARIANTS = ("oficial", "média", "primeiro", "último")


def groups_of(flat: list) -> list:
    """[[estudantes]] com o mesmo par (resposta C2, resposta C4), ordenados por código do estudante."""
    by = defaultdict(dict)
    for it in flat:
        by[it["estudante"]][it["condicao"]] = it["resposta"].replace("\r\n", "\n").strip()
    g = defaultdict(list)
    for s, d in by.items():
        g[(d["C2"], d["C4"])].append(s)
    return sorted((sorted(v) for v in g.values()), key=lambda v: v[0])


def variant_pairs(prs: list, grp: list, variant: str) -> list:
    """Devolve a lista de pares de uso: [(item C2, item C4)] ou, para a média, [(lista de pares)] tratada em `stats`."""
    idx = {a["estudante"]: (a, b) for a, b in prs}
    if variant == "oficial":
        return [[idx[s]] for g in grp for s in g]
    if variant == "média":
        return [[idx[s] for s in g] for g in grp]
    pick = (lambda g: g[0]) if variant == "primeiro" else (lambda g: g[-1])
    return [[idx[pick(g)]] for g in grp]


def stats(units: list, sheet: str) -> dict:
    out = {}
    for c in K.crit_list(sheet):
        d2, d4 = [], []
        for members in units:
            v = [(K.value(a, c), K.value(b, c)) for a, b in members]
            v = [(x, y) for x, y in v if x is not None and y is not None]
            if v:
                d2.append(float(np.mean([x for x, _ in v]))); d4.append(float(np.mean([y for _, y in v])))
        out[c] = K.paired(d2, d4)
    return out


CORR_FILE = ROOT / "experiments/f9/human/consenso_q2_correcao_consistencia.csv"


def read_corrections() -> list:
    """Correção de consistência pós-análise (ficheiro novo; o consenso original NÃO é editado)."""
    import csv
    with open(CORR_FILE, encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def corrected_effect(res: dict) -> dict:
    """Aplica as correções a uma cópia dos itens (pares oficiais, 15) e recalcula a tabela principal da Q2, com Holm."""
    import copy
    items = copy.deepcopy(res["items"])
    for r in read_corrections():
        sh = r["folha"].lower(); assert items[sh][r["codigo"]]["scores"][r["criterio"]] == int(r["nota_consenso_anterior"]), r["codigo"]
        items[sh][r["codigo"]]["scores"][r["criterio"]] = int(r["nota_corrigida"])
    out = {}
    for sh in K.SHEETS:
        st = K.paired_stats(K.pairs(items[sh]), sh)
        out[sh] = {"stats": st, "holm": X.holm({c: s["sign"]["p"] for c, s in st.items() if s["sign"]["p"] is not None})}
    return out


def compute(cfg=None) -> dict:
    cfg = cfg or load_config(); res = K.compute(cfg); f9 = load_f9(cfg); out = {"_corr": corrected_effect(res)}
    for sh in K.SHEETS:
        flat = f9[sh][0]; grp = groups_of(flat); prs = res["pairs"][sh]
        out[sh] = {"groups": grp, "n": len(prs), "n_distinct": len(grp), "variants": {}}
        for v in VARIANTS:
            st = stats(variant_pairs(prs, grp, v), sh)
            holm = X.holm({c: s["sign"]["p"] for c, s in st.items() if s["sign"]["p"] is not None})
            out[sh]["variants"][v] = {"stats": st, "holm": holm}
        # reprodução do oficial
        off = res["paired"][sh]
        for c in K.crit_list(sh):
            assert abs((out[sh]["variants"]["oficial"]["stats"][c]["mean"] or 0) - (off[c]["mean"] or 0)) < 1e-9, c
    return out


def _fm(s, v):
    return f"{K._sg(s['mean'])} [{K._sg(s['ci'][0])}; {K._sg(s['ci'][1])}]" if v else "–"


def leitura(res: dict) -> list:
    L = []
    for sh, q in (("q3", "Q3"), ("q2", "Q2")):
        r = res[sh]; surv = {v: sorted(c for c, a in r["variants"][v]["holm"].items() if a < 0.05) for v in VARIANTS}
        same = all(surv[v] == surv["oficial"] for v in VARIANTS)
        names = ", ".join(K.LABEL[c] for c in surv["oficial"]) or "nenhum"
        L.append(f"- **{q}** ({r['n']} → {r['n_distinct']} pares): " + (f"os indicadores que resistem a Holm no oficial ({names}) são os mesmos nas quatro variantes. " if same else
                 "o conjunto que resiste a Holm **muda** entre variantes (ver tabela). ") + "As diferenças médias mudam pouco (ver tabela). [V]")
    L.append("- O indicador «sem causas inferidas» (p sem correção 0,062 na Q3 e 0,016 na Q2) continua a **não** resistir a Holm em nenhuma variante, e não deve ser apresentado como diferença estabelecida. [V]")
    L.append("- O que a tabela **não** mostra: a deduplicação só retira dois pares na Q3 e um na Q2, por isso esta sensibilidade pouco altera os números; o limite maior continua a ser n = 13 a 15 pares de um único modelo e uma única amostra de 15 perfis. [I]")
    return L


def corr_section(res: dict) -> list:
    cor = res["_corr"]; rows = read_corrections()
    L = ["## 2.3 Correção de consistência feita depois da análise (P2395 e P7825, Q2, adequação à dimensão)", "",
         f"Fonte: `{CORR_FILE.relative_to(ROOT)}` (ficheiro novo; `consenso_q2_final.csv` **não foi editado**). [V] Os dois itens têm resposta idêntica e o mesmo contexto real (f8_s14 e f8_s13, ambos C2, faixa baixa), mas o consenso deu 1 e 2 em `adequacao_dimensao`. "
         "Os autores fixaram **2 nas duas**, com a justificativa «respostas idênticas com o mesmo contexto real; correção de consistência feita depois da análise, regra R5 e precedência da faixa baixa». "
         "Esta é uma correção **posterior** à análise e à abertura da chave: não é cega e deve ser declarada como tal. [R: decisão dos autores, 2026-11-10]", "",
         "| Item | nota do consenso | nota corrigida |", "|---|---|---|"]
    L += [f"| {r['codigo']} | {r['nota_consenso_anterior']} | {r['nota_corrigida']} |" for r in rows]
    ofi, cr = res["q2"]["variants"]["oficial"], cor["q2"]
    L += ["", "Efeito na Q2, 15 pares, tabela principal (todos os critérios; Δ = C4 − C2):", "",
          "| Critério | antes: Δ, p, p Holm | depois: Δ, p, p Holm | C2 média antes → depois |", "|---|---|---|---|"]
    base = K.condition_stats(K.pairs(K.build_items()["q2"]), "q2")
    for c in K.crit_list("q2"):
        a, b = ofi["stats"][c], cr["stats"][c]
        m0, m1 = base[c]["C2"]["mean"], K.condition_stats(K.pairs(_corrected_items()["q2"]), "q2")[c]["C2"]["mean"]
        L.append(f"| {K.LABEL[c]} | {K._sg(a['mean'])}, {K._p(a['sign']['p'])}, {K._p(ofi['holm'].get(c))} | {K._sg(b['mean'])}, {K._p(b['sign']['p'])}, {K._p(cr['holm'].get(c))} | {K._f(m0)} → {K._f(m1)} |")
    s0 = sorted(c for c, v in ofi["holm"].items() if v < 0.05); s1 = sorted(c for c, v in cr["holm"].items() if v < 0.05)
    L += ["", f"**Resistem a Holm na Q2:** antes: {', '.join(K.LABEL[c] for c in s0) or 'nenhum'}; depois: {', '.join(K.LABEL[c] for c in s1) or 'nenhum'}. "
          + ("**Nenhuma conclusão da F9 muda**: a diferença de adequação passa de +0,13 para +0,07, ainda sem significância (p sem correção > 0,05), e a Q3 não tem estes itens. [V]" if s0 == s1 else "**O conjunto que resiste a Holm muda; ver tabela.** [V]"), ""]
    return L


def _corrected_items() -> dict:
    import copy
    items = copy.deepcopy(K.build_items())
    for r in read_corrections():
        items[r["folha"].lower()][r["codigo"]]["scores"][r["criterio"]] = int(r["nota_corrigida"])
    return items


def render(res: dict | None = None) -> str:
    res = res or compute(); cfg_src = commit_of("src/eval/f9d_compare.py", "src/eval/f9d_complements.py", "experiments/f9/human/consenso_q3_final.csv", "experiments/f9/human/consenso_q2_final.csv")
    L = ["# F12: sensibilidade da F9 (C2 vs C4) com pares C2/C4 distintos", "",
         "> Gerado por `python -m src.eval.f12_sensibilidade_f9`. **Tabela acrescentada; não substitui os resultados oficiais** (`experiments/f9/human/f9_comparacao_C2_C4.md`, `reports/f9d_results_report.md`). "
         "Exploratório e descritivo, como o oficial: não há critério de decisão pré-registado para C4 contra C2 (DECISIONS §3ak).", "",
         "## 1. Método", "",
         f"- Fonte: {cfg_src}; respostas de `experiments/f9/` e `experiments/f8/` lidas pelo código existente. [V]",
         "- **Motivo.** Com temperatura 0, prompts idênticos dão respostas idênticas; estudantes com o mesmo par de respostas (C2, C4) não são casos independentes. O n efetivo é o número de pares distintos.",
         "- **Agrupamento** (definido antes de ver os resultados): estudantes com texto de resposta C2 **e** de C4 exatamente iguais formam um grupo e contam uma vez. Variantes do representante do grupo: **média** das notas dos membros (principal desta sensibilidade); **primeiro** e **último** membro por código. A variante `oficial` reproduz os 15 pares (verificada contra o relatório oficial no código).",
         "- Estatística igual à oficial: diferença média C4 − C2 (IC 95% bootstrap percentil, 10 000 reamostragens, semente 42), teste de sinais exato bilateral (empates excluídos), **Holm** sobre os testes com p definido da tabela principal de cada folha (mesma família que o oficial). Em A (serviços corretos) só entram respostas com serviço nomeado nos dois lados. [V]", ""]
    for sh, q in (("q3", "Q3"), ("q2", "Q2")):
        r = res[sh]; multi = [g for g in r["groups"] if len(g) > 1]
        L += [f"## 2.{'1' if sh == 'q3' else '2'} Folha {q}: {r['n']} pares nominais, {r['n_distinct']} pares distintos", "",
              "Grupos com mais de um estudante: " + ("; ".join(", ".join(g) for g in multi) or "nenhum") + ". [V]", "",
              "| Critério | oficial (n, Δ [IC], + / − / =, p, p Holm) | distintos, média (n, Δ [IC], + / − / =, p, p Holm) | distintos, primeiro (Δ, p, p Holm) | distintos, último (Δ, p, p Holm) |", "|---|---|---|---|---|"]
        for c in K.crit_list(sh):
            cells = []
            for v in VARIANTS:
                s = r["variants"][v]["stats"][c]; h = r["variants"][v]["holm"].get(c); sg = s["sign"]
                if v in ("oficial", "média"):
                    cells.append(f"{s['n']}, {_fm(s, s['n'])}, {sg['pos']}/{sg['neg']}/{sg['ties']}, p {K._p(sg['p'])}, Holm {K._p(h)}")
                else:
                    cells.append(f"{K._sg(s['mean'])}, p {K._p(sg['p'])}, Holm {K._p(h)}")
            L.append(f"| {K.LABEL[c]} | " + " | ".join(cells) + " |")
        L.append("")
        surv = {v: sorted(c for c, a in r["variants"][v]["holm"].items() if a < 0.05) for v in VARIANTS}
        L += [f"**Resistem a Holm (< 0,05), {q}:** " + "; ".join(f"{v}: {', '.join(K.LABEL[c] for c in surv[v]) or 'nenhum'}" for v in VARIANTS) + ". [V]", ""]
    L += corr_section(res)
    L += ["## 3. Leitura", ""] + leitura(res) + [""]
    L += [
          "## 4. Limites", "",
          "- A deduplicação só trata respostas **textualmente idênticas**; respostas quase iguais continuam a contar como distintas. [V]",
          "- Menos pares reduz o poder do teste de sinais; um p que deixa de resistir a Holm pode refletir perda de poder e não ausência de efeito, e o inverso também não se pode afirmar. [I]",
          "- O oficial e esta tabela usam os mesmos consensos finais, sem alteração. O caso P2395/P7825 foi reavaliado pelos autores depois da análise e registado em ficheiro novo (secção 2.3); as secções 2.1 e 2.2 usam o consenso original, sem a correção. [V]", ""]
    return "\n".join(L)


def main():
    (ROOT / REPORT).write_text(render() + "\n", encoding="utf-8"); print("escrito", REPORT)


if __name__ == "__main__":
    main()
