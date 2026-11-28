"""F6: interface do recuperador de passagens e recuperador falso (lista vazia). O RAG real pertence à F9 (condicional, CLAUDE.md §16)."""
from abc import ABC, abstractmethod


class Retriever(ABC):
    @abstractmethod
    def retrieve(self, question, context) -> list: ...


class FakeRetriever(Retriever):
    def retrieve(self, question, context) -> list:
        return []
