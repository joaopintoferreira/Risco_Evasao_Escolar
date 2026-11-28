"""F9d: ingestão e integridade dos resultados reais da F9c (C4, C0R e sondas), SÓ-LEITURA sobre os logs (nunca reescreve `experiments/f9/llama31/`).

Fundamentação: Art. §4.8 (avaliação em três camadas; checagens automáticas e avaliação manual); CLAUDE.md §10 (F9) e §7.10 (registo completo); docs/DECISIONS.md §3ak.
Tudo é DESCRITIVO: este módulo não corrige, não repete gerações e não altera nenhum artefacto congelado (prompts, regras, corpus, índice, manifesto, verificadores,
lista de nomes de serviço). Lê os JSONL como bytes/linhas (sem `RunLog`, que repararia ficheiros), valida contra `experiments/f9/prompt_manifest.json` e contra o
estado do repositório, e devolve problemas em lista (`problems`); quem chama decide parar. Uso: `python -m src.eval.f9d_report` (análise, relatório e folha cega).
"""
import glob
import json
import subprocess
from collections import Counter, defaultdict
from pathlib import Path

from src.common.config import ROOT, load_config
from src.eval.f9_manifest import MANIFEST
from src.prompting.builder import messages_sha256


def read_jsonl(path) -> list:
    """Lê um JSONL sem o modificar. Uma última linha incompleta ou inválida é erro (não é reparada)."""
    data = Path(path).read_bytes()
    if data and not data.endswith(b"\n"):
        raise ValueError(f"{path}: última linha incompleta")
    return [json.loads(l) for l in data.decode("utf-8").splitlines() if l.strip()]


def load_raw(cfg: dict, base=None) -> tuple:
    """(registos de shards, registos de sondas) como lidos; cada registo ganha `_file`."""
    base = Path(base) if base else ROOT / cfg["f9"]["run"]["repo_log_dir"]
    shards, probes = [], []
    for f in sorted(glob.glob(str(base / "shard_*" / "f9_results.jsonl"))):
        shards += [{**r, "_file": str(Path(f).relative_to(base))} for r in read_jsonl(f)]
    for f in sorted(glob.glob(str(base / "probes" / "f9_probes.jsonl"))):
        probes += [{**r, "_file": str(Path(f).relative_to(base))} for r in read_jsonl(f)]
    return shards, probes


def _git(*args) -> str:
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True).stdout.strip()


def validate(cfg: dict, shards: list, probes: list, f8_ref: dict | None = None) -> dict:
    """Integridade da corrida. Devolve {"problems": [...], "notes": [...], ...contagens...}. `problems` vazio = pode analisar."""
    man = json.loads((ROOT / MANIFEST).read_text(encoding="utf-8"))
    art = man["artifacts"]; allr = shards + probes; problems, notes = [], []
    exp_keys = {(g["experiment_id"], g["condition"], g["question_id"]): g for g in man["generations"]}
    got = Counter((r["experiment_id"], r["condition"], r["question_id"]) for r in allr)
    n_cond = Counter((r["condition"], r["question_id"]) for r in allr if r["status"] == "ok")
    if len(allr) != man["n_generations"]:
        problems.append(f"{len(allr)} registos (esperado {man['n_generations']})")
    if any(r["status"] != "ok" for r in allr):
        problems.append("há registos com status != ok: " + str(Counter(r["status"] for r in allr)))
    dup = [k for k, v in got.items() if v > 1]
    if dup: problems.append(f"{len(dup)} (estudante, condição, pergunta) duplicados: {dup[:3]}")
    if len({r["key"] for r in allr}) != len(allr): problems.append("chaves duplicadas")
    missing, extra = sorted(set(exp_keys) - set(got)), sorted(set(got) - set(exp_keys))
    if missing: problems.append(f"faltam {len(missing)} gerações do manifesto: {missing[:3]}")
    if extra: problems.append(f"{len(extra)} registos fora do manifesto: {extra[:3]}")
    # contagens por shard e por estudante
    per_shard = Counter(r["shard"] for r in shards)
    if sorted(per_shard.values()) != [40, 40, 40] or len(per_shard) != 3: problems.append(f"shards: {dict(per_shard)} (esperado 3 x 40)")
    file_vs_field = [r["experiment_id"] for r in shards if r["_file"].split("/")[0] != f"shard_{r['shard']}"]
    if file_vs_field: problems.append(f"campo `shard` não corresponde ao ficheiro: {file_vs_field[:3]}")
    stu_shards = defaultdict(set)
    for r in shards: stu_shards[r["experiment_id"]].add(r["shard"])
    if any(len(v) != 1 for v in stu_shards.values()): problems.append("estudante repartido por mais de um shard")
    per_stu = Counter(r["experiment_id"] for r in shards)
    if len(per_stu) != 30 or set(per_stu.values()) != {4}: problems.append(f"registos por estudante: {dict(Counter(per_stu.values()))} em {len(per_stu)} estudantes (esperado 30 x 4)")
    for c in (("C4", "Q1"), ("C4", "Q2"), ("C4", "Q3"), ("C0R", "Q3")):
        if n_cond[c] != 30: problems.append(f"{c}: {n_cond[c]} (esperado 30)")
    if len(probes) != 6: problems.append(f"{len(probes)} sondas (esperado 6)")
    # prompts, chunks e hashes contra o manifesto
    bad_prompt = [k for r in allr if (k := (r["experiment_id"], r["condition"], r["question_id"])) in exp_keys and r["prompt_sha256"] != exp_keys[k]["prompt_sha256"]]
    bad_chunks = [k for r in allr if (k := (r["experiment_id"], r["condition"], r["question_id"])) in exp_keys and [p["chunk_id"] for p in r["rag"]["passages"]] != exp_keys[k]["chunks"]]
    bad_msg = [r["experiment_id"] for r in allr if messages_sha256(r["messages"]) != r["prompt_sha256"]]
    if bad_prompt: problems.append(f"{len(bad_prompt)} prompt_sha256 diferentes do manifesto: {bad_prompt[:3]}")
    if bad_chunks: problems.append(f"{len(bad_chunks)} listas de chunks diferentes do manifesto: {bad_chunks[:3]}")
    if bad_msg: problems.append(f"{len(bad_msg)} registos cujo hash das mensagens guardadas não confere com prompt_sha256")
    for fld, want in (("corpus_sha256", art["corpus_sha256"]), ("index_sha256", art["index_sha256"]), ("rules_sha256", art["rag_rules_text_sha256"])):
        bad = [r["experiment_id"] for r in allr if r["rag"].get(fld) != want]
        if bad: problems.append(f"{len(bad)} registos com {fld} diferente do congelado")
    for fld, key in (("system_prompt", "system_prompt_sha256"), ("behaviors", "behaviors_sha256")):
        bad = [r["experiment_id"] for r in allr if r["artifacts"].get(fld) != art[key]]
        if bad: problems.append(f"{len(bad)} registos com artifacts.{fld} diferente do congelado")
    # ambiente
    def uniq(get): return {json.dumps(get(r), sort_keys=True) for r in allr}
    commits = uniq(lambda r: r["git"]["commit"]); dirty = uniq(lambda r: r["git"]["dirty"])
    if len(commits) != 1: problems.append(f"commits diferentes: {commits}")
    if dirty != {"false"}: problems.append(f"árvore suja em algum registo: {dirty}")
    commit = json.loads(next(iter(commits)))
    if _git("cat-file", "-t", commit) != "commit": problems.append(f"commit {commit[:8]} não existe no repositório local")
    rev = cfg["f7"]["models"][cfg["f9"]["run"]["model_key"]].get("revision")
    if uniq(lambda r: r["model_commit"]) != {json.dumps(rev)}: problems.append(f"model_commit != revisão fixada {rev}")
    for fld, get in (("libs", lambda r: r["libs"]), ("backend", lambda r: r["backend"]), ("params_effective", lambda r: r["params_effective"]), ("params_requested", lambda r: r["params_requested"]),
                     ("model_id", lambda r: r["model_id"]), ("prompt_format", lambda r: r["prompt_format"]), ("artifacts", lambda r: r["artifacts"])):
        if len(uniq(get)) != 1: problems.append(f"{fld} incoerente entre registos")
    if f8_ref:
        for fld in ("libs", "model_commit", "model_id"):
            if json.dumps(allr[0][fld], sort_keys=True) != json.dumps(f8_ref[fld], sort_keys=True): problems.append(f"{fld} difere da F8")
        diff_art = sorted(k for k in allr[0]["artifacts"] if allr[0]["artifacts"][k] != f8_ref["artifacts"].get(k))
        if diff_art: notes.append(f"artifacts que diferem da F8: {diff_art} (o hash do `config` muda porque a F9 acrescentou chaves à configuração; os restantes iguais)")
    # conteúdo
    trunc = [(r["experiment_id"], r["condition"], r["question_id"], r["output_tokens"]) for r in allr if r.get("hit_max_new_tokens")]
    empty = [r["experiment_id"] for r in allr if not (r.get("answer") or "").strip()]
    prot = [(r["experiment_id"], r["condition"], r["question_id"], r["protected_terms_in_answer"]) for r in allr if r.get("protected_terms_in_answer")]
    if empty: problems.append(f"{len(empty)} respostas vazias")
    if prot: problems.append(f"termos protegidos na resposta: {prot[:3]}")
    if trunc: notes.append(f"{len(trunc)} respostas truncadas (hit_max_new_tokens): {trunc}")
    secs = [r["generation_seconds"] for r in allr]; tps = [r["tokens_per_second"] for r in allr]
    stats = {"n": len(allr), "commit": commit, "model_commit": allr[0]["model_commit"], "libs": allr[0]["libs"], "backend": allr[0]["backend"],
             "params_effective": allr[0]["params_effective"], "truncated": trunc, "empty": empty, "gpu_peak_mem_mb_max": max(r["gpu_peak_mem_mb"] for r in allr),
             "input_tokens_mean": sum(r["input_tokens"] for r in allr) / len(allr), "input_tokens_max": max(r["input_tokens"] for r in allr),
             "output_tokens_mean": sum(r["output_tokens"] for r in allr) / len(allr), "generation_seconds_total": sum(secs), "generation_seconds_mean": sum(secs) / len(secs),
             "tokens_per_second_mean": sum(tps) / len(tps), "created_utc": [min(r["created_utc"] for r in allr), max(r["created_utc"] for r in allr)],
             "per_shard": dict(per_shard), "per_condition": {f"{c}|{q}": n for (c, q), n in sorted(n_cond.items())}}
    return {"problems": problems, "notes": notes, **stats}
