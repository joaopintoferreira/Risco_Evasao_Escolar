"""F12: LLM-as-a-Judge (sugestão da professora, Transcrição_2 15:25–21:28). Juiz = o mesmo Llama 3.1 8B Instruct (decisão dos autores, 2026-11-24).

Nada aqui executa o modelo: o runner só corre no Colab (seção 10 do notebook) ou com backend falso nos testes. docs/DECISIONS.md §3ap.
"""
import hashlib
from pathlib import Path

import yaml

from src.common.config import ROOT


def load_judge_config() -> dict:
    return yaml.safe_load((ROOT / "configs/judge.yaml").read_text(encoding="utf-8"))["judge"]


def file_sha256(path) -> str:
    p = Path(path)
    return hashlib.sha256((p if p.is_absolute() else ROOT / p).read_bytes()).hexdigest()


def input_hashes(jcfg: dict) -> dict:
    """Hash de cada artefacto que define a execução (rubricas, prompt, itens, controles, léxico, configuração do juiz)."""
    keys = ("rubrics_file", "prompt_file", "items_file", "controls_file", "lexicon_file")
    return {**{k: file_sha256(jcfg[k]) for k in keys}, "judge_config": file_sha256("configs/judge.yaml")}
