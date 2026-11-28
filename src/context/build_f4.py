"""F4: seis contextos reais de treino para revisão humana. Uso: `python -m src.context.build_f4`.

Seleção original (mantida fixa; FIXED_EXAMPLES): declarada ANTES de escolher (sem escolha manual): para cada requisito, por esta ordem, sorteou-se (seed de configs/config.yaml)
uma folha ainda não usada, uniformemente entre as folhas elegíveis (diversidade de caminhos, sem ponderar pelo tamanho), e depois um
estudante de treino dessa folha. Requisitos: (1) faixa baixa; (2) faixa média; (3) faixa alta; (4) caminho com fator financeiro =
condição classificada como risco sobre atributo financeiro; (5) caminho que passa por `credited`; (6) caminho misto = condições de risco
acadêmica E financeira. Um exemplo pode cumprir vários. Só treino; hold-out não referenciado; sem LLM.
"""
import numpy as np

from src.common.config import ROOT, load_config, set_seed
from src.context.builder import build_context
from src.data.catalog import load_catalog
from src.data.loader import load_raw
from src.explain.path import extract_path, load_band_rates, record_id
from src.explain.tree import build_final_tree


# Seleção original (sorteio com seed 42, uma folha por requisito, sem escolha manual): mantida FIXA por decisão do utilizador.
FIXED_EXAMPLES = [("faixa baixa", 3023, 7), ("faixa média", 2050, 26), ("faixa alta", 3854, 13),
                  ("fator financeiro (condição de risco financeira)", 3586, 4), ("passa por credited", 284, 40),
                  ("misto (risco acadêmico e financeiro)", 4326, 20)]


def leaf_info(sp, cat):
    risk = lambda dim: any(cat[c.feature]["dimensao"] == dim and c.klass == "risco" for c in sp.conditions)
    return {"band": sp.band, "fin": risk("financeira"), "aca": risk("academica"), "credited": any("credited" in c.feature for c in sp.conditions)}


def main():
    cfg = load_config(); set_seed(cfg["seed"])
    eps, cuts = cfg["f3"]["eps"], cfg["bands"]["cuts"]
    ft = build_final_tree(cfg, load_raw(cfg)); cat = {f["nome"]: f for f in load_catalog(cfg)}; rates = load_band_rates(cfg)
    leaves = ft.model.apply(ft.X_train)
    reps = {int(lf): extract_path(ft, ft.X_train[int(np.flatnonzero(leaves == lf)[0])], "x", eps, cuts) for lf in sorted(set(leaves.tolist()))}
    info = {lf: leaf_info(sp, cat) for lf, sp in reps.items()}
    slots = [("faixa baixa", lambda i: i["band"] == "baixa"), ("faixa média", lambda i: i["band"] == "média"),
             ("faixa alta", lambda i: i["band"] == "alta"), ("fator financeiro (condição de risco financeira)", lambda i: i["fin"]),
             ("passa por credited", lambda i: i["credited"]), ("misto (risco acadêmico e financeiro)", lambda i: i["fin"] and i["aca"])]
    picks = []
    for name, pos, expected_leaf in FIXED_EXAMPLES:  # os MESMOS seis estudantes; sem novo sorteio
        idx = int(np.flatnonzero(ft.train_pos == pos)[0])
        lf = int(leaves[idx]); assert lf == expected_leaf, f"{record_id(pos)}: folha {lf} != {expected_leaf}"
        picks.append((name, lf, idx))
    L = ["# F4: seis contextos reais do conjunto de treino (revisão humana)", "",
         "**Todos os textos abaixo foram gerados deterministicamente por código (`src/context/builder.py`), sem LLM.** "
         "Registos do conjunto de TREINO; o hold-out não foi consultado. Identificadores técnicos anonimizados (posição 0-based no CSV).", "",
         "Seleção (declarada antes, seed 42, sorteio por requisito, sem escolha manual): ver docstring de `src/context/build_f4.py`. "
         "Os seis estudantes são os mesmos da primeira versão (mantidos fixos); só a apresentação dos blocos foi corrigida.", ""]
    cover = {"baixa": False, "média": False, "alta": False, "financeiro": False, "credited": False, "misto": False}
    for k, (name, lf, idx) in enumerate(picks, 1):
        if lf is None:
            L += [f"## Exemplo {k} — {name}", "", "Nenhuma folha elegível.", ""]; continue
        sp = extract_path(ft, ft.X_train[idx], record_id(ft.train_pos[idx]), eps, cuts); ctx = build_context(sp, cat, rates, eps); inf = info[lf]
        cover[sp.band] = True; cover["financeiro"] |= inf["fin"]; cover["credited"] |= inf["credited"]; cover["misto"] |= inf["fin"] and inf["aca"]
        L += [f"## Exemplo {k} — {name} — {sp.record_id}", "", f"Faixa: **{sp.band}**. Texto gerado deterministicamente, sem LLM.", "", "```text", ctx.render(), "```", "",
              "**Resumo técnico (auditoria, não faz parte do contexto):**", "",
              f"- Folha {sp.leaf}: {sp.n_leaf} estudantes de treino; fração não ponderada de Dropout na folha = {sp.frac_leaf:.3f} (interna; define a faixa pelos cortes {cuts}).",
              f"- Taxa OOF da faixa usada no texto: {100 * ctx.band_rate:.1f}% (n = {ctx.band_n}).", "- Caminho real (decision_path), pai → filho:"]
        for i, c in enumerate(sp.conditions, 1):
            L.append(f"  {i}. nó {c.parent} → {c.child}: `{c.feature} {c.op} {c.threshold:.4g}` (valor do estudante: {c.observed:g}); "
                     f"treino {c.n_parent} → {c.n_child}; fração de Dropout {c.frac_parent:.3f} → {c.frac_child:.3f}; delta {c.delta:+.3f}; **{c.klass}**")
        L.append("- Fatores acionáveis agregados no contexto (uma linha por variável; delta líquido do ponto inicial ao final): " +
                 ("; ".join(f"{c.text} [{c.klass}, delta líquido {c.delta_net:+.3f}]" for c in ctx.actionable) or "nenhum"))
        if inf["credited"]:
            L.append("- **Passa por `credited`:** a condição é explicativa, mas **não acionável** (não aparece no bloco de fatores acionáveis nem como ação).")
        L.append("")
    L += ["## Cobertura dos requisitos", "", "| requisito | coberto |", "|---|---|"] + [f"| {k} | {'sim' if v else 'NÃO'} |" for k, v in cover.items()]
    (ROOT / cfg["f4"]["examples_file"]).write_text("\n".join(L) + "\n", encoding="utf-8")
    print(cover, [(n, lf, idx) for n, lf, idx in picks])


if __name__ == "__main__":
    main()
