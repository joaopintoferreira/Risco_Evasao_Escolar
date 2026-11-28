"""F9c: manifesto dos prompts congelados de C4, C0R e das sondas (126 gerações) e dos artefactos que os determinam. NÃO chama nenhum LLM.

Fundamentação: docs/DECISIONS.md §3ak (F9c, passo 2). O manifesto guarda, por geração, o hash do prompt enviado (`prompt_sha256`) e os ids dos chunks recuperados, mais os hashes
do bloco de regras, do índice, do corpus, do ficheiro de nomes de serviço e das sondas. `tests/test_f9c.py::F9_FROZEN` repete os hashes-resumo; o teste falha se algo mudar.
Uso: `python -m src.eval.f9_manifest` (reescreve o manifesto; só com decisão explícita dos autores) | `--check` (compara sem escrever).
"""
import hashlib
import json
import sys

import yaml

from src.common.config import ROOT, load_config, sha256_of
from src.eval.f7_runner import EXAMPLE_IDS
from src.eval.f8_sample import load_frozen
from src.llm.backend import FakeBackend
from src.prompting.builder import load_rag_rules
from src.retrieval.retriever import RagRetriever
from src.service.provider import TrainPathProvider
from src.service.schemas import Question
from src.service.service import AssistantService

MANIFEST = "experiments/f9/prompt_manifest.json"


def canonical_sha(obj) -> str:
    return hashlib.sha256(json.dumps(obj, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()


def artifact_hashes(cfg: dict, ret: RagRetriever) -> dict:
    f9 = cfg["f9"]
    return {"rag_rules_file_sha256": sha256_of(ROOT / f9["rag_rules_file"]),
            "rag_rules_text_sha256": hashlib.sha256(load_rag_rules(ROOT / f9["rag_rules_file"]).encode("utf-8")).hexdigest(),
            "corpus_sha256": ret.meta["corpus_sha256"], "index_sha256": ret.meta["index_sha256"], "chunks_file_sha256": sha256_of(ROOT / f9["chunks_file"]),
            "service_names_sha256": sha256_of(ROOT / "data/corpus/f9_service_names.yaml"), "probes_sha256": sha256_of(ROOT / f9["run"]["probes_file"]),
            "system_prompt_sha256": sha256_of(ROOT / cfg["f6"]["system_prompt_file"]), "behaviors_sha256": sha256_of(ROOT / cfg["f6"]["behaviors_file"])}


def build_manifest(cfg: dict | None = None) -> dict:
    cfg = cfg or load_config(); ret = RagRetriever(cfg); provider = TrainPathProvider(cfg); sample, _ = load_frozen(cfg)
    svc = AssistantService.from_config(FakeBackend(), ret, None, cfg, generation=cfg["f7"]["generation"], system_role=True, rag_conditions=("C4", "C0R"))
    qs = {q["id"]: Question(q["text"], q["id"]) for q in cfg["f8"]["questions"]}; run = cfg["f9"]["run"]["conditions"]
    gens = []
    for s in sample["students"]:
        path = provider.path_for(s["csv_position"])
        for qid in ("Q1", "Q2", "Q3"):
            for cond in ("C4", "C0R"):
                if qid in run[cond]:
                    p = svc.prepare(path, qs[qid], cond)
                    gens.append({"experiment_id": s["id"], "condition": cond, "question_id": qid, "prompt_sha256": p.prompt_sha256, "chunks": [x.meta["chunk_id"] for x in p.passages]})
    spec = yaml.safe_load((ROOT / cfg["f9"]["run"]["probes_file"]).read_text(encoding="utf-8"))
    ppath = provider.path_for(EXAMPLE_IDS[spec["context_example"]])
    for sd in spec["sondas"]:
        p = svc.prepare(ppath, Question(sd["pergunta"], sd["id"]), "C4")
        gens.append({"experiment_id": f"f9_probe_{sd['id']}", "condition": "C4", "question_id": sd["id"], "prompt_sha256": p.prompt_sha256, "chunks": [x.meta["chunk_id"] for x in p.passages]})
    arts = artifact_hashes(cfg, ret)
    return {"version": "f9c-1", "n_generations": len(gens), "artifacts": arts, "prompts_digest_sha256": canonical_sha(gens), "generations": gens}


def main():
    m = build_manifest()
    if "--check" in sys.argv:
        old = json.loads((ROOT / MANIFEST).read_text(encoding="utf-8"))
        print("IGUAL" if old == m else "DIFERENTE"); raise SystemExit(0 if old == m else 1)
    (ROOT / MANIFEST).parent.mkdir(parents=True, exist_ok=True)
    (ROOT / MANIFEST).write_text(json.dumps(m, indent=1, ensure_ascii=False, sort_keys=True) + "\n", encoding="utf-8")
    print(m["n_generations"], "prompts; digest", m["prompts_digest_sha256"]); print(json.dumps(m["artifacts"], indent=1))


if __name__ == "__main__":
    main()
