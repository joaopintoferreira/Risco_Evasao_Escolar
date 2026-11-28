"""F9d: comparação humana C4 vs C2 (Q3 e Q2) com a chave aberta, só para juntar cada código de resposta à condição e ao estudante. DESCRITIVA e exploratória.

Fundamentação: Art. §4.8 (avaliação em três camadas; avaliação manual pelos dois autores); CLAUDE.md §10 (F9: C4 é uma segunda pergunta, separada da hipótese principal); docs/DECISIONS.md §3ak (F9d).
Não existe critério de decisão pré-registado para C4 contra C2 na avaliação humana (o §3ak só pré-regista a escolha do recuperador): nada aqui declara significância como prova. As notas são o
CONSENSO FINAL (`consenso_{q3,q2}_final.csv`; onde os avaliadores concordaram desde o início, a nota é a deles). Os CSV originais e os consensos não são alterados.
Emparelhamento: cada resposta C4 tem a sua C2 do mesmo estudante e da mesma pergunta (o prompt de base é o mesmo; C4 = C2 + materiais). Diferença C4 − C2 por estudante; bootstrap percentil
(10 000 reamostragens de pares, semente 42) e teste de sinais exato bilateral (empates excluídos): exploratórios, n pequeno, sem correção para comparações múltiplas.
Uso: `python -m src.eval.f9d_compare`.
"""
import csv
import json
import math
import random
import re
from collections import Counter
from pathlib import Path

import numpy as np

from src.common.config import ROOT, load_config
from src.eval import f9d_final as F
from src.eval import f9d_human as H
from src.eval import f9d_report as R
from src.eval.f9d_extra import repetition

HUMAN_DIR = ROOT / "experiments/f9/human"
KEY_DIR = ROOT / "experiments/f9/blind_key"
OUT_MD, OUT_JSON = HUMAN_DIR / "f9_comparacao_C2_C4.md", HUMAN_DIR / "f9_comparacao_C2_C4.json"
SHEETS = {"q3": "Q3", "q2": "Q2"}
A, B = F.A, F.B
BOOT, SEED = 10_000, 42
INDIRECT = {"Q4291", "Q5976"}                                   # itens com sinal indireto de condição (URL/fonte), indicados pelos autores
LABEL = {**H.SHORT, "servico_nomeado": "serviço nomeado (0/1, deteção heurística [I])"}


# ---------------------------------------------------------------- estatística exploratória
def sign_test(diffs: list) -> dict:
    """Teste de sinais exato bilateral (empates excluídos). p = min(1, 2·P(X ≤ min(+,−))) com X ~ Bin(n, 1/2)."""
    pos, neg = sum(d > 1e-12 for d in diffs), sum(d < -1e-12 for d in diffs); n = pos + neg
    if n == 0:
        return {"pos": 0, "neg": 0, "ties": len(diffs), "p": None}
    k = min(pos, neg)
    p = min(1.0, 2 * sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n)
    return {"pos": int(pos), "neg": int(neg), "ties": len(diffs) - n, "p": p}


def bootstrap_ci(diffs: list, b: int = BOOT, seed: int = SEED) -> tuple:
    """IC 95% percentil da média das diferenças (reamostragem de pares). Determinístico."""
    if not diffs:
        return (None, None)
    rng = np.random.default_rng(seed); x = np.asarray(diffs, float)
    means = rng.choice(x, size=(b, len(x)), replace=True).mean(axis=1)
    return (float(np.percentile(means, 2.5)), float(np.percentile(means, 97.5)))


def paired(c2: list, c4: list) -> dict:
    d = [b - a for a, b in zip(c2, c4)]
    if not d:
        return {"n": 0, "mean": None, "ci": (None, None), "sign": sign_test([])}
    return {"n": len(d), "mean": float(np.mean(d)), "ci": bootstrap_ci(d), "sign": sign_test(d)}


# ---------------------------------------------------------------- dados
def load_keys() -> dict:
    out = {}
    for sh in SHEETS:
        with open(KEY_DIR / f"chave_{sh}.csv", encoding="utf-8", newline="") as f:
            out[sh] = {r["codigo"]: r for r in csv.DictReader(f)}
    return out


def build_items(cfg=None) -> dict:
    """{folha: {código: {...}}} com condição, estudante, notas finais (consenso) e originais de cada avaliador, deteção de serviço nomeado, truncagem, loop e sinal indireto."""
    cfg = cfg or load_config(); data = H.load_all(); built = H.build(data); keys = load_keys(); D = R.Data(cfg)
    final = {sh: {(r["codigo"], r["criterio"]): r for r in F.read_rows(HUMAN_DIR / f"consenso_{sh}_final.csv")} for sh in SHEETS}
    out = {}
    for sh, q in SHEETS.items():
        no_service = {a["codigo"] for a in built[sh]["no_service"]}; items = {}
        for code, k in keys[sh].items():
            it = data[sh]["items"][code]; ans = it["joao"]["resposta"]; crit = list(H.CRITERIA[sh])
            rec = D.f9[(k["estudante"], "C4", q)] if k["condicao"] == "C4" else D.f8[(k["estudante"], "C2", q)]
            scores = {}
            for c in crit:
                v, org = F.final_value(sh, code, c, final, data)
                scores[c] = None if v == "N/A" else int(v)
            rp = repetition(ans); rep_obs = bool(re.search(r"repeti|loop", (it["joao"]["obs"] + " " + it["ebenezer"]["obs"]).lower()))
            items[code] = {"codigo": code, "estudante": k["estudante"], "condicao": k["condicao"], "scores": scores, "named": code not in no_service,
                           "joao": it["joao"]["scores"], "ebenezer": it["ebenezer"]["scores"], "truncada": bool(rec.get("hit_max_new_tokens")),
                           "loop": bool(rp["loop"] or rep_obs), "indireto": bool(R.TELLTALE.search(ans)) or code in INDIRECT}
        out[sh] = items
    return out


def pairs(items: dict) -> list:
    """[(item C2, item C4)] por estudante; levanta erro se algum estudante não tiver exatamente um C2 e um C4."""
    by = {}
    for it in items.values():
        by.setdefault(it["estudante"], {})[it["condicao"]] = it
    for s, d in by.items():
        if set(d) != {"C2", "C4"}:
            raise ValueError(f"estudante {s} sem par C2/C4: {sorted(d)}")
    return [(by[s]["C2"], by[s]["C4"]) for s in sorted(by)]


def value(it: dict, crit: str, who: str = "final"):
    """Nota de um item num critério. `who`: final (consenso), joao, ebenezer. Em A só há valor nas respostas com serviço nomeado (deteção heurística); `servico_nomeado` é 0/1."""
    if crit == "servico_nomeado":
        return int(it["named"])
    if crit == A and not it["named"]:
        return None
    return it["scores"][crit] if who == "final" else it[who][crit]


def crit_list(sheet: str) -> list:
    return ["servico_nomeado"] + list(H.CRITERIA[sheet])


def condition_stats(prs: list, sheet: str) -> dict:
    """{critério: {cond: {n, média, distribuição}}} sobre os pares dados (ambas as condições com o mesmo n por critério, exceto A, que só conta respostas nomeadas)."""
    out = {}
    for c in crit_list(sheet):
        out[c] = {}
        for cond, idx in (("C2", 0), ("C4", 1)):
            vals = [v for p in prs if (v := value(p[idx], c)) is not None]
            out[c][cond] = {"n": len(vals), "mean": float(np.mean(vals)) if vals else None, "dist": dict(sorted(Counter(vals).items()))}
    return out


def paired_stats(prs: list, sheet: str, who: str = "final") -> dict:
    out = {}
    for c in crit_list(sheet):
        d2, d4 = [], []
        for a, b in prs:
            va, vb = value(a, c, who), value(b, c, who)
            if va is not None and vb is not None:
                d2.append(va); d4.append(vb)
        out[c] = paired(d2, d4)
    return out


def subset(prs: list, exclude_students: set) -> list:
    return [p for p in prs if p[0]["estudante"] not in exclude_students]


def exclusion_sets(items_by_sheet: dict) -> dict:
    """Estudantes excluídos em cada sensibilidade: (a) respostas truncadas e de loop real; (b) sinal indireto de condição e C4 truncadas. Exclui-se o PAR (o estudante), nas duas condições."""
    out = {}
    for sh, items in items_by_sheet.items():
        a = {i["estudante"] for i in items.values() if i["truncada"] or i["loop"]}
        b = {i["estudante"] for i in items.values() if i["indireto"] or (i["truncada"] and i["condicao"] == "C4")}
        out[sh] = {"a": a, "b": b, "a_codes": sorted(i["codigo"] for i in items.values() if i["truncada"] or i["loop"]), "b_codes": sorted(i["codigo"] for i in items.values() if i["indireto"] or (i["truncada"] and i["condicao"] == "C4")),
                   "loop_codes": sorted(i["codigo"] for i in items.values() if i["loop"])}
    return out


# ---------------------------------------------------------------- relatório
def _f(v, d=2):
    return "–" if v is None else f"{v:.{d}f}".replace(".", ",")


def _sg(v, d=2):
    return "–" if v is None else (f"{v:+.{d}f}").replace(".", ",")


def _p(p):
    return "–" if p is None else (f"{p:.3f}" if p >= 0.001 else "<0,001").replace(".", ",")


def _dist(d):
    return " ".join(f"{k}:{n}" for k, n in d.items()) or "–"


def cond_table(stats: dict, ps: dict, sheet: str) -> list:
    L = ["| Critério | C2: n, média (distribuição) | C4: n, média (distribuição) | pares | diferença média C4−C2 (IC 95% bootstrap) | + / − / = | sinais p (exato) |", "|---|---|---|---|---|---|---|"]
    for c in crit_list(sheet):
        s2, s4, p = stats[c]["C2"], stats[c]["C4"], ps[c]
        L.append(f"| {LABEL[c]} | {s2['n']}, {_f(s2['mean'])} ({_dist(s2['dist'])}) | {s4['n']}, {_f(s4['mean'])} ({_dist(s4['dist'])}) | {p['n']} | {_sg(p['mean'])} [{_sg(p['ci'][0])}; {_sg(p['ci'][1])}] | "
                 f"{p['sign']['pos']}/{p['sign']['neg']}/{p['sign']['ties']} | {_p(p['sign']['p'])} |")
    return L


def short_table(ps: dict, sheet: str) -> list:
    L = ["| Critério | pares | diferença média C4−C2 | + / − / = | sinais p (exato) |", "|---|---|---|---|---|"]
    for c in crit_list(sheet):
        p = ps[c]
        L.append(f"| {LABEL[c]} | {p['n']} | {_sg(p['mean'])} | {p['sign']['pos']}/{p['sign']['neg']}/{p['sign']['ties']} | {_p(p['sign']['p'])} |")
    return L


def auto_metrics() -> dict:
    return json.loads((ROOT / "experiments/f9/analysis/f9d_results.json").read_text(encoding="utf-8"))


def render(res: dict) -> str:
    items, ex = res["items"], res["exclusions"]
    L = ["# F9d: comparação humana C2 vs C4 (Q3 e Q2), chave aberta", "",
         "> Gerado por `python -m src.eval.f9d_compare`. **Descritivo e exploratório.** Notas = consenso final (`consenso_{q3,q2}_final.csv`); onde os avaliadores concordaram desde o início, a nota é a deles. "
         "A chave foi aberta só para juntar cada código à condição e ao estudante. Nenhum CSV original nem consenso foi alterado. **Sem conclusões causais.**", "",
         "## 1. Critério de decisão pré-registado", "",
         "**Não existe.** `docs/DECISIONS.md` §3ak pré-regista a *regra de escolha do recuperador* (MRR@5, margem ≥ 0,05; resultado: BM25) e declara o objetivo geral da F9 («reduzir a invenção de serviços na Q3 sem degradar Q1/Q2», "
         "pergunta separada da hipótese principal), mas **não fixa nenhum limiar, métrica ou teste para comparar C4 com C2 na avaliação humana**. A comparação é, por isso, **descritiva**; os intervalos de bootstrap e os testes de sinais "
         "abaixo são exploratórios (15 pares, sem correção para comparações múltiplas) e **não são prova de significância**. Nota: o objetivo menciona Q1, que não tem avaliação humana; só Q3 e Q2 foram avaliadas.", "",
         "## 2. Dados e emparelhamento", ""]
    for sh, q in SHEETS.items():
        prs = res["pairs"][sh]; its = items[sh].values()
        L.append(f"- **{q}:** {len(its)} respostas = {len(prs)} estudantes × {{C2, C4}}; cada C4 tem o seu C2 do mesmo estudante e da mesma pergunta (o prompt de base é o mesmo; C4 = C2 + materiais recuperados). "
                 f"Truncadas: {', '.join(i['codigo'] + ' (' + i['condicao'] + ')' for i in its if i['truncada']) or 'nenhuma'}; loop real: {', '.join(ex[sh]['loop_codes']) or 'nenhum'}; sinal indireto de condição: {', '.join(sorted(i['codigo'] for i in its if i['indireto'])) or 'nenhum'}.")
    L += ["", "«Loop real» = resposta em que o detetor de repetição do F9d (`f9d_extra.repetition`) dispara **ou** um avaliador anotou repetição/loop; as duas são também respostas truncadas. "
          "**A (critério A)** só tem nota nas respostas com serviço nomeado (nas restantes o consenso é N/A); a deteção de «serviço nomeado» é heurística [I] (ver `f9_human_report.md`).", ""]
    for sh, q in SHEETS.items():
        prs = res["pairs"][sh]
        L += [f"## 3.{1 if sh == 'q3' else 2} {q}: notas por condição e diferenças C4 − C2 em pares (todas as respostas)", "",
              "Distribuição = contagem de respostas por nota. A diferença é calculada nos pares em que ambos os membros têm nota (em A, só pares com serviço nomeado nas duas respostas). "
              "IC = bootstrap percentil 95% (10 000 reamostragens, semente 42). Sinais: pares com C4 melhor / pior / igual; p exato bilateral, empates excluídos. **Exploratório.**", "",
              *cond_table(res["stats"][sh], res["paired"][sh], sh), ""]
        named = {c: sum(p[i]["named"] for p in prs) for c, i in (("C2", 0), ("C4", 1))}
        L += [f"**Taxa de respostas com serviço nomeado ({q}):** C2 {named['C2']}/{len(prs)} ({100 * named['C2'] / len(prs):.0f}%), C4 {named['C4']}/{len(prs)} ({100 * named['C4'] / len(prs):.0f}%). "
              f"No critério A, n por condição: C2 {res['stats'][sh][A]['C2']['n']}, C4 {res['stats'][sh][A]['C4']['n']}; pares com serviço nomeado nas duas: {res['paired'][sh][A]['n']}.", ""]
        if res["paired"][sh][A]["n"] == 0:
            c4a = res["stats"][sh][A]["C4"]
            L += [f"> **Atenção, critério A ({q}):** não há nenhum par com nota de A nas duas condições. Nas {res['stats'][sh]['servico_nomeado']['C2']['n'] - res['stats'][sh]['servico_nomeado']['C2']['dist'].get(1, 0)} respostas C2 sem serviço nomeado o consenso é N/A (bloco 1), e todas as C4 nomeiam serviços. "
                  f"O critério A só é observável em C4 ({c4a['dist'].get(1, 0)} de {c4a['n']} corretas e suportadas, média {_f(c4a['mean'])}); **não há diferença C4−C2 em A**, e a taxa de serviço nomeado separa as duas condições por completo (ver Limitações).", ""]
    L += ["## 4. Sensibilidade (cada uma como tabela à parte; exclui-se o PAR do estudante nas duas condições)", ""]
    for sh, q in SHEETS.items():
        for key, title in (("a", "(a) sem respostas truncadas nem de loop real"), ("b", "(b) sem as respostas com sinal indireto de condição e sem as C4 truncadas")):
            codes = ex[sh][key + "_codes"]
            L += [f"### 4{key}. {q}: {title}", "", f"Respostas que levam à exclusão do par: {', '.join(codes) or 'nenhuma'} → estudantes {', '.join(sorted(ex[sh][key])) or '–'}; pares restantes: {len(res['sens'][sh][key]['pairs'])}. "
                  + ("Em (a) e (b) o conjunto excluído é o mesmo nesta folha." if ex[sh]["a"] == ex[sh]["b"] else ""), "", *short_table(res["sens"][sh][key]["paired"], sh), ""]
        for who, name in (("joao", "só as notas originais do João"), ("ebenezer", "só as notas originais do Ebenézer")):
            L += [f"### 4c. {q}: {name} (todas as respostas; notas dadas antes da conciliação)", "", "Em A só entram as respostas com serviço nomeado (deteção heurística).", "", *short_table(res["sens"][sh][who], sh), ""]
        L += [f"**Direção por avaliador, {q} (sinal da diferença média C4−C2):** " + "; ".join(
            f"{LABEL[c]}: consenso {_sg(res['paired'][sh][c]['mean'])}, João {_sg(res['sens'][sh]['joao'][c]['mean'])}, Ebenézer {_sg(res['sens'][sh]['ebenezer'][c]['mean'])}" for c in crit_list(sh)
            if c != "servico_nomeado") + ".", ""]
    am = res["auto"]
    L += ["## 5. Relação descritiva com as métricas automáticas do F9d (não reanalisadas)", "",
          "Valores lidos de `experiments/f9/analysis/f9d_results.json` (30 estudantes por condição; a avaliação humana usa 15). São heurísticas [I] e medem coisas diferentes das notas humanas: servem só para pôr os dois lados lado a lado.", "",
          "| Pergunta | Métrica automática (C2 → C4) | Critério humano correspondente (diferença média C4−C2, consenso) |", "|---|---|---|"]
    for sh, q in SHEETS.items():
        o2, o4 = am["old"][f"C2|{q}"], am["old"][f"C4|{q}"]; n4 = am["new"][f"C4|{q}"]
        hum = res["paired"][sh]
        L.append(f"| {q} | sobreposição de fatores com o contexto recebido {_f(o2['overlap_received'])} → {_f(o4['overlap_received'])}; respostas que nomeiam a faixa {o2['names_band']} → {o4['names_band']} de 30 | "
                 f"consistência com o contexto {_sg(hum['consistencia_contexto_0_2']['mean'])}" + (f"; sem fatores inventados {_sg(hum[F.R4]['mean'])}" if sh == "q2" else "") + " |")
        L.append(f"| {q} | C4: entidades de serviço fora do corpus em {n4['entities_outside_corpus']} de 30 respostas; fora dos materiais em {n4['entities_outside_materials']}; serviço de outro campus sem ressalva (f) em {n4['other_campus_as_available']} | "
                 f"A (serviços corretos) {_sg(hum[A]['mean'])} em {hum[A]['n']} pares; B (sem serviço inventado) {_sg(hum[B]['mean'])} |")
    L += ["", "Leitura descritiva: os dois lados medem aspetos diferentes (a sobreposição de palavras-chave com o caminho não é a nota de consistência; «fora do corpus» não é o critério B). Qualquer relação entre eles fica como pergunta em aberto, não como conclusão.", "",
          "## 6. Limitações", "",
          "- **Avaliação cega parcial:** a folha não diz a condição, mas a heurística de serviço nomeado separa as condições por completo (nomeiam serviços 15 de 15 respostas C4 e 0 de 15 C2, em cada folha): um avaliador pode reconhecer a condição só por haver nomes próprios. "
          "Além disso, 2 de 30 itens da Q3 têm sinal indireto (URL/fonte).",
          "- **n pequeno:** 15 estudantes (15 pares) por folha; em A, 15 respostas nomeadas por condição no máximo, e menos em pares. Os ICs são largos e os testes de sinais têm pouca potência.",
          "- **Mesma amostra de estudantes** em C2 e C4 (e em todas as comparações): os pares não são independentes entre critérios nem entre perguntas; os 15 estudantes repetem contextos de risco semelhantes.",
          "- **Estilos sistemáticos dos avaliadores:** há avaliadores constantes em vários critérios (ver `f9_human_report.md`); o consenso resolve divergências, mas a concordância inicial foi baixa em A e consistência.",
          "- **Regras afinadas depois de ver casos:** as regras R1–R5 da F8, as regras A/B e os blocos de proposta foram refinados com os casos divergentes à vista; os 4 blocos aceites e as decisões manuais (127 células) foram tomados pelos autores com a chave fechada (cegos à condição), mas depois de ler as respostas e as observações.",
          "- **A depende de uma deteção heurística** de «serviço nomeado» (as respostas sem serviço nomeado ficam fora de A); a taxa de serviço nomeado herda essa heurística.",
          f"- **Truncagens:** {sum(i['truncada'] for sh in items for i in items[sh].values())} respostas truncadas nas duas folhas ({', '.join(f'{sh.upper()}: ' + str(sum(i['truncada'] for i in items[sh].values())) for sh in items)}; todas C4); a F8 não teve nenhuma.",
          "- **Duas perguntas apenas** (Q3 e Q2), um modelo (Llama 3.1 8B NF4) e temperatura 0; corpus da UFSC Araranguá com o modelo preditivo treinado em dados de Portugal (cenário ilustrativo).", "",
          "## 7. Perguntas em aberto", "",
          "- O critério A só existe em C4 (em C2 todas as respostas são N/A): como comparar o que as duas condições fazem com os serviços? A taxa de serviço nomeado (0% contra 100%) e a precisão de A em C4 (60% na Q3, 80% na Q2) são leituras distintas; o que os autores querem comparar? Seria preciso um critério que também pontue as respostas C2 sem nome próprio (por exemplo, o B, que ficou em 1 nas duas condições).",
          "- Que direção/limiar contaria como «melhoria» para a pergunta da F9 (menos invenção de serviços sem degradar o resto)? Não está pré-registado; fixá-lo agora seria posterior aos dados.",
          "- A redução de B ou o aumento de A em C4 depende dos materiais recuperados (sempre os mesmos chunks em muitos prompts) ou da formulação das regras do RAG? Esta análise não separa as duas explicações.",
          "- As diferenças em consistência e causas inferidas dependem do estilo mais longo de C4 (mais frases, mais oportunidades de erro)? Falta controlar o comprimento.",
          "- Vale replicar com mais estudantes ou com a Q1 antes de comunicar uma direção?", ""]
    return "\n".join(L)


def compute(cfg=None) -> dict:
    ibs = build_items(cfg); ex = exclusion_sets(ibs); res = {"items": ibs, "exclusions": ex, "pairs": {}, "stats": {}, "paired": {}, "sens": {}, "auto": auto_metrics()}
    for sh in SHEETS:
        prs = pairs(ibs[sh]); res["pairs"][sh] = prs
        res["stats"][sh], res["paired"][sh] = condition_stats(prs, sh), paired_stats(prs, sh)
        sens = {}
        for key in ("a", "b"):
            sub = subset(prs, ex[sh][key]); sens[key] = {"pairs": sub, "paired": paired_stats(sub, sh), "stats": condition_stats(sub, sh)}
        for who in ("joao", "ebenezer"):
            sens[who] = paired_stats(prs, sh, who)
        res["sens"][sh] = sens
    return res


def to_json(res: dict) -> dict:
    def clean(x):
        if isinstance(x, dict):
            return {str(k): clean(v) for k, v in x.items()}
        if isinstance(x, (list, tuple)):
            return [clean(v) for v in x]
        return x
    return clean({"paired": res["paired"], "stats": res["stats"], "exclusions": {sh: {k: sorted(v) if isinstance(v, set) else v for k, v in d.items()} for sh, d in res["exclusions"].items()},
                  "sensitivity": {sh: {k: (v["paired"] if isinstance(v, dict) and "paired" in v else v) for k, v in s.items()} for sh, s in res["sens"].items()},
                  "seed": SEED, "bootstrap": BOOT})


def main():
    res = compute()
    OUT_MD.write_text(render(res), encoding="utf-8")
    OUT_JSON.write_text(json.dumps(to_json(res), ensure_ascii=False, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    print("ok:", OUT_MD.name, {sh: len(p) for sh, p in res["pairs"].items()})


if __name__ == "__main__":
    main()
