"""F8: corrida do contraste C0, C1, C2, C2b, C3 (sem RAG), com shards e retoma. NÃO é executada aqui: o autor corre-a no Colab (Llama 3.1).

Fundamentação: CLAUDE.md §10 (F8); docs/DECISIONS.md §3ad. Ordem: estudante -> pergunta -> condição (uma queda de sessão deixa estudantes completos).
Batch 1, greedy, parâmetros de f7.generation, modelo f7.models.<f8.model_key> com system_role. O estudante da amostra é pseudónimo (f8_sNN).
C3 (placebo): contexto e comportamento do DOADOR (faixa e dimensão diferentes; nunca o próprio), pergunta do estudante; o id do doador vai no log.
"""
from pathlib import Path

from src.eval.f7_runner import Runner
from src.eval.runlog import RunLog
from src.eval.f8_sample import load_frozen
from src.service.schemas import Question


def shard_of(index: int, n_shards: int) -> int:
    return index % n_shards


def shard_dir_name(i: int) -> str:
    return f"shard_{i}"


def f8_questions(cfg: dict) -> list:
    return [Question(q["text"], q["id"]) for q in cfg["f8"]["questions"]]


class F8Runner(Runner):
    def __init__(self, cfg, service, provider, backend, log: RunLog, sample: dict, donors: dict, shard: tuple = (0, 1), progress=print):
        super().__init__(cfg, service, provider, backend, log, progress)
        self.sample, self.donors, self.shard = sample, donors["donors"], shard
        self.by_id = {s["id"]: s for s in sample["students"]}
        self.student_index = {s["id"]: i for i, s in enumerate(sample["students"])}

    def my_students(self) -> list:
        i, n = self.shard
        return [s for s in self.sample["students"] if shard_of(self.student_index[s["id"]], n) == i]

    def prepare(self, student: dict, question: Question, condition: str):
        """(Prepared, extra) da condição. C3 usa o caminho do doador com a condição C2 e a pergunta do estudante."""
        if condition == "C3":
            donor = self.by_id[self.donors[student["id"]]]
            assert donor["id"] != student["id"] and donor["band"] != student["band"] and donor["dimension"] != student["dimension"]
            prep = self.service.prepare(self.provider.path_for(donor["csv_position"]), question, "C2")
            received = (donor["band"], donor["dimension"], donor["id"])
        else:
            prep = self.service.prepare(self.provider.path_for(student["csv_position"]), question, condition)
            received = (None if condition == "C0" else student["band"], None if condition in ("C0", "C1") else student["dimension"], None)
        extra = {"stratum": student["stratum"], "band": student["band"], "dimension_rule": student["dimension"], "donor_id": received[2],
                 "band_received": received[0], "dimension_received": received[1], "shard": self.shard[0]}
        return prep, extra

    def run_shard(self) -> dict:
        conds = self.cfg["f8"]["conditions"]
        for s in self.my_students():
            for q in f8_questions(self.cfg):
                for cond in conds:
                    prep, extra = self.prepare(s, q, cond)
                    self.execute(s["id"], cond, q.question_id, q.text, self.payload(prep), prep.prompt_sha256, prep.sections.as_dict(), extra=extra)
        return {"counts": dict(self.counts), "students": len(self.my_students())}


def expected_generations(cfg: dict, n_students: int) -> int:
    return n_students * len(cfg["f8"]["questions"]) * len(cfg["f8"]["conditions"])


def make_runner(cfg, backend, log_dir, shard, system_role=True, progress=print):
    """Monta serviço + provider + log do shard e devolve o F8Runner (usado pelo notebook e pelos testes)."""
    from src.rag.retriever import FakeRetriever
    from src.service.provider import TrainPathProvider
    from src.service.service import AssistantService
    sample, donors = load_frozen(cfg)
    service = AssistantService.from_config(backend, FakeRetriever(), None, cfg, generation=cfg["f7"]["generation"], system_role=system_role)
    log = RunLog(Path(log_dir) / shard_dir_name(shard[0]) / "f8_results.jsonl")
    return F8Runner(cfg, service, TrainPathProvider(cfg), backend, log, sample, donors, shard, progress)
