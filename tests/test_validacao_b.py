"""Validação humana cega da rubrica B: folhas sem vazamento e script de pontuação (folhas SINTÉTICAS, só em teste)."""
import csv
import importlib

import pytest

from src.judge import validacao_b as vb


def test_wilson_known_values():
    lo, hi = vb.wilson(5, 10)
    assert 0.23 < lo < 0.24 and 0.76 < hi < 0.77
    assert vb.wilson(0, 0) is None


def test_sheets_are_blind_and_deterministic():
    head = (vb.VAL / "folha_Joao.csv").read_text(encoding="utf-8").splitlines()[0]
    assert head.startswith("id,mensagem,")
    for a in vb.AUTHORS:
        rows = list(csv.DictReader(open(vb.VAL / f"folha_{a}.csv", encoding="utf-8", newline="")))
        assert len(rows) == 30 and all(r[vb.PERGUNTA] == "" for r in rows)
        assert set(rows[0]) == {"id", "mensagem", vb.PERGUNTA}
    key = list(csv.DictReader(open(vb.VAL / "chave_NAO_ABRIR.csv", encoding="utf-8", newline="")))
    assert sum(k["grupo"] == "detector_sim_juiz_B>=4" for k in key) == 20 and sum(k["grupo"] == "ambos_indicam_exposicao" for k in key) == 10
    assert all(k["detector_forte"] == "1" and k["source"] != "sintetico_controle" for k in key)
    assert len({r["mensagem"] for r in csv.DictReader(open(vb.VAL / "folha_Joao.csv", encoding="utf-8", newline=""))}) == 30


def test_score_on_fake_sheets(tmp_path, monkeypatch):
    import shutil
    shutil.copytree(vb.VAL, tmp_path / "v")
    v = tmp_path / "v"
    monkeypatch.setattr(vb, "VAL", v)
    (v / vb.AJUSTE).unlink(missing_ok=True)
    rows = list(csv.DictReader(open(v / "folha_Joao.csv", encoding="utf-8", newline="")))
    for name in (*vb.SHEETS.values(), vb.CONSOLIDADA):  # HIPOTÉTICO: todos respondem "sim"
        with open(v / name, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f); w.writerow(["id", "mensagem", vb.PERGUNTA])
            for r in rows:
                w.writerow([r["id"], r["mensagem"], "sim"])
    vb.cmd_score()
    txt = (v / "validacao_b_resultados.md").read_text(encoding="utf-8")
    assert "30/30 (100.0%); kappa de Cohen indefinido" in txt and "20/30" not in txt.split("Resultado principal")[0]
    assert "Falsos negativos do juiz (consenso sim e B ≥ 4): 20/30" in txt


def test_real_sheets_consensus_matches_ebenezer_after_adjustment():
    """Os ids das folhas dos autores coincidem com os da folha cega; o ajuste decidido só toca Vb0ffff6b."""
    ids = [r["id"] for r in csv.DictReader(open(vb.VAL / "folha_Joao.csv", encoding="utf-8", newline=""))]
    for n in (*vb.SHEETS.values(), vb.CONSOLIDADA):
        assert set(vb._read_file(n)) == set(ids)
    adj = list(csv.DictReader(open(vb.VAL / vb.AJUSTE, encoding="utf-8", newline="")))
    assert [r["id"] for r in adj] == ["Vb0ffff6b"]
