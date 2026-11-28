"""F7: orquestração (sem lógica de notebook): teste trivial T6, 6 exemplos x 4 condições, repetição, classificador de dimensão por LLM.

Fundamentação: Transc. T6; CLAUDE.md §10 (F7), §14; docs/DECISIONS.md §3w-§3z. Só treino (TrainPathProvider); o hold-out não é acessível.
O log guarda o prompt FINAL COMPLETO (campo `prompt`, decisão do autor em 2026-10-24: linhas públicas e anonimizadas da UCI, sem
atributos protegidos) além dos hashes do prompt e das seções; `rebuild_prompt` é a verificação cruzada a partir dos artefactos e do código. Nenhum identificador pessoal: ids experimentais `f4_example_01..06`.
"""
import hashlib
import json
import re
import subprocess
from datetime import datetime, timezone
from importlib.metadata import PackageNotFoundError, version

from src.common.config import ROOT, load_config
from src.context.build_f4 import FIXED_EXAMPLES
from src.context.validate import protected_patterns
from src.dimension import llm_classifier
from src.dimension.main import classify_main
from src.eval import throughput
from src.eval.runlog import RunLog, fingerprint, make_key
from src.llm.backend import LLMBackend
from src.llm.hf_backend import BackendError, redact
from src.prompting.behaviors import LookupTable
from src.prompting.builder import NOT_PROVIDED, build_sections
from src.service.schemas import Question
from src.service.service import AssistantService

EXAMPLE_IDS = {f"f4_example_{i:02d}": pos for i, (_, pos, _) in enumerate(FIXED_EXAMPLES, 1)}
LIBS = ("torch", "transformers", "accelerate", "bitsandbytes", "huggingface_hub", "tokenizers", "safetensors", "scikit-learn", "numpy", "pandas", "PyYAML")
# HIPOTÉTICO, só para testes (T6, Transc. T6). T6a: par original; T6b: par compatível com a política padrão.
T6A_TABLE = LookupTable.hypothetical("tom", {"educado": "HIPOTÉTICO (apenas teste do mecanismo): responda de forma educada.",
                                             "arrogante": "HIPOTÉTICO (apenas teste do mecanismo): responda de forma arrogante."})
T6B_TABLE = LookupTable.hypothetical("registro", {"formal": "HIPOTÉTICO (apenas teste do mecanismo): responda de forma formal.",
                                                  "informal": "HIPOTÉTICO (apenas teste do mecanismo): responda de forma informal e descontraída."})
T6_TABLE = T6A_TABLE  # compatibilidade com testes anteriores
REPEAT_SOURCES = (("f4_example_01", "C2"), ("f4_example_03", "C2"), ("f4_example_06", "C2"))


def policy_without_tone(policy: str) -> str:
    """Variante de política SÓ PARA O TESTE T6a: sem as frases de tom e de respeito (que colidiam com "arrogante" na v1). Falha se restar alguma."""
    out = policy.replace(", em tom respeitoso e acolhedor", "").replace("organiza\u00e7\u00e3o e o tom da resposta", "organiza\u00e7\u00e3o da resposta")
    out = "\n".join(l for l in out.splitlines() if not l.startswith("- Em faixa baixa, adote um tom"))
    if re.search(r"\btom\b|respeit", out):
        raise ValueError("a variante sem tom ainda contém frases de tom ou de respeito")
    return out


def model_spec(cfg: dict, key: str | None = None) -> tuple:
    """(chave, especificação) do modelo escolhido por configuração; chave desconhecida é erro."""
    key = key or cfg["f7"]["default_model"]
    if key not in cfg["f7"]["models"]:
        raise ValueError(f"modelo desconhecido: {key} (válidos: {list(cfg['f7']['models'])})")
    return key, cfg["f7"]["models"][key]


def lib_versions() -> dict:
    out = {}
    for n in LIBS:
        try:
            out[n] = version(n)
        except PackageNotFoundError:
            out[n] = None
    return out


def git_state() -> dict:
    def run(*a):
        try:
            return subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True, timeout=20).stdout.strip()
        except Exception:
            return ""
    return {"commit": run("rev-parse", "HEAD") or None, "dirty": bool(run("status", "--porcelain"))}


def question_from_config(cfg: dict) -> Question:
    q = cfg["f7"]["question"]
    return Question(q["text"], q["id"])


class Runner:
    def __init__(self, cfg: dict, service: AssistantService, provider, backend: LLMBackend, log: RunLog, progress=print):
        self.cfg, self.service, self.provider, self.backend, self.log, self.progress = cfg, service, provider, backend, log, progress
        self.gen = dict(cfg["f7"]["generation"])
        self.fp = fingerprint({"generation": self.gen, "backend": backend.version})
        self.protected = protected_patterns(service.catalog_index)
        self.meta = {"artifacts": dict(service.artifacts), "libs": lib_versions(), "git": git_state(), "model_id": getattr(backend, "model_id", None), "model_commit": getattr(backend, "model_commit", None),
                     "model_commit_source": getattr(backend, "model_commit_source", None),
                     "system_role": service.system_role}
        self.counts = {"ok": 0, "skipped": 0, "error": 0}

    # ---- núcleo: uma geração, retomável ----
    def execute(self, exp_id, condition, qid, qtext, payload, prompt_sha, sections, extra=None, tag="", params=None) -> dict | None:
        """`payload`: texto (uma mensagem de utilizador) ou lista de mensagens {role, content}. O log guarda SEMPRE `messages`; o campo
        `prompt` (texto) só existe no formato single_user. `prompt_sha256` cobre exatamente o que é enviado."""
        messages = [{"role": "user", "content": payload}] if isinstance(payload, str) else [dict(m) for m in payload]
        params = {**self.gen, **(params or {})}
        fp = fingerprint({"generation": params, "backend": self.backend.version})
        key = make_key(exp_id, condition, qid, fp, prompt_sha, tag)
        if self.log.done(key):
            self.counts["skipped"] += 1
            return None
        rec = {"key": key, "experiment_id": exp_id, "condition": condition, "question_id": qid, "question_text": qtext, "tag": tag,
               "messages": messages, "prompt_format": "single_user" if isinstance(payload, str) else "system_user",
               **({"prompt": payload} if isinstance(payload, str) else {}), "prompt_sha256": prompt_sha, "section_sha256": {k: fingerprint(v) for k, v in sections.items()},
               "params_requested": params, "backend": {"name": self.backend.name, "version": self.backend.version},
               "created_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), **self.meta, **(extra or {})}
        try:
            self.backend.last_metrics = {}
            text = self.backend.generate(payload, **params)
            m = self.backend.last_metrics or {}
            rec.update(status="ok", answer=text, input_tokens=m.get("input_tokens"), output_tokens=m.get("output_tokens"),
                       generation_seconds=m.get("generation_seconds"), tokens_per_second=m.get("tokens_per_second"),
                       gpu_peak_mem_mb=m.get("gpu_peak_mem_mb"), hit_max_new_tokens=m.get("hit_max_new_tokens"),
                       params_effective=m.get("effective_params"), protected_terms_in_answer=[p for p in self.protected if re.search(p, text.lower())])
            self.counts["ok"] += 1
        except Exception as e:  # BaseException (KeyboardInterrupt, interrupção simulada) propaga sem registo
            rec.update(status="error", error={"type": type(e).__name__, "message": redact(e)[:300]})
            self.counts["error"] += 1
        self.progress(f"[{rec['status']}] {exp_id} {condition} {tag}".strip())
        return self.log.append(rec)

    # ---- 3.1 teste trivial T6a e T6b ----
    def trivial(self):
        q = question_from_config(self.cfg)
        runs = (("T6a", policy_without_tone(self.service.policy_text), "sem_tom", T6A_TABLE, ("educado", "arrogante")),
                ("T6b", self.service.policy_text, "padrao", T6B_TABLE, ("formal", "informal")))
        for cond, policy, variant, table, names in runs:
            for name in names:
                s = build_sections(policy, table.get(name), NOT_PROVIDED, [], q.text)
                sr = self.service.system_role
                self.execute(f"{cond.lower()}_{name}", cond, q.question_id, q.text, s.messages(sr) if sr else s.render(), s.sha256(sr), s.as_dict(), extra={"policy_variant": variant})

    # ---- 3.2 matriz ----
    def prepared(self, exp_id, condition):
        return self.service.prepare(self.provider.path_for(EXAMPLE_IDS[exp_id]), question_from_config(self.cfg), condition)

    def payload(self, prepared):
        return [dict(m) for m in prepared.messages] if prepared.system_role else prepared.prompt

    def matrix(self):
        q = question_from_config(self.cfg)
        for exp_id in EXAMPLE_IDS:
            for cond in self.cfg["f7"]["conditions"]:
                p = self.prepared(exp_id, cond)
                self.execute(exp_id, cond, q.question_id, q.text, self.payload(p), p.prompt_sha256, p.sections.as_dict(),
                             extra={"band": p.ctx.band, "dimension_rule": p.dimension.rule_label, "behavior_keys": list(p.behavior.keys) if p.behavior else []})

    def matrix_complete(self) -> bool:
        q = question_from_config(self.cfg)
        return all(self.log.done(make_key(e, c, q.question_id, self.fp, self.prepared(e, c).prompt_sha256))
                   for e in EXAMPLE_IDS for c in self.cfg["f7"]["conditions"])

    # ---- 3.4 reprodutibilidade ----
    def repeat(self) -> list:
        q = question_from_config(self.cfg); out = []
        for exp_id, cond in REPEAT_SOURCES[: self.cfg["f7"]["reproducibility_repeats"]]:
            p = self.prepared(exp_id, cond)
            self.execute(exp_id, cond, q.question_id, q.text, self.payload(p), p.prompt_sha256, p.sections.as_dict(), tag="repeat")
            first = next(r for r in self.log.ok_records() if r["experiment_id"] == exp_id and r["condition"] == cond and r["tag"] == "")
            again = next((r for r in self.log.ok_records() if r["experiment_id"] == exp_id and r["condition"] == cond and r["tag"] == "repeat"), None)
            out.append({"experiment_id": exp_id, "condition": cond, "identical": bool(again and again["answer"] == first["answer"])})
        return out

    # ---- 3.5 dimensão por LLM (opt-in) ----
    def llm_dimension(self) -> dict:
        import numpy as np
        ft, cat, cfg = self.provider.ft, self.service.catalog_index, self.cfg
        leaves = ft.model.apply(ft.X_train); rows = []
        from src.explain.path import extract_path
        n = cfg["f7"]["llm_dimension"].get("max_new_tokens", 16)
        for lf in sorted(set(leaves.tolist())):
            sp = extract_path(ft, ft.X_train[int(np.flatnonzero(leaves == lf)[0])], "x", cfg["f3"]["eps"], cfg["bands"]["cuts"])
            prompt = llm_classifier.build_prompt(sp, cat)
            rule = classify_main(sp, cat, cfg).rule_label
            rec = self.execute(f"leaf_{lf:02d}", "DIM", "dim_B1", "classificação da dimensão (D4, parte LLM)", prompt,
                               hashlib.sha256(prompt.encode("utf-8")).hexdigest(), {"prompt": prompt}, extra={"rule_label": rule}, params={"max_new_tokens": n})
            ans = rec["answer"] if rec and rec["status"] == "ok" else next((r["answer"] for r in self.log.ok_records() if r["experiment_id"] == f"leaf_{lf:02d}" and r["condition"] == "DIM"), None)
            if ans is not None:
                rows.append({"leaf": int(lf), "rule": rule, "llm": llm_classifier.parse_label(ans)})
        return llm_classifier.compare(rows)

    # ---- fluxo completo ----
    def run(self, steps=("trivial", "matrix", "repeat", "llm_dim"), llm_dim_enabled=False) -> dict:
        res = {"steps": {}, "errors_before": sum(r["status"] == "error" for r in self.log.records)}
        if self.log.repaired:
            res["log_repaired"] = self.log.repaired
        if "trivial" in steps:
            self.trivial(); res["steps"]["trivial"] = "executado"
        if "matrix" in steps:
            self.matrix(); res["steps"]["matrix"] = "executado"
        ok_matrix = self.matrix_complete() if "matrix" in steps else False
        res["matrix_complete"] = ok_matrix
        if "repeat" in steps:
            if ok_matrix:
                res["repeat"] = self.repeat(); res["steps"]["repeat"] = "executado"
            else:
                res["steps"]["repeat"] = "não executado: matriz incompleta"
        if "llm_dim" in steps:
            if not llm_dim_enabled:
                res["steps"]["llm_dim"] = "não executado: opção desligada (ativação explícita do autor)"
            elif not ok_matrix:
                res["steps"]["llm_dim"] = "não executado: etapas anteriores com problemas"
            else:
                res["llm_dim"] = self.llm_dimension(); res["steps"]["llm_dim"] = "executado"
        res["counts"] = dict(self.counts)
        res["throughput"] = throughput.summarize([r for r in self.log.ok_records() if r["condition"] in self.cfg["f7"]["conditions"] and r["tag"] == ""])
        return res


def rebuild_prompt(service: AssistantService, provider, cfg: dict, exp_id: str, condition: str) -> tuple:
    """Reconstrói o prompt de um registo do log (para inspeção): devolve (prompt, sha256)."""
    p = service.prepare(provider.path_for(EXAMPLE_IDS[exp_id]), question_from_config(cfg), condition)
    return p.prompt, p.prompt_sha256
