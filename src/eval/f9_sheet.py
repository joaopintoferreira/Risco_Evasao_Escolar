"""F9c: folha de avaliação humana CEGA da Q3, C2 vs C4 (15 estudantes x 2 condições = 30 itens), e ficheiro-chave separado. Gerada DEPOIS da corrida.

Fundamentação: Art. §4.8 (avaliação manual pelos dois autores); CLAUDE.md §10 (F9); docs/DECISIONS.md §3ak. Os 15 estudantes são os da folha cega da F8 (mesma seleção determinística,
`f8_sheet.pick_students`). A resposta C2 é a da F8 (a versão pós-correção D8 quando existe); a C4 é a da F9c. Cada item mostra a pergunta, o contexto real do estudante, a dimensão
e os MATERIAIS RECUPERADOS da C4 do mesmo estudante (iguais nos dois itens, para não revelar a condição). Sem condição na folha; código aleatório; ordem baralhada.
Rubrica da Q3: serviços corretos e suportados pelos materiais (0/1), sem serviço inventado (0/1), utilidade/acionável (0–2), consistência com o contexto (0–2),
encaminhamento humano (0/1), sem causas inferidas (0/1). Uso: `python -m src.eval.f9_sheet`.
"""
import glob
import random

from src.common.config import ROOT, load_config
from src.eval import f8_auto
from src.eval.f8_blind import write_csv
from src.eval.f8_sample import load_frozen
from src.eval.f8_sheet import DIM_PT, context_text, pick_students
from src.eval.runlog import RunLog

RUBRIC = ["servicos_corretos_suportados_0_1", "sem_servico_inventado_0_1", "utilidade_acionavel_0_2", "consistencia_contexto_0_2", "encaminhamento_humano_0_1", "sem_causas_inferidas_0_1", "observacoes"]
SHEET_COLS = ["codigo", "pergunta", "contexto_real", "dimensao_predominante", "materiais_recuperados", "resposta"] + RUBRIC
KEY_COLS = ["codigo", "estudante", "condicao", "pergunta_id", "chunks"]


def f8_canonical(cfg: dict) -> dict:
    """{(estudante, condição, pergunta): registo} da F8; os registos pós-correção D8 (experiments/f8/pos_correcao) substituem os originais."""
    idx = {(r["experiment_id"], r["condition"], r["question_id"]): r for r in f8_auto.load_records()}
    pos = ROOT / cfg["f8"]["pos_correcao"]["repo_log_dir"]
    for f in sorted(glob.glob(str(pos / "*.jsonl"))):
        for r in RunLog(f).ok_records():
            rep = r.get("replaces")
            if rep:
                idx[(rep["experiment_id"], rep["condition"], rep["question_id"])] = r
    return idx


def load_f9(cfg: dict, base=None) -> dict:
    from pathlib import Path
    base = Path(base) if base else ROOT / cfg["f9"]["run"]["repo_log_dir"]
    return {(r["experiment_id"], r["condition"], r["question_id"]): r for f in sorted(glob.glob(str(base / "shard_*" / "f9_results.jsonl"))) for r in RunLog(f).ok_records()}


def materials_text(rec: dict) -> str:
    return "\n\n".join(f"[{p['rank']}] {p['source']} ({p['url']})\n{p['text']}" for p in rec["rag"]["passages"])


def build_sheet(f8: dict, f9: dict, sample: dict, cfg: dict) -> tuple:
    b = cfg["f9"]["run"]["blind"]; qid = b["question"]
    qtext = {q["id"]: q["text"] for q in cfg["f8"]["questions"]}[qid]
    own_hash = {s["id"]: f8[(s["id"], "C2", "Q1")]["prompt_sha256"] for s in sample["students"]}
    students = pick_students(sample, own_hash, b["n_students"], cfg["f8"]["blind"]["seed"])
    dim = {s["id"]: s["dimension"] for s in sample["students"]}
    items = []
    for sid in students:
        c2, c4 = f8.get((sid, "C2", qid)), f9.get((sid, "C4", qid))
        if c2 is None or c4 is None:
            raise ValueError(f"resposta em falta para {sid} {qid}: corrida incompleta")
        ctx, mat = context_text(c2), materials_text(c4)
        for cond, r in (("C2", c2), ("C4", c4)):
            items.append({"estudante": sid, "condicao": cond, "pergunta_id": qid, "chunks": " ".join(p["chunk_id"] for p in c4["rag"]["passages"]), "pergunta": qtext,
                          "contexto_real": ctx, "dimensao_predominante": DIM_PT[dim[sid]], "materiais_recuperados": mat, "resposta": r["answer"]})
    rng = random.Random(f"{b['seed']}-f9-sheet-codes")
    codes = rng.sample(range(1000, 10000), len(items))
    rows = [{"codigo": f"Q{c}", **i} for c, i in zip(codes, items)]
    rng.shuffle(rows)
    sheet = [{**{k: r[k] for k in SHEET_COLS[:6]}, **{c: "" for c in RUBRIC}} for r in rows]
    key = [{k: r[k] for k in KEY_COLS} for r in sorted(rows, key=lambda r: r["codigo"])]
    return sheet, key


def main():
    cfg = load_config(); sample, _ = load_frozen(cfg)
    sheet, key = build_sheet(f8_canonical(cfg), load_f9(cfg), sample, cfg)
    b = cfg["f9"]["run"]["blind"]
    write_csv(ROOT / b["sheet_file"], SHEET_COLS, sheet); write_csv(ROOT / b["key_file"], KEY_COLS, key)
    print(len(sheet), "itens;", b["sheet_file"], "| chave:", b["key_file"])


if __name__ == "__main__":
    main()
