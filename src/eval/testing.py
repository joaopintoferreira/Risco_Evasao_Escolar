"""Auxiliares PARTILHADOS pelos testes da F7 e da F8 (backends falsos que simulam interrupção e falha).

Vivem em `src/eval` (nome único `src.eval.testing`) para que os testes não dependam de o nome `tests` resolver para a pasta do projeto:
no Colab existe um pacote de terceiros `tests` em dist-packages que tem prioridade. Sem lógica de negócio nem importações pesadas.
"""
from src.llm.backend import FakeBackend
from src.llm.hf_backend import BackendError


class Interrupt(BaseException):
    """Interrupção simulada (como KeyboardInterrupt ou desconexão do Colab)."""


class InterruptingBackend(FakeBackend):
    def __init__(self, after: int):
        super().__init__(); self.after = after

    def generate(self, prompt, **params):
        if len(self.calls) >= self.after:
            raise Interrupt()
        return super().generate(prompt, **params)


class FlakyBackend(FakeBackend):
    def __init__(self, fail_on: int):
        super().__init__(); self.fail_on = fail_on

    def generate(self, prompt, **params):
        n = len(self.calls) + 1
        if n == self.fail_on:
            self.calls.append((prompt, params))
            raise BackendError("memória de GPU insuficiente durante a geração (teste)")
        return super().generate(prompt, **params)
