"""F6: montagem determinística do prompt. Ordem fixa: política, comportamento, contexto, passagens, pergunta.

Fundamentação: Transc. T3 (legenda do formato no prompt), T5; CLAUDE.md §9.4, §9.5, §10 (F6); docs/DECISIONS.md §3q, §3r.
Os blocos de contexto entram VERBATIM (sem reescrita, resumo ou normalização). A pergunta também. Qualquer campo proibido é removido
antes de existirem os blocos (src/context), nunca inserido para ser ocultado depois.
"""
import hashlib
import json
import re
from dataclasses import dataclass
from pathlib import Path

TITLES = ("1. POLÍTICA", "2. COMPORTAMENTO", "3. CONTEXTO", "4. MATERIAIS RECUPERADOS", "5. PERGUNTA DO ESTUDANTE")
NO_PASSAGES = "(nenhum material recuperado)"
NOT_PROVIDED = "(não fornecido nesta condição)"  # seção omitida pela condição experimental; os títulos e a política não mudam
LOW_BAND_PRECEDENCE = ("Em caso de conflito entre a orientação da dimensão e o modificador da faixa baixa, prevalece o modificador da faixa: "
                       "tom preventivo e não alarmista.")


def messages_sha256(messages: list) -> str:
    return hashlib.sha256(json.dumps(messages, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()


@dataclass(frozen=True)
class PromptSections:
    policy: str
    behavior: str
    context: str
    passages: str
    question: str

    def as_dict(self) -> dict:
        return dict(vars(self))

    def render(self) -> str:
        parts = (self.policy, self.behavior, self.context, self.passages, self.question)
        return "\n\n".join(f"## {t}\n{p}" for t, p in zip(TITLES, parts))

    def messages(self, system_role: bool = False) -> list:
        """Mensagens de chat. Formato padrão: UMA mensagem de utilizador com o prompt inteiro (Mistral). Com `system_role`
        (modelos cujo template aceita o papel de sistema, p.ex. Llama 3.1): POLÍTICA e COMPORTAMENTO no sistema; CONTEXTO, MATERIAIS
        e PERGUNTA no utilizador. A ordem das cinco seções é a mesma nos dois formatos."""
        if not system_role:
            return [{"role": "user", "content": self.render()}]
        parts = (self.policy, self.behavior, self.context, self.passages, self.question)
        block = lambda idx: "\n\n".join(f"## {TITLES[i]}\n{parts[i]}" for i in idx)
        return [{"role": "system", "content": block((0, 1))}, {"role": "user", "content": block((2, 3, 4))}]

    def sha256(self, system_role: bool = False) -> str:
        """Formato padrão: sha256 do texto (compatível com a F7 v1/v2). Com papel de sistema: sha256 do JSON canónico das DUAS mensagens."""
        return messages_sha256(self.messages(system_role)) if system_role else hashlib.sha256(self.render().encode("utf-8")).hexdigest()


def load_policy(path: str | Path) -> str:
    """Lê a política fixa e remove apenas os comentários HTML de revisão (`<!-- ... -->`); o resto é literal."""
    return re.sub(r"<!--.*?-->", "", Path(path).read_text(encoding="utf-8"), flags=re.S).strip()


def format_behavior(behavior) -> str:
    """Orientação da dimensão e, depois, o modificador da faixa. Em faixa baixa, o modificador prevalece (precedência explícita)."""
    lines = [f"Orientação da dimensão do risco ({behavior.dimension_key}): {behavior.dimension_text}",
             f"Modificador da faixa ({behavior.band_key}): {behavior.band_text}"]
    if behavior.band_key == "baixa":
        lines.append(LOW_BAND_PRECEDENCE)
    return "\n".join(lines)


def format_passages(passages) -> str:
    if not passages:
        return NO_PASSAGES
    return "\n".join(f"[{i}] {p.text}\n(fonte: {p.source}; url: {p.url or 'n/d'}; data: {p.date or 'n/d'})" for i, p in enumerate(passages, 1))


def build_sections(policy: str, behavior_text: str, context_text: str, passages, question_text: str) -> PromptSections:
    return PromptSections(policy, behavior_text, context_text, format_passages(passages), question_text)


def load_rag_rules(path: str | Path) -> str:
    """F9c: bloco de regras do RAG (arquivo versionado; só os comentários HTML são removidos). Emitido apenas quando há materiais."""
    return re.sub(r"<!--.*?-->", "", Path(path).read_text(encoding="utf-8"), flags=re.S).strip()


def format_materials(passages, rules: str) -> str:
    """Conteúdo da seção MATERIAIS RECUPERADOS nas condições com RAG: regras + passagens. Sem passagens: igual a `format_passages` (sem regras)."""
    if not passages:
        return format_passages(passages)
    return rules + "\n\n" + format_passages(passages)
