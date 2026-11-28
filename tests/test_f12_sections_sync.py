"""F12: `docs/relatorio/{desenvolvimento,avaliacao,limitacoes,conclusao,apendices}.tex` são fatias de `artigo_final.tex` (scripts/sincronizar_secoes.py)."""
import importlib.util

import pytest

from src.common.config import ROOT

spec = importlib.util.spec_from_file_location("sync", ROOT / "scripts/sincronizar_secoes.py")
sync = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sync)
pytestmark = pytest.mark.skipif(not sync.SRC.exists(), reason="pasta do Overleaf não presente")


def test_section_files_match_artigo_final():
    for name, body in sync.slices(sync.SRC.read_text(encoding="utf-8")).items():
        assert (sync.OUT / f"{name}.tex").read_text(encoding="utf-8") == body, f"{name}.tex fora de sincronia: correr python scripts/sincronizar_secoes.py"
