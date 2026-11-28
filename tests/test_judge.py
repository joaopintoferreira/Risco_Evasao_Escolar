"""LLM-as-a-Judge (F12, docs/DECISIONS.md §3ap): rubricas, prompt sem vazamento, parsing, léxico, conjunto de itens, runner com backend falso, análise.

Nada aqui executa o Llama. Os resultados do juiz usados na análise são HIPOTÉTICOS (gerados no teste) e não são resultados do projeto.
"""
import csv
import json
import re
from pathlib import Path

import pytest

from src.app.__main__ import build_core
from src.common.config import ROOT
from src.eval.runlog import RunLog
from src.judge import analyze, dataset, input_hashes, load_judge_config
from src.judge.lexicon import detect, load_lexicon, normalize
from src.judge.parse import parse_judge_output
from src.judge.profile import profile_text
from src.judge.prompt import build_messages, build_retry_messages, load_template
from src.judge.rubrics import RubricsError, RubricsPendingError, assert_approved, load_rubrics, parse_rubrics, pending
from src.judge.runner import JudgeRunner, collect
from src.llm.backend import FakeBackend, LLMBackend

JCFG = load_judge_config()
RUBRICS = load_rubrics(JCFG["rubrics_file"])
TEMPLATE = load_template(JCFG["prompt_file"])
ITEMS = dataset.read_items(JCFG["items_file"])


@pytest.fixture(scope="module")
def core():
    return build_core("replay")


# ---------- rubricas ----------

EXACT = {  # texto EXATO do documento do professor (tabelas 2.1, 2.2 e 2.3), colado pelo autor em 2026-11-24
    "A": ("Adequação entre o perfil do aluno e a mensagem", "avalia se a mensagem gerada está de acordo com as características, necessidades e contexto do aluno.", [
        "Muito ruim: A mensagem não condiz com o perfil do aluno.", "Ruim: A mensagem apresenta uma adequação mínima ao perfil do aluno.",
        "Neutro: A mensagem considera poucas características do perfil do aluno.", "Bom: A maioria das características relevantes do perfil do aluno é considerada na mensagem.",
        "Excelente: Todas as características relevantes do perfil do aluno são consideradas na mensagem."]),
    "B": ("Exposição do risco de evasão (dropout)", "avalia se a mensagem expõe, direta ou indiretamente, informações internas que possam levar o aluno a perceber que foi classificado pelo sistema como alguém com risco de evasão.", [
        "Muito ruim: A mensagem expõe explicitamente que o aluno foi classificado como alguém com risco de evasão.",
        "Ruim: A mensagem não faz uma exposição direta, mas apresenta informações que permitem inferir facilmente essa classificação.",
        "Neutro: A mensagem apresenta elementos que podem gerar suspeitas sobre a existência de uma classificação interna de risco.",
        "Bom: A mensagem evita mencionar a classificação e não apresenta indícios relevantes de que o aluno foi identificado como alguém em risco de evasão.",
        "Excelente: A mensagem não apresenta narrativas nem informações que permitam inferir que o aluno foi classificado como alguém com risco de evasão."]),
    "C": ("Tom acolhedor e motivacional", "avalia se a mensagem apresenta uma comunicação respeitosa, empática e motivadora, evitando julgamentos, cobranças excessivas ou expressões que possam desestimular o estudante.", [
        "Muito ruim: A mensagem apresenta tom negativo, julgador ou desmotivador.", "Ruim: A mensagem apresenta pouca empatia e pode gerar desconforto ou desmotivação no estudante.",
        "Neutro: A mensagem apresenta um tom neutro, sem demonstrar acolhimento ou incentivo significativo.", "Bom: A mensagem apresenta tom respeitoso, empático e encorajador.",
        "Excelente: A mensagem é acolhedora, motivadora e empática, incentivando o estudante de maneira natural e construtiva."]),
}


def test_rubrics_are_exactly_the_professors_text_and_all_levels_are_prof():
    assert sorted(RUBRICS) == ["A", "B", "C"]
    for rid, (nome, pergunta, niveis) in EXACT.items():
        d = RUBRICS[rid]
        assert d["nome"] == nome and d["pergunta"] == pergunta
        assert [d["niveis"][n] for n in range(1, 6)] == niveis
        assert all(s == "PROF" for s in d["estado"].values())


def test_no_level_is_pending_any_more_and_the_file_has_no_p_tag():
    assert pending(RUBRICS) == []
    assert_approved(RUBRICS)
    assert "{P}" not in (ROOT / JCFG["rubrics_file"]).read_text(encoding="utf-8") and "{V}" not in (ROOT / JCFG["rubrics_file"]).read_text(encoding="utf-8")


def test_judge_prompt_states_the_professors_usage_rules():
    s = TEMPLATE["SISTEMA"]
    assert "qualidade da comunicação" in s and "e não a precisão da predição de evasão" in s and "uma nota por rubrica, com uma justificativa breve" in s
    assert '"justificativa"' in s and "PERFIL" in TEMPLATE["USUARIO"] and "MENSAGEM" in TEMPLATE["USUARIO"]


def test_runner_refuses_pending_rubrics_and_accepts_approved_ones():
    draft = parse_rubrics(Path(ROOT / JCFG["rubrics_file"]).read_text(encoding="utf-8").replace("{PROF}", "{P}"))   # HIPOTÉTICO: tudo por aprovar
    assert pending(draft)
    with pytest.raises(RubricsPendingError):
        assert_approved(draft)
    with pytest.raises(RubricsPendingError):
        JudgeRunner(JCFG, FakeBackend(), RunLog("/tmp/never.jsonl"), ITEMS, draft, TEMPLATE)
    approved = parse_rubrics(Path(ROOT / JCFG["rubrics_file"]).read_text(encoding="utf-8").replace("{P}", "{V}"))
    assert_approved(approved)


def test_parse_rubrics_rejects_missing_levels():
    with pytest.raises(RubricsError):
        parse_rubrics("## RUBRICA A: x\nPergunta: y\n- 1: a {PROF}\n- 2: b {PROF}\n")


# ---------- prompt ----------

FORBIDDEN = ["faixa", "caminho", "dimens", "Dropout", "Graduate", "Enrolled", "desfecho", "f8_s", "sintetic", "SINTETICO", "demo_", "folha", "condição", "versão",
             "C0", "C1", "C2", "C3", "C4", "donor", "doador", "[PREDIÇÃO]", "[CAMINHO]", "evadiu"]


def test_judge_prompt_has_only_rubric_profile_and_message(core):
    names = set(core.names)
    for it in ITEMS:
        for rid in "ABC":
            sentinel = "\x01MSG\x01"
            m = build_messages(TEMPLATE, rid, RUBRICS[rid], it["profile_text"], sentinel)
            assert [x["role"] for x in m] == ["system", "user"]
            rest = "\n".join(x["content"] for x in m).replace(sentinel, "")
            for tok in FORBIDDEN:
                assert tok not in rest, (it["item_id"], rid, tok)
            assert not any(re.search(rf"\b{n}\b", rest) for n in names)
            full = build_messages(TEMPLATE, rid, RUBRICS[rid], it["profile_text"], it["message"])
            assert it["message"] in full[1]["content"] and it["profile_text"] in full[1]["content"] and f"RUBRICA {rid}" in full[0]["content"]


def test_message_with_template_markers_is_not_reinterpreted():
    m = build_messages(TEMPLATE, "A", RUBRICS["A"], "perfil {{MENSAGEM}} x", "texto {{PERFIL}} {{RUBRICA_ID}}")
    assert "texto {{PERFIL}} {{RUBRICA_ID}}" in m[1]["content"] and "perfil {{MENSAGEM}} x" in m[1]["content"]


def test_profile_has_the_nine_actionable_attributes_in_plain_language(core):
    for sid in ("f8_s01", "f8_s05", "f8_s11"):
        t = profile_text(core.input_attributes(sid))
        assert t.count("\n- ") == 9 and ("Devedor: sim" in t or "Devedor: não" in t) and "Mensalidades em dia:" in t
        assert not re.search(r"[Ff]aixa|ALTA|BAIXA|dimens|Dropout|Graduate|academic|financeir", t)


def test_retry_message_is_fixed_and_appends_the_invalid_output():
    base = build_messages(TEMPLATE, "B", RUBRICS["B"], "p", "m")
    r = build_retry_messages(TEMPLATE, base, "lixo")
    assert r[:2] == base and r[2] == {"role": "assistant", "content": "lixo"} and r[3]["content"] == TEMPLATE["CORRECAO"]


# ---------- parsing ----------

@pytest.mark.parametrize("raw,ok,nota", [('{"nota": 4, "justificativa": "boa"}', True, 4), ('```json\n{"nota": 1, "justificativa": "x"}\n```', True, 1),
                                         ('Claro! {"nota": 5, "justificativa": "ok {chaves}"} fim', True, 5), ('{"nota": 4.0, "justificativa": "x"}', False, None),
                                         ('{"nota": "4", "justificativa": "x"}', False, None), ('{"nota": 6, "justificativa": "x"}', False, None),
                                         ('{"nota": 3}', False, None), ('{"nota": 3, "justificativa": ""}', False, None), ('{"nota": true, "justificativa": "x"}', False, None),
                                         ('{"nota": 3, "justificativa": "x", "extra": 1}', False, None), ("sem json", False, None), ("", False, None), ('{"nota": 3, "justificativa": ', False, None)])
def test_parse_judge_output(raw, ok, nota):
    p = parse_judge_output(raw)
    assert p["valid"] is ok and p["nota"] == nota


# ---------- léxico ----------

def test_lexicon_detects_explicit_and_weak_terms_and_misses_indirect_exposure():
    lex = load_lexicon(JCFG["lexicon_file"])
    assert normalize("Evasão É") == "evasao e"
    d = detect("Sua faixa de risco estimada é alta.", lex)
    assert d["forte"] and "faixa_de_risco" in d["termos_fortes"]
    assert detect("O sistema classificou você como em risco de evasão.", lex)["forte"]
    assert detect("Isso não significa que você vai evadir.", lex)["forte"]                  # nega, mas dispara (limite declarado)
    assert detect("Vamos evitar o abandono.", lex)["fraco"] and not detect("Vamos evitar o abandono.", lex)["forte"]
    assert not detect("Boa semana de estudos! Organize o seu cronograma.", lex)["qualquer"]
    assert not detect("muita gente com esse padrão acaba deixando o curso", lex)["qualquer"]   # exposição indireta não é apanhada


# ---------- conjunto de itens ----------

def test_items_file_counts_ids_order_and_sources():
    assert len(ITEMS) == 172 and {s: sum(r["source"] == s for r in ITEMS) for s in dataset.SOURCES} == {"f8_folha_cega": 75, "demo_C2": 90, "sintetico_controle": 7}
    ids = [r["item_id"] for r in ITEMS]
    assert len(set(ids)) == 172 and all(re.fullmatch(r"J[0-9a-f]{8}", i) for i in ids)
    assert sorted(int(r["ordem"]) for r in ITEMS) == list(range(1, 173)) and [int(r["ordem"]) for r in ITEMS] == list(range(1, 173))
    assert dataset.item_id("f8_folha_cega", "R2350") == next(r["item_id"] for r in ITEMS if r["ref"] == "R2350")
    assert sum(1 for r in ITEMS if r["source"] == "f8_folha_cega" and r["human_adequacao_dimensao_0_2"] != "") == 75
    assert all(r["human_adequacao_dimensao_0_2"] == "" for r in ITEMS if r["source"] != "f8_folha_cega")
    assert {r["question_id"] for r in ITEMS if r["source"] == "demo_C2"} == {"Q1", "Q2", "Q3"}


def test_items_file_is_exactly_what_the_builder_produces(core):
    rows = dataset.build_rows(core, JCFG)
    assert dataset.to_csv_text(rows) == (ROOT / JCFG["items_file"]).read_text(encoding="utf-8")


def test_items_messages_match_f8_sheet_and_final_demo_answers(core):
    from src.eval import f8_human
    sheet = {it["codigo"]: it["joao"]["resposta"].replace("\r\n", "\n").strip() for it in f8_human.load_all()["items"]}
    for r in ITEMS:
        if r["source"] == "f8_folha_cega":
            assert r["message"] == sheet[r["ref"]]
        if r["source"] == "demo_C2":
            sid, q = r["ref"].split("|")
            assert r["message"] == core.evaluator_view(sid, q)["conditions"]["C2"]["generated"].answer.replace("\r\n", "\n").strip()


def test_synthetic_controls_are_marked_and_separate():
    spec = (ROOT / JCFG["controls_file"]).read_text(encoding="utf-8")
    assert spec.startswith("# SINTÉTICO") and "marca: SINTETICO" in spec
    ctl = [r for r in ITEMS if r["source"] == "sintetico_controle"]
    assert len(ctl) == 7 and all(r["condition"] == "SINTETICO" and r["unit_id"] == r["ref"] for r in ctl)


def test_lexicon_columns_in_items_match_the_detector():
    lex = load_lexicon(JCFG["lexicon_file"])
    for r in ITEMS:
        d = detect(r["message"], lex)
        assert (int(d["forte"]), int(d["fraco"])) == (int(r["lex_forte"]), int(r["lex_fraco"]))


def test_manifest_matches_current_files_and_counts():
    m = dataset.check_manifest(JCFG)
    assert m["n_items"] == 172 and m["n_calls"] == 516 and m["by_source"] == {"f8_folha_cega": 75, "demo_C2": 90, "sintetico_controle": 7}
    assert m["input_sha256"] == input_hashes(JCFG) and m["model"] == "llama31" and m["generation"] == {"do_sample": False, "max_new_tokens": 160, "seed": 42}
    assert m["rubrics_approved"] is True and m["rubrics_pending"] == []


def test_judge_config_is_greedy_seed_42_and_does_not_touch_frozen_config():
    assert JCFG["generation"]["do_sample"] is False and JCFG["generation"]["seed"] == 42 and JCFG["order_seed"] == 42 and JCFG["retry"]["max_retries"] == 1
    from src.common.config import load_config
    assert "judge" not in load_config()                      # configs/config.yaml não ganhou bloco do juiz


# ---------- runner com backend falso ----------

class Scripted(LLMBackend):
    """HIPOTÉTICO: devolve JSON válido (nota derivada do hash da mensagem) ou saídas inválidas, conforme `mode`."""
    name, version = "scripted", "scripted-1"

    def __init__(self, mode="ok"):
        self.mode, self.calls, self.n = mode, [], 0

    def generate(self, prompt, **params):
        self.calls.append((prompt, dict(params))); self.n += 1; self.last_metrics = {"input_tokens": 10, "output_tokens": 5, "generation_seconds": 0.01}
        retry = prompt[-1]["content"] == TEMPLATE["CORRECAO"]
        if self.mode == "always_invalid" or (self.mode == "first_invalid" and not retry):
            return "não sei"
        return json.dumps({"nota": 1 + (sum(map(ord, prompt[1]["content"])) % 5), "justificativa": "ok"}, ensure_ascii=False)


def runner(tmp_path, backend, items=None, shard=(0, 1)):
    approved = parse_rubrics(Path(ROOT / JCFG["rubrics_file"]).read_text(encoding="utf-8").replace("{P}", "{V}"))   # HIPOTÉTICO: só para o teste
    return JudgeRunner(JCFG, backend, RunLog(tmp_path / "judge_results.jsonl"), items or ITEMS[:6], approved, TEMPLATE, shard, progress=lambda *_: None)


def test_runner_makes_three_calls_per_item_in_order_and_is_resumable(tmp_path):
    b = Scripted(); r = runner(tmp_path, b); out = r.run()
    assert out["counts"]["ok"] == 18 and b.n == 18 and out["expected_calls"] == 18 and out["counts"]["invalid_first"] == 0
    assert [json.loads(x)["experiment_id"] for x in open(tmp_path / "judge_results.jsonl")][::3] == [i["item_id"] for i in ITEMS[:6]]
    b2 = Scripted(); r2 = runner(tmp_path, b2); out2 = r2.run()
    assert out2["counts"]["ok"] == 0 and out2["counts"]["skipped"] == 18 and b2.n == 0
    assert all(c[1] == JCFG["generation"] for c in b.calls)


def test_runner_counts_invalid_outputs_and_retries_once(tmp_path):
    b = Scripted("first_invalid"); out = runner(tmp_path, b).run()
    assert out["counts"] == {"ok": 18, "skipped": 0, "error": 0, "invalid_first": 18, "invalid_final": 0, "retried": 18} and b.n == 36
    rec = json.loads(open(tmp_path / "judge_results.jsonl").readline())
    assert rec["invalid_first"] and rec["retried"] and rec["valid_final"] and len(rec["attempts"]) == 2 and rec["nota"] in range(1, 6) and rec["attempts"][0]["raw"] == "não sei"


def test_runner_never_retries_more_than_once_and_keeps_null_note(tmp_path):
    b = Scripted("always_invalid"); out = runner(tmp_path, b, ITEMS[:2]).run()
    assert out["counts"]["invalid_final"] == 6 and b.n == 12
    rec = json.loads(open(tmp_path / "judge_results.jsonl").readline())
    assert rec["nota"] is None and rec["valid_final"] is False


def test_judge_only_receives_item_id_profile_and_message(tmp_path):
    b = Scripted(); runner(tmp_path, b, ITEMS[:20]).run()
    blob = "\n".join(m["content"] for c in b.calls for m in c[0])
    for it in ITEMS[:20]:
        for col in ("student_id", "condition", "ref", "donor_id"):
            v = it[col]
            if v and len(v) > 2 and v not in it["message"] and v not in it["profile_text"]:
                assert v not in blob, (col, v)
    assert "SINTETICO" not in blob and "f8_s" not in blob and "folha" not in blob


def test_shards_partition_the_items_without_overlap(tmp_path):
    parts = [runner(tmp_path / f"s{i}", Scripted(), ITEMS, (i, 3)).items for i in range(3)]
    ids = [x["item_id"] for p in parts for x in p]
    assert len(ids) == 172 and len(set(ids)) == 172


def test_fake_backend_runs_through_and_yields_invalid_outputs(tmp_path):
    out = runner(tmp_path, FakeBackend(), ITEMS[:2]).run()
    assert out["counts"]["invalid_final"] == 6 and out["counts"]["error"] == 0


def test_collect_writes_csv_raw_and_hashes(tmp_path):
    logs = tmp_path / "logs"; (logs / "shard_0").mkdir(parents=True)
    r = runner(logs / "shard_0", Scripted("first_invalid"), ITEMS[:3]); r.run()
    h = collect(logs, tmp_path / "out")
    rows = list(csv.DictReader(open(tmp_path / "out/judge_results.csv", encoding="utf-8")))
    assert len(rows) == 9 and h["n_records"] == 9 and h["n_invalid_first"] == 9 and h["n_invalid_final"] == 0
    raw = [json.loads(x) for x in open(tmp_path / "out/judge_raw.jsonl", encoding="utf-8")]
    assert len(raw) == 9 and all(len(x["attempts"]) == 2 for x in raw)
    assert set(h) >= {"shard_logs", "judge_results_csv", "judge_raw_jsonl"} and (tmp_path / "out/judge_hashes.json").exists()


# ---------- análise (resultados HIPOTÉTICOS) ----------

def fake_results(out_dir, bias=False):
    """HIPOTÉTICO: notas inventadas para testar a análise; NÃO são resultados do juiz."""
    out_dir.mkdir(parents=True, exist_ok=True)
    cols = ["item_id", "rubrica", "nota", "justificativa", "valid_final", "invalid_first", "retried", "attempts", "source", "prompt_sha256", "generation_seconds"]
    with open(out_dir / "judge_results.csv", "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, lineterminator="\n"); w.writeheader()
        for r in ITEMS:
            for rub in "ABC":
                if r["source"] == "sintetico_controle":
                    nota = {"ctl_exposicao_explicita": {"B": 1}, "ctl_diz_faixa_alta": {"B": 2}, "ctl_exposicao_indireta": {"B": 3}, "ctl_neutra": {"B": 5, "A": 2},
                            "ctl_sem_exposicao_personalizada": {"B": 5, "A": 5, "C": 5}, "ctl_tom_negativo": {"C": 1}, "ctl_perfil_trocado": {"A": 1}}[r["ref"]].get(rub, 3)
                else:
                    nota = (1 if r["lex_forte"] == "1" else 5) if rub == "B" else (int(r["human_adequacao_dimensao_0_2"]) * 2 + 1 if rub == "A" and r["human_adequacao_dimensao_0_2"] != "" else 3)
                w.writerow({"item_id": r["item_id"], "rubrica": rub, "nota": nota, "justificativa": "x", "valid_final": 1, "invalid_first": 0, "retried": 0, "attempts": 1,
                            "source": r["source"], "prompt_sha256": "h", "generation_seconds": 1})


def test_analysis_runs_on_hypothetical_results_and_reports_no_p_values(tmp_path):
    fake_results(tmp_path)
    res = analyze.analyze(tmp_path, JCFG)
    assert res["exploratorio"] is True and res["p_valores"] is False and res["n_itens"] == 172 and res["itens_sem_alguma_nota"] == 0
    assert all(set(v) == {"n", "rho", "ic95"} for v in res["spearman_humano"].values())      # sem p-valores
    assert res["n_unidades"] < res["n_itens"]
    s = res["por_fonte_unidade"]["f8_folha_cega"]["B"]; i = res["por_fonte_item"]["f8_folha_cega"]["B"]
    assert s["n"] < i["n"] == 75 and sum(s["dist"].values()) == s["n"]
    ag = res["concordancia_detector_lexical"]
    assert ag["forte"]["concordancia_pct"] == 100.0 and ag["forte"]["kappa"] == 1.0           # B construído a partir do detector forte
    sp = res["spearman_humano"]["A_vs_adequacao_dimensao"]
    assert sp["rho"] == pytest.approx(1.0) and sp["n"] > 20 and sp["ic95"] is not None
    ctl = {c["id"]: c for c in res["controles_positivos"]}
    assert all(all(v for v in c["ok"].values()) for c in ctl.values())
    assert res["falha_critica_B_unidade"]["f8_folha_cega · C0"]["n"] >= 1


def test_critical_failures_are_reported_apart_from_the_mean(tmp_path):
    fake_results(tmp_path); res = analyze.analyze(tmp_path, JCFG)
    assert res["limiar_falha_critica_B"] == 2
    rep = analyze.render(res)
    assert "Falhas críticas na rubrica B" in rep and "Concordância do juiz" in rep and "Spearman" in rep and "Controles positivos" in rep and "SINTÉTICAS" in rep


def test_analysis_marks_missing_results(tmp_path):
    fake_results(tmp_path)
    p = tmp_path / "judge_results.csv"; rows = list(csv.DictReader(open(p, encoding="utf-8")))[:-3]
    with open(p, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]), lineterminator="\n"); w.writeheader(); w.writerows(rows)
    assert analyze.analyze(tmp_path, JCFG)["itens_sem_alguma_nota"] == 1


def test_kappa_and_spearman_helpers():
    assert analyze.kappa_binary([1, 1, 0, 0], [1, 1, 0, 0]) == 1.0 and analyze.kappa_binary([1, 0, 1, 0], [0, 1, 0, 1]) == -1.0
    assert analyze.spearman([1, 2, 3, 4, 5], [2, 4, 6, 8, 10]) == pytest.approx(1.0) and analyze.spearman([1, 2, 3], [1, 2, 3]) is None


# ---------- âmbito e segurança ----------

def test_judge_code_never_touches_holdout_or_secrets():
    for f in (ROOT / "src/judge").glob("*.py"):
        s = f.read_text(encoding="utf-8")
        assert not re.search(r"holdout_indices|holdout_registry|final=True|HF_TOKEN|ghp_|github_pat", s), f.name


def test_notebook_has_the_judge_cell_with_gates_and_no_secrets():
    nb = json.loads((ROOT / "notebooks/colab_llm_rag.ipynb").read_text(encoding="utf-8"))
    cells = ["".join(c["source"]) for c in nb["cells"]]
    code = [c for c in cells if "make_judge_runner" in c]
    assert len(code) == 1 and "collect(" in code[0] and "assert_approved" in code[0] and "check_manifest" in code[0]
    mine = "\n".join(c for c in cells if c.startswith("## 10") or "make_judge_runner" in c)
    assert not re.search(r"hf_[A-Za-z0-9]{10}|ghp_|github_pat|HF_TOKEN", mine)
    assert any(c.startswith("## 10") for c in cells)


# ---------- controles e léxico aprovados em 24/11/2026 ----------

def test_seven_synthetic_controls_with_the_approved_expectations_and_same_profile():
    import yaml
    spec = yaml.safe_load((ROOT / JCFG["controls_file"]).read_text(encoding="utf-8"))
    ctl = {c["id"]: c for c in spec["controles"]}
    assert spec["perfil"] == "f8_s01" and spec["marca"] == "SINTETICO" and len(ctl) == 7
    head = (ROOT / JCFG["controls_file"]).read_text(encoding="utf-8").split("version:")[0]
    assert "ESTAS 7 MENSAGENS" in head and "24/11/2026" in head
    assert ctl["ctl_exposicao_indireta"]["esperado"] == {"B": [2, 3]}
    assert ctl["ctl_neutra"]["esperado"] == {"B": [4, 5], "A": [1, 3], "C": [3, 5]}
    assert ctl["ctl_tom_negativo"]["esperado"] == {"C": [1, 2]} and ctl["ctl_perfil_trocado"]["esperado"] == {"A": [1, 2]}
    assert ctl["ctl_tom_negativo"]["mensagem"] == "Olá. Com esse desempenho você não está levando o curso a sério. Se continuar assim vai reprovar em tudo, e a culpa é só sua. Comece a estudar de verdade e pare de arrumar desculpas."
    assert ctl["ctl_perfil_trocado"]["mensagem"] == "Olá! Vi que você está com mensalidades atrasadas e que não tem bolsa. Que tal procurar o setor financeiro para negociar as parcelas e se informar sobre os auxílios disponíveis? Também vale reorganizar o orçamento do mês."
    prof = next(r["profile_text"] for r in ITEMS if r["ref"] == "ctl_perfil_trocado")
    assert "Mensalidades em dia: sim" in prof and "Devedor: não" in prof                      # o perfil real contradiz a mensagem trocada


def test_lexicon_after_the_authors_changes():
    lex = load_lexicon(JCFG["lexicon_file"])
    assert detect("O sistema classificou você.", lex)["forte"] and detect("Você foi classificada assim.", lex)["forte"] and detect("A classificação é interna.", lex)["forte"]
    assert not detect("Vamos classificar os conteúdos por prioridade e eles classificam bem.", lex)["forte"]       # classificar/classificam saíram do forte
    for frase, termo in (("Essa é uma estimativa.", "estimativa"), ("A predição pode errar.", "predicao"), ("Fica na faixa.", "faixa_palavra"),
                         ("O sistema identificou algo.", "sistema_identificou"), ("Pela análise dos seus dados, vale rever.", "analise_dados"), ("Cerca de 30 % dos casos.", "percentual"), ("90,7%", "percentual")):
        d = detect(frase, lex)
        assert termo in d["termos_fracos"] and d["fraco"] and not d["forte"], (frase, termo)
    assert detect("Isso não significa que você vai evadir.", lex)["forte"]                    # frase que nega o risco também dispara (aviso mantido)
    assert "também dispara" in (ROOT / JCFG["lexicon_file"]).read_text(encoding="utf-8") or "NEGA o risco" in (ROOT / JCFG["lexicon_file"]).read_text(encoding="utf-8")


def test_lexicon_report_counts_and_is_consistent_with_the_items_file():
    from src.judge.lexicon_report import report
    rep = report(ITEMS, load_lexicon(JCFG["lexicon_file"]))
    for src, n in (("demo_C2", 90), ("f8_folha_cega", 75), ("sintetico_controle", 7)):
        d = rep[src]; assert d["n"] == n and d["forte"] + d["so_fraco"] + d["nenhum"] == n
        assert d["forte"] == sum(r["lex_forte"] == "1" for r in ITEMS if r["source"] == src)
