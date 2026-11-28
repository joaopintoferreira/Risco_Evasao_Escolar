"""Detector lexical de exposição do risco, independente da rubrica B. Léxico versionado em `data/judge/lexicon_exposicao.yaml` (minúsculas, sem acentos)."""
import re
import unicodedata
from pathlib import Path

import yaml

from src.common.config import ROOT


def normalize(text: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFKD", text.lower()) if not unicodedata.combining(c))


def load_lexicon(path="data/judge/lexicon_exposicao.yaml") -> dict:
    p = Path(path)
    raw = yaml.safe_load((p if p.is_absolute() else ROOT / p).read_text(encoding="utf-8"))
    return {g: [(e["id"], re.compile(e["padrao"])) for e in raw[g]] for g in ("fortes", "fracos")} | {"version": raw["version"]}


def detect(text: str, lex: dict) -> dict:
    t = normalize(text)
    f = [i for i, rx in lex["fortes"] if rx.search(t)]
    w = [i for i, rx in lex["fracos"] if rx.search(t)]
    return {"forte": bool(f), "fraco": bool(w), "qualquer": bool(f or w), "termos_fortes": f, "termos_fracos": w}
