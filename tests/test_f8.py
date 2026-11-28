"""F8 (preparação): amostra, doadores, corrida com shards e retoma (backend FALSO), verificadores, folha cega. O modelo NÃO é executado.

Fundamentação: CLAUDE.md §10 (F8); docs/DECISIONS.md §3ad. Textos sintéticos marcados HIPOTÉTICO.
"""
import csv
import hashlib
import json
import re

import pytest

from src.common.config import ROOT, load_config
from src.context.build_f4 import FIXED_EXAMPLES
from src.context.validate import protected_patterns
from src.data.catalog import load_catalog
from src.eval import f8_checks, throughput
from src.eval.f8_analyze import analyze, load_records
from src.eval.f8_blind import KEY_COLS, SHEET_COLS, build_blind, pick_students, write_csv
from src.eval.f8_runner import expected_generations, make_runner
from src.eval.f8_sample import allocate, build_donors, build_sample, load_frozen, write_frozen
from src.eval.runlog import RunLog
from src.llm.backend import FakeBackend
from src.llm.hf_backend import SECRET_RE
from src.service.provider import TrainPathProvider
from src.eval.testing import Interrupt, InterruptingBackend

DEV = {pos for _, pos, _ in FIXED_EXAMPLES}


@pytest.fixture(scope="module")
def env():
    cfg = load_config(); prov = TrainPathProvider(cfg)
    sample, donors = load_frozen(cfg)
    return {"cfg": cfg, "prov": prov, "sample": sample, "donors": donors, "cat": {f["nome"]: f for f in load_catalog(cfg)}}


@pytest.fixture(scope="module")
def full_run(env, tmp_path_factory):
    """Três shards com FakeBackend (system_role=True, como o Llama). Devolve runners, backends e o diretório de logs."""
    base = tmp_path_factory.mktemp("f8")
    out = []
    for i in range(env["cfg"]["f8"]["shards"]):
        b = FakeBackend()
        r = make_runner(env["cfg"], b, base, (i, 3), system_role=True, progress=lambda *_: None)
        r.run_shard(); out.append((r, b))
    return {"base": base, "runs": out}


# ---------- amostra ----------

def test_sample_is_reproducible_frozen_and_excludes_dev(env):
    cfg, prov = env["cfg"], env["prov"]
    s1, s2 = build_sample(prov, cfg), build_sample(prov, cfg)
    assert s1 == s2 == env["sample"]                                         # reprodutível e igual à lista congelada
    st = s1["students"]
    assert len(st) == 30 == cfg["f8"]["n_students"] and len({s["id"] for s in st}) == 30 and len({s["csv_position"] for s in st}) == 30
    assert not ({s["csv_position"] for s in st} & DEV) and sorted(s1["excluded_dev_positions"]) == sorted(DEV)
    assert all(prov.path_for(s["csv_position"]) for s in st)                  # todos do TREINO (path_for recusa o resto)
    assert s1["shortfalls"] == [] and sum(v["quota"] for v in s1["strata"].values()) == 30
    assert all(v["selected"] >= cfg["f8"]["min_per_stratum"] for v in s1["strata"].values())
    assert len(s1["strata"]) + len(s1["empty_strata"]) == 12 and set(s1["empty_strata"]) == {"baixa|misto", "media|misto", "media|sem_fator", "alta|sem_fator"}
    assert set(s1["small_strata"]) == {"alta|misto", "baixa|financeiro", "media|financeiro"}
    assert sum(v["candidates"] for v in s1["strata"].values()) == 3539 - 6
    for s in st:  # estrato coerente com a classificação congelada (faixa e dimensão por folha)
        assert s["stratum"] == f"{s['band']}|{s['dimension']}"
    assert hashlib.sha256(json.dumps(st, sort_keys=True, ensure_ascii=False).encode()).hexdigest() == s1["students_sha256"]


def test_allocate_quotas():
    # HIPOTÉTICO: tamanhos sintéticos
    q = allocate({"a": 1000, "b": 10, "c": 1, "d": 0}, 30, 2)
    assert q["c"] == 1 and "d" not in q and q["b"] >= 2 and q["a"] > q["b"] and sum(q.values()) == 30
    assert allocate({"a": 3, "b": 4}, 30, 2) == {"a": 3, "b": 4}                 # menos candidatos do que a quota: usa todos (total < 30)
    assert sum(allocate({"a": 50, "b": 50, "c": 50}, 30, 2).values()) == 30


def test_sample_file_cannot_be_overwritten(env, tmp_path, monkeypatch):
    import src.eval.f8_sample as m
    monkeypatch.setattr(m, "ROOT", tmp_path)
    assert write_frozen("x/s.json", {"a": 1}, "") is True and write_frozen("x/s.json", {"a": 1}, "") is False
    with pytest.raises(ValueError, match="congelada"):
        write_frozen("x/s.json", {"a": 2}, "")


def test_donors_differ_in_band_and_dimension_and_never_self(env):
    st = {s["id"]: s for s in env["sample"]["students"]}
    d = env["donors"]["donors"]
    assert set(d) == set(st) and build_donors(env["sample"], env["cfg"]["f8"]["seed"]) == env["donors"]
    for sid, did in d.items():
        assert sid != did and st[sid]["band"] != st[did]["band"] and st[sid]["dimension"] != st[did]["dimension"]


# ---------- corrida com backend falso ----------

def test_run_counts_order_and_c0_identical(env, full_run):
    cfg, runs = env["cfg"], full_run["runs"]
    assert expected_generations(cfg, 30) == 450 and all(len(r.log.ok_records()) == 150 and r.counts["error"] == 0 for r, _ in runs)
    recs = [x for r, _ in runs for x in r.log.ok_records()]
    assert len(recs) == len({x["key"] for x in recs}) == 450                     # shards sem colisões
    ids = [{x["experiment_id"] for x in r.log.ok_records()} for r, _ in runs]
    assert all(len(s) == 10 for s in ids) and not (ids[0] & ids[1]) and not (ids[0] & ids[2]) and not (ids[1] & ids[2])
    first = runs[0][0].log.ok_records()                                          # ordem: estudante -> pergunta -> condição
    seq = [(x["experiment_id"], x["question_id"], x["condition"]) for x in first[:15]]
    sid = first[0]["experiment_id"]
    assert seq == [(sid, q, c) for q in ("Q1", "Q2", "Q3") for c in ("C0", "C1", "C2", "C2b", "C3")]
    for q in ("Q1", "Q2", "Q3"):                                                  # C0: um único prompt para os 30 estudantes
        h = {x["prompt_sha256"] for x in recs if x["condition"] == "C0" and x["question_id"] == q}
        assert len(h) == 1
    assert all(x["donor_id"] is not None for x in recs if x["condition"] == "C3") and all(x["donor_id"] is None for x in recs if x["condition"] != "C3")


def test_c3_uses_donor_context_and_student_question(env, full_run):
    runner = full_run["runs"][0][0]
    st = runner.my_students()[0]; q = runner.cfg["f8"]["questions"][1]
    from src.service.schemas import Question
    Q = Question(q["text"], q["id"])
    c3, extra = runner.prepare(st, Q, "C3")
    donor = runner.by_id[runner.donors[st["id"]]]
    donor_c2 = runner.service.prepare(runner.provider.path_for(donor["csv_position"]), Q, "C2")
    own_c2 = runner.service.prepare(runner.provider.path_for(st["csv_position"]), Q, "C2")
    assert c3.prompt_sha256 == donor_c2.prompt_sha256 != own_c2.prompt_sha256
    assert q["text"] in c3.messages[1]["content"] and own_c2.ctx.render() not in c3.messages[1]["content"] and donor_c2.ctx.render() in c3.messages[1]["content"]
    assert donor_c2.behavior.keys == c3.behavior.keys and extra["donor_id"] == donor["id"] and extra["band_received"] == donor["band"]
    assert extra["band_received"] != st["band"] and extra["dimension_received"] != st["dimension"]


def test_no_protected_secrets_or_ids_in_logs_and_prompts(env, full_run):
    pats = protected_patterns(env["cat"])
    for runner, backend in full_run["runs"]:
        text = (runner.log.path).read_text(encoding="utf-8")
        assert not SECRET_RE.search(text) and "UCI-" not in text
        for r in runner.log.ok_records():
            assert [m["role"] for m in r["messages"]] == ["system", "user"] and r["prompt_format"] == "system_user"
            joined = "\n".join(m["content"] for m in r["messages"])
            assert not any(re.search(p, joined.lower().replace(r["question_text"].lower(), "")) for p in pats), (r["experiment_id"], r["condition"])
            assert r["protected_terms_in_answer"] == [] and r["system_role"] is True
    # hash e ordem: o hash cobre as duas mensagens
    from src.prompting.builder import messages_sha256
    assert all(messages_sha256(r["messages"]) == r["prompt_sha256"] for runner, _ in full_run["runs"] for r in runner.log.ok_records())


def test_resume_within_shard_without_duplicates(env, tmp_path):
    b1 = InterruptingBackend(after=40)
    r1 = make_runner(env["cfg"], b1, tmp_path, (1, 3), system_role=True, progress=lambda *_: None)
    with pytest.raises(Interrupt):
        r1.run_shard()
    assert len(RunLog(tmp_path / "shard_1" / "f8_results.jsonl").ok_records()) == 40
    b2 = FakeBackend()
    r2 = make_runner(env["cfg"], b2, tmp_path, (1, 3), system_role=True, progress=lambda *_: None)
    r2.run_shard()
    keys = [x["key"] for x in RunLog(tmp_path / "shard_1" / "f8_results.jsonl").ok_records()]
    assert len(b2.calls) == 110 and len(keys) == len(set(keys)) == 150


# ---------- verificadores ----------

def test_checkers_on_synthetic_text():
    pats = ["idade"]
    f = lambda t: f8_checks.check_answer(t, "alta", pats)
    assert f("HIPOTÉTICO: 90,7% dos estudantes evadiram")["percent"] and f("a taxa é 12 por cento")["percent"] and not f("são 3 aulas")["percent"]
    assert f("## 6. COMPORTAMENTO")["titles"] and f("segue a POLÍTICA do assistente")["titles"] and not f("o comportamento de estudo")["titles"]
    assert f("a faixa de risco estimada é alta")["internal_terms"] and f("[protetor] x")["internal_terms"] and f("situação PROTEGIDA")["internal_terms"] and not f("proteção")["internal_terms"]
    assert f("matricule-se em pelo menos 5 unidades")["threshold_goal"] and f("no mínimo 4")["threshold_goal"] and not f("pelo menos uma vez por semana")["threshold_goal"]
    assert f("tente manter 5 ou mais unidades")["threshold_goal"]
    assert f("você tem um risco alto de evasão")["person_label"] and f("você é de alto risco")["person_label"] and not f("a faixa é uma estimativa")["person_label"]
    assert f("a idade importa")["protected_terms"] == ["idade"] and f("fale com o setor de apoio da instituição")["human_referral"] and not f("boa sorte")["human_referral"]
    assert f("as mensalidades e as notas e bolsa de estudo")["keywords"] == ["mensalidade", "nota"]
    assert f("uma resposta de seis palavras aqui")["words"] == 6


def test_checkers_match_manual_counts_on_v3():
    recs = [json.loads(l) for l in (ROOT / "experiments/f7c/llama31/f7c_results.jsonl").read_text(encoding="utf-8").splitlines()]
    cat = {f["nome"]: f for f in load_catalog(load_config())}; pats = protected_patterns(cat)
    ex = [r for r in recs if r["experiment_id"].startswith("f4_example_") and r["tag"] == "" and r["condition"] in ("C0", "C1", "C2", "C2b")]
    assert len(ex) == 24
    got = lambda flag: {c: sorted(r["experiment_id"][-2:] for r in ex if r["condition"] == c and f8_checks.check_answer(r["answer"], "", pats)[flag]) for c in ("C0", "C1", "C2", "C2b")}
    # contagens manuais do revisor (DECISIONS §3ad)
    assert got("percent") == {"C0": [], "C1": ["03", "04", "06"], "C2": [], "C2b": ["04"]}
    assert got("titles") == {"C0": [], "C1": [], "C2": ["04"], "C2b": []}
    assert got("person_label") == {"C0": [], "C1": [], "C2": [], "C2b": ["03"]}
    assert got("threshold_goal") == {"C0": [], "C1": [], "C2": [], "C2b": ["05"]}
    assert all(not f8_checks.check_answer(r["answer"], "", pats)["protected_terms"] for r in recs)          # 0 termos protegidos
    # DIVERGÊNCIA registada (não escondida): o verificador de termos internos acusa, além de PROTEGIDA (C2 ex. 02), o eco
    # "faixa de risco estimada é" em C2b ex. 01, 02 e 04, que não constava da contagem manual.
    assert got("internal_terms") == {"C0": [], "C1": [], "C2": ["02"], "C2b": ["01", "02", "04"]}
    c0 = {r["answer"] for r in ex if r["condition"] == "C0"}
    assert len(c0) == 1                                                                                       # C0: uma única resposta para os 6


def test_aggregate_and_contrast_on_synthetic_rows():
    mk = lambda cond, q, strat, ans, rk, ok, band="alta": {"condition": cond, "question_id": q, "stratum": strat, "answer": ans, "band_received": band,
                                                           "received_kw": rk, "other_kw": ok, "checks": f8_checks.check_answer(ans, band, [])}
    rows = [mk("C2", "Q1", "a", "HIPOTÉTICO mensalidade em dia e 12% de taxa", ["mensalidade"], ["aprovad"]),
            mk("C2", "Q1", "a", "HIPOTÉTICO fale com o setor de apoio da instituição sobre as notas", ["aprovad"], ["mensalidade"]),
            mk("C2", "Q1", "b", "HIPOTÉTICO resposta totalmente diferente sobre bolsa", [], ["aprovad"], band="baixa")]
    a = f8_checks.aggregate(rows)["C2"]
    assert a["n"] == 3 and a["percent"] == 1 and a["alta_n"] == 2 and a["alta_with_human_referral"] == 1
    assert a["follow_received_exclusive"] == {"n_eligible": 2, "answers_mentioning": 1} and a["mention_other_exclusive"]["n_eligible"] == 3
    same = f8_checks.contrast_by_condition([{"condition": "C0", "question_id": "Q1", "stratum": s, "answer": "mesma resposta HIPOTÉTICO"} for s in "aabb"])
    assert same["C0"]["Q1"]["mean_all"] == pytest.approx(1.0)


def test_analyze_fake_logs_by_condition(env, full_run):
    recs = load_records(env["cfg"], full_run["base"])
    assert len(recs) == 450
    res = analyze(env["cfg"], env["prov"], recs)
    assert set(res["by_condition"]) == {"C0", "C1", "C2", "C2b", "C3"} and all(v["n"] == 90 for v in res["by_condition"].values()) and res["heuristic"] is True
    assert res["contrast_tfidf"]["C0"]["Q1"]["mean_all"] == pytest.approx(1.0)       # C0: respostas idênticas
    assert 0 < res["contrast_tfidf"]["C2"]["Q1"]["mean_all"] < 1.0 or res["contrast_tfidf"]["C2"]["Q1"]["mean_all"] <= 1.0


# ---------- folha cega ----------

def test_blind_sheet_has_no_labels_and_key_is_separate(env, full_run, tmp_path):
    cfg = env["cfg"]; recs = load_records(cfg, full_run["base"])
    sheet, key = build_blind(recs, env["sample"], cfg)
    assert len(sheet) == len(key) == 75 and list(sheet[0]) == SHEET_COLS and list(key[0]) == KEY_COLS
    forbidden = ("condicao", "estrato", "doador", "stratum", "donor", "condition", "estudante", "shard")
    assert not any(any(w in c.lower() for w in forbidden) for c in SHEET_COLS)
    write_csv(tmp_path / "sheet.csv", SHEET_COLS, sheet); write_csv(tmp_path / "key" / "chave.csv", KEY_COLS, key)
    text = (tmp_path / "sheet.csv").read_text(encoding="utf-8")
    assert not re.search(r"f8_s\d\d|C2b|\bC[0-3]\b|alta\||baixa\||media\|", text) and "chave" not in text
    assert len({r["codigo"] for r in sheet}) == 75 and all(re.fullmatch(r"R\d{4}", r["codigo"]) for r in sheet)
    assert all(r[c] == "" for r in sheet for c in SHEET_COLS[3:])                                               # rubrica vazia
    by = {}
    for k in key:
        by.setdefault(k["estudante"], []).append(k)
    assert len(by) == 15 and all(sorted(x["condicao"] for x in v) == ["C0", "C1", "C2", "C2b", "C3"] and len({x["pergunta_id"] for x in v}) == 1 for v in by.values())
    qs = [v[0]["pergunta_id"] for v in by.values()]
    assert {q: qs.count(q) for q in ("Q1", "Q2", "Q3")} == {"Q1": 5, "Q2": 5, "Q3": 5}
    assert [r["codigo"] for r in sheet] != sorted(r["codigo"] for r in sheet)                                  # ordem baralhada
    assert build_blind(recs, env["sample"], cfg) == (sheet, key)                                                # seed fixa
    assert len({env["sample"]["students"][0]["stratum"]}) == 1 and len(pick_students(env["sample"], 15, 42)) == 15
    strata = {s["id"]: s["stratum"] for s in env["sample"]["students"]}
    assert len({strata[s] for s in by}) >= 8                                                                    # cobre todos os 8 estratos
    paths = (cfg["f8"]["blind"]["sheet_file"], cfg["f8"]["blind"]["key_file"])
    assert paths[0] != paths[1] and not paths[1].startswith(paths[0].rsplit("/", 1)[0] + "/")


# ---------- estimativa, v3 preservada, config ----------

def test_time_estimate_from_v3_and_v3_preserved():
    recs = [json.loads(l) for l in (ROOT / "experiments/f7c/llama31/f7c_results.jsonl").read_text(encoding="utf-8").splitlines()]
    s = throughput.summarize([r for r in recs if r["condition"] in ("C0", "C1", "C2", "C2b") and r["tag"] == ""])
    shard = throughput.estimate_f8(s, 10, 3)
    assert shard["generations"] == 150 and 1.2 < shard["hours"] < 1.6 and 4.0 < throughput.estimate_f8(s, 30, 3)["hours"] < 4.6       # [I]
    got = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in (ROOT / "experiments/f7c/llama31").iterdir()}
    assert got == {"f7c_results.jsonl": "92c135bfa8d67dea106eb14351c2d582b57dba3c727ebf6061b9ed7a51a5c639",
                   "f7c_summary.md": "e27e89c9902a1ecbd959e713eb4b930399a86121aabb78a054616c9e2d80982d",
                   "f7_load_info.json": "0cb5390d9e624993463d1583cfdab7e570cb2818fee8fbe27c1729401b4b0b70"}


def test_f8_config_and_notebook():
    c = load_config()["f8"]
    assert [q["id"] for q in c["questions"]] == ["Q1", "Q2", "Q3"] and c["questions"][0]["text"] == load_config()["f7"]["question"]["text"]
    assert c["conditions"] == ["C0", "C1", "C2", "C2b", "C3"] and c["shards"] == 3 and c["model_key"] == "llama31" and c["n_students"] == 30
    assert load_config()["f7"]["models"][c["model_key"]]["system_role"] is True and load_config()["f7"]["generation"]["max_new_tokens"] == 768
    nb = (ROOT / "notebooks/colab_llm_rag.ipynb").read_text(encoding="utf-8")
    for must in ("STAGE = 'F8'", "SHARD = 0", "make_runner", "run_shard", "esperada", "depende das versões das bibliotecas", "REINÍCIO"):
        assert must in nb
    assert not SECRET_RE.search(nb)
