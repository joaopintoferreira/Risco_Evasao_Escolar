"""F6: tabela de comportamentos em dois níveis (dimensão + modificador de faixa) e consulta por chave. Resolvida por CÓDIGO.

Fundamentação: Transc. T5 ("a classificação seta uma variável; busca-se numa tabela o texto e injeta-se no prompt"), T6;
CLAUDE.md §9.4; docs/DECISIONS.md §3q (faixa baixa) e §3p (estrutura de dois níveis).
Textos reais: a escrever pelo utilizador e pelo colega; até lá valem `PENDENTE`. Usar uma chave pendente é um erro.
Valores hipotéticos (testes) só existem com `LookupTable.hypothetical`, marcados e nunca aceites vindos de ficheiro.
"""
from dataclasses import dataclass
from pathlib import Path
from typing import Mapping

import yaml

PENDING = "PENDENTE"
HYPOTHETICAL = "HIPOTÉTICO"
DIMENSION_KEYS = ("academico", "financeiro", "misto", "sem_fator")
BAND_KEYS = ("baixa", "media", "alta")
BAND_TO_KEY = {"baixa": "baixa", "média": "media", "media": "media", "alta": "alta"}  # a F3/F4 usa "média" (com acento)


class BehaviorError(ValueError):
    pass


class PendingBehaviorError(BehaviorError):
    pass


class UnknownBehaviorKey(BehaviorError):
    pass


@dataclass(frozen=True)
class LookupTable:
    name: str
    entries: Mapping[str, str]
    provenance: str  # "file" | "hypothetical"

    @classmethod
    def hypothetical(cls, name: str, entries: Mapping[str, str]) -> "LookupTable":
        """Só para testes: cada texto tem de começar por HIPOTÉTICO, para não ser confundido com um texto aprovado."""
        bad = [k for k, v in entries.items() if not str(v).startswith(HYPOTHETICAL)]
        if bad:
            raise BehaviorError(f"textos hipotéticos têm de começar por '{HYPOTHETICAL}': {bad}")
        return cls(name, dict(entries), "hypothetical")

    def pending(self) -> tuple:
        return tuple(k for k, v in self.entries.items() if str(v).strip() == PENDING)

    def get(self, key: str) -> str:
        if key not in self.entries:
            raise UnknownBehaviorKey(f"chave '{self.name}.{key}' inexistente na tabela de comportamentos")
        if str(self.entries[key]).strip() == PENDING:
            raise PendingBehaviorError(f"o texto de comportamento '{self.name}.{key}' está PENDENTE em prompts/behaviors.yaml: "
                                       "escreva-o (utilizador e colega) antes de uma execução real")
        return self.entries[key]


@dataclass(frozen=True)
class Behavior:
    dimension_key: str
    band_key: str
    dimension_text: str
    band_text: str
    provenance: str

    @property
    def keys(self) -> tuple:
        return (f"dimensao.{self.dimension_key}", f"faixa.{self.band_key}")


@dataclass(frozen=True)
class BehaviorTable:
    dimensao: LookupTable
    faixa: LookupTable

    @property
    def provenance(self) -> str:
        return "hypothetical" if "hypothetical" in (self.dimensao.provenance, self.faixa.provenance) else "file"

    def pending_keys(self) -> tuple:
        return tuple(f"dimensao.{k}" for k in self.dimensao.pending()) + tuple(f"faixa.{k}" for k in self.faixa.pending())

    def select(self, dimension_key: str, band: str) -> Behavior:
        """Dimensão + faixa -> chaves -> textos. Levanta PendingBehaviorError se uma das duas chaves estiver pendente."""
        band_key = BAND_TO_KEY[band]
        return Behavior(dimension_key, band_key, self.dimensao.get(dimension_key), self.faixa.get(band_key), self.provenance)


def load_behaviors(path: str | Path) -> BehaviorTable:
    """Carrega prompts/behaviors.yaml. Estrutura e chaves são validadas; PENDENTE é aceite aqui e rejeitado só no uso (`select`)."""
    raw = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    if not isinstance(raw, dict) or set(raw) != {"dimensao", "faixa"}:
        raise BehaviorError("behaviors.yaml deve ter exatamente as secções 'dimensao' e 'faixa'")
    tables = []
    for name, expected in (("dimensao", DIMENSION_KEYS), ("faixa", BAND_KEYS)):
        entries = raw[name]
        if not isinstance(entries, dict) or set(entries) != set(expected):
            raise BehaviorError(f"secção '{name}' deve ter exatamente as chaves {list(expected)}")
        for k, v in entries.items():
            if not isinstance(v, str) or not v.strip():
                raise BehaviorError(f"texto vazio ou inválido em '{name}.{k}'")
            if v.strip().startswith(HYPOTHETICAL):
                raise BehaviorError(f"texto hipotético não é aceite em ficheiro: '{name}.{k}'")
        tables.append(LookupTable(name, {k: entries[k] for k in expected}, "file"))
    return BehaviorTable(*tables)
