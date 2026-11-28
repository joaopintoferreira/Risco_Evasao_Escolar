"""Rubricas do juiz: leitura de `prompts/judge_rubrics.md`, estado de cada nível ({PROF} professora, {P} proposta por aprovar, {V} validado) e bloqueio enquanto houver {P}.

Fundamentação: Transcrição_2 16:38–18:29 («a definição de cada um dos itens de forma discursiva»). docs/DECISIONS.md §3ap.
"""
import re
from pathlib import Path

from src.common.config import ROOT

HEAD = re.compile(r"^## RUBRICA ([A-Z]): (.+?)\s*$")
LEVEL = re.compile(r"^- ([1-5]): (.+?)\s*\{(PROF|P|V)\}\s*$")


class RubricsError(ValueError):
    pass


class RubricsPendingError(RubricsError):
    pass


def parse_rubrics(text: str) -> dict:
    out, cur = {}, None
    for line in text.splitlines():
        m = HEAD.match(line)
        if m:
            cur = m.group(1); out[cur] = {"nome": m.group(2), "pergunta": "", "niveis": {}, "estado": {}}
            continue
        if cur is None:
            continue
        if line.startswith("Pergunta:"):
            out[cur]["pergunta"] = line[len("Pergunta:"):].strip()
        m = LEVEL.match(line)
        if m:
            n = int(m.group(1))
            if n in out[cur]["niveis"]:
                raise RubricsError(f"rubrica {cur}: nível {n} repetido")
            out[cur]["niveis"][n] = m.group(2).strip(); out[cur]["estado"][n] = m.group(3)
    for r, d in out.items():
        if sorted(d["niveis"]) != [1, 2, 3, 4, 5] or not d["pergunta"]:
            raise RubricsError(f"rubrica {r}: precisa de pergunta e dos níveis 1 a 5 (encontrados {sorted(d['niveis'])})")
    return out


def load_rubrics(path="prompts/judge_rubrics.md") -> dict:
    p = Path(path)
    return parse_rubrics((p if p.is_absolute() else ROOT / p).read_text(encoding="utf-8"))


def pending(rubrics: dict) -> list:
    return [(r, n) for r, d in rubrics.items() for n, s in d["estado"].items() if s == "P"]


def assert_approved(rubrics: dict) -> None:
    p = pending(rubrics)
    if p:
        raise RubricsPendingError("rubricas com níveis por aprovar pelos autores ({P}): " + ", ".join(f"{r}{n}" for r, n in p)
                                  + ". Troque {P} por {V} em prompts/judge_rubrics.md depois de rever e regenere o manifesto.")


def render_levels(rubric: dict) -> str:
    return "\n".join(f"{n}: {rubric['niveis'][n]}" for n in range(1, 6))
