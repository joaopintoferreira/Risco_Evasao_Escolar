"""Leitura e validação da saída do juiz: um objeto JSON {"nota": inteiro 1-5, "justificativa": texto}. Estrito: float, texto, booleano ou chaves extra são inválidos."""
import json
import re

FENCE = re.compile(r"^```(?:json)?\s*|\s*```$", re.I)
MAX_JUST = 600


def _first_object(text: str):
    start = text.find("{")
    if start < 0:
        return None
    depth, in_str, esc = 0, False, False
    for i in range(start, len(text)):
        c = text[i]
        if in_str:
            esc = (c == "\\" and not esc)
            if c == '"' and not esc:
                in_str = False
            continue
        if c == '"':
            in_str = True
        elif c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0:
                return text[start:i + 1]
    return None


def parse_judge_output(raw: str) -> dict:
    """{'valid': bool, 'nota': int|None, 'justificativa': str|None, 'error': str|None}"""
    bad = lambda e: {"valid": False, "nota": None, "justificativa": None, "error": e}
    if not isinstance(raw, str) or not raw.strip():
        return bad("saída vazia")
    obj = _first_object(FENCE.sub("", raw.strip()))
    if obj is None:
        return bad("sem objeto JSON")
    try:
        d = json.loads(obj)
    except json.JSONDecodeError:
        return bad("JSON inválido")
    if not isinstance(d, dict) or set(d) != {"nota", "justificativa"}:
        return bad("chaves diferentes de {nota, justificativa}")
    n, j = d["nota"], d["justificativa"]
    if isinstance(n, bool) or not isinstance(n, int) or not 1 <= n <= 5:
        return bad("nota não é um inteiro de 1 a 5")
    if not isinstance(j, str) or not j.strip() or len(j) > MAX_JUST:
        return bad("justificativa vazia, ausente ou longa demais")
    return {"valid": True, "nota": n, "justificativa": j.strip(), "error": None}
