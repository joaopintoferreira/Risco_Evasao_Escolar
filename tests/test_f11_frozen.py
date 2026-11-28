"""F11: nada congelado muda por causa da integração (prompts, catálogo, tabela de comportamentos, regras do RAG, corpus, índice, prompts da F9, hold-out, logs).

Fundamentação: docs/DECISIONS.md §3ac, §3ak. Reutiliza as constantes já registadas nos testes das fases anteriores (uma só fonte de verdade).
"""
import hashlib
import json
import subprocess

from src.common.config import ROOT, load_config
from tests.test_f7 import PROMPT_FROZEN
from tests.test_f9c import F9_FROZEN, F9_PROMPTS_DIGEST
from tests.test_frozen import FROZEN


def test_prompt_artifacts_unchanged():
    for path, h in PROMPT_FROZEN.items():
        assert hashlib.sha256((ROOT / path).read_bytes()).hexdigest() == h, path


def test_f9_artifacts_and_126_prompts_unchanged():
    from collections import Counter
    from src.eval import f9_manifest
    from src.retrieval.retriever import RagRetriever
    cfg = load_config()
    assert f9_manifest.artifact_hashes(cfg, RagRetriever(cfg)) == F9_FROZEN
    stored = json.loads((ROOT / f9_manifest.MANIFEST).read_text(encoding="utf-8"))
    assert stored["n_generations"] == 126 and stored["prompts_digest_sha256"] == F9_PROMPTS_DIGEST
    assert Counter(g["condition"] for g in stored["generations"]) == {"C4": 96, "C0R": 30}          # 96 C4 = 90 estudantes×perguntas + 6 sondas


def test_data_and_holdout_unchanged():
    for path, expected in FROZEN.items():
        assert hashlib.sha256((ROOT / path).read_bytes()).hexdigest() == expected, path


def test_f11_touches_only_allowed_paths():
    out = subprocess.run(["git", "diff", "--name-only", "HEAD", "--", "prompts", "catalog", "experiments", "data", "configs",
                          "requirements.txt", "requirements-colab.txt"], cwd=ROOT, capture_output=True, text=True).stdout
    assert out.strip() == ""
