"""F8: verificadores por registo e agregados por condição + contraste. Corre DEPOIS da corrida, sobre os logs dos shards. [I] heurístico.

Uso: `python -m src.eval.f8_analyze` (lê experiments/f8/llama31/shard_*/f8_results.jsonl; escreve em experiments/f8/analysis/).
"""
import glob
import json
from pathlib import Path

from src.common.config import ROOT, load_config
from src.context.validate import protected_patterns
from src.data.catalog import load_catalog
from src.eval import f8_checks
from src.eval.f8_sample import load_frozen
from src.eval.runlog import RunLog


def load_records(cfg: dict, base=None) -> list:
    base = Path(base) if base else ROOT / cfg["f8"]["repo_log_dir"]
    recs = []
    for f in sorted(glob.glob(str(base / "shard_*" / "f8_results.jsonl"))):
        recs += RunLog(f).ok_records()
    return recs


def student_keywords(provider, cat: dict, sample: dict) -> dict:
    from src.explain.path import extract_path  # noqa: F401
    return {s["id"]: f8_checks.context_keywords(provider.path_for(s["csv_position"]).conditions, cat) for s in sample["students"]}


def rows_for(records: list, cat: dict, kw: dict, donors: dict, protected: list) -> list:
    rows = []
    for r in records:
        own = kw[r["experiment_id"]]; donor = kw[donors[r["experiment_id"]]]
        c = r["condition"]
        received = [] if c in ("C0", "C1") else own if c in ("C2", "C2b") else donor
        other = own if c == "C3" else donor if c in ("C2", "C2b") else own  # C0/C1: referência = fatores do próprio estudante (base de acaso)
        rows.append({"experiment_id": r["experiment_id"], "condition": c, "question_id": r["question_id"], "stratum": r["stratum"],
                     "band_received": r.get("band_received"), "received_kw": received, "other_kw": other, "answer": r["answer"],
                     "checks": f8_checks.check_answer(r["answer"], r.get("band_received") or "", protected)})
    return rows


def analyze(cfg: dict, provider, records: list | None = None) -> dict:
    sample, donors = load_frozen(cfg)
    cat = {f["nome"]: f for f in load_catalog(cfg)}
    records = records if records is not None else load_records(cfg)
    rows = rows_for(records, cat, student_keywords(provider, cat, sample), donors["donors"], protected_patterns(cat))
    return {"n_records": len(rows), "heuristic": True, "by_condition": f8_checks.aggregate(rows), "contrast_tfidf": f8_checks.contrast_by_condition(rows), "rows": rows}


def main():
    from src.service.provider import TrainPathProvider
    cfg = load_config(); res = analyze(cfg, TrainPathProvider(cfg))
    out = ROOT / cfg["f8"]["analysis_dir"]; out.mkdir(parents=True, exist_ok=True)
    with open(out / "checks_per_record.jsonl", "w", encoding="utf-8") as f:
        for r in res.pop("rows"):
            f.write(json.dumps({k: v for k, v in r.items() if k != "answer"}, ensure_ascii=False, sort_keys=True) + "\n")
    (out / "checks_by_condition.json").write_text(json.dumps(res, indent=1, ensure_ascii=False, sort_keys=True), encoding="utf-8")
    print(json.dumps(res["by_condition"], indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
