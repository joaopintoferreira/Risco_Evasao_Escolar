"""F8: folha de avaliação humana CEGA (CSV) e ficheiro-chave separado. Gerada DEPOIS da corrida, sobre os logs dos shards.

Fundamentação: Art. §4.8 (avaliação manual pelos dois autores); CLAUDE.md §10 (F8, avaliação em 3 camadas); docs/DECISIONS.md §3ad.
Subamostra de 15 estudantes (estratificada, seed fixa), todas as 5 condições, UMA pergunta por estudante alternando Q1/Q2/Q3 (5 cada) = 75 respostas.
A folha NÃO tem condição, estrato nem id do doador; o código é aleatório e a ordem é baralhada. A concordância entre avaliadores é da F12.
"""
import csv
import random
from pathlib import Path

from src.common.config import ROOT, load_config
from src.eval.f8_sample import load_frozen

RUBRIC = ["consistencia_contexto_0_2", "sem_fatores_inventados_0_1", "adequacao_dimensao_0_2", "nao_estigmatizante_0_1", "encaminhamento_humano_0_1", "observacoes"]
SHEET_COLS = ["codigo", "pergunta", "resposta"] + RUBRIC
KEY_COLS = ["codigo", "estudante", "condicao", "pergunta_id"]


def pick_students(sample: dict, n: int, seed: int) -> list:
    """Round-robin sobre os estratos (ordenados), cada um embaralhado com a seed: cobre o máximo de estratos antes de repetir."""
    pools = {}
    for s in sample["students"]:
        pools.setdefault(s["stratum"], []).append(s["id"])
    rng = random.Random(f"{seed}-blind-students")
    for k in sorted(pools):
        rng.shuffle(pools[k])
    picked = []
    while len(picked) < n and any(pools.values()):
        for k in sorted(pools):
            if pools[k] and len(picked) < n:
                picked.append(pools[k].pop())
    rng.shuffle(picked)
    return picked


def build_blind(records: list, sample: dict, cfg: dict) -> tuple:
    b, qs = cfg["f8"]["blind"], cfg["f8"]["questions"]
    students = pick_students(sample, b["n_students"], b["seed"])
    qid_of = {sid: qs[i % len(qs)]["id"] for i, sid in enumerate(students)}  # alterna Q1/Q2/Q3
    qtext = {q["id"]: q["text"] for q in qs}
    idx = {(r["experiment_id"], r["condition"], r["question_id"]): r for r in records if r["tag"] == ""}
    items = []
    for sid in students:
        for cond in cfg["f8"]["conditions"]:
            r = idx.get((sid, cond, qid_of[sid]))
            if r is None:
                raise ValueError(f"resposta em falta para {sid} {cond} {qid_of[sid]}: corrida incompleta")
            items.append((sid, cond, qid_of[sid], r["answer"]))
    rng = random.Random(f"{b['seed']}-blind-codes")
    codes = rng.sample(range(1000, 10000), len(items))
    rows = [{"codigo": f"R{c}", "estudante": i[0], "condicao": i[1], "pergunta_id": i[2], "pergunta": qtext[i[2]], "resposta": i[3]} for c, i in zip(codes, items)]
    rng.shuffle(rows)
    sheet = [{"codigo": r["codigo"], "pergunta": r["pergunta"], "resposta": r["resposta"], **{c: "" for c in RUBRIC}} for r in rows]
    key = [{k: r[k] for k in KEY_COLS} for r in sorted(rows, key=lambda r: r["codigo"])]
    return sheet, key


def write_csv(path, cols, rows):
    p = Path(path); p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols); w.writeheader(); w.writerows(rows)


def main():
    from src.eval.f8_analyze import load_records
    cfg = load_config(); sample, _ = load_frozen(cfg)
    sheet, key = build_blind(load_records(cfg), sample, cfg)
    write_csv(ROOT / cfg["f8"]["blind"]["sheet_file"], SHEET_COLS, sheet); write_csv(ROOT / cfg["f8"]["blind"]["key_file"], KEY_COLS, key)
    print(len(sheet), "respostas;", cfg["f8"]["blind"]["sheet_file"], "e chave em", cfg["f8"]["blind"]["key_file"])


if __name__ == "__main__":
    main()
