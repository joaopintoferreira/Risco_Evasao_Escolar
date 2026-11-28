"""F6: dimensão principal (B1, eps e N de configs/config.yaml) aplicada ao caminho real. Reutiliza src/dimension/rules.py.

Fundamentação: Transc. T4; CLAUDE.md §9.3; docs/DECISIONS.md §3n (fórmula B1) e §3p (B1, eps = 0,05, N = 10 pp, [P], N post hoc).
A dimensão é a contribuição DOMINANTE, não exclusiva: o contexto continua a mostrar todas as condições do caminho.
"""
from dataclasses import dataclass

from src.dimension.rules import contributions, classify_dominance

# rótulo da regra (F5) -> chave da tabela de comportamentos (prompts/behaviors.yaml)
BEHAVIOR_KEY = {"academica": "academico", "financeira": "financeiro", "mista": "misto", "sem_fator": "sem_fator"}


class DimensionConfigError(ValueError):
    pass


@dataclass(frozen=True)
class DimensionResult:
    rule_label: str      # academica | financeira | mista | sem_fator (rótulo da F5)
    key: str             # academico | financeiro | misto | sem_fator (chave de behaviors.yaml)
    definition: str
    eps: float
    n_pp: float
    s_academica: float   # contribuição B1 (soma dos deltas de risco elegíveis)
    s_financeira: float


def main_params(cfg: dict) -> tuple:
    """(definição, eps, N em pp) da configuração, uma única fonte. Levanta erro se eps divergir do usado no contexto (f3.eps)."""
    f5 = cfg["f5"]; definition, n_pp, eps = f5["main"]["definition"], f5["main"]["n_pp"], f5["eps_main"]
    if definition != "B1":
        raise DimensionConfigError(f"definição principal não suportada no serviço: {definition} (só B1; A/B2/B3 são sensibilidade da F5)")
    if abs(eps - cfg["f3"]["eps"]) > 1e-12:
        raise DimensionConfigError(f"f5.eps_main ({eps}) difere de f3.eps ({cfg['f3']['eps']}): contexto e dimensão usariam classes diferentes")
    return definition, float(eps), float(n_pp)


def classify_main(sp, catalog_index: dict, cfg: dict) -> DimensionResult:
    definition, eps, n_pp = main_params(cfg)
    s_aca, s_fin = contributions(sp, eps, catalog_index, definition)
    label = classify_dominance(s_aca, s_fin, n_pp)
    return DimensionResult(label, BEHAVIOR_KEY[label], definition, eps, n_pp, s_aca, s_fin)
