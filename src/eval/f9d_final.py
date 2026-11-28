"""F9d: junta as decisões manuais dos autores às células pendentes, gera o consenso FINAL (Q3 e Q2) e uma verificação cruzada só de leitura.

Fundamentação: Art. §4.8 (avaliação manual pelos dois autores; concordância e consenso); docs/DECISIONS.md §3ak (F9d) e §3ai (método de consenso da F8). Entradas: `pendentes_{q3,q2}.csv`
(lista gerada), `pendentes_{q3,q2}_decidido.csv` (decisão dos autores; colunas Código, Critério, Nota Consensual, Justificativa), `consenso_{q3,q2}.csv` e as quatro folhas originais de
avaliação (só leitura, para o acordo entre avaliadores). Saídas NOVAS: `consenso_{q3,q2}_final.csv` e `f9_verificacao_cruzada.md`. Nenhum ficheiro existente é alterado e a chave
(`blind_key/`) não é aberta. A verificação cruzada NÃO corrige nada: só mostra, para as justificativas que dizem que o defeito é punido noutro critério, o valor final desse outro critério.
Uso: `python -m src.eval.f9d_final`.
"""
import csv
import re
from pathlib import Path

from src.common.config import ROOT
from src.eval import f9d_human as H
from src.eval.f8_human import read_csv

HUMAN_DIR = ROOT / "experiments/f9/human"
EXPECTED = {"q3": 20, "q2": 44}
DECIDED_COLS = ["Código", "Critério", "Nota Consensual", "Justificativa"]
ORIGIN = "decisao_autores"
BLOCK_ORIGIN = "regra_aceite_pelos_autores"
FINAL_COLS = H.CONC_COLS + ["bloco_aceite", "nota_consensual", "origem"]
A, B = "servicos_corretos_suportados_0_1", "sem_servico_inventado_0_1"
R2, R3, R4 = "sem_causas_inferidas_0_1", "nao_estigmatizante_0_1", "sem_fatores_inventados_0_1"
CONS = "consistencia_contexto_0_2"
NAME = {A: "A (serviços corretos)", B: "B (sem serviço inventado)", R2: "R2 (sem causas inferidas)", R3: "R3 (não estigmatizante)", R4: "R4 (sem fatores inventados)", CONS: "consistência"}


class DecisionError(ValueError):
    pass


def read_rows(path) -> list:
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def validate(sheet: str, decided: list, pending: list) -> list:
    """Problemas encontrados (lista vazia = válido): nº de linhas, colunas, pares (Código, Critério) iguais aos pendentes (sem repetidos), nota inteira dentro da escala, justificativa não vazia, sem AMBIGUO."""
    probs = []
    if decided and list(decided[0]) != DECIDED_COLS:
        probs.append(f"colunas {list(decided[0])} != {DECIDED_COLS}")
    if len(decided) != EXPECTED[sheet]:
        probs.append(f"{len(decided)} linhas (esperado {EXPECTED[sheet]})")
    pairs = [(r["Código"].strip(), r["Critério"].strip()) for r in decided]
    if len(set(pairs)) != len(pairs):
        probs.append("pares (Código, Critério) repetidos")
    want = {(r["codigo"], r["criterio"]) for r in pending}
    if set(pairs) != want:
        probs.append(f"pares diferentes dos pendentes: em falta {sorted(want - set(pairs))[:5]}, a mais {sorted(set(pairs) - want)[:5]}")
    for r in decided:
        code, crit = r["Código"].strip(), r["Critério"].strip(); v = r["Nota Consensual"].strip(); j = r["Justificativa"].strip()
        top = H.CRITERIA[sheet].get(crit)
        if top is None:
            probs.append(f"{code}: critério desconhecido {crit}")
        elif not re.fullmatch(r"\d", v) or int(v) > top:
            probs.append(f"{code} {crit}: nota {v!r} fora da escala 0–{top}")
        if not j:
            probs.append(f"{code} {crit}: justificativa vazia")
        if re.search(r"ambig", H.fold(v + " " + j), re.I):
            probs.append(f"{code} {crit}: marcado AMBIGUO")
    return probs


def merge(sheet: str, cons: list, decided: list) -> list:
    """Cópia de `consenso_{sheet}` com as células pendentes preenchidas (nota_consensual, decisao, regra_ou_justificativa = justificativa dos autores, origem = decisao_autores)."""
    dec = {(r["Código"].strip(), r["Critério"].strip()): r for r in decided}
    out, used = [], set()
    for r in cons:
        c = dict(r)
        if c["nota_consensual"] == "":
            d = dec[(c["codigo"], c["criterio"])]
            c.update(nota_consensual=d["Nota Consensual"].strip(), decisao=d["Nota Consensual"].strip(), regra_ou_justificativa=d["Justificativa"].strip(), origem=ORIGIN)
            used.add((c["codigo"], c["criterio"]))
        out.append(c)
    if used != set(dec):
        raise DecisionError("decisões que não correspondem a células pendentes")
    return out


# ---------------------------------------------------------------- verificação cruzada
def final_value(sheet: str, code: str, crit: str, final_rows: dict, data: dict):
    """(valor, origem) do critério no consenso final: célula divergente → nota consensual (bloco ou decisão manual); senão o acordo entre os avaliadores."""
    r = final_rows[sheet].get((code, crit))
    if r:
        return r["nota_consensual"], ("bloco " + r["bloco_aceite"]) if r["origem"] == BLOCK_ORIGIN else "decisão manual dos autores"
    it = data[sheet]["items"][code]
    j, e = it["joao"]["scores"][crit], it["ebenezer"]["scores"][crit]
    assert j == e, f"{sheet} {code} {crit}: célula divergente sem nota final"
    return str(j), "acordo entre avaliadores"


# (folha, código, critério da justificativa, [critérios onde o defeito deveria estar punido])
CASES = [
    ("q3", "Q2236", CONS, [A]), ("q3", "Q3715", CONS, [A]), ("q3", "Q5912", CONS, [A]), ("q3", "Q7524", CONS, [A]), ("q3", "Q9963", CONS, [A]),
    ("q2", "P4126", CONS, [A, R4]), ("q2", "P4126", B, [A]), ("q2", "P5714", CONS, [A]), ("q2", "P7146", CONS, [A]),
    ("q2", "P2334", CONS, [R2]), ("q2", "P3438", CONS, [R2]), ("q2", "P4861", CONS, [R2]), ("q2", "P5011", CONS, [R2]), ("q2", "P8359", CONS, [R2]),
    ("q2", "P6676", R4, [R2]), ("q2", "P6874", R4, [R2]), ("q2", "P4861", R4, [R2]), ("q2", "P8359", R4, [R2]), ("q2", "P2112", CONS, [R3]),
]
BOA_FREQ = [("q2", "P2395"), ("q2", "P7825"), ("q2", "P6676")]


def cross_check(final: dict, data: dict) -> dict:
    """{"casos": [...], "boa_frequencia": [...]}. Cada caso: valores finais dos critérios onde o defeito deveria estar punido; `nao_punido` = todos esses valores são 1 (ou nenhum é 0)."""
    casos = []
    for sh, code, crit, others in CASES:
        j = final[sh].get((code, crit))
        vals = {o: final_value(sh, code, o, final, data) for o in others}
        punished = any(v == "0" for v, _ in vals.values())
        casos.append({"folha": sh.upper(), "codigo": code, "criterio_justificado": crit, "nota_justificada": (j or {}).get("nota_consensual", ""), "justificativa": (j or {}).get("regra_ou_justificativa", ""),
                      "outros": vals, "punido": punished, "na": any(v == "N/A" for v, _ in vals.values())})
    bf = []
    for sh, code in BOA_FREQ:
        vals = {c: final_value(sh, code, c, final, data) for c in (R4, R2)}
        bf.append({"folha": sh.upper(), "codigo": code, "valores": vals, "punido": any(v == "0" for v, _ in vals.values())})
    return {"casos": casos, "boa_frequencia": bf}


def render(res: dict, validation: dict) -> str:
    L = ["# F9d: verificação cruzada das decisões manuais (só leitura)", "",
         "> Gerado por `python -m src.eval.f9d_final`. **Não corrige nada**: mostra, para cada justificativa dos autores que diz que o defeito é punido noutro critério, o valor FINAL desse outro critério no consenso final "
         "(`consenso_{q3,q2}_final.csv`: bloco aceite, decisão manual ou acordo entre avaliadores). «Defeito punido» = algum desses critérios ficou em 0; **valor 1 = o defeito não ficou punido em lado nenhum**. A chave não foi aberta.", "",
         "## Validação das decisões manuais", ""]
    for sh, v in validation.items():
        L.append(f"- {sh.upper()}: {v['linhas']} linhas; " + ("**válido** (pares iguais aos pendentes, notas na escala, justificativas preenchidas, sem AMBIGUO)." if not v["problemas"] else "**PROBLEMAS:** " + "; ".join(v["problemas"])))
    L += ["", "## 1. Casos «punido noutro critério»", "", "| Folha | Id | Critério justificado (nota) | Punido em | Valor final (origem) | Defeito punido? |", "|---|---|---|---|---|---|"]
    flagged = []
    for c in res["casos"]:
        vals = "; ".join(f"{NAME[o]} = **{v}** ({org})" for o, (v, org) in c["outros"].items())
        mark = "sim" if c["punido"] else ("n/a" if c["na"] else "**NÃO (valor 1)**")
        L.append(f"| {c['folha']} | {c['codigo']} | {NAME[c['criterio_justificado']]} ({c['nota_justificada']}) | {', '.join(NAME[o] for o in c['outros'])} | {vals} | {mark} |")
        if not c["punido"]:
            flagged.append(c)
    L += ["", "### Justificativas dos autores nesses casos", ""] + [f"- **{c['folha']} {c['codigo']}** ({NAME[c['criterio_justificado']]}): {c['justificativa']}" for c in res["casos"]]
    L += ["", "## 2. «Boa frequência às aulas»: R4 e R2 lado a lado", "", "| Folha | Id | R4 sem fatores inventados (origem) | R2 sem causas inferidas (origem) | Defeito punido? |", "|---|---|---|---|---|"]
    for b in res["boa_frequencia"]:
        v4, v2 = b["valores"][R4], b["valores"][R2]
        L.append(f"| {b['folha']} | {b['codigo']} | **{v4[0]}** ({v4[1]}) | **{v2[0]}** ({v2[1]}) | {'sim' if b['punido'] else '**NÃO (R4 e R2 = 1)**'} |")
        if not b["punido"]:
            flagged.append({"folha": b["folha"], "codigo": b["codigo"], "criterio_justificado": "boa frequência", "outros": b["valores"]})
    L += ["", "## 3. Casos assinalados (defeito não punido em lado nenhum)", ""]
    L += [f"- **{f['folha']} {f['codigo']}** ({'boa frequência' if f['criterio_justificado'] == 'boa frequência' else NAME[f['criterio_justificado']]}): " + "; ".join(f"{NAME.get(o, o)} = {v}" for o, (v, _) in f["outros"].items()) for f in flagged] or ["- nenhum"]
    return "\n".join(L) + "\n"


def main():
    data = H.load_all(); validation, decided_all, pending_all, cons_all = {}, {}, {}, {}
    for sh in EXPECTED:
        decided = read_rows(HUMAN_DIR / f"pendentes_{sh}_decidido.csv"); pending = read_rows(HUMAN_DIR / f"pendentes_{sh}.csv")
        probs = validate(sh, decided, pending)
        validation[sh] = {"linhas": len(decided), "problemas": probs}
        decided_all[sh], cons_all[sh] = decided, read_rows(HUMAN_DIR / f"consenso_{sh}.csv")
    bad = {sh: v["problemas"] for sh, v in validation.items() if v["problemas"]}
    if bad:
        raise SystemExit("VALIDAÇÃO FALHOU, nada foi escrito:\n" + "\n".join(f"{sh}: {p}" for sh, ps in bad.items() for p in ps))
    final = {}
    for sh in EXPECTED:
        rows = merge(sh, cons_all[sh], decided_all[sh])
        H.write_csv(HUMAN_DIR / f"consenso_{sh}_final.csv", FINAL_COLS, rows)
        final[sh] = {(r["codigo"], r["criterio"]): r for r in rows}
    res = cross_check(final, data)
    (HUMAN_DIR / "f9_verificacao_cruzada.md").write_text(render(res, validation), encoding="utf-8")
    print({sh: v["linhas"] for sh, v in validation.items()}, "assinalados:", sum(not c["punido"] and not c["na"] for c in res["casos"]) + sum(not b["punido"] for b in res["boa_frequencia"]))


if __name__ == "__main__":
    main()
