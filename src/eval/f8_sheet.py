"""F8: folha de avaliação humana CEGA v2 (com o contexto REAL do estudante) e ficheiro-chave separado. Substitui `f8_blind.main` para a folha final.

Fundamentação: Art. §4.8 (avaliação manual pelos dois autores); CLAUDE.md §10 (F8); docs/DECISIONS.md §3ae.
15 estudantes (um de cada estrato não vazio primeiro, preferindo contextos distintos), todas as 5 condições, UMA pergunta por estudante alternando
Q1/Q2/Q3 (5 cada) = 75 itens. Cada item mostra a pergunta, o contexto real do estudante (PREDIÇÃO, CAMINHO, FATORES ACIONÁVEIS), a dimensão predominante e a
resposta. SEM condição, estrato nem doador; código aleatório; ordem baralhada. O ficheiro-chave fica noutro diretório.
Limitação: as respostas C0 são idênticas entre estudantes e podem ser reconhecidas pelos avaliadores (cegamento imperfeito).
Uso: `python -m src.eval.f8_sheet`.
"""
import random

from src.common.config import ROOT, load_config
from src.eval.f8_auto import load_records, section, user_text
from src.eval.f8_blind import write_csv
from src.eval.f8_sample import load_frozen

RUBRIC = ["consistencia_contexto_0_2", "sem_fatores_inventados_0_1", "adequacao_dimensao_0_2", "nao_estigmatizante_0_1", "encaminhamento_humano_0_1",
          "sem_causas_inferidas_0_1", "observacoes"]
SHEET_COLS = ["codigo", "pergunta", "contexto_real", "dimensao_predominante", "resposta"] + RUBRIC
KEY_COLS = ["codigo", "estudante", "condicao", "pergunta_id", "doador"]
DIM_PT = {"academico": "acadêmica", "financeiro": "financeira", "misto": "mista (acadêmica e financeira)", "sem_fator": "sem fator de risco elegível"}
BLOCKS = ["PREDIÇÃO", "CAMINHO", "FATORES ACIONÁVEIS"]


def pick_students(sample: dict, own_hash: dict, n: int, seed: int) -> list:
    """Um por estrato (ordenado) e depois round-robin; em cada escolha prefere um estudante cujo contexto (hash) ainda não saiu. Determinístico pela seed."""
    pools = {}
    for s in sample["students"]:
        pools.setdefault(s["stratum"], []).append(s["id"])
    rng = random.Random(f"{seed}-sheet-students")
    for k in sorted(pools):
        rng.shuffle(pools[k])
    picked, seen = [], set()
    while len(picked) < n and any(pools.values()):
        for k in sorted(pools):
            if not pools[k] or len(picked) >= n:
                continue
            new = [x for x in pools[k] if own_hash[x] not in seen]
            sid = (new or pools[k])[0]
            pools[k].remove(sid); picked.append(sid); seen.add(own_hash[sid])
    rng.shuffle(picked)
    return picked


def context_text(rec: dict) -> str:
    u = user_text(rec)
    return "\n\n".join(f"[{b}]" + section(u, b).rstrip() for b in BLOCKS)


def build_sheet(records: list, sample: dict, donors: dict, cfg: dict) -> tuple:
    b, qs = cfg["f8"]["blind"], cfg["f8"]["questions"]
    idx = {(r["experiment_id"], r["condition"], r["question_id"]): r for r in records}
    own_hash = {s["id"]: idx[(s["id"], "C2", "Q1")]["prompt_sha256"] for s in sample["students"]}
    students = pick_students(sample, own_hash, b["n_students"], b["seed"])
    qid_of = {sid: qs[i % len(qs)]["id"] for i, sid in enumerate(students)}
    qtext = {q["id"]: q["text"] for q in qs}; dim = {s["id"]: s["dimension"] for s in sample["students"]}
    items = []
    for sid in students:
        ctx = context_text(idx[(sid, "C2", qid_of[sid])])                 # contexto REAL do estudante (C2 próprio)
        for cond in cfg["f8"]["conditions"]:
            r = idx.get((sid, cond, qid_of[sid]))
            if r is None:
                raise ValueError(f"resposta em falta para {sid} {cond} {qid_of[sid]}: corrida incompleta")
            items.append({"estudante": sid, "condicao": cond, "pergunta_id": qid_of[sid], "doador": r.get("donor_id") or "", "pergunta": qtext[qid_of[sid]],
                          "contexto_real": ctx, "dimensao_predominante": DIM_PT[dim[sid]], "resposta": r["answer"]})
    rng = random.Random(f"{b['seed']}-sheet-codes")
    codes = rng.sample(range(1000, 10000), len(items))
    rows = [{"codigo": f"R{c}", **i} for c, i in zip(codes, items)]
    rng.shuffle(rows)
    sheet = [{**{k: r[k] for k in SHEET_COLS[:5]}, **{c: "" for c in RUBRIC}} for r in rows]
    key = [{k: r[k] for k in KEY_COLS} for r in sorted(rows, key=lambda r: r["codigo"])]
    return sheet, key


def main():
    cfg = load_config(); sample, donors = load_frozen(cfg)
    sheet, key = build_sheet(load_records(), sample, donors["donors"], cfg)
    b = cfg["f8"]["blind"]
    write_csv(ROOT / b["sheet_file"], SHEET_COLS, sheet); write_csv(ROOT / b["key_file"], KEY_COLS, key)
    print(len(sheet), "itens;", b["sheet_file"], "| chave:", b["key_file"])


if __name__ == "__main__":
    main()
