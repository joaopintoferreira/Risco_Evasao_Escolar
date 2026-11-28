"""F3: artefactos do caminho de decisão. Uso: `python -m src.explain.build_f3`.

Escreve: data/processed/f3_tree_nodes.json (identidade e contagens por nó), reports/f3_path_types.csv (tipos de caminho = folhas,
com contagens no TREINO) e reports/f3_report.md. Só treino; o hold-out não é referenciado. Sem atributos protegidos (M2).
"""
import json
import sys

import numpy as np
import pandas as pd
import sklearn

from src.common.config import ROOT, load_config, set_seed
from src.data.catalog import load_catalog
from src.explain.path import StudentPath, band_of, classify, extract_path
from src.explain.tree import artifact_path, build_final_tree, node_table, verify_identity


def main():
    cfg = load_config(); set_seed(cfg["seed"])
    eps, eps_alt, cuts = cfg["f3"]["eps"], cfg["f3"]["eps_alt"], cfg["bands"]["cuts"]
    ft = build_final_tree(cfg); cat = {f["nome"]: f for f in load_catalog(cfg)}
    ap = artifact_path(cfg)
    if ap.exists():
        verify_identity(ft, cfg)
    else:
        ap.write_text(json.dumps({
            "tree_sha256": ft.sha256, "sklearn_version": sklearn.__version__, "python": sys.version.split()[0],
            "final_model": cfg["final_model"], "n_train": int(len(ft.train_pos)), "columns": ft.columns,
            "csv_sha256": json.loads((ROOT / cfg["paths"]["split_file"]).read_text())["meta"]["csv_sha256"],
            "nodes": node_table(ft), "origem_contagens": "observações de treino que chegam ao nó; frações NÃO ponderadas"},
            indent=1, ensure_ascii=False), encoding="utf-8")
    leaves = ft.model.apply(ft.X_train)
    rows = []
    for leaf in sorted(set(leaves.tolist())):
        idx = int(np.flatnonzero(leaves == leaf)[0])
        sp: StudentPath = extract_path(ft, ft.X_train[idx], "x", eps, cuts)
        feats = [c.feature for c in sp.conditions]
        fin = any(cat[f]["dimensao"] == "financeira" for f in feats); aca = any(cat[f]["dimensao"] == "academica" for f in feats)
        fin_r = any(cat[c.feature]["dimensao"] == "financeira" and c.klass == "risco" for c in sp.conditions)
        aca_r = any(cat[c.feature]["dimensao"] == "academica" and c.klass == "risco" for c in sp.conditions)
        n_leaf = int((leaves == leaf).sum())
        assert n_leaf == sp.n_leaf
        rows.append({"leaf_id": leaf, "path": sp.signature(), "n_conditions": len(feats), "n_train": n_leaf,
                     "n_dropout_train": int(ft.pos[leaf]), "frac_dropout_leaf": float(ft.frac[leaf]), "band": sp.band,
                     "has_financial_attr": fin, "has_academic_attr": aca, "has_credited": any("credited" in f for f in feats),
                     "mixed_presence": fin and aca, "has_financial_risk_cond": fin_r, "has_academic_risk_cond": aca_r, "mixed_risk_cond": fin_r and aca_r, "n_risk_cond": sum(c.klass == "risco" for c in sp.conditions),
                     "n_protective_cond": sum(c.klass == "protetor" for c in sp.conditions)})
    pt = pd.DataFrame(rows); pt.to_csv(ROOT / cfg["f3"]["path_types_file"], index=False)
    assert pt.n_train.sum() == len(ft.train_pos) == 3539

    # sensibilidade eps 0,02 vs 0,05: arestas da árvore e passos de estudantes de treino
    t = ft.model.tree_; edges = []
    for p in range(t.node_count):
        for c in (t.children_left[p], t.children_right[p]):
            if c != -1:
                d = float(ft.frac[c] - ft.frac[p]); edges.append((p, c, d, classify(d, eps_alt), classify(d, eps)))
    changed = [e for e in edges if e[3] != e[4]]
    step_changed = 0; steps_total = 0
    for leaf, n_leaf in zip(pt.leaf_id, pt.n_train):
        node = leaf; chain = []
        parent = {c: p for p in range(t.node_count) for c in (t.children_left[p], t.children_right[p]) if c != -1}
        while node in parent:
            chain.append((parent[node], node)); node = parent[node]
        steps_total += n_leaf * len(chain)
        step_changed += n_leaf * sum(1 for (p, c) in chain if classify(ft.frac[c] - ft.frac[p], eps_alt) != classify(ft.frac[c] - ft.frac[p], eps))
    from collections import Counter
    trans = Counter(f"{e[3]} → {e[4]}" for e in changed)

    def share(mask): return int(pt[mask].n_train.sum())
    L = ["# F3: caminho de decisão da árvore final", "",
         "Gerado por `python -m src.explain.build_f3`. **Só dados de treino; o hold-out não foi aberto nem lido.**", "",
         "## Árvore", "",
         f"- Hash estrutural: `{ft.sha256}`", f"- Hiperparâmetros: {cfg['final_model']['scenario']}/{cfg['final_model']['feature_set']}, profundidade {cfg['final_model']['max_depth']}, min_samples_leaf {cfg['final_model']['min_samples_leaf']}, class_weight {cfg['final_model']['class_weight']}, seed {cfg['final_model']['random_state']}",
         f"- Nós: {t.node_count}; folhas: {len(pt)}; estudantes de treino: {len(ft.train_pos)}",
         "- Identidade: não existia artefacto serializado da árvore da F2. Reconstruída de forma determinística e verificada contra o código usado no hold-out (`tests/test_explain.py`).", "",
         f"## Classificação das condições (eps = {eps}, decisão nova [P]) e sensibilidade com eps = {eps_alt}", "",
         f"- Arestas da árvore (pai → filho): {len(edges)}; mudam de classe: **{len(changed)}** ({dict(trans) or 'nenhuma'}).",
         f"- Passos de caminho dos {len(ft.train_pos)} estudantes de treino: {steps_total}; mudam de classe: **{step_changed}** ({100*step_changed/steps_total:.1f}%).",
         "- A classificação descreve a variação da fração observada de Dropout no nó, não um efeito causal.", "",
         "## Tipos de caminho = folhas (contagens no treino)", "",
         f"Total de estudantes de treino: {int(pt.n_train.sum())} (= conjunto de treino disponível).", "",
         "| folha | n treino | faixa | condições | financeiro (presença) | acadêmico (presença) | credited | misto (presença) | risco financeiro | risco acadêmico |", "|---|---|---|---|---|---|---|---|---|---|"]
    for r in pt.sort_values("n_train", ascending=False).itertuples():
        L.append(f"| {r.leaf_id} | {r.n_train} | {r.band} | {r.n_conditions} | {'sim' if r.has_financial_attr else 'não'} | {'sim' if r.has_academic_attr else 'não'} | {'sim' if r.has_credited else 'não'} | {'sim' if r.mixed_presence else 'não'} | {'sim' if r.has_financial_risk_cond else 'não'} | {'sim' if r.has_academic_risk_cond else 'não'} |")
    L += ["", "## Resumos (treino)", "",
          "Contagens descritivas: presença de atributos (qualquer classe) e presença de condições classificadas como risco (eps = 0,05). **Não é a dimensão de risco da F5**, que continua por fazer.", "",
          "| grupo | folhas | estudantes |", "|---|---|---|"]
    for nm, m in (("faixa baixa", pt.band == "baixa"), ("faixa média", pt.band == "média"), ("faixa alta", pt.band == "alta"),
                  ("com atributo financeiro no caminho", pt.has_financial_attr), ("com credited no caminho", pt.has_credited),
                  ("misto (acadêmico e financeiro presentes)", pt.mixed_presence), ("com condição de RISCO financeira", pt.has_financial_risk_cond), ("com condição de RISCO acadêmica", pt.has_academic_risk_cond),
                  ("com condições de risco acadêmica E financeira", pt.mixed_risk_cond), ("só acadêmico", pt.has_academic_attr & ~pt.has_financial_attr),
                  ("só financeiro", pt.has_financial_attr & ~pt.has_academic_attr)):
        L.append(f"| {nm} | {int(m.sum())} | {share(m)} |")
    (ROOT / cfg["f3"]["report_file"]).write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L[:22]))


if __name__ == "__main__":
    main()
