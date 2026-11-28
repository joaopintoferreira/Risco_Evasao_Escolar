"""F9d: aplica os quatro blocos de proposta ACEITES pelos autores à conciliação (Q3 e Q2) e gera a lista de células pendentes para conciliação manual.

Fundamentação: Art. §4.8 (avaliação manual pelos dois autores); docs/DECISIONS.md §3ak (F9d) e §3ai (método de consenso da F8). Entradas: `conciliacao_{q3,q2}.csv` (NÃO alterados) e,
através deles, a folha cega (contexto, resposta, observações); nunca consulta `blind_key/` nem os quatro CSV originais de avaliação. Saídas em `experiments/f9/human/`:
`consenso_{q3,q2}.csv` (todas as células divergentes; nota consensual preenchida só nas cobertas por bloco aceite) e `pendentes_{q3,q2}.csv` (uma linha por célula pendente).
Decisão dos autores: blocos 1 (A→N/A), 2 (encaminhamento média/baixa→1), 3 (A=0 por função/nome errado) e 4 (causas inferidas R2→0) aceites, EXCETO a célula de causas da resposta P2395
(Q2), que fica sem nota consensual. Uso: `python -m src.eval.f9d_consenso`.
"""
import csv
import re
from pathlib import Path

from src.common.config import ROOT
from src.eval import f9d_human as H

HUMAN_DIR = ROOT / "experiments/f9/human"
BLOCKS = {"A_NA": 1, "ENC_MEDIA_BAIXA": 2, "A0_FUNCAO_NOME": 3, "CAUSAS_R2": 4}
EXCLUDED = {("Q2", "P2395", "sem_causas_inferidas_0_1")}        # (folha, código, critério): bloco 4 aceite exceto esta célula
ORIGIN = "regra_aceite_pelos_autores"
CONS_COLS = H.CONC_COLS + ["bloco_aceite", "nota_consensual", "origem"]
PEND_COLS = ["codigo", "folha", "criterio", "regra_aplicavel", "nota_joao", "nota_ebenezer", "citacoes_ebenezer", "citacoes_joao", "obs_ebenezer", "obs_joao", "faixa_risco",
             "excerto_resposta", "excerto_contexto"]


def read_conc(sheet: str) -> list:
    with open(HUMAN_DIR / f"conciliacao_{sheet}.csv", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def justification(row: dict) -> str:
    b = BLOCKS[row["proposta_regra"]]
    ev = row["proposta_evidencia"]
    if b == 1:
        txt = "bloco 1: A→N/A, sem serviço nomeado"
    elif b == 2:
        txt = "bloco 2: encaminhamento 1 (R1, faixa média/baixa, sem tom alarmista nem promessa de serviço garantido)"
    elif b == 3:
        txt = "bloco 3: A=0, nome inexistente ou expandido errado" if re.search(r"expansão errada|não consta|nome que o corpus não traz", ev) else "bloco 3: A=0, função falsa atribuída ao serviço"
    else:
        txt = "bloco 4: sem causas inferidas=0 (R2, causa/estado não trazido pelo contexto)"
    return f"{txt}. Evidência: {ev}"


def apply_blocks(rows: list) -> tuple:
    """(linhas de consenso, nº resolvido por bloco). Célula coberta = tem `proposta_regra` de um bloco aceite e não está em EXCLUDED."""
    out, cnt = [], {b: 0 for b in BLOCKS.values()}
    for r in rows:
        c = {k: r[k] for k in H.CONC_COLS} | {"bloco_aceite": "", "nota_consensual": "", "origem": ""}
        covered = r["proposta_regra"] in BLOCKS and (r["folha"], r["codigo"], r["criterio"]) not in EXCLUDED
        if covered:
            b = BLOCKS[r["proposta_regra"]]
            c.update(bloco_aceite=str(b), nota_consensual=r["decisao"], decisao=r["decisao"], origem=ORIGIN, regra_ou_justificativa=justification(r)); cnt[b] += 1
        else:
            c.update(decisao="", regra_ou_justificativa="")                                 # pendente: sem nota consensual (a proposta original fica em `proposta_regra`/`proposta_evidencia`)
        out.append(c)
    return out, cnt


def pending_rows(cons: list) -> list:
    """Uma linha por célula pendente (sem nota consensual), ordenada por critério e depois por código. Excertos a partir das citações dos avaliadores, sem juízo."""
    res = []
    for r in cons:
        if r["nota_consensual"] != "":
            continue
        qe, qj = H.quotes(r["obs_ebenezer"]), H.quotes(r["obs_joao"])
        ans, ctx = r["resposta"], r["contexto_real"]
        sents, seen = [], set()
        for q in qe + qj:
            s = H.sentence_with(ans, q) or H.approx_sentence(ans, q)
            if s and s not in seen:
                seen.add(s); sents.append(s)
        text = " ".join(qe + qj + sents)
        exc_ctx = H.context_excerpt(ctx, text) if text.strip() else ""
        if not exc_ctx:
            exc_ctx = next((l.strip() for l in ctx.splitlines() if l.startswith("Faixa de risco")), "")
        res.append({"codigo": r["codigo"], "folha": r["folha"], "criterio": r["criterio"], "regra_aplicavel": r["regra_aplicavel"], "nota_joao": r["nota_joao"], "nota_ebenezer": r["nota_ebenezer"],
                    "citacoes_ebenezer": " | ".join(qe), "citacoes_joao": " | ".join(qj), "obs_ebenezer": r["obs_ebenezer"], "obs_joao": r["obs_joao"], "faixa_risco": r["faixa_risco"],
                    "excerto_resposta": "\n".join(sents) if sents else (r["proposta_evidencia"] if r["criterio"] == "encaminhamento_humano_0_1" else ""), "excerto_contexto": exc_ctx})
    return sorted(res, key=lambda x: (x["criterio"], x["codigo"]))


def main():
    summary = {}
    for sh in ("q3", "q2"):
        cons, cnt = apply_blocks(read_conc(sh)); pend = pending_rows(cons)
        H.write_csv(HUMAN_DIR / f"consenso_{sh}.csv", CONS_COLS, cons)
        H.write_csv(HUMAN_DIR / f"pendentes_{sh}.csv", PEND_COLS, pend)
        summary[sh] = {"total": len(cons), "resolvidas_por_bloco": cnt, "pendentes": len(pend)}
    print(summary)


if __name__ == "__main__":
    main()
