"""F10/F11: lançador. Local sem GPU: `python -m src.app --mode replay` (modo final da entrega). O código do modo live (célula 6b do notebook, `build_core(mode='live', backend=...)`)
e os seus testes ficam no repositório, mas o modo live NÃO faz parte da entrega e não é oferecido pela linha de comandos nem pela interface (docs/DECISIONS.md §3an)."""
import argparse

from src.app.core import DemoCore, Replay
from src.common.config import load_config
from src.eval.f8_sample import load_frozen


def build_core(mode: str = "replay", backend=None, eval_log=None, cfg: dict | None = None) -> DemoCore:
    from src.rag.retriever import FakeRetriever
    from src.service.provider import TrainPathProvider
    from src.service.service import AssistantService
    from src.llm.backend import FakeBackend
    cfg = cfg or load_config()
    be = backend or FakeBackend()
    if mode == "live" and backend is None:
        raise ValueError("modo live exige um backend já carregado (HFBackend.load na GPU)")
    service = AssistantService.from_config(be, FakeRetriever(), None, cfg, generation=cfg["f7"]["generation"], system_role=True)
    sample, donors = load_frozen(cfg)
    from src.retrieval.retriever import RagRetriever
    provider = TrainPathProvider(cfg)
    rag_service = AssistantService.from_config(be, RagRetriever(cfg), None, cfg, generation=cfg["f7"]["generation"], system_role=True, rag_conditions=("C4", "C0R"))   # F9c
    from src.app.profiles import load_names, load_outcomes
    names = load_names(sample["students"])
    outcomes = load_outcomes(cfg, sample["students"], provider.ft.train_pos)
    return DemoCore(cfg, service, provider, sample, donors, mode, Replay(cfg) if mode == "replay" else None, be, eval_log, rag_service, names, outcomes)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--mode", choices=("replay",), default="replay", help="único modo oferecido: respostas pré-geradas (o modo live não faz parte da entrega, docs/DECISIONS.md §3an)")
    ap.add_argument("--share", action="store_true", help="link público do Gradio (desligado por omissão; só para dados públicos da UCI)")
    ap.add_argument("--port", type=int, default=None)
    ap.add_argument("--eval-log", default=None, help="JSONL local opcional com as interações do avaliador (sem dados pessoais)")
    a = ap.parse_args()
    from src.app.ui import launch
    launch(build_core(a.mode, eval_log=a.eval_log), share=a.share, server_port=a.port)


if __name__ == "__main__":
    main()
