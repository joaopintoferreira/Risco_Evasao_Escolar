"""Runner do juiz (retomável). NÃO é executado aqui: corre no Colab (seção 10) com o Llama 3.1 já carregado, ou com backend falso nos testes.

Uma chamada por (item, rubrica) = 3 por mensagem; temperatura 0 (gulosa); saída JSON validada; uma nova tentativa fixa se a primeira saída for inválida;
contagem de saídas inválidas por chamada. O log reutiliza `RunLog` (JSONL, retoma, integridade por hash, recusa segredos). Fundamentação: docs/DECISIONS.md §3ap.
"""
import csv
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

from src.common.config import ROOT
from src.eval.f7_runner import git_state, lib_versions
from src.eval.runlog import RunLog, fingerprint, make_key
from src.judge import input_hashes
from src.judge.dataset import JUDGE_READS, check_manifest, read_items
from src.judge.parse import parse_judge_output
from src.judge.prompt import build_messages, build_retry_messages, load_template
from src.judge.rubrics import assert_approved, load_rubrics
from src.llm.backend import LLMBackend
from src.llm.hf_backend import redact


class JudgeRunner:
    def __init__(self, jcfg: dict, backend: LLMBackend, log: RunLog, items: list, rubrics: dict, template: dict, shard=(0, 1), progress=print, allow_draft=False):
        if not allow_draft:                                   # bloqueio: só corre com todas as rubricas aprovadas pelos autores
            assert_approved(rubrics)
        self.jcfg, self.backend, self.log, self.rubrics, self.template, self.progress = jcfg, backend, log, rubrics, template, progress
        self.gen = dict(jcfg["generation"]); self.retries = int(jcfg["retry"]["max_retries"]); self.shard = shard
        ordered = sorted(items, key=lambda r: int(r["ordem"]))
        self.items = [r for n, r in enumerate(ordered) if n % shard[1] == shard[0]]
        self.fp = fingerprint({"generation": self.gen, "backend": backend.version, "retries": self.retries})
        self.meta = {"libs": lib_versions(), "git": git_state(), "model_id": getattr(backend, "model_id", None), "model_commit": getattr(backend, "model_commit", None),
                     "artifacts": input_hashes(jcfg) if not allow_draft else {}}
        self.counts = {"ok": 0, "skipped": 0, "error": 0, "invalid_first": 0, "invalid_final": 0, "retried": 0}

    def expected_calls(self) -> int:
        return len(self.items) * len(self.jcfg["rubrics"])

    def _generate(self, messages) -> tuple:
        self.backend.last_metrics = {}
        raw = self.backend.generate([dict(m) for m in messages], **self.gen)
        return raw, dict(self.backend.last_metrics or {})

    def judge_one(self, item: dict, rid: str):
        view = {k: item[k] for k in JUDGE_READS}               # só estas colunas chegam ao juiz
        messages = build_messages(self.template, rid, self.rubrics[rid], view["profile_text"], view["message"])
        sha = hashlib.sha256(json.dumps(messages, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()
        key = make_key(view["item_id"], f"rubrica_{rid}", "NA", self.fp, sha)
        if self.log.done(key):
            self.counts["skipped"] += 1
            return None
        rec = {"key": key, "experiment_id": view["item_id"], "condition": f"rubrica_{rid}", "question_id": "NA", "rubrica": rid, "source": item["source"],
               "messages": messages, "prompt_sha256": sha, "params_requested": self.gen, "backend": {"name": self.backend.name, "version": self.backend.version},
               "shard": self.shard[0], "created_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), **self.meta}
        try:
            attempts, msgs, final = [], messages, None
            for n in range(self.retries + 1):
                raw, met = self._generate(msgs)
                p = parse_judge_output(raw)
                attempts.append({"raw": raw, "valid": p["valid"], "error": p["error"], "input_tokens": met.get("input_tokens"), "output_tokens": met.get("output_tokens"),
                                 "generation_seconds": met.get("generation_seconds"), "hit_max_new_tokens": met.get("hit_max_new_tokens")})
                if p["valid"]:
                    final = p; break
                msgs = build_retry_messages(self.template, messages, raw)
            first_bad = not attempts[0]["valid"]
            rec.update(status="ok", attempts=attempts, valid_final=final is not None, invalid_first=first_bad, retried=len(attempts) > 1,
                       nota=final["nota"] if final else None, justificativa=final["justificativa"] if final else None)
            self.counts["ok"] += 1; self.counts["invalid_first"] += first_bad; self.counts["retried"] += len(attempts) > 1; self.counts["invalid_final"] += final is None
        except Exception as e:                                  # erro do backend: registado e repetido na retoma (KeyboardInterrupt propaga)
            rec.update(status="error", error={"type": type(e).__name__, "message": redact(e)[:300]})
            self.counts["error"] += 1
        self.progress(f"[{rec['status']}] {view['item_id']} {rid}")
        return self.log.append(rec)

    def run(self) -> dict:
        for it in self.items:
            for rid in self.jcfg["rubrics"]:
                self.judge_one(it, rid)
        return {"counts": dict(self.counts), "items": len(self.items), "expected_calls": self.expected_calls()}


def make_judge_runner(jcfg: dict, backend: LLMBackend, log_dir, shard=(0, 1), progress=print, check=True) -> JudgeRunner:
    """Usado pelo notebook: confere o manifesto congelado (rubricas aprovadas incluídas) antes de gastar GPU."""
    if check:
        m = check_manifest(jcfg)
        if not m["rubrics_approved"]:
            assert_approved(load_rubrics(jcfg["rubrics_file"]))
    base = Path(log_dir) / f"shard_{shard[0]}"
    return JudgeRunner(jcfg, backend, RunLog(base / "judge_results.jsonl"), read_items(jcfg["items_file"]), load_rubrics(jcfg["rubrics_file"]), load_template(jcfg["prompt_file"]), shard, progress)


def collect(log_dir, out_dir) -> dict:
    """Junta os shards: `judge_results.csv` (notas), `judge_raw.jsonl` (JSON bruto de cada tentativa) e `judge_hashes.json` (hash de cada artefacto)."""
    log_dir, out_dir = Path(log_dir), Path(out_dir); out_dir.mkdir(parents=True, exist_ok=True)
    recs, logs = [], sorted(log_dir.glob("shard_*/judge_results.jsonl"))
    for f in logs:
        recs += RunLog(f).ok_records()
    recs.sort(key=lambda r: (r["experiment_id"], r["rubrica"]))
    cols = ["item_id", "rubrica", "nota", "justificativa", "valid_final", "invalid_first", "retried", "attempts", "source", "prompt_sha256", "generation_seconds"]
    with open(out_dir / "judge_results.csv", "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, lineterminator="\n"); w.writeheader()
        for r in recs:
            w.writerow({"item_id": r["experiment_id"], "rubrica": r["rubrica"], "nota": "" if r["nota"] is None else r["nota"], "justificativa": r["justificativa"] or "",
                        "valid_final": int(r["valid_final"]), "invalid_first": int(r["invalid_first"]), "retried": int(r["retried"]), "attempts": len(r["attempts"]),
                        "source": r["source"], "prompt_sha256": r["prompt_sha256"], "generation_seconds": round(sum(a.get("generation_seconds") or 0 for a in r["attempts"]), 3)})
    with open(out_dir / "judge_raw.jsonl", "w", encoding="utf-8") as fh:
        for r in recs:
            fh.write(json.dumps({"item_id": r["experiment_id"], "rubrica": r["rubrica"], "attempts": [{"raw": a["raw"], "valid": a["valid"], "error": a["error"]} for a in r["attempts"]]},
                                ensure_ascii=False, sort_keys=True) + "\n")
    sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
    hashes = {"shard_logs": {str(f.relative_to(log_dir)): sha(f) for f in logs}, "judge_results_csv": sha(out_dir / "judge_results.csv"), "judge_raw_jsonl": sha(out_dir / "judge_raw.jsonl"),
              "n_records": len(recs), "n_invalid_first": sum(r["invalid_first"] for r in recs), "n_invalid_final": sum(not r["valid_final"] for r in recs)}
    (out_dir / "judge_hashes.json").write_text(json.dumps(hashes, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    return hashes
