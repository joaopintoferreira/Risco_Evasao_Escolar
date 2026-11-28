"""F6: AssistantService, orquestração sem lógica de interface e sem LLM real.

Fundamentação: Art. §4.4 (pipeline), §4.5; Transc. T3, T5; CLAUDE.md §9.4-§9.6, §10 (F6), §15 (a interface é camada fina sobre isto).
Cadeia: caminho real (F3) -> contexto (F4) -> dimensão B1 (F5) -> comportamento (tabela) -> prompt determinístico -> backend injetado
-> resposta auditável. O backend e o recuperador são injetados (FakeBackend/FakeRetriever nesta fase).
"""
import hashlib
import json
import platform
import re
from dataclasses import dataclass, replace
from importlib.metadata import version as pkg_version

from src.common.config import ROOT, load_config, sha256_of
from src.context.builder import build_context
from src.context.validate import ContextValidationError, protected_patterns
from src.data.catalog import load_catalog
from src.dimension.main import classify_main
from src.explain.path import load_band_rates
from src.llm.backend import LLMBackend
from src.prompting.behaviors import BAND_TO_KEY, BehaviorTable, load_behaviors
from src.prompting.builder import NOT_PROVIDED, build_sections, format_behavior, format_materials, load_policy, load_rag_rules
from src.rag.retriever import FakeRetriever, Retriever
from src.service.schemas import AssistantResponse, Question

SCHEMA_VERSION = "f6-1"


def artifact_hashes(cfg: dict) -> dict:
    """sha256 dos artefactos que determinam o prompt. Não inclui nenhum dado do hold-out."""
    p, f6 = cfg["paths"], cfg["f6"]
    files = {"config": "configs/config.yaml", "csv": p["raw_csv"], "split_indices": p["split_file"], "catalog": p["catalog"],
             "band_rates": p["band_rates_file"], "tree_nodes": cfg["f3"]["tree_artifact"],
             "behaviors": f6["behaviors_file"], "system_prompt": f6["system_prompt_file"]}
    out = {k: sha256_of(ROOT / v) for k, v in files.items()}
    out["tree_structural_sha256"] = json.loads((ROOT / cfg["f3"]["tree_artifact"]).read_text(encoding="utf-8"))["tree_sha256"]
    return out


def assert_no_protected(catalog_index: dict, **texts: str) -> None:
    """Última barreira: termos de atributos protegidos não podem existir na política, no comportamento nem no contexto."""
    for name, text in texts.items():
        low = text.lower()
        hits = [p for p in protected_patterns(catalog_index) if re.search(p, low)]
        if hits:
            raise ContextValidationError(f"termo de atributo protegido em '{name}': {hits}")


CONDITIONS = ("C0", "C1", "C2", "C2b")
RAG_CONDITIONS = ("C4", "C0R")   # F9c: C4 = C2 + materiais; C0R = C0 + materiais. Só existem num serviço criado com `rag_conditions`.


@dataclass(frozen=True)
class Prepared:
    """Prompt já montado (sem geração): permite calcular a chave de retoma antes de gastar GPU."""
    path: object
    question: Question
    condition: str
    ctx: object
    dimension: object
    behavior: object
    passages: tuple
    sections: object
    prompt: str          # texto completo das cinco seções (renderização única)
    prompt_sha256: str   # hash do que é ENVIADO: texto (single_user) ou JSON das duas mensagens (system_user)
    messages: tuple = ()
    system_role: bool = False


class AssistantService:
    def __init__(self, *, cfg: dict, backend: LLMBackend, retriever: Retriever, behaviors: BehaviorTable, catalog_index: dict,
                 band_rates: dict, policy_text: str, artifacts: dict, generation: dict | None = None, system_role: bool = False,
                 rag_conditions: tuple | None = None, rag_rules: str | None = None):
        # rag_conditions=None: comportamento legado (o recuperador injetado é consultado em todas as condições; com FakeRetriever nunca devolve nada).
        # rag_conditions=(...): SÓ essas condições consultam o recuperador e recebem o bloco de regras; C0–C3 nunca recebem materiais (F9c, byte-identidade com a F8).
        self.system_role = system_role
        self.rag_conditions, self.rag_rules = (tuple(rag_conditions) if rag_conditions is not None else None), rag_rules
        self.cfg, self.backend, self.retriever, self.behaviors = cfg, backend, retriever, behaviors
        self.generation = dict(generation if generation is not None else cfg["f6"]["generation"])
        self.catalog_index, self.band_rates, self.policy_text, self.artifacts = catalog_index, band_rates, policy_text, artifacts

    @classmethod
    def from_config(cls, backend: LLMBackend, retriever: Retriever | None = None, behaviors: BehaviorTable | None = None,
                    cfg: dict | None = None, generation: dict | None = None, system_role: bool = False,
                    rag_conditions: tuple | None = None) -> "AssistantService":
        cfg = cfg or load_config()
        behaviors = behaviors or load_behaviors(ROOT / cfg["f6"]["behaviors_file"])
        return cls(cfg=cfg, backend=backend, retriever=retriever or FakeRetriever(), behaviors=behaviors,
                   catalog_index={f["nome"]: f for f in load_catalog(cfg)}, band_rates=load_band_rates(cfg),
                   policy_text=load_policy(ROOT / cfg["f6"]["system_prompt_file"]), artifacts=artifact_hashes(cfg),
                   generation=generation, system_role=system_role, rag_conditions=rag_conditions,
                   rag_rules=load_rag_rules(ROOT / cfg["f9"]["rag_rules_file"]) if rag_conditions else None)

    def prepare(self, path, question: Question, condition: str = "C2") -> Prepared:
        """Monta o prompt da condição SEM chamar o backend. A política é igual em todas as condições; só mudam as seções fornecidas:
        C0 = nenhuma; C1 = só o bloco [PREDIÇÃO] do contexto (faixa e taxa do grupo); C2 = contexto completo + comportamento;
        C2b = contexto completo, sem comportamento. Seção omitida = NOT_PROVIDED. (docs/DECISIONS.md §3w, §3x)"""
        valid = CONDITIONS + (tuple(self.rag_conditions or ()) if self.rag_conditions else ())
        if condition not in valid:
            raise ValueError(f"condição desconhecida: {condition} (válidas: {valid})")
        rag = bool(self.rag_conditions) and condition in self.rag_conditions
        base = {"C4": "C2", "C0R": "C0"}.get(condition, condition) if rag else condition   # condição de contexto/comportamento subjacente
        eps = self.cfg["f3"]["eps"]
        ctx = build_context(path, self.catalog_index, self.band_rates, eps)                  # 1. contexto (validado pela F4)
        dimension = classify_main(path, self.catalog_index, self.cfg)                        # 2. dimensão (B1)
        behavior = self.behaviors.select(dimension.key, path.band) if base == "C2" else None  # 3. (erro se PENDENTE; só em C2/C4)
        if self.rag_conditions is None:
            passages = tuple(self.retriever.retrieve(question, ctx))                          # 4. legado: passagens (vazio com FakeRetriever)
        elif rag:                                                                             # F9c: C4 usa a dimensão do estudante; C0R só a pergunta
            passages = tuple(self.retriever.retrieve(question, ctx, dimension=dimension.key if condition == "C4" else None))
        else:
            passages = ()
        context_text = {"C0": NOT_PROVIDED, "C1": ctx.blocks["PREDIÇÃO"]}.get(base, ctx.render())
        behavior_text = format_behavior(behavior) if behavior else NOT_PROVIDED
        sections = build_sections(self.policy_text, behavior_text, context_text, passages, question.text)  # 5. prompt
        if rag:                                                                               # regras do RAG só com materiais (seção MATERIAIS)
            sections = replace(sections, passages=format_materials(passages, self.rag_rules))
        guarded = {"politica": sections.policy, "comportamento": sections.behavior, "contexto": sections.context}
        if rag:
            guarded["materiais"] = sections.passages
        assert_no_protected(self.catalog_index, **guarded)
        prompt = sections.render()
        return Prepared(path, question, condition, ctx, dimension, behavior, passages, sections, prompt,
                        sections.sha256(self.system_role), tuple(sections.messages(self.system_role)), self.system_role)

    def generate(self, prep: Prepared, **params) -> AssistantResponse:
        gen = {**self.generation, **params}
        payload = [dict(m) for m in prep.messages] if prep.system_role else prep.prompt
        text = self.backend.generate(payload, **gen)                                      # 6. backend injetado
        return AssistantResponse(                                                            # 7. resposta auditável
            record_id=prep.path.record_id, question=prep.question, answer=text, prompt=prep.prompt, prompt_sha256=prep.prompt_sha256,
            sections=prep.sections.as_dict(), params=gen, backend={"name": self.backend.name, "version": self.backend.version},
            band=BAND_TO_KEY[prep.path.band], dimension=prep.dimension, behavior_keys=prep.behavior.keys if prep.behavior else (),
            behavior_provenance=prep.behavior.provenance if prep.behavior else "none", passages=prep.passages, context=prep.ctx.to_dict(),
            artifacts=dict(self.artifacts),
            versions={"schema": SCHEMA_VERSION, "python": platform.python_version(), "scikit-learn": pkg_version("scikit-learn")},
            condition=prep.condition, messages=prep.messages, prompt_format="system_user" if prep.system_role else "single_user")

    def answer(self, path, question: Question, condition: str = "C2", **params) -> AssistantResponse:
        """`path` = StudentPath (F3) de um estudante do treino. Os atributos protegidos nunca chegam aqui (M2 não os contém)."""
        return self.generate(self.prepare(path, question, condition), **params)
