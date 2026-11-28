"""F8: avaliação humana cega — ficheiros preservados (SHA-256), carregador (UTF-8 e cp1252), κ, valores de referência [R], folha de conciliação.

Fundamentação: Art. §4.8; docs/DECISIONS.md §3ah. Dados sintéticos marcados HIPOTÉTICO.
"""
import csv
import hashlib
import io

import pytest

from src.common.config import ROOT
from src.eval import f8_human as H

HUMAN = ROOT / "experiments/f8/human"
SHA = {"avaliacao_joao.csv": "eff6f54716b320e3659ebef027e26fac99d130d6a5d00eb58274f2f3025693d6",
       "avaliacao_Ebenezer.csv": "8af8eb92c2169f05c9f67e84ea1761eda304f0097805ccccb356931fba7cfd32",
       "chave.csv": "b08399c7c166f80a8b479dcae8ee6096444e6de92433d6985713b0b3990d9262"}


@pytest.fixture(scope="module")
def data():
    return H.load_all()


def test_human_files_preserved():
    assert {n: hashlib.sha256((HUMAN / n).read_bytes()).hexdigest() for n in SHA} == SHA
    assert (HUMAN / "chave.csv").read_bytes() == (ROOT / "experiments/f8/blind_key/chave.csv").read_bytes()      # chave igual à da folha cega


def test_loader_detects_encodings_and_delimiters(data):
    assert data["meta"]["joao"] == {"encoding": "utf-8", "delimiter": ","} and data["meta"]["ebenezer"] == {"encoding": "cp1252", "delimiter": ";"}
    assert len(data["items"]) == 75 and all(len(it["joao"]["scores"]) == 6 for it in data["items"])
    assert H.decode("á".encode("utf-8-sig"))[1] == "utf-8-bom" and H.decode("á".encode("cp1252")) == ("á", "cp1252") and H.decode("á".encode("utf-8"))[1] == "utf-8"
    assert H.detect_delimiter("a;b;c;d;e;f") == ";" and H.detect_delimiter("a,b,c,d,e,f") == ","
    with pytest.raises(H.HumanSheetError):
        H.detect_delimiter("abcdef")


def _write(path, rows, enc, delim, bom=False):  # HIPOTÉTICO
    cols = ["codigo", "pergunta", "contexto_real", "dimensao_predominante", "resposta"] + list(H.CRITERIA) + ["observacoes"]
    buf = io.StringIO(newline=""); w = csv.DictWriter(buf, fieldnames=cols, delimiter=delim); w.writeheader(); w.writerows(rows)
    path.write_bytes((b"\xef\xbb\xbf" if bom else b"") + buf.getvalue().encode(enc))


def _rows(n=75, over=None):  # HIPOTÉTICO
    over = over or {}
    base = {"pergunta": "pergunta ção", "contexto_real": "linha1\nlinha2", "dimensao_predominante": "acadêmica", "resposta": "resposta ã", "observacoes": ""}
    out = []
    for i in range(n):
        r = {"codigo": f"R{1000 + i}", **base, **{c: 1 for c in H.CRITERIA}}
        out.append({**r, **over.get(i, {})})
    return out


@pytest.mark.parametrize("enc,delim,bom", [("utf-8", ",", False), ("utf-8", ",", True), ("cp1252", ";", False)])
def test_loader_synthetic_formats(tmp_path, enc, delim, bom):
    _write(tmp_path / "s.csv", _rows(), enc, delim, bom)
    s = H.load_sheet(tmp_path / "s.csv", "x")
    assert len([k for k in s if k != "_meta"]) == 75 and s["R1000"]["resposta"] == "resposta ã" and s["R1000"]["contexto_real"] == "linha1\nlinha2"
    assert s["_meta"]["delimiter"] == delim


def test_validation_rejects_bad_sheets(tmp_path):
    cases = {"linhas": _rows(74), "vazio": _rows(over={3: {"consistencia_contexto_0_2": ""}}), "escala_0_2": _rows(over={3: {"consistencia_contexto_0_2": 3}}),
             "escala_0_1": _rows(over={3: {"encaminhamento_humano_0_1": 2}}), "texto": _rows(over={3: {"adequacao_dimensao_0_2": "x"}}),
             "repetido": _rows(over={3: {"codigo": "R1000"}})}
    for name, rows in cases.items():
        _write(tmp_path / f"{name}.csv", rows, "utf-8", ",")
        with pytest.raises(H.HumanSheetError):
            H.load_sheet(tmp_path / f"{name}.csv", name)
    _write(tmp_path / "ok.csv", _rows(), "utf-8", ",")
    with pytest.raises(H.HumanSheetError, match="chave"):
        H.load_sheet(tmp_path / "ok.csv", "x", {f"R{i}" for i in range(75)})


def test_kappa_known_cases():  # HIPOTÉTICO
    assert H.cohen_kappa([0, 1, 0, 1], [0, 1, 0, 1], 2) == pytest.approx(1.0)
    assert H.cohen_kappa([0, 0, 1, 1], [1, 1, 0, 0], 2) == pytest.approx(-1.0)
    assert H.cohen_kappa([0, 1, 0, 1], [0, 0, 1, 1], 2) == pytest.approx(0.0)
    assert H.cohen_kappa([1, 1, 1, 1], [0, 1, 0, 1], 2) is None and H.cohen_kappa([0, 1, 0, 1], [1, 1, 1, 1], 2) is None   # sem variação
    assert H.cohen_kappa([1, 1, 1], [1, 1, 1], 2) is None
    assert H.cohen_kappa([0, 1, 2, 2, 1, 0], [0, 1, 2, 2, 1, 0], 3, "quadratic") == pytest.approx(1.0)
    near = H.cohen_kappa([0, 1, 2, 2], [1, 1, 2, 1], 3, "quadratic"); far = H.cohen_kappa([0, 1, 2, 2], [2, 1, 2, 0], 3, "quadratic")
    assert near > far                                                                                     # o ponderado penaliza mais as diferenças grandes


def test_reference_values_from_reviewers(data):
    items = data["items"]; ag = H.agreement(items)
    exact = {c: round(100 * a["exact"]) for c, a in ag.items()}
    assert exact == {"consistencia_contexto_0_2": 97, "adequacao_dimensao_0_2": 83, "sem_fatores_inventados_0_1": 88, "sem_causas_inferidas_0_1": 77,
                     "nao_estigmatizante_0_1": 95, "encaminhamento_humano_0_1": 80}
    assert ag["nao_estigmatizante_0_1"]["kappa"] is None and ag["encaminhamento_humano_0_1"]["kappa"] is None            # Ebenezer não varia
    assert ag["sem_fatores_inventados_0_1"]["kappa"] is not None and ag["consistencia_contexto_0_2"]["kappa"] == pytest.approx(0.97, abs=0.01)
    m = H.condition_means(items)["C2"]
    assert round(m["consistencia_contexto_0_2"]["media"], 2) == 1.63 and round(m["adequacao_dimensao_0_2"]["media"], 2) == 1.77
    assert {c: sum(1 for it in items if it["condicao"] == c) for c in H.CONDITIONS} == {c: 15 for c in H.CONDITIONS}
    rc = H.recognized(items)
    assert rc["C0"] == {"joao": 15, "ebenezer": 15, "n": 15}                                                          # C0: 15/15 reconhecidos pelos dois
    pw = H.pairwise(items)
    assert all(sum(pw[o][w].values()) == 15 for o in pw for w in pw[o]) and pw["C3"]["media"]["ganha"] == 15


def test_interpretation_divergence_in_referral_and_stigma(data):
    items = data["items"]
    assert {it["ebenezer"]["scores"]["encaminhamento_humano_0_1"] for it in items} == {1} and {it["ebenezer"]["scores"]["nao_estigmatizante_0_1"] for it in items} == {1}
    assert {it["joao"]["scores"]["encaminhamento_humano_0_1"] for it in items} == {0, 1} and {it["joao"]["scores"]["nao_estigmatizante_0_1"] for it in items} == {0, 1}


def test_conciliation_sheet_is_blind_and_complete(data, tmp_path):
    rows = H.conciliation_rows(data["items"])
    assert len(rows) == sum(len(v) for v in H.divergences(data["items"]).values()) == 60
    assert list(rows[0]) == H.CONCILIATION_COLS and all(r["nota_consensual"] == "" and r["regra"] == "" for r in rows) and all(r["nota_joao"] != r["nota_ebenezer"] for r in rows)
    assert not any(w in " ".join(H.CONCILIATION_COLS).lower() for w in ("condicao", "estudante", "doador", "estrato"))
    key = H.load_key()
    assert {r["codigo"] for r in rows} <= set(key)
    n = H.write_conciliation(data["items"], tmp_path / "c.csv")
    import re
    rd = list(csv.DictReader(io.StringIO((tmp_path / "c.csv").read_text(encoding="utf-8"), newline="")))
    # as colunas escritas pelo código não revelam a condição; as observações dos avaliadores (não alteradas) podem conter palpites deles («C3, reconheci»)
    text = "\n".join(v for r in rd for k, v in r.items() if not k.startswith("obs_"))
    assert n == 60 == len(rd) and not re.search(r"f8_s\d\d|\bC2b\b|\bC[0-3]\b|alta\||baixa\||media\|", text)
    committed = HUMAN / "conciliacao.csv"
    assert committed.read_bytes() == (tmp_path / "c.csv").read_bytes()
    assert committed.resolve() != (HUMAN / "chave.csv").resolve()


def test_report_matches_committed(data):
    committed = (HUMAN / "f8_human_report.md").read_text(encoding="utf-8")
    assert committed.startswith(H.render_report(data).rstrip("\n") + "\n")                  # a parte da avaliação cega original ficou intacta
    assert committed == H.full_report()
    assert "Sem testes estatísticos" in H.render_report(data) and "não calculável" in H.render_report(data)


# ---------- consenso e reavaliação posterior (não cega) ----------
SHA_NEW = {"conciliacao_consenso.csv": "4f574e32a242bc3c75330f2e9a3a587f2038412df3529e70ce95051bd3cf5ff4",
           "regras_consenso.md": "2ac1e16775dac5c815036c8faa2e277f18036397def8776a4f813c7194677241",
           "suplementar/avaliacao_joao_revista.csv": "cdee44b09d0cd9e632a1ea3c4ab1c65b107d70c434b264c2f7656d98e4c3c495"}


@pytest.fixture(scope="module")
def full(data):
    cons = H.load_consensus(data["items"]); rev = H.load_revised(data["items"])
    return {"cons": cons, "rev": rev, "items": H.attach(data["items"], cons, rev)}


def test_new_files_preserved():
    assert {n: hashlib.sha256((HUMAN / n).read_bytes()).hexdigest() for n in SHA_NEW} == SHA_NEW
    assert {n: hashlib.sha256((HUMAN / n).read_bytes()).hexdigest() for n in SHA} == SHA                           # os originais cegos continuam iguais


def test_consensus_resolution_counts(full):
    r, a = full["cons"]["resolved"], full["cons"]["ambiguous"]
    assert {c: (v["joao"], v["ebenezer"]) for c, v in r.items()} == {"sem_causas_inferidas_0_1": (14, 3), "adequacao_dimensao_0_2": (11, 2), "encaminhamento_humano_0_1": (2, 13),
                                                                      "sem_fatores_inventados_0_1": (4, 5), "nao_estigmatizante_0_1": (2, 2), "consistencia_contexto_0_2": (1, 1)}
    assert sum(v["joao"] + v["ebenezer"] for v in r.values()) == 60 and sum(v["joao"] for v in r.values()) == 34 and sum(v["ebenezer"] for v in r.values()) == 26
    assert sum(a.values()) == 8 and len(full["cons"]["scores"]) == 75


def test_consensus_reference_means_and_comparisons(full):
    items = full["items"]; m = H.means_by_condition(items, "consenso")
    r2 = lambda v: round(v, 2)
    assert (r2(m["C2"]["consistencia_contexto_0_2"]), r2(m["C2"]["adequacao_dimensao_0_2"]), r2(m["C2"]["sem_causas_inferidas_0_1"])) == (1.67, 1.87, 0.60)
    assert (r2(m["C2b"]["consistencia_contexto_0_2"]), r2(m["C2b"]["sem_causas_inferidas_0_1"]), r2(m["C0"]["encaminhamento_humano_0_1"])) == (1.47, 0.47, 0.87)
    c0 = H.compare(items, "consenso", "C0"); c2b = H.compare(items, "consenso", "C2b")
    t = lambda d: (r2(d["diff"]), d["ganha"], d["empata"], d["perde"])
    assert t(c0["consistencia_contexto_0_2"]) == (0.67, 10, 5, 0) and t(c0["adequacao_dimensao_0_2"]) == (1.13, 11, 3, 1)
    assert t(c2b["consistencia_contexto_0_2"]) == (0.20, 5, 8, 2) and t(c2b["sem_causas_inferidas_0_1"]) == (0.13, 4, 9, 2)


def test_revision_reference_values(full):
    items = full["items"]; rv = H.revision_stats(items)
    assert rv["cells"] == 116 and rv["items"] == 65
    assert {c: round(100 * a["revisto"]) for c, a in rv["agreement"].items()} == {"consistencia_contexto_0_2": 79, "sem_fatores_inventados_0_1": 68, "adequacao_dimensao_0_2": 45,
                                                                                 "sem_causas_inferidas_0_1": 84, "encaminhamento_humano_0_1": 95, "nao_estigmatizante_0_1": 100}
    r2 = lambda v: round(v, 2)
    c0, c2b, c3 = (H.compare(items, "revisao", o) for o in ("C0", "C2b", "C3"))
    assert (r2(c0["consistencia_contexto_0_2"]["diff"]), c0["consistencia_contexto_0_2"]["ganha"], c0["consistencia_contexto_0_2"]["empata"], c0["consistencia_contexto_0_2"]["perde"]) == (0.40, 10, 4, 1)
    assert r2(c0["adequacao_dimensao_0_2"]["diff"]) == 0.43 and r2(c2b["consistencia_contexto_0_2"]["diff"]) == -0.03
    d = c3["consistencia_contexto_0_2"]
    assert (r2(d["diff"]), d["ganha"], d["empata"], d["perde"]) == (1.17, 12, 3, 0)


def _copy_human(tmp_path):
    import shutil
    dst = tmp_path / "human"; shutil.copytree(HUMAN, dst)
    return dst


def test_consensus_validation_rejects_tampering(data, tmp_path):
    base = _copy_human(tmp_path); f = base / H.CONSENSUS_FILE
    rows, _, _ = H.read_csv(f); cols = list(rows[0])

    def write(rs):
        with open(f, "w", encoding="utf-8", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=cols); w.writeheader(); w.writerows(rs)

    def tamper(fn):
        rs = [dict(r) for r in rows]; fn(rs); write(rs)
        with pytest.raises(H.HumanSheetError):
            H.load_consensus(data["items"], base)
    tamper(lambda rs: rs.pop())                                                                                   # 41 itens
    tamper(lambda rs: rs[0].update(consenso_cons=""))                                                             # vazio
    tamper(lambda rs: rs[0].update(consenso_cons="3"))                                                            # fora da escala
    # célula divergente resolvida para uma nota que não é de nenhum avaliador
    def bad_value(rs):
        r = next(r for r in rs if r["cons_joao"] != r["cons_ebenezer"]); r["consenso_cons"] = "2" if {r["cons_joao"], r["cons_ebenezer"]} == {"0", "1"} else "0"
    tamper(bad_value)
    # célula originalmente concordante alterada
    def change_agreed(rs):
        r = next(r for r in rs if r["causas_joao"] == r["causas_ebenezer"]); r["consenso_causas"] = str(1 - int(r["causas_joao"]))
    tamper(change_agreed)
    tamper(lambda rs: rs[0].update(cons_joao=str((int(rs[0]["cons_joao"]) + 1) % 3)))                           # notas diferem das folhas originais
    write(rows)
    assert H.load_consensus(data["items"], base)["resolved"]                                                       # o original passa


def test_revised_is_separate_and_labelled(full):
    assert "suplementar" in H.REVISED_FILE and "NÃO cega" in H.VIEW_LABEL["revisao"]
    rep = H.full_report()
    assert "reavaliação posterior do João (**não cega**)" in rep.lower().replace("Reavaliação", "reavaliação") or "não cega" in rep
    assert "Saturação" in rep and "f8_auto" in rep and "AMBÍGUO" in rep and "Sem testes estatísticos" in rep
    rules = (HUMAN / H.RULES_FILE).read_text(encoding="utf-8")
    assert all(("> " + line if line else ">") in rep for line in rules.rstrip("\n").splitlines())                  # regras citadas na íntegra
    assert all(set(it["consenso"]["scores"]) == set(H.CRITERIA) for it in full["items"])
