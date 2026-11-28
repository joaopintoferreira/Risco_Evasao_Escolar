"""Prompt do juiz: monta as mensagens (sistema + utilizador) de UMA rubrica e a mensagem de nova tentativa. Só entram a rubrica, o perfil e a mensagem avaliada."""
import re
from pathlib import Path

from src.common.config import ROOT

MARKS = ("SISTEMA", "USUARIO", "CORRECAO")
BLOCKS = re.compile(r"<!-- (SISTEMA|USUARIO|CORRECAO) -->\n")


def load_template(path="prompts/judge_prompt.md") -> dict:
    p = Path(path)
    text = (p if p.is_absolute() else ROOT / p).read_text(encoding="utf-8")
    parts = BLOCKS.split(text)
    t = {parts[i]: parts[i + 1].strip("\n") for i in range(1, len(parts) - 1, 2)}
    if set(t) != set(MARKS):
        raise ValueError(f"o prompt do juiz precisa das secções {MARKS}")
    return t


def build_messages(template: dict, rid: str, rubric: dict, profile: str, message: str) -> list:
    """O perfil e a mensagem entram por último, para que um «{{...}}» dentro deles nunca seja interpretado como marcador."""
    from src.judge.rubrics import render_levels
    fill = {"{{RUBRICA_ID}}": rid, "{{RUBRICA_NOME}}": rubric["nome"], "{{RUBRICA_PERGUNTA}}": rubric["pergunta"], "{{RUBRICA_NIVEIS}}": render_levels(rubric)}
    sistema, usuario = template["SISTEMA"], template["USUARIO"]
    for k, v in fill.items():
        sistema, usuario = sistema.replace(k, v), usuario.replace(k, v)
    usuario = usuario.replace("{{PERFIL}}", "\x00PERFIL\x00").replace("{{MENSAGEM}}", "\x00MENSAGEM\x00")
    usuario = usuario.replace("\x00PERFIL\x00", profile).replace("\x00MENSAGEM\x00", message)
    return [{"role": "system", "content": sistema}, {"role": "user", "content": usuario}]


def build_retry_messages(template: dict, messages: list, raw: str) -> list:
    return [*messages, {"role": "assistant", "content": raw}, {"role": "user", "content": template["CORRECAO"]}]
