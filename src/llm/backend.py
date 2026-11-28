"""F6: interface de backend de LLM e backend falso determinístico. Sem rede, sem modelo real (o LLM real é a F7).

Fundamentação: CLAUDE.md §9.6 (`LLMBackend.generate(prompt, **params)` atrás de interface, backend falso nos testes), §10 (F6).
"""
import hashlib
import json
from abc import ABC, abstractmethod


class LLMBackend(ABC):
    name: str = "abstract"
    version: str = "0"
    # Métricas da ÚLTIMA chamada (tokens, tempo, memória, parâmetros efetivos); {} se o backend não as mede. Acrescentado na F7.
    last_metrics: dict = {}

    @abstractmethod
    def generate(self, prompt, **params) -> str: ...  # prompt: str (mensagem única de utilizador) ou lista de mensagens de chat


class FakeBackend(LLMBackend):
    """Resposta determinística derivada só do prompt. Regista as chamadas para os testes."""
    name = "fake"
    version = "fake-1"

    def __init__(self):
        self.calls: list = []

    def generate(self, prompt, **params) -> str:
        """`prompt`: texto (uma mensagem de utilizador) ou lista de mensagens {role, content} (F7 v3, papel de sistema)."""
        self.calls.append((prompt, dict(params)))
        self.last_metrics = {}
        text = prompt if isinstance(prompt, str) else json.dumps(prompt, ensure_ascii=False, sort_keys=True)
        digest = hashlib.sha256(text.encode("utf-8")).hexdigest()
        return f"[RESPOSTA FALSA] prompt_sha256={digest[:16]} caracteres={len(text)}"
