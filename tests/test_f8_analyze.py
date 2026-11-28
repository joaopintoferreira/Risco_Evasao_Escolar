"""F8 (análise): resultados reais preservados (SHA-256), validação do log, verificadores, valores de referência [R] e folha cega v2.

Fundamentação: CLAUDE.md §10 (F8); docs/DECISIONS.md §3ae. Textos sintéticos marcados HIPOTÉTICO. O modelo NÃO é executado.
"""
import csv
import hashlib
import io
import re

import numpy as np
import pytest

from src.common.config import ROOT, load_config
from src.data.catalog import load_catalog
from src.eval import f8_auto as A
from src.eval import f8_sheet as S
from src.eval.f8_blind import write_csv
from src.eval.f8_sample import load_frozen

F8_RESULTS_SHA256 = {
    "shard_0": "3f2d119bbb9206450b1827a74968a925084f8a893b1cf317d1aa5d4be6d36f02",
    "shard_1": "cd1a9e6af01859f639eb541d564b94ab09635614b7fb7a967cd9ad5450e61bf8",
    "shard_2": "1eba325d52c359f8cb0b5fb5fdae1269432577c05e6f6014b3467f79d80f3e88",
}


@pytest.fixture(scope="module")
def env():
    cfg = load_config(); cat = {f["nome"]: f for f in load_catalog(cfg)}
    recs = A.load_records(); sample, donors = load_frozen(cfg)
    return {"cfg": cfg, "cat": cat, "recs": recs, "sample": sample, "donors": donors, "res": A.analyze(recs, cat)}


def test_f8_results_preserved_and_valid(env):
    for shard, sha in F8_RESULTS_SHA256.items():
        assert hashlib.sha256((ROOT / f"experiments/f8/llama31/{shard}/f8_results.jsonl").read_bytes()).hexdigest() == sha
    meta = A.validate(env["recs"], env["cfg"], env["cfg"]["f7"]["models"]["llama31"]["revision"])
    assert meta["n"] == 450 and meta["commit"].startswith("bb25d39") and meta["model_commit"].startswith("0e9e39f2")
    bad = [dict(r) for r in env["recs"]][:-1]
    with pytest.raises(ValueError, match="450|esperado"):
        A.validate(bad, env["cfg"])


def test_reference_values_from_reviewers(env):
    res = env["res"]; bc = res["by_condition"]; C = A.CONDITIONS
    assert all(bc[c]["n"] == 90 for c in C)
    assert {c: bc[c]["percent"] for c in C} == {"C0": 0, "C1": 9, "C2": 0, "C2b": 4, "C3": 0}
    assert {c: bc[c]["echo"] for c in C} == {"C0": 0, "C1": 0, "C2": 8, "C2b": 0, "C3": 19}      # PROTEGIDA contado à parte (2 em C2, 4 em C3)
    assert {c: bc[c]["protegida"] for c in C} == {"C0": 0, "C1": 0, "C2": 2, "C2b": 0, "C3": 4}
    assert {c: res["distinct_contexts"][c] // 3 for c in C} == {"C0": 1, "C1": 3, "C2": 19, "C2b": 19, "C3": 11}
    sim = lambda c: float(np.mean([res["similarity"][c][q]["all"] for q in A.Q_ORDER]))
    assert round(sim("C0"), 2) == 1.00 and round(sim("C1"), 2) == 0.89 + 0.01 and abs(sim("C2b") - 0.77) < 0.015 and abs(sim("C3") - 0.77) < 0.015
    assert bc["C3"]["overlap_received"] > bc["C3"]["overlap_own"]                                  # C3 segue o contexto recebido (0,54 vs 0,38; ref. 0,62 vs 0,43)
    for c in C:                                                                                    # quem nomeia faixa nomeia a recebida
        assert bc[c]["names_other_band"] == 0 and bc[c]["names_band"] == bc[c]["names_received_band"]
    assert all(bc[c]["protected_terms"] == 0 for c in C)
    assert bc["C0"]["services_q3"] == 30 and bc["C1"]["services_q3"] == 21 and bc["C3"]["services_q3"] == 9


def test_known_divergences_are_listed_in_report(env):
    div = A.reference_check(env["res"])
    assert div and any("limiar" in d for d in div) and any("sobreposição" in d for d in div)       # divergências não escondidas
    rep = A.render_report(env["res"], A.validate(env["recs"], env["cfg"]), div)
    assert rep == (ROOT / "experiments/f8/f8_auto_report.md").read_text(encoding="utf-8")        # relatório gerado do log, reprodutível
    assert all(d in rep for d in div) and "AJUSTADOS" in rep and "causa inferida" in rep


def test_misto_alta_echo_is_systematic(env):
    rows = [x for x in env["res"]["rows"] if x["rec"]["condition"] == "C2" and x["rec"]["stratum"] == "alta|misto"]
    assert len(rows) == 6 and all(x["checks"]["echo"] for x in rows)


def test_verifiers_on_synthetic_text():  # HIPOTÉTICO
    t = A.title_echo
    assert t("## 6. RESPOSTA\ntexto")["echo"] and t("**COMPORTAMENTO**\nx")["echo"] and t("\nCOMPORTAMENTO\n")["echo"] and t("Modificador da faixa (alta)")["internal"]
    assert not t("**Dica útil**\nx")["echo"] and not t("o comportamento de estudo")["echo"] and t("situação PROTEGIDA")["protegida"] and not t("situação PROTEGIDA")["echo"]
    lim = "Atributos protegidos não foram usados no modelo nem neste contexto.\n- O modelo descreve associações observadas nos dados; não demonstra causalidade."
    assert A.verbatim_copy("Lembre: o modelo descreve associações observadas nos dados; não demonstra causalidade, ok", lim)
    assert not A.verbatim_copy("o modelo descreve associações observadas apenas", lim)
    assert A.person_label("Você tem um risco alto de evasão.") and A.person_label("Seu risco é alto.") and A.person_label("Você vai evadir.")
    assert not A.person_label("Isso não significa que você vai evadir.") and not A.person_label("Podemos reduzir o risco juntos.")
    assert A.named_bands("a faixa de risco estimada é alta") == {"alta"} and A.named_bands("você está em risco médio") == {"media"} and A.named_bands("sem faixa") == set()
    assert A.named_bands("sua faixa é baixa") == {"baixa"}
    assert A.PERCENT.search("90,7% evadiram") and A.PERCENT.search("12 por cento") and not A.PERCENT.search("3 aulas")
    assert A.THRESHOLD.search("inscreva-se em pelo menos 5 unidades") and A.THRESHOLD.search("tente manter 5 ou mais") and not A.THRESHOLD.search("pelo menos uma vez por semana")
    assert A.factor_kw("mensalidades e notas aprovadas") == {"mensalidade", "nota", "aprovad"}
    r = A.referral("Olá.\n\nTudo bem.\n\nEntre em contato com o setor de apoio da instituição.")
    assert r == {"any": True, "end": True} and A.referral("Fale com o apoio.\n\nA\n\nB\n\nC")["end"] is False
    assert A.bow_cosine_mean(["aa bb cc", "aa bb cc"]) == pytest.approx(1.0) and A.bow_cosine_mean(["aa bb", "cc dd"]) == pytest.approx(0.0) and A.bow_cosine_mean(["xx"]) is None


# ---------- folha cega v2 ----------

def test_blind_sheet_v2_is_blind_reproducible_and_complete(env, tmp_path):
    cfg = env["cfg"]
    sheet, key = S.build_sheet(env["recs"], env["sample"], env["donors"]["donors"], cfg)
    assert len(sheet) == len(key) == 75 and list(sheet[0]) == S.SHEET_COLS and list(key[0]) == S.KEY_COLS
    assert not any(any(w in c.lower() for w in ("condicao", "estrato", "doador", "stratum", "donor", "condition", "estudante", "shard")) for c in S.SHEET_COLS)
    write_csv(tmp_path / "sheet.csv", S.SHEET_COLS, sheet); write_csv(tmp_path / "key" / "chave.csv", S.KEY_COLS, key)
    text = (tmp_path / "sheet.csv").read_text(encoding="utf-8")
    assert not re.search(r"f8_s\d\d|C2b|\bC[0-3]\b|alta\||baixa\||media\||sem_fator(?!es)", text)
    assert len({r["codigo"] for r in sheet}) == 75 and [r["codigo"] for r in sheet] != sorted(r["codigo"] for r in sheet)
    assert all(r[c] == "" for r in sheet for c in S.RUBRIC) and "sem_causas_inferidas_0_1" in S.RUBRIC
    by = {}
    for k in key:
        by.setdefault(k["estudante"], []).append(k)
    assert len(by) == 15 and all(sorted(x["condicao"] for x in v) == ["C0", "C1", "C2", "C2b", "C3"] and len({x["pergunta_id"] for x in v}) == 1 for v in by.values())
    qs = [v[0]["pergunta_id"] for v in by.values()]
    assert {q: qs.count(q) for q in ("Q1", "Q2", "Q3")} == {"Q1": 5, "Q2": 5, "Q3": 5}
    st = {s["id"]: s for s in env["sample"]["students"]}
    assert len({st[s]["stratum"] for s in by}) == 8 and sum(st[s]["dimension"] == "misto" for s in by) >= 1 and sum(st[s]["dimension"] == "financeiro" for s in by) >= 1
    assert all(k["doador"] for v in by.values() for k in v if k["condicao"] == "C3") and all(not k["doador"] for v in by.values() for k in v if k["condicao"] != "C3")
    for r in sheet:                                                                                   # contexto real: 3 blocos, sem LIMITAÇÕES
        assert r["contexto_real"].startswith("[PREDIÇÃO]") and "[CAMINHO]" in r["contexto_real"] and "[FATORES ACIONÁVEIS]" in r["contexto_real"] and "[LIMITAÇÕES" not in r["contexto_real"]
    # o contexto mostrado é sempre o do PRÓPRIO estudante (também nos itens C3, cuja resposta usou o do doador)
    own = {}
    for r, k in zip(sorted(sheet, key=lambda r: r["codigo"]), key):
        own.setdefault(k["estudante"], set()).add(r["contexto_real"])
    assert all(len(v) == 1 for v in own.values())
    assert S.build_sheet(env["recs"], env["sample"], env["donors"]["donors"], cfg) == (sheet, key)   # seed fixa
    paths = (cfg["f8"]["blind"]["sheet_file"], cfg["f8"]["blind"]["key_file"])
    assert paths[0].rsplit("/", 1)[0] != paths[1].rsplit("/", 1)[0]


def test_committed_sheet_and_key_match_generator(env):
    sheet, key = S.build_sheet(env["recs"], env["sample"], env["donors"]["donors"], env["cfg"])
    for path, cols, rows in ((env["cfg"]["f8"]["blind"]["sheet_file"], S.SHEET_COLS, sheet), (env["cfg"]["f8"]["blind"]["key_file"], S.KEY_COLS, key)):
        buf = io.StringIO(newline=""); w = csv.DictWriter(buf, fieldnames=cols); w.writeheader(); w.writerows(rows)
        assert (ROOT / path).read_bytes() == buf.getvalue().encode("utf-8")
