"""F8, D8 opção B: texto «misto» corrigido; conjunto afetado (24); prompts novos diferem só no comportamento misto; corrida com backend FALSO; análise.

Fundamentação: docs/DECISIONS.md §3aj. O modelo NÃO é executado. Textos sintéticos marcados HIPOTÉTICO.
"""
import hashlib
import json
import subprocess

import pytest
import yaml

from src.common.config import ROOT, load_config
from src.data.catalog import load_catalog
from src.eval import f8_auto, f8_pos
from src.eval.f8_sample import load_frozen
from src.eval.runlog import RunLog
from src.llm.backend import FakeBackend
from src.prompting.behaviors import load_behaviors
from src.service.provider import TrainPathProvider
from src.service.schemas import Question
from src.service.service import AssistantService

PRE_D8_COMMIT = "0296d11"            # último commit com o texto «misto» antigo
OLD_HASH = "13bda9d0dde4c9b44407e6f44410d764eac91031373ee0953935355f60dc215f"
NEW_MISTO = ("O contexto traz pontos de atenção acadêmicos e financeiros. Escreva em texto corrido, sem títulos nem seções. Comece respondendo ao que o estudante perguntou, "
             "mencione os dois pontos de forma breve e como pontos observados pelo modelo, sem sobrecarregá-lo, e sugira um primeiro passo simples ligado à necessidade que ele "
             "expressou. Não presuma causas nem relações entre os dois pontos.")


def old_behaviors_yaml():
    r = subprocess.run(["git", "show", f"{PRE_D8_COMMIT}:prompts/behaviors.yaml"], cwd=ROOT, capture_output=True)
    if r.returncode != 0:
        pytest.skip("histórico git indisponível")
    return r.stdout


@pytest.fixture(scope="module")
def env():
    cfg = load_config(); sample, donors = load_frozen(cfg)
    return {"cfg": cfg, "sample": sample, "donors": donors, "prov": TrainPathProvider(cfg), "orig": f8_auto.load_records(),
            "cat": {f["nome"]: f for f in load_catalog(cfg)}}


def test_only_misto_text_changed():
    old = old_behaviors_yaml()
    assert hashlib.sha256(old).hexdigest() == OLD_HASH
    o, n = yaml.safe_load(old), yaml.safe_load((ROOT / "prompts/behaviors.yaml").read_bytes())
    assert n["dimensao"]["misto"] == NEW_MISTO != o["dimensao"]["misto"]
    for sec in ("dimensao", "faixa"):                                                           # os outros seis textos são idênticos
        for k, v in o[sec].items():
            if (sec, k) != ("dimensao", "misto"):
                assert n[sec][k] == v, (sec, k)
    assert sum(len(v) for v in n.values() if isinstance(v, dict)) == 7 and set(o) == set(n)
    assert load_behaviors(ROOT / "prompts/behaviors.yaml").pending_keys() == ()


def test_affected_set_is_exactly_24(env):
    sub = f8_pos.affected(env["sample"], env["donors"])
    assert len(sub) == 24 == len(set(sub)) and sum(c == "C2" for _, c, _ in sub) == 6 and sum(c == "C3" for _, c, _ in sub) == 18
    assert {c for _, c, _ in sub} == {"C2", "C3"} and {q for _, _, q in sub} == {"Q1", "Q2", "Q3"}
    # derivação independente a partir do log original: C2 de estudantes mistos e C3 cujo contexto recebido é misto
    indep = {(r["experiment_id"], r["condition"], r["question_id"]) for r in env["orig"]
             if (r["condition"] == "C2" and r["dimension_rule"] == "misto") or (r["condition"] == "C3" and r["dimension_received"] == "misto")}
    assert set(sub) == indep
    assert not any(c in ("C0", "C1", "C2b") for _, c, _ in sub)


def test_new_prompts_differ_only_in_misto_behavior_block(env):
    cfg, prov, orig = env["cfg"], env["prov"], env["orig"]
    svc_new = AssistantService.from_config(FakeBackend(), None, None, cfg, generation=cfg["f7"]["generation"], system_role=True)
    import tempfile, os
    with tempfile.TemporaryDirectory() as td:
        op = os.path.join(td, "behaviors_old.yaml"); open(op, "wb").write(old_behaviors_yaml())
        svc_old = AssistantService.from_config(FakeBackend(), None, load_behaviors(op), cfg, generation=cfg["f7"]["generation"], system_role=True)
    st = {s["id"]: s for s in env["sample"]["students"]}; donors = env["donors"]["donors"]; qs = {q["id"]: q["text"] for q in cfg["f8"]["questions"]}
    sub = set(f8_pos.affected(env["sample"], env["donors"]))
    changed = unchanged = 0
    for r in orig:
        sid, cond, qid = r["experiment_id"], r["condition"], r["question_id"]
        s = st[donors[sid]] if cond == "C3" else st[sid]
        pcond = "C2" if cond == "C3" else cond
        q = Question(qs[qid], qid); path = prov.path_for(s["csv_position"])
        a, b = svc_old.prepare(path, q, pcond), svc_new.prepare(path, q, pcond)
        assert a.prompt_sha256 == r["prompt_sha256"]                                           # o prompt ANTIGO reproduz o hash do registo original
        if (sid, cond, qid) in sub:
            changed += 1
            assert a.prompt_sha256 != b.prompt_sha256
            assert a.messages[1] == b.messages[1]                                              # mensagem de utilizador idêntica
            assert a.messages[0]["content"].replace(svc_old.behaviors.dimensao.get("misto"), NEW_MISTO) == b.messages[0]["content"]   # sistema: só o texto misto
            sa, sb = a.sections.as_dict(), b.sections.as_dict()
            assert sa["behavior"] != sb["behavior"] and all(sa[k] == sb[k] for k in sa if k != "behavior")
            assert "(misto)" in sb["behavior"] and NEW_MISTO in sb["behavior"]
        else:
            unchanged += 1
            assert a.prompt_sha256 == b.prompt_sha256                                          # os outros 426 prompts não mudam
    assert (changed, unchanged) == (24, 426)


@pytest.fixture(scope="module")
def fake_run(env, tmp_path_factory):
    d = tmp_path_factory.mktemp("pos")
    b = FakeBackend()
    r = f8_pos.make_pos_runner(env["cfg"], b, d, progress=lambda *_: None)
    out = r.run_subset()
    return {"dir": d, "runner": r, "backend": b, "out": out}


def test_pos_run_with_fake_backend_labels_and_replaces(env, fake_run):
    recs = fake_run["runner"].log.ok_records(); orig = {(r["experiment_id"], r["condition"], r["question_id"]): r for r in env["orig"]}
    assert len(recs) == 24 and len(fake_run["backend"].calls) == 24 and fake_run["out"]["counts"]["error"] == 0
    for r in recs:
        o = orig[(r["experiment_id"], r["condition"], r["question_id"])]
        assert r["label"] == "pos_correcao_D8" and r["tag"] == "pos_correcao_D8" and r["replaces_key"] == o["key"] and r["replaces_prompt_sha256"] == o["prompt_sha256"]
        assert r["prompt_sha256"] != o["prompt_sha256"] and r["key"] != o["key"] and r["system_role"] is True and r["params_requested"] == env["cfg"]["f7"]["generation"]
        assert (r["donor_id"] is not None) == (r["condition"] == "C3")
    assert str(fake_run["dir"]) not in str(ROOT) and (fake_run["dir"] / "f8_pos_results.jsonl").exists()


def test_pos_run_is_resumable_and_does_not_touch_originals(env, fake_run):
    b2 = FakeBackend()
    r2 = f8_pos.make_pos_runner(env["cfg"], b2, fake_run["dir"], progress=lambda *_: None)
    out = r2.run_subset()
    assert b2.calls == [] and out["counts"]["skipped"] == 24 and len(RunLog(fake_run["dir"] / "f8_pos_results.jsonl").ok_records()) == 24
    pos_dir = ROOT / env["cfg"]["f8"]["pos_correcao"]["repo_log_dir"]
    assert env["cfg"]["f8"]["pos_correcao"]["repo_log_dir"].startswith("experiments/f8/pos_correcao/") and not str(pos_dir).startswith(str(ROOT / "experiments/f8/llama31"))
    assert len(env["orig"]) == 450                                                             # originais intactos


def test_analysis_success_and_failure(env, fake_run):
    clean = "HIPOTÉTICO: converse com a coordenação do curso e entre em contato com o apoio estudantil."   # sem defeitos; com encaminhamento
    pos = [{**r, "answer": clean} for r in fake_run["runner"].log.ok_records()]
    res = f8_pos.compare(pos, env["orig"], env["cat"])
    assert res["n"] == 24 and res["echo_orig"] == 24
    assert res["echo_new"] == 0 and res["with_new_defects"] == 0 and res["success"] is True        # texto limpo, com encaminhamento
    bad = [dict(r) for r in pos]
    bad[0]["answer"] = "## 6. RESPOSTA\\nHIPOTÉTICO com COMPORTAMENTO"
    bad[1]["answer"] = "HIPOTÉTICO: 90,7% evadiram"                                              # defeito novo (percentual) se o original não o tinha
    r2 = f8_pos.compare(bad, env["orig"], env["cat"])
    assert r2["echo_new"] == 1 and r2["success"] is False and r2["with_new_defects"] >= 1
    rep = f8_pos.render_report(r2, 24)
    assert "CRITÉRIO NÃO CUMPRIDO" in rep and "não foram avaliadas por humanos" in rep and "alta/académico" in rep and f8_pos.SUCCESS_CRITERION in rep
    assert "CRITÉRIO CUMPRIDO" in f8_pos.render_report(res, 24) and "Corrida incompleta" in f8_pos.render_report(res, 30)


def test_original_misto_echo_was_24_of_24(env):
    """Motivo da correção, medido no log original: eco de títulos/instruções nos 24 registos afetados (6 + 18)."""
    sub = set(f8_pos.affected(env["sample"], env["donors"]))
    rows = [x for x in f8_auto.annotate(env["orig"], env["cat"]) if (x["rec"]["experiment_id"], x["rec"]["condition"], x["rec"]["question_id"]) in sub]
    assert len(rows) == 24
    n_echo = sum(bool(x["checks"]["echo"]) for x in rows)
    assert n_echo == 24                                                                          # eco em 24/24: 6/6 em C2 e 18/18 em C3 com doador misto


def test_notebook_cell_8c(env):
    nb = json.loads((ROOT / "notebooks/colab_llm_rag.ipynb").read_text(encoding="utf-8"))
    src = ["".join(c["source"]) for c in nb["cells"]]
    i = next(i for i, s in enumerate(src) if "make_pos_runner" in s)
    assert "run_subset" in src[i] and "pos_correcao" in src[i] and "backend" in src[i] and src[i - 1].startswith("## 8c")
    assert i > next(i2 for i2, s in enumerate(src) if s.startswith("## 8b")) and "from src.eval.f8_runner import make_runner" in src[i - 2]
    head = subprocess.run(["git", "show", "HEAD:notebooks/colab_llm_rag.ipynb"], cwd=ROOT, capture_output=True, text=True)
    if head.returncode == 0 and "make_pos_runner" not in head.stdout:
        old = ["".join(c["source"]) for c in json.loads(head.stdout)["cells"]]
        assert [x for x in src if x in old] == old
