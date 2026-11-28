"""F6: esquemas tipados do contrato de serviço. Contexto reutiliza `src.context.builder.Context`; dimensão reutiliza a da F5.

Fundamentação: CLAUDE.md §10 (F6), §15 (a interface futura lê estes objetos); docs/DECISIONS.md §3r.
"""
from dataclasses import dataclass, field

from src.context.builder import Context  # noqa: F401  (reexportado: contrato de contexto)
from src.dimension.main import DimensionResult  # noqa: F401  (reexportado: contrato de dimensão)
from src.prompting.behaviors import Behavior  # noqa: F401  (reexportado: contrato de comportamento)


@dataclass(frozen=True)
class Question:
    text: str
    question_id: str | None = None


@dataclass(frozen=True)
class Passage:
    text: str
    source: str
    url: str | None = None
    date: str | None = None
    meta: dict | None = None   # F9c: proveniência da recuperação (chunk_id, fonte_id, rank, score, abrangencia, secao); não entra no prompt


@dataclass(frozen=True)
class AssistantResponse:
    """Tudo o que a avaliação e a interface (duas vistas) precisam, sem recalcular nada."""
    record_id: str
    question: Question
    answer: str
    prompt: str
    prompt_sha256: str
    sections: dict          # política, comportamento, contexto, passagens, pergunta (texto de cada seção do prompt)
    params: dict
    backend: dict           # {"name", "version"}
    band: str               # baixa | media | alta
    dimension: DimensionResult
    behavior_keys: tuple    # ex.: ("dimensao.academico", "faixa.baixa")
    behavior_provenance: str  # "file" | "hypothetical"
    passages: tuple
    context: dict           # Context.to_dict()
    artifacts: dict         # nome -> sha256 dos artefactos relevantes
    versions: dict
    extra: dict = field(default_factory=dict)
    condition: str = "C2"  # F7: C0 | C1 | C2 | C2b (F6 sempre C2)
    messages: tuple = ()   # F7 v3: mensagens enviadas ao backend (uma de utilizador, ou sistema + utilizador)
    prompt_format: str = "single_user"  # single_user | system_user

    def to_dict(self) -> dict:
        d = dict(vars(self))
        d["question"] = vars(self.question)
        d["dimension"] = vars(self.dimension)
        d["passages"] = [vars(p) for p in self.passages]
        d["behavior_keys"] = list(self.behavior_keys)
        return d
