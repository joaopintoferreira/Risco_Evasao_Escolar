"""F9c: corrida das condições com RAG (C4 = C2 + materiais; C0R = C0 + materiais, só Q3) e das sondas de cobertura. NÃO é executada aqui: o autor corre-a no Colab.

Fundamentação: CLAUDE.md §10 (F9); docs/DECISIONS.md §3ak. Mesma amostra congelada de 30 estudantes (experiments/f8/sample.json), mesmos parâmetros do LLM da F8
(f7.generation) e papel de sistema. Ordem: estudante -> pergunta -> condição (uma queda de sessão deixa estudantes completos). Cada registo guarda, em `rag`, os ids dos
chunks, scores, abrangência de cada chunk, a consulta, os hashes do corpus e do índice e o hash das regras do RAG. As sondas (6 consultas fixas com um contexto fixo
de um exemplo de desenvolvimento) vão para um log à parte e ficam fora das contas.
"""
import hashlib
from pathlib import Path

import yaml

from src.common.config import ROOT
from src.eval.f7_runner import EXAMPLE_IDS, Runner
from src.eval.f8_runner import F8Runner, shard_dir_name
from src.eval.f8_sample import load_frozen
from src.eval.runlog import RunLog
from src.retrieval.retriever import RagRetriever
from src.retrieval.search import build_query
from src.service.schemas import Question

RAG_CONDITIONS = ("C4", "C0R")


def rag_record(service, retriever: RagRetriever, prep) -> dict:
    """Proveniência da recuperação de um prompt já montado (`prep.passages` tem as passagens usadas)."""
    dim = prep.dimension.key if prep.condition == "C4" else None
    return {"condition_base": {"C4": "C2", "C0R": "C0"}[prep.condition], "query": build_query(prep.question.text, dim, retriever.cfg["f9"]), "query_dimension": dim,
            "retriever": retriever.meta["retriever"], "corpus_sha256": retriever.meta["corpus_sha256"], "index_sha256": retriever.meta["index_sha256"],
            "top_k": retriever.meta["top_k"], "max_por_fonte": retriever.meta["max_por_fonte"],
            "rules_sha256": hashlib.sha256(service.rag_rules.encode("utf-8")).hexdigest(),
            "passages": [{**p.meta, "source": p.source, "url": p.url, "text": p.text} for p in prep.passages]}


def f9_questions(cfg: dict, condition: str) -> list:
    wanted = cfg["f9"]["run"]["conditions"][condition]
    return [q for q in (Question(x["text"], x["id"]) for x in cfg["f8"]["questions"]) if q.question_id in wanted]


def expected_f9_generations(cfg: dict, n_students: int) -> int:
    return n_students * sum(len(v) for v in cfg["f9"]["run"]["conditions"].values())


class F9Runner(F8Runner):
    def __init__(self, cfg, service, provider, backend, log: RunLog, sample, donors, retriever: RagRetriever, shard=(0, 1), probe_log: RunLog | None = None, progress=print):
        super().__init__(cfg, service, provider, backend, log, sample, donors, shard, progress)
        self.retriever, self.probe_log = retriever, probe_log

    def run_shard(self) -> dict:
        for s in self.my_students():
            path = self.provider.path_for(s["csv_position"])
            for q in f9_questions(self.cfg, "C4"):                      # Q1, Q2, Q3; C0R só onde configurado (Q3)
                for cond in RAG_CONDITIONS:
                    if q.question_id not in self.cfg["f9"]["run"]["conditions"][cond]:
                        continue
                    prep = self.service.prepare(path, q, cond)
                    extra = {"stratum": s["stratum"], "band": s["band"], "dimension_rule": s["dimension"], "shard": self.shard[0], "rag": rag_record(self.service, self.retriever, prep),
                             "band_received": None if cond == "C0R" else s["band"], "dimension_received": None if cond == "C0R" else s["dimension"], "donor_id": None}
                    self.execute(s["id"], cond, q.question_id, q.text, self.payload(prep), prep.prompt_sha256, prep.sections.as_dict(), extra=extra)
        return {"counts": dict(self.counts), "students": len(self.my_students())}

    def run_probes(self) -> dict:
        """6 sondas de cobertura em C4 com o contexto fixo de um exemplo de desenvolvimento. Fora das contas (log à parte)."""
        spec = yaml.safe_load((ROOT / self.cfg["f9"]["run"]["probes_file"]).read_text(encoding="utf-8"))
        path = self.provider.path_for(EXAMPLE_IDS[spec["context_example"]])
        runner = Runner(self.cfg, self.service, self.provider, self.backend, self.probe_log, self.progress)
        for pr in spec["sondas"]:
            q = Question(pr["pergunta"], pr["id"])
            prep = self.service.prepare(path, q, "C4")
            extra = {"probe": True, "context_example": spec["context_example"], "cobertura_esperada": pr["cobertura"], "origem": pr["origem"],
                     "band": path.band, "dimension_rule": prep.dimension.rule_label, "rag": rag_record(self.service, self.retriever, prep)}
            runner.execute(f"f9_probe_{pr['id']}", "C4", pr["id"], q.text, self.payload(prep), prep.prompt_sha256, prep.sections.as_dict(), extra=extra)
        return {"counts": dict(runner.counts), "probes": len(spec["sondas"])}


def make_f9_runner(cfg, backend, log_dir, shard, system_role=True, progress=print):
    """Monta serviço (com RAG só em C4/C0R), provider, recuperador e logs; devolve o F9Runner (usado pelo notebook e pelos testes)."""
    from src.service.provider import TrainPathProvider
    from src.service.service import AssistantService
    sample, donors = load_frozen(cfg)
    retriever = RagRetriever(cfg)
    service = AssistantService.from_config(backend, retriever, None, cfg, generation=cfg["f7"]["generation"], system_role=system_role, rag_conditions=RAG_CONDITIONS)
    base = Path(log_dir)
    return F9Runner(cfg, service, TrainPathProvider(cfg), backend, RunLog(base / shard_dir_name(shard[0]) / "f9_results.jsonl"), sample, donors, retriever, shard,
                    RunLog(base / "probes" / "f9_probes.jsonl"), progress)


def estimate_seconds(cfg: dict, f8_records: list, retriever: RagRetriever | None = None) -> dict:
    """Estimativa [I] do tempo da F9c a partir dos registos da F8 (tokens/s de saída e tempo de geração) e do nº de palavras dos materiais.
    Entrada extra por geração ~ palavras(materiais + regras) * 1,7 tokens/palavra (razão do português; pressuposto). O pré-preenchimento (prefill) custa pouco
    face à geração; usa-se o tempo médio por geração da F8 mais uma folga proporcional ao aumento de tokens de entrada."""
    import numpy as np
    ok = [r for r in f8_records if r.get("generation_seconds")]
    sec = float(np.mean([r["generation_seconds"] for r in ok])); tin = float(np.mean([r["input_tokens"] for r in ok]))
    n = expected_f9_generations(cfg, cfg["f8"]["n_students"]) + 6
    return {"f8_mean_seconds_per_generation": sec, "f8_mean_input_tokens": tin, "n_generations": n, "estimated_hours": n * sec / 3600,
            "estimated_hours_with_input_overhead_10pct": n * sec * 1.10 / 3600}
