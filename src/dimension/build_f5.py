"""F5: classificação da dimensão de risco (definições A e B) sobre os 3 539 estudantes de treino. Uso: `python -m src.dimension.build_f5`.

Só treino e o caminho real da F3; hold-out não referenciado; sem LLM. Escreve reports/f5_*.csv e reports/f5_dimension_report.md.
Não escolhe a definição final nem N. Fórmulas: docs/DECISIONS.md §3n e src/dimension/rules.py.
"""
import numpy as np
import pandas as pd

from src.common.config import ROOT, load_config, set_seed
from src.context.templates import verbalize_condition
from src.data.catalog import load_catalog
from src.data.loader import load_raw
from src.dimension.rules import CATS, classify_A, classify_B, contributions, eligible_dim
from src.explain.path import classify, extract_path, record_id
from src.explain.tree import build_final_tree

BANDS = ("baixa", "média", "alta")
REF_FIN_PURE = {"students": 23, "leaves": 1}  # referência a verificar (sem impor)


def variant_specs(cfg):
    e1, e2 = cfg["f5"]["eps_main"], cfg["f5"]["eps_alt"]; ns = cfg["f5"]["n_values_pp"]; out = {}
    tag = lambda e: f"eps{int(round(e * 100)):02d}"
    for e in (e1, e2):
        out[f"A_{tag(e)}"] = ("A", e, None)
        for n in ns:
            out[f"B1_{tag(e)}_N{n}"] = ("B1", e, n)
    out["Afc_eps05_diagnostico"] = ("Afc", e1, None)  # A "estilo F3": conta também credited (não acionável)
    for e in (e1, e2):
        for n in ns:
            out[f"B2_{tag(e)}_N{n}"] = ("B2", e, n)
    for n in ns:
        out[f"B3_N{n}"] = ("B3", e1, n)  # independente de eps
    return out


def classify_with(spec, sp, cat):
    kind, eps, n = spec
    if kind == "A":
        return classify_A(sp, eps, cat)
    if kind == "Afc":
        return classify_A(sp, eps, cat, include_nonactionable=True)
    return classify_B(sp, eps, n, cat, mode=kind)


def compute_all(cfg: dict) -> dict:
    set_seed(cfg["seed"])
    eps, cuts = cfg["f5"]["eps_main"], cfg["bands"]["cuts"]
    ft = build_final_tree(cfg, load_raw(cfg)); cat = {f["nome"]: f for f in load_catalog(cfg)}
    specs = variant_specs(cfg)
    rows = []
    for i in range(len(ft.X_train)):
        sp = extract_path(ft, ft.X_train[i], record_id(ft.train_pos[i]), eps, cuts)
        rows.append({"record_id": sp.record_id, "leaf": sp.leaf, "band": sp.band, **{k: classify_with(s, sp, cat) for k, s in specs.items()}})
    stu = pd.DataFrame(rows)
    assert len(stu) == len(ft.train_pos) == 3539
    # unidade de contagem: a classificação é constante dentro da folha?
    const = {k: bool((stu.groupby("leaf")[k].nunique() == 1).all()) for k in specs}
    # nível folha
    leaves = {}
    for lf, g in stu.groupby("leaf"):
        i = int(np.flatnonzero(ft.model.apply(ft.X_train) == lf)[0]); sp = extract_path(ft, ft.X_train[i], "x", eps, cuts)
        s_aca, s_fin = contributions(sp, eps, cat, "B1")
        leaves[lf] = {"leaf": lf, "n_train": len(g), "band": sp.band, "frac_leaf": sp.frac_leaf, "S_aca_B1_eps05": s_aca, "S_fin_B1_eps05": s_fin,
                      "path": " ; ".join(f"{verbalize_condition(c.feature, c.op, c.threshold, cat[c.feature])} [{classify(c.delta, eps)}]" for c in sp.conditions),
                      **{k: g[k].iloc[0] for k in specs}}
    leaf_df = pd.DataFrame(leaves.values())
    # tabelas longas
    long = []
    for k in specs:
        for d in CATS:
            for b in BANDS:
                m = (stu[k] == d) & (stu.band == b)
                long.append({"variant": k, "dimension": d, "band": b, "n_students": int(m.sum()), "n_leaves": int(stu[m].leaf.nunique())})
    long = pd.DataFrame(long)
    return {"ft": ft, "cat": cat, "specs": specs, "students": stu, "leaves": leaf_df, "long": long, "constant_within_leaf": const}


def cell(long, v, d=None, b=None):
    q = long[long.variant == v]
    if d is not None: q = q[q.dimension == d]
    if b is not None: q = q[q.band == b]
    return int(q.n_students.sum()), int(q.n_leaves.sum())


def variant_table(res, v):
    long, stu, leaf_df = res["long"], res["students"], res["leaves"]
    L = ["| dimensão | baixa | média | alta | total |", "|---|---|---|---|---|"]
    for d in CATS:
        cells = [cell(long, v, d, b) for b in BANDS]
        n_t = sum(c[0] for c in cells); l_t = int(leaf_df[leaf_df[v] == d].shape[0])
        L.append(f"| {d} | " + " | ".join(f"{n} ({l})" for n, l in cells) + f" | {n_t} ({l_t}) |")
    totals = [cell(long, v, None, b) for b in BANDS]
    L.append("| **total** | " + " | ".join(f"{n} ({l})" for n, l in totals) + f" | {len(stu)} ({len(leaf_df)}) |")
    return L


def main():
    cfg = load_config(); res = compute_all(cfg); rep = ROOT / "reports"
    stu, leaf_df, long, specs, cat = res["students"], res["leaves"], res["long"], res["specs"], res["cat"]
    long.to_csv(ROOT / cfg["f5"]["variants_file"], index=False); leaf_df.to_csv(ROOT / cfg["f5"]["leaf_file"], index=False)
    main_variants = ["A_eps05", "A_eps02", "B1_eps05_N5", "B1_eps05_N10", "B1_eps02_N5", "B1_eps02_N10"]
    L = ["# F5: dimensão de risco por regra (definições A e B), conjunto de treino", "",
         "Gerado por `python -m src.dimension.build_f5`. **Só os 3 539 estudantes de treino e o caminho real da F3. Hold-out não aberto, sem LLM.** "
         "**Nenhuma definição, N ou tratamento foi escolhido: o relatório compara.** Fórmulas: `docs/DECISIONS.md` §3n.", "",
         "Células: estudantes (folhas distintas). Faixa pelos cortes 0,3/0,7 sobre a fração da folha. "
         "Em B, 'acadêmica' e 'financeira' significam dimensão dominante (ou única com contribuição positiva).", "",
         "**Faixa:** atribuída pela fração não ponderada de Dropout da folha (F3), com os cortes 0,3 e 0,7. **Unidade de contagem:** cada folha corresponde a um único "
         "caminho real; todos os estudantes que a percorrem partilham a mesma classificação, por isso uma folha cai numa só célula (dimensão, faixa) e as folhas distintas "
         "de cada coluna e linha somam as 26 folhas. Os estudantes e as folhas de cada variante somam 3 539 e 26.", "",
         f"Classificação constante dentro de cada folha (verificada por cálculo por estudante, em todas as variantes): {all(res['constant_within_leaf'].values())}. "
         f"Folhas: {len(leaf_df)}; estudantes: {len(stu)}.", ""]
    for v in main_variants:
        L += [f"## Variante {v}", ""] + variant_table(res, v) + [""]
    # 2.5 referência de financeira pura
    fa = cell(long, "A_eps05", "financeira"); fa2 = cell(long, "A_eps02", "financeira"); fc = cell(long, "Afc_eps05_diagnostico", "financeira")
    L += ["## Verificação prioritária: risco financeiro puro (referência: 23 estudantes numa única folha)", "",
          f"- A, eps 0,05, só treino: **{fa[0]} estudantes em {fa[1]} folha(s)**. Referência {REF_FIN_PURE['students']} em {REF_FIN_PURE['leaves']}: "
          f"**{'coincide' if (fa[0], fa[1]) == (REF_FIN_PURE['students'], REF_FIN_PURE['leaves']) else 'NÃO coincide'}**.",
          f"- A, eps 0,02: {fa2[0]} estudantes em {fa2[1]} folha(s).",
          f"- Diagnóstico 'estilo F3' (conta também `credited` como acadêmico): {fc[0]} estudantes em {fc[1]} folha(s).", ""]
    fpl = leaf_df[leaf_df["A_eps05"] == "financeira"]
    for r in fpl.itertuples():
        L.append(f"- Folha {r.leaf} ({r.n_train} estudantes, faixa {r.band}): {r.path}")
    L += ["", "### Cobertura financeira: A contra B1", "", "| variante | financeira (estudantes) | folhas | diferença face a A (mesmo eps) |", "|---|---|---|---|"]
    for e in ("eps05", "eps02"):
        a = cell(long, f"A_{e}", "financeira")
        L.append(f"| A_{e} | {a[0]} | {a[1]} | 0 |")
        for n in (5, 10):
            b = cell(long, f"B1_{e}_N{n}", "financeira"); d = b[0] - a[0]
            L.append(f"| B1_{e}_N{n} | {b[0]} | {b[1]} | {d:+d} ({'aumenta' if d > 0 else 'reduz' if d < 0 else 'mantém'}) |")
    L += ["", "Maior cobertura **não** é interpretada como melhor desempenho: não há métrica validada para isso.", ""]
    # 2.6 faixa baixa com fatores de risco
    L += ["## Faixa baixa com condições de risco elegíveis", "", "| variante | estudantes (baixa, ≥1 fator) | folhas | acadêmica | financeira | mista |", "|---|---|---|---|---|---|"]
    for v in main_variants + ["B2_eps05_N5", "B3_N5"]:
        m = (stu.band == "baixa") & (stu[v] != "sem_fator")
        by = {d: int(((stu[v] == d) & m).sum()) for d in ("academica", "financeira", "mista")}
        L.append(f"| {v} | {int(m.sum())} | {stu[m].leaf.nunique()} | {by['academica']} | {by['financeira']} | {by['mista']} |")
    low = leaf_df[(leaf_df.band == "baixa") & (leaf_df["A_eps05"] != "sem_fator")].sort_values("n_train", ascending=False)
    L += ["", f"Folhas da faixa baixa com pelo menos uma condição de risco elegível (A, eps 0,05): {len(low)} de {int((leaf_df.band == 'baixa').sum())} folhas baixas.", "",
          "| folha | n treino | A | B1 eps05 N5 | B1 eps05 N10 | S_acad | S_fin | caminho (classes eps 0,05) |", "|---|---|---|---|---|---|---|---|"]
    for r in low.itertuples():
        L.append(f"| {r.leaf} | {r.n_train} | {r.A_eps05} | {r.B1_eps05_N5} | {r.B1_eps05_N10} | {r.S_aca_B1_eps05:.3f} | {r.S_fin_B1_eps05:.3f} | {r.path} |")
    low.drop(columns=[c for c in low.columns if c.startswith(("B2", "B3", "Afc"))]).to_csv(ROOT / cfg["f5"]["low_band_file"], index=False)
    L += ["", "A folha 7 (exemplo 1 da F4: faixa baixa com `aprovadas até 4` e `até 2` classificadas como risco) é um caso deste tipo.", ""]
    # sensibilidade das interpretações de B
    L += ["## Sensibilidade das interpretações de 'delta positivo acumulado' (B2, B3 contra B1)", "",
          "| comparação | estudantes com classe diferente | folhas diferentes |", "|---|---|---|"]
    for e in ("eps05", "eps02"):
        for n in (5, 10):
            b1 = f"B1_{e}_N{n}"; b2 = f"B2_{e}_N{n}"
            L.append(f"| B2 vs B1 ({e}, N={n}) | {int((stu[b1] != stu[b2]).sum())} | {stu[stu[b1] != stu[b2]].leaf.nunique()} |")
    for n in (5, 10):
        b3 = f"B3_N{n}"
        for e in ("eps05", "eps02"):
            b1 = f"B1_{e}_N{n}"
            L.append(f"| B3 vs B1 ({e}, N={n}) | {int((stu[b1] != stu[b3]).sum())} | {stu[stu[b1] != stu[b3]].leaf.nunique()} |")
    L += ["", "B3 não depende de eps; B2 e B3 são alternativas de sensibilidade, não propostas.", ""]
    L += ["## Concordância A contra B1 (mesmo eps)", "", "| comparação | estudantes com classe diferente | folhas diferentes |", "|---|---|---|"]
    for e in ("eps05", "eps02"):
        for n in (5, 10):
            a, b = f"A_{e}", f"B1_{e}_N{n}"
            L.append(f"| A vs B1 ({e}, N={n}) | {int((stu[a] != stu[b]).sum())} | {stu[stu[a] != stu[b]].leaf.nunique()} |")
    (ROOT / cfg["f5"]["report_file"]).write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L[:12])); print(fa, fa2, fc)


if __name__ == "__main__":
    main()
