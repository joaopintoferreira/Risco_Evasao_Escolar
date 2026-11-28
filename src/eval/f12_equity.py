"""F12: auditoria de equidade mínima, descritiva, só com predições OUT-OF-FOLD do treino (n = 3 539).

Fundamentação: CLAUDE.md §7.6 (atributos protegidos só em auditoria de equidade, etapa separada), §10 (F12); docs/DECISIONS.md §3an.
Os atributos protegidos são lidos do catálogo (`protegido: true`) e servem SÓ para agrupar; não entram no modelo, no contexto nem na interface.
O hold-out NÃO é aberto. Sem testes de hipótese, sem afirmações causais. Intervalos de Wilson a 95%.
Marcas: [V] = calculado agora a partir de dados do repositório com o código do repositório; [R] = rótulo de código vindo de documentação não reverificada.
Gera `reports/f12_equidade.md`. Uso: `python -m src.eval.f12_equity`.
"""
import numpy as np
import pandas as pd

from src.common.config import ROOT, load_config, set_seed
from src.data.catalog import load_catalog, select_columns
from src.data.loader import binary_target, load_raw
from src.data.split import cv_folds, train_indices
from src.dimension.build_f5 import compute_all
from src.eval.f12_consolidate import commit_of, f
from src.models.band_rates import band_of
from src.models.evaluate import oof_scores
from src.models.run_f2 import wilson

REPORT = "reports/f12_equidade.md"
MIN_N = 30
MAIN_VARIANT = "B1_eps05_N10"
LABELS = {  # [R] Realinho et al. 2022, Tabelas A1 e A8–A10; ver reports/f12_dicionario_variaveis.md
    "Gender": {0: "feminino", 1: "masculino"},
    "Marital status": {1: "solteiro", 2: "casado", 3: "viúvo", 4: "divorciado", 5: "união de fato", 6: "separado legalmente"},
    "International": {0: "não", 1: "sim"},
    "Educational special needs": {0: "não", 1: "sim"},
}
AGE_BINS = [(17, 19, "17–19"), (20, 24, "20–24"), (25, 29, "25–29"), (30, 200, "30 ou mais")]  # cortes de análise, só para esta auditoria


def pct(k, n):
    lo, hi = wilson(k, n)
    return f"{100 * k / n:.1f}% [{100 * lo:.1f}; {100 * hi:.1f}] ({k}/{n})".replace(".", ",") if n else "–"


def groups(df: pd.DataFrame, protected: list) -> dict:
    """{atributo: [(rótulo, máscara, nota)]}; grupos com n < MIN_N vão para a lista de omitidos."""
    out = {}
    for a in protected:
        v = df[a]; items = []
        if a == "Age at enrollment":
            for lo, hi, lab in AGE_BINS:
                items.append((f"{lab} anos", ((v >= lo) & (v <= hi)).to_numpy()))
        else:
            codes = v.value_counts().index.tolist()
            codes = sorted(codes, key=lambda c: -int((v == c).sum()))
            big = [c for c in codes if int((v == c).sum()) >= MIN_N]
            small = [c for c in codes if c not in big]
            for c in big:
                lab = LABELS.get(a, {}).get(c)
                items.append((f"código {c}" + (f" ({lab}) [R]" if lab else ""), (v == c).to_numpy()))
            if small and len(big) >= 1 and int(v.isin(small).sum()) >= MIN_N:
                items.append((f"restantes códigos agrupados ({', '.join(str(c) for c in small)})", v.isin(small).to_numpy()))
        out[a] = items
    return out


def compute() -> dict:
    cfg = load_config(); set_seed(cfg["seed"])
    fm, cuts = cfg["final_model"], cfg["bands"]["cuts"]
    thr = {"F2": cfg["classification_thresholds"]["value_f2"], "F1": cfg["classification_thresholds"]["value_f1"]}
    df = load_raw(cfg); y_all = binary_target(df, cfg).to_numpy()
    tr = np.array(train_indices(cfg)); y = y_all[tr]; dtr = df.iloc[tr].reset_index(drop=True)
    cols = select_columns(load_catalog(cfg), fm["scenario"], fm["feature_set"])
    s, _ = oof_scores(f"DT-{fm['max_depth']}", cfg["seed"], dtr[cols].to_numpy(float), y, cv_folds(cfg), tr)
    stu = compute_all(cfg)["students"]
    assert (stu.record_id.to_numpy() == np.array([f"UCI-{int(p):04d}" for p in tr])).all()
    dim = stu[MAIN_VARIANT].to_numpy(); band = np.array([band_of(x, cuts) for x in s])
    protected = [e["nome"] for e in load_catalog(cfg) if e["protegido"]]
    assert not set(protected) & set(cols), "atributo protegido no modelo"
    return {"cfg": cfg, "thr": thr, "y": y, "s": s, "dim": dim, "band": band, "protected": protected, "groups": groups(dtr, protected),
            "cols": cols, "dtr": dtr}


def metrics(y, s, m, t):
    yy, flag = y[m], s[m] >= t
    n, pos = int(m.sum()), int(yy.sum()); neg = n - pos
    return {"n": n, "pos": pos, "flag": int(flag.sum()), "tp": int((flag & (yy == 1)).sum()), "fp": int((flag & (yy == 0)).sum()), "neg": neg}


def render() -> str:
    R = compute(); y, s, dim, band, thr = R["y"], R["s"], R["dim"], R["band"], R["thr"]
    allm = np.ones(len(y), bool)
    src = commit_of("configs/config.yaml", "data/processed/split_indices.json", "catalog/feature_catalog.yaml")
    L = ["# F12: auditoria de equidade mínima (descritiva)", "",
         "> Gerado por `python -m src.eval.f12_equity`. **Descritivo**: sem testes de hipótese e sem afirmações causais. Os grupos servem só para agrupar predições; os atributos protegidos **não entram** no modelo, no contexto do LLM nem na interface.", "",
         "## 1. Método", "",
         f"- Fonte dos dados: `data/raw/student_dropout_academic_success.csv.csv` (hash verificado pelo loader) e {src}. [V]",
         f"- Unidade: os {len(y)} estudantes do conjunto de **treino** (n = 3 539); predições **out-of-fold** (CV estratificada de 5 folds, árvore de profundidade 5, S2/M2). **O hold-out não foi aberto.** [V]",
         f"- Score: fração não ponderada de Dropout na folha. Predito Dropout = score ≥ limiar. Limiares fixados antes da F2: **F2 = {f(thr['F2'], 3)}** e **F1 = {f(thr['F1'], 3)}** (`configs/config.yaml`). [V]",
         "- Métricas por grupo, com IC 95% de Wilson entre colchetes e contagens entre parênteses: **taxa de sinalização** = previstos Dropout / n; **recall** = verdadeiros positivos / Dropout reais do grupo; **taxa de falsos positivos (FPR)** = previstos Dropout / não-Dropout reais do grupo. Dropout real inclui apenas `Target = Dropout`; Graduate e Enrolled são não-Dropout (D2). [V]",
         f"- Só se apresentam grupos com n ≥ {MIN_N}. Códigos raros são agrupados em «restantes» quando a soma chega a {MIN_N}; os demais ficam listados como omitidos. Rótulos de código marcados [R] vêm de Realinho et al. (2022), não reverificados aqui. A idade usa cortes de análise definidos só para esta auditoria (17–19, 20–24, 25–29, 30 ou mais). [V]",
         "- Dimensão do risco: classificação por regra (B1, eps = 0,05, N = 10 pp) a partir do caminho na **árvore final treinada em todo o treino** (a árvore final vê estes estudantes no treino; a faixa vem do score OOF, a dimensão vem da folha da árvore final). [V]", ""]
    tot = {t: metrics(y, s, allm, thr[t]) for t in thr}
    L += ["## 2. Todos os estudantes de treino (referência)", "",
          "| Limiar | Sinalização | Recall | FPR |", "|---|---|---|---|"]
    for t in thr:
        m = tot[t]; L.append(f"| {t} ({f(thr[t], 3)}) | {pct(m['flag'], m['n'])} | {pct(m['tp'], m['pos'])} | {pct(m['fp'], m['neg'])} |")
    L += [f"| prevalência de Dropout | {pct(int(y.sum()), len(y))} | | |", ""]
    omitted = []
    for k, a in enumerate(R["protected"], 3):
        items = R["groups"][a]
        L += [f"## {k}. Atributo protegido: `{a}`", ""]
        v = R["dtr"][a]
        covered = np.zeros(len(y), bool)
        for _, m in items: covered |= m
        miss = sorted({int(c) for c in v[~covered]})
        if miss:
            omitted.append(f"`{a}`: códigos {', '.join(str(c) for c in miss)} (n = {int((~covered).sum())} no total, abaixo de {MIN_N}).")
        if not items:
            L += ["Nenhum grupo com n suficiente.", ""]; continue
        L += ["### 3.x Sinalização, recall e FPR".replace("3.x", f"{k}.1"), "",
              "| Grupo | n | Dropout real | Limiar | Sinalização | Recall | FPR |", "|---|---|---|---|---|---|---|"]
        for lab, m in items:
            for t in thr:
                x = metrics(y, s, m, thr[t])
                L.append(f"| {lab} | {x['n']} | {pct(x['pos'], x['n'])} | {t} | {pct(x['flag'], x['n'])} | {pct(x['tp'], x['pos'])} | {pct(x['fp'], x['neg'])} |")
        L += ["", f"### {k}.2 Distribuição por faixa e por dimensão (% do grupo, contagens entre parênteses)", "",
              "| Grupo | n | baixa | média | alta | acadêmica | financeira | mista | sem fator |", "|---|---|---|---|---|---|---|---|---|"]
        for lab, m in items:
            n = int(m.sum())
            cells = [f"{100 * int((band[m] == b).sum()) / n:.1f}% ({int((band[m] == b).sum())})".replace(".", ",") for b in ("baixa", "média", "alta")]
            cells += [f"{100 * int((dim[m] == d).sum()) / n:.1f}% ({int((dim[m] == d).sum())})".replace(".", ",") for d in ("academica", "financeira", "mista", "sem_fator")]
            L.append(f"| {lab} | {n} | " + " | ".join(cells) + " |")
        L.append("")
    L += ["## Grupos omitidos por n < 30", ""] + ([f"- {o}" for o in omitted] or ["- nenhum"]) + [""]
    L += ["## Como ler, e limites", "",
          "- Os intervalos de Wilson de grupos pequenos são **largos** (por exemplo, com n próximo de 30 a amplitude passa de 30 pontos percentuais); diferenças entre grupos dentro dos intervalos **não** permitem concluir que haja diferença nem que não haja.",
          "- Diferenças de sinalização entre grupos podem refletir diferenças na taxa real de Dropout do grupo; por isso o recall e o FPR aparecem à parte. Nada aqui explica **porquê** um grupo difere (sem análise causal).",
          "- Em grupos pequenos, poucos estudantes definem as contagens; um único registo altera visivelmente a taxa.", "",
          "## Limitações", "",
          "1. **Proxies:** o modelo M2 usa só variáveis acadêmicas e financeiras, mas estas podem correlacionar com atributos protegidos (por exemplo, bolsa, mensalidade e desempenho). Excluir o atributo do modelo não garante equidade nem a mede. [I]",
          "2. **Interseccionalidade não avaliada:** os grupos são analisados um atributo de cada vez; cruzamentos (por exemplo, sexo × idade) não foram feitos e teriam n muito menor. [V]",
          "3. **Contexto específico:** dados de uma instituição portuguesa (Instituto Politécnico de Portalegre); os resultados não se transferem para outro contexto, nem para a UFSC. [R: CLAUDE.md §4]",
          "4. **Só treino e OOF:** não há confirmação em dados fora do treino; o hold-out foi aberto uma vez para outro fim e não é reutilizado aqui. [V]",
          "5. **Limiares e faixas não otimizados por grupo;** os limiares foram fixados antes, no conjunto agregado. [V]",
          "6. **Dimensão** vem da árvore final treinada com estes estudantes (não é OOF), ao contrário da faixa. [V]",
          "7. **Idade:** cortes definidos para esta auditoria, sem justificativa externa [P]. **Nacionalidade e estado civil:** códigos raros agrupados ou omitidos; os rótulos [R] não foram reverificados. [R]",
          "8. **Enrolled** conta como não-Dropout (D2); seu desfecho final é desconhecido. [V]", ""]
    return "\n".join(L)


def main():
    (ROOT / REPORT).write_text(render() + "\n", encoding="utf-8")
    print(f"escrito {REPORT}")


if __name__ == "__main__":
    main()
