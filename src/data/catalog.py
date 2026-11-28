"""Catálogo semântico de atributos e seleção por cenário e conjunto (F1).

Fundamentação: CLAUDE.md §5 (catálogo), §8.1 (D1, D5). Transc. T3 (representação semântica).
Cenários: S1 = matrícula; S2 = matrícula + 1º sem.; S3 = + 2º sem. (S3 só sensibilidade, com aviso de vazamento).
Conjuntos: M0 todos; M1 sem protegidos nem macroeconômicos; M2 só acadêmicos + financeiros (condicional a D3).
"""
import yaml

from src.common.config import ROOT

SCENARIOS = {"S1": {"matricula"}, "S2": {"matricula", "1sem"}, "S3": {"matricula", "1sem", "2sem"}}


def load_catalog(cfg: dict) -> list[dict]:
    with open(ROOT / cfg["paths"]["catalog"], encoding="utf-8") as f:
        return yaml.safe_load(f)["features"]


def _in_set(f: dict, feature_set: str) -> bool:
    if feature_set == "M0":
        return True
    if feature_set == "M1":
        return not f["protegido"] and f["dimensao"] != "contextual"
    if feature_set == "M2":
        return f["dimensao"] in ("academica", "financeira")
    raise ValueError(f"Conjunto desconhecido: {feature_set}")


def select_columns(catalog: list[dict], scenario: str, feature_set: str) -> list[str]:
    moments = SCENARIOS[scenario]
    return [f["nome"] for f in catalog if f["momento"] in moments and _in_set(f, feature_set)]
