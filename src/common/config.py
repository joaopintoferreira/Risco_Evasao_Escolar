"""Carregamento da configuração e verificação do hash do CSV.

Fundamentação: CLAUDE.md §7.3 (reprodutibilidade: seed fixa em config, hash do CSV validado).
"""
import hashlib
import random
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[2]


def load_config(path: str | Path = "configs/config.yaml") -> dict:
    with open(ROOT / path, encoding="utf-8") as f:
        return yaml.safe_load(f)


def set_seed(seed: int) -> None:
    random.seed(seed)
    np.random.seed(seed)


def sha256_of(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def verify_csv_hash(cfg: dict) -> str:
    """Compara o hash do CSV com o registrado em SHA256.txt; levanta ValueError se divergir."""
    expected = (ROOT / cfg["paths"]["sha256_file"]).read_text().split()[0]
    actual = sha256_of(ROOT / cfg["paths"]["raw_csv"])
    if actual != expected:
        raise ValueError(f"Hash do CSV diverge: esperado {expected}, obtido {actual}")
    return actual
