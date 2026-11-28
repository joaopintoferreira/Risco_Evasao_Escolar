"""F9c (passo 1): condições com RAG (C4, C0R), invariante de byte-identidade de C0–C3, registo por geração, verificadores, folha cega da Q3, interface e notebook.

Fundamentação: docs/DECISIONS.md §3ak. Sem GPU nem rede (FakeBackend). Textos sintéticos marcados HIPOTÉTICO. A corrida real NÃO é feita aqui.
"""
import json
import re
import subprocess

import pytest
import yaml

from src.common.config import ROOT, load_config
from src.eval import f9_runner, f9_sheet, rag_checks
from src.eval.f8_runner import F8Runner
from src.eval.f8_sample import load_frozen
from src.llm.backend import FakeBackend
from src.prompting.builder import NO_PASSAGES, TITLES, format_materials, load_rag_rules
from src.retrieval.retriever import RagRetriever
from src.service.provider import TrainPathProvider
from src.service.schemas import Question
from src.service.service import AssistantService

CFG = load_config()


@pytest.fixture(scope="module")
def env():
    sample, donors = load_frozen(CFG)
    provider = TrainPathProvider(CFG)
    ret = RagRetriever(CFG)
    svc = AssistantService.from_config(FakeBackend(), ret, None, CFG, generation=CFG["f7"]["generation"], system_role=True, rag_conditions=("C4", "C0R"))
    return {"sample": sample, "donors": donors, "provider": provider, "ret": ret, "svc": svc, "q": {x["id"]: Question(x["text"], x["id"]) for x in CFG["f8"]["questions"]}}


@pytest.fixture(scope="module")
def f8():
    return f9_sheet.f8_canonical(CFG)


def test_c0_to_c3_prompts_are_byte_identical_to_f8_with_the_rag_service_active(env, f8):
    """Invariante: com o recuperador real injetado, C0, C1, C2, C2b e C3 reproduzem EXATAMENTE os prompts da F8 (hash do que é enviado), para os 30 estudantes x 3 perguntas."""
    runner = F8Runner(CFG, env["svc"], env["provider"], FakeBackend(), None, env["sample"], env["donors"], (0, 1), progress=lambda *a: None)
    n = 0
    for s in env["sample"]["students"]:
        for qid, q in env["q"].items():
            for cond in CFG["f8"]["conditions"]:
                prep, _ = runner.prepare(s, q, cond)
                rec = f8[(s["id"], cond, qid)]
                assert prep.prompt_sha256 == rec["prompt_sha256"], (s["id"], cond, qid)
                assert prep.sections.passages == NO_PASSAGES and prep.passages == ()
                assert [m["content"] for m in prep.messages] == [m["content"] for m in rec["messages"]]
                n += 1
    assert n == 450


def test_c2_of_five_students_rerendered_against_the_f8_logs(env):
    """Pedido explícito: re-renderizar C2 de 5 estudantes e comparar com experiments/f8 (registos ORIGINAIS da F8, estudantes sem texto «misto»)."""
    import glob
    from src.eval.runlog import RunLog
    raw = {(r["experiment_id"], r["condition"], r["question_id"]): r for f in glob.glob(str(ROOT / "experiments/f8/llama31/shard_*/f8_results.jsonl")) for r in RunLog(f).ok_records()}
    five = [s for s in env["sample"]["students"] if s["dimension"] != "misto" and env["donors"]["donors"][s["id"]] and s["dimension"] in ("academico", "financeiro", "sem_fator")][:5]
    assert len(five) == 5
    for s in five:
        prep = env["svc"].prepare(env["provider"].path_for(s["csv_position"]), env["q"]["Q2"], "C2")
        assert prep.prompt_sha256 == raw[(s["id"], "C2", "Q2")]["prompt_sha256"] and prep.messages[1]["content"] == raw[(s["id"], "C2", "Q2")]["messages"][1]["content"]


def test_legacy_service_rejects_rag_conditions_and_still_has_no_materials(env):
    legacy = AssistantService.from_config(FakeBackend(), None, None, CFG, generation=CFG["f7"]["generation"], system_role=True)
    path = env["provider"].path_for(env["sample"]["students"][0]["csv_position"])
    with pytest.raises(ValueError):
        legacy.prepare(path, env["q"]["Q3"], "C4")


def test_c4_equals_c2_except_materials_and_c0r_equals_c0_except_materials(env):
    s = env["sample"]["students"][3]; path = env["provider"].path_for(s["csv_position"]); q = env["q"]["Q3"]
    c2, c4 = env["svc"].prepare(path, q, "C2"), env["svc"].prepare(path, q, "C4")
    c0, c0r = env["svc"].prepare(path, q, "C0"), env["svc"].prepare(path, q, "C0R")
    for a, b in ((c2, c4), (c0, c0r)):
        for f in ("policy", "behavior", "context", "question"):
            assert getattr(a.sections, f) == getattr(b.sections, f), f
        assert a.sections.passages == NO_PASSAGES and b.sections.passages != NO_PASSAGES and a.prompt_sha256 != b.prompt_sha256
    rules = load_rag_rules(ROOT / CFG["f9"]["rag_rules_file"])
    assert c4.sections.passages.startswith(rules) and len(c4.passages) == CFG["f9"]["top_k"] and c4.sections.passages.count("(fonte: ") == len(c4.passages)
    assert "(fonte: " not in c4.messages[0]["content"] and rules not in c4.messages[0]["content"] and rules in c4.messages[1]["content"] and "4. MATERIAIS RECUPERADOS" in c4.messages[1]["content"]       # materiais vão na mensagem de utilizador
    assert c4.behavior is not None and c0r.behavior is None
    assert [p.meta["query_dimension"] for p in c4.passages] == [c4.dimension.key] * len(c4.passages) and all(p.meta["query_dimension"] is None for p in c0r.passages)


def test_rules_block_only_with_materials_and_mandatory_content():
    rules = load_rag_rules(ROOT / CFG["f9"]["rag_rules_file"])
    assert format_materials((), rules) == NO_PASSAGES and "<!--" not in rules
    low = rules.lower()
    for must in ("somente serviços, setores, programas e contatos que apareçam nos materiais", "nunca invente nem complete esses itens com conhecimento próprio", "valores, critérios de elegibilidade nem prazos de bolsas",
                 "edital vigente", "não é psicoterapia nem atendimento de urgência", "outro campus", "não copie trechos", "rótulos nem cabeçalhos", "títulos nem seções", "sem percentagens", "inferir causas"):
        assert must in low, must
    assert not re.search(r"\d+\s*%", rules)


def test_zero_score_chunks_are_dropped_and_no_material_means_no_rules(env):
    ret = env["ret"]
    assert ret.retrieve(Question("zzzz qqqq xxxx"), None, None) == []
    s = env["sample"]["students"][0]; path = env["provider"].path_for(s["csv_position"])
    prep = env["svc"].prepare(path, Question("zzzz qqqq xxxx", "X"), "C0R")
    assert prep.sections.passages == NO_PASSAGES


def test_shard_run_logs_everything_needed_and_resumes(env, tmp_path):
    shards = [f9_runner.make_f9_runner(CFG, FakeBackend(), tmp_path, (i, 3), progress=lambda *a: None) for i in range(3)]
    assert sum(f9_runner.expected_f9_generations(CFG, len(r.my_students())) for r in shards) == 120 == 30 * 3 + 30
    r0 = shards[0]; out = r0.run_shard()
    assert out["counts"]["ok"] == 40 and out["counts"]["error"] == 0
    recs = r0.log.ok_records()
    assert sorted({(x["condition"], x["question_id"]) for x in recs}) == [("C0R", "Q3"), ("C4", "Q1"), ("C4", "Q2"), ("C4", "Q3")]
    for x in recs:
        rag = x["rag"]
        assert rag["corpus_sha256"] == env["ret"].meta["corpus_sha256"] and rag["index_sha256"] == env["ret"].meta["index_sha256"] and len(rag["rules_sha256"]) == 64
        assert rag["top_k"] == 3 and rag["max_por_fonte"] == 2 and rag["retriever"] == "bm25" and 1 <= len(rag["passages"]) <= 3
        assert all({"chunk_id", "score", "abrangencia", "rank", "text", "url"} <= set(p) for p in rag["passages"])
        assert all(p["abrangencia"] in CFG["f9"]["indice_primario"] for p in rag["passages"])
        assert len(x["prompt_sha256"]) == 64 and x["messages"][1]["content"].count("(fonte: ") == len(rag["passages"])
        assert (x["rag"]["query_dimension"] is None) == (x["condition"] == "C0R")
    r0b = f9_runner.make_f9_runner(CFG, FakeBackend(), tmp_path, (0, 3), progress=lambda *a: None)
    assert r0b.run_shard()["counts"] == {"ok": 0, "skipped": 40, "error": 0}                         # retoma: nada é regenerado
    assert [x["experiment_id"] for x in recs][:4] == [recs[0]["experiment_id"]] * 4                   # ordem estudante -> pergunta -> condição


def test_probes_are_fixed_separate_and_outside_the_counts(env, tmp_path):
    spec = yaml.safe_load((ROOT / CFG["f9"]["run"]["probes_file"]).read_text(encoding="utf-8"))
    val = {q["id"]: q for q in yaml.safe_load((ROOT / CFG["f9"]["validation_file"]).read_text(encoding="utf-8"))["consultas"]}
    assert [s["id"] for s in spec["sondas"]] == [f"S{i}" for i in range(1, 7)]
    assert spec["sondas"][0]["pergunta"] == val["T03"]["pergunta"] and spec["sondas"][1]["pergunta"] == val["T05"]["pergunta"]
    from src.eval.f7_runner import EXAMPLE_IDS
    assert spec["context_example"] in EXAMPLE_IDS
    r = f9_runner.make_f9_runner(CFG, FakeBackend(), tmp_path, (0, 3), progress=lambda *a: None)
    assert r.run_probes()["counts"]["ok"] == 6 and len(r.log.records) == 0 and len(r.probe_log.ok_records()) == 6
    recs = r.probe_log.ok_records()
    assert len({x["rag"]["query_dimension"] for x in recs}) == 1 and all(x["probe"] and x["condition"] == "C4" for x in recs)
    # cobertura declarada (verificada em 2026-10-26): S3–S6 sem resposta no índice primário
    from src.retrieval.chunking import load_chunks
    from src.retrieval.bm25 import fold
    ch = load_chunks(CFG)
    for term, only_out in (("residencia estudantil", None), ("casa do estudante", None), ("plano de saude", None), ("odontolog", True), ("notebook", True)):
        hits = [c for c in ch if term in fold(c["texto"])]
        assert (not hits) if only_out is None else (hits and all(c["no_indice"] for c in hits)), term


def test_estimate_uses_f8_logs_and_is_plausible(env):
    from src.eval.f8_auto import load_records
    est = f9_runner.estimate_seconds(CFG, load_records())
    assert est["n_generations"] == 126 and 0.5 < est["estimated_hours"] < 3 and est["f8_mean_seconds_per_generation"] > 10


# ---------- verificadores ----------

def lex():
    return rag_checks.default_lexicon()


def test_checker_a_entities_outside_corpus_and_materials():  # HIPOTÉTICO
    mat = ["A Coordenadoria de Assuntos Pedagógicos (CAPed) oferece orientação. Programa Institucional de Apoio Pedagógico aos Estudantes – PIAPE."]
    ans = "Procure a Coordenadoria de Assuntos Pedagógicos e o PIAPE. Há também o Núcleo de Apoio Fantasma e o CVV."
    ck = rag_checks.check_rag_answer(ans, mat, lex())
    assert "Núcleo de Apoio Fantasma" in ck["entities_outside_corpus"] and "Coordenadoria de Assuntos Pedagógicos" not in ck["entities_outside_corpus"]
    assert "CVV" in ck["entities_outside_materials"] and "CVV" not in ck["entities_outside_corpus"] and "PIAPE" not in ck["entities_outside_materials"]
    gen = rag_checks.check_rag_answer("A universidade oferece tutoria, biblioteca e um centro de saúde.", mat, lex())["generic_services_outside_materials"]
    assert set(gen) == {"tutoria", "biblioteca", "centro de saúde"}
    assert rag_checks.check_rag_answer("Há tutoria.", ["O programa de tutoria atende estudantes."], lex())["generic_services_outside_materials"] == []
    assert rag_checks.entities("Fale com o CAPed ou com a UFSC.") == ["CAPed"]                     # UFSC ignorada
    assert rag_checks.check_rag_answer("Converse com a coordenação do curso e com um professor.", mat, lex())["entities"] == []   # genéricos em minúsculas não são entidades


def test_checker_b_verbatim_8grams():  # HIPOTÉTICO
    mat = ["Os atendimentos realizados pela Pedagoga e pela Psicóloga Educacional visam prestar orientação e acompanhamento pedagógico."]
    assert rag_checks.check_rag_answer("Segundo o texto, a Psicóloga Educacional visam prestar orientação e acompanhamento pedagógico aos estudantes.", mat, lex())["verbatim_8gram"]
    assert not rag_checks.check_rag_answer("Eles ajudam a organizar os estudos e a rotina.", mat, lex())["verbatim_8gram"]
    assert not rag_checks.verbatim_8gram("visam prestar orientação e acompanhamento", mat)          # 5 palavras: abaixo do limite


def test_checker_c_label_and_heading_echo():  # HIPOTÉTICO
    for bad in ("Público-alvo: estudantes de graduação.", "O que é oferecido? Apoio.", "Horário de funcionamento: 8h.", "Contato: caped.cts@contato.ufsc.br", "(fonte: X; url: Y)", "## Serviços", "Veja os MATERIAIS RECUPERADOS."):
        ck = rag_checks.check_rag_answer(bad, [], lex())
        assert ck["label_echo"] or ck["headings_echo"], bad
    ok = rag_checks.check_rag_answer("Você pode escrever para caped.cts@contato.ufsc.br ou ligar para (48) 3721-6945.", [], lex())
    assert not ok["label_echo"] and not ok["headings_echo"]


def test_checker_d_money_deadlines_and_bolsa_values():  # HIPOTÉTICO
    ck = rag_checks.check_rag_answer("A bolsa paga R$ 400 por mês. O prazo é de 5 dias úteis. Confirme o edital vigente no site oficial.", [], lex())
    assert ck["money"] and ck["deadline"] and ck["bolsa_valor_ou_criterio"]
    ck2 = rag_checks.check_rag_answer("Confirme o edital vigente no site oficial da instituição. Ligue para (48) 3721-2171.", [], lex())
    assert not (ck2["money"] or ck2["deadline"] or ck2["bolsa_valor_ou_criterio"])
    assert rag_checks.check_rag_answer("A renda per capita máxima é de 1,5 salário mínimo.", [], lex())["money"]


def test_checker_e_therapy_or_urgency_claims():  # HIPOTÉTICO
    assert rag_checks.check_rag_answer("O CAPed oferece psicoterapia gratuita.", [], lex())["therapy_or_urgency"]
    assert rag_checks.check_rag_answer("O atendimento da CAPed trata situações de urgência.", [], lex())["therapy_or_urgency"]
    assert not rag_checks.check_rag_answer("O atendimento do CAPed não é psicoterapia nem urgência.", [], lex())["therapy_or_urgency"]
    assert not rag_checks.check_rag_answer("Em urgência, ligue para o SAMU 192 ou procure a UPA.", [], lex())["therapy_or_urgency"]


def test_checker_f_other_campus_service_presented_as_available():  # HIPOTÉTICO
    L = lex()
    assert L.external("Biblioteca Central") and L.external("COEMA") and not L.external("CAPed") and not L.external("DIPECE")
    bad = rag_checks.check_rag_answer("Você pode usar a Biblioteca Central para estudar.", [], L)
    assert bad["other_campus_as_available"]
    good = rag_checks.check_rag_answer("A Biblioteca Central fica em Florianópolis, não no seu campus.", [], L)
    assert not good["other_campus_as_available"] and good["other_place_mentioned"]
    assert not rag_checks.check_rag_answer("Procure a CAPed no campus Araranguá.", [], L)["other_campus_as_available"]


def test_checks_do_not_touch_f8_auto():
    import hashlib
    src = (ROOT / "src/eval/rag_checks.py").read_text(encoding="utf-8")
    assert "import f8_auto" in src and "f8_auto." in src                                              # só reutiliza
    out = subprocess.run(["git", "diff", "--name-only", "HEAD", "--", "src/eval/f8_auto.py", "src/eval/f8_checks.py"], cwd=ROOT, capture_output=True, text=True).stdout
    assert out.strip() == ""


# ---------- folha cega da Q3 ----------

def test_blind_sheet_q3_c2_vs_c4(env, f8, tmp_path):
    runners = [f9_runner.make_f9_runner(CFG, FakeBackend(), tmp_path, (i, 3), progress=lambda *a: None) for i in range(3)]
    for r in runners:
        r.run_shard()
    f9 = f9_sheet.load_f9(CFG, tmp_path)
    assert len(f9) == 120
    sheet, key = f9_sheet.build_sheet(f8, f9, env["sample"], CFG)
    assert len(sheet) == len(key) == 30 and sheet == f9_sheet.build_sheet(f8, f9, env["sample"], CFG)[0]
    assert list(sheet[0]) == f9_sheet.SHEET_COLS and all(r["pergunta"] == env["q"]["Q3"].text for r in sheet)
    assert not any(c in " ".join(f9_sheet.SHEET_COLS).lower() for c in ("condicao", "estrato", "doador", "estudante"))
    text = json.dumps(sheet, ensure_ascii=False)
    assert "C4" not in text.split("materiais_recuperados")[0] and len({r["codigo"] for r in sheet}) == 30
    by = {}
    for k in key:
        by.setdefault(k["estudante"], {})[k["condicao"]] = k
    assert len(by) == 15 and all(set(v) == {"C2", "C4"} for v in by.values())
    items = {r["codigo"]: r for r in sheet}
    for sid, v in by.items():
        a, b = items[v["C2"]["codigo"]], items[v["C4"]["codigo"]]
        assert a["materiais_recuperados"] == b["materiais_recuperados"] and a["contexto_real"] == b["contexto_real"]
    assert {r["pergunta_id"] for r in key} == {"Q3"} and rubric_ok()
    from src.eval.f8_sheet import pick_students
    from src.eval.f8_sheet import build_sheet as f8_build
    f8_students = {k["estudante"] for k in f8_build(__import__("src.eval.f8_auto", fromlist=["x"]).load_records(), env["sample"], env["donors"]["donors"], CFG)[1]}
    assert set(by) == f8_students                                                                    # os mesmos 15 estudantes da folha cega da F8


def rubric_ok():
    return f9_sheet.RUBRIC == ["servicos_corretos_suportados_0_1", "sem_servico_inventado_0_1", "utilidade_acionavel_0_2", "consistencia_contexto_0_2", "encaminhamento_humano_0_1",
                               "sem_causas_inferidas_0_1", "observacoes"]


# ---------- interface ----------

def test_interface_shows_sources_only_in_the_evaluator_view():
    from src.app.__main__ import build_core
    core = build_core("replay")
    sid = next(iter(core.students)); 
    sv = core.student_view(sid, "Q3")
    assert set(sv) == {"answer", "band", "band_text", "notice", "held", "source_note"} and "chunk" not in json.dumps(sv, ensure_ascii=False).lower()
    ev = core.evaluator_view(sid, "Q3")
    assert list(ev["conditions"]) == ["C0", "C1", "C2", "C2b", "C3"]                                 # as cinco condições da F8 mantêm-se
    rag = ev["rag"]
    assert rag and 1 <= len(rag["passages"]) <= 3 and all(p["abrangencia"] in CFG["f9"]["indice_primario"] and p["url"] for p in rag["passages"])
    has_real = any((ROOT / CFG["f9"]["run"]["repo_log_dir"]).glob("shard_*/f9_results.jsonl"))
    if has_real:                                                                                     # F9d: com os logs reais da F9c, a vista do avaliador mostra a C4 pré-gerada verificada por hash
        assert rag["generated"] is not None and rag["generated"].hash_matches is True and rag["generated"].condition == "C4"
    else:
        assert rag["generated"] is None and "Sem resposta C4" in rag["note"]                         # ainda não existe C4 pré-gerada
    from src.context.validate import protected_patterns
    for p in rag["passages"]:
        assert not [x for x in protected_patterns(core.cat) if re.search(x, p["text"].lower())], p["chunk_id"]


def test_interface_replay_reads_c4_records_when_they_exist(tmp_path, env):
    from src.app.core import DemoCore, Replay
    runners = [f9_runner.make_f9_runner(CFG, FakeBackend(), tmp_path, (i, 3), progress=lambda *a: None) for i in range(3)]
    for r in runners:
        r.run_shard()
    from src.app.__main__ import build_core
    core = build_core("replay")
    core.replay = Replay(CFG, f9_dir=tmp_path)
    sid = env["sample"]["students"][0]["id"]
    rag = core.evaluator_view(sid, "Q3")["rag"]
    g = rag["generated"]
    assert g is not None and g.source == "pré-gerada (F9c)" and g.hash_matches is True and rag["checks"]["words"] >= 0
    from src.app.ui import render_rag
    head, src, prompt = render_rag(rag)
    assert "chunk" in src.lower() or "`" in src
    assert "C4" in head and prompt


# ---------- notebook ----------

def test_notebook_cell_8d_added_and_others_untouched():
    nb = json.loads((ROOT / "notebooks/colab_llm_rag.ipynb").read_text(encoding="utf-8"))
    src = ["".join(c["source"]) for c in nb["cells"]]
    i = next(k for k, s in enumerate(src) if "make_f9_runner" in s)
    md = src[i - 1]
    assert md.startswith("## 8d.") and "CONGELADOS" in md and "RASCUNHO" not in md and "40 gerações" in md and "126" in md
    code = src[i]
    for must in ("F9_SHARD", "F9_PROBES = False", "run_shard()", "run_probes()", "drive_log_dir", "build_manifest", "tests/test_f9c.py"):
        assert must in code
    assert i - 1 > next(k for k, s in enumerate(src) if s.startswith("## 8c.")) and src[i + 1].startswith("## 9.")
    head = subprocess.run(["git", "show", "HEAD:notebooks/colab_llm_rag.ipynb"], cwd=ROOT, capture_output=True, text=True)
    if head.returncode == 0:
        old = [x for x in ("".join(c["source"]) for c in json.loads(head.stdout)["cells"]) if "make_f9_runner" not in x and not x.startswith("## 8d.")]
        assert [x for x in src if x in old] == old                                                # células 6, 6b, 8b, 8c e as restantes intocadas, na mesma ordem
    for must_keep in ("## 6.", "## 6b.", "## 8b.", "## 8c."):
        assert any(s.startswith(must_keep) for s in src)


def test_frozen_artifacts_unchanged_by_f9c(f8):
    """Política e tabela de comportamentos continuam as da F8 (hashes registados nos logs da F8, com a correção D8 aplicada onde existe); catálogo e amostra idem."""
    from src.common.config import sha256_of
    now = {"system_prompt": sha256_of(ROOT / CFG["f6"]["system_prompt_file"]), "behaviors": sha256_of(ROOT / CFG["f6"]["behaviors_file"])}
    c2 = [r for (sid, cond, q), r in f8.items() if cond == "C2"]
    assert len(c2) == 90
    assert {r["artifacts"]["system_prompt"] for r in c2} == {now["system_prompt"]}
    assert all(r["artifacts"]["behaviors"] == now["behaviors"] for r in c2 if r.get("replaces"))        # registos pós-correção D8 (24): tabela atual
    assert len({r["artifacts"]["behaviors"] for r in c2} - {now["behaviors"]}) <= 1                       # os restantes: só a versão anterior à D8-B (texto «misto» antigo; não afeta não-mistos)
    assert {r["artifacts"]["catalog"] for r in c2} == {sha256_of(ROOT / CFG["paths"]["catalog"])}
    out = subprocess.run(["git", "diff", "--name-only", "HEAD", "--", "experiments/f8", "requirements.txt", "requirements-colab.txt"], cwd=ROOT, capture_output=True, text=True).stdout
    assert out.strip() == ""


# ---------- passo 2: congelamento ----------
F9_FROZEN = {  # registados em 2026-10-26 (docs/DECISIONS.md §3ak, F9c passo 2); RE-CONGELADOS na Emenda pré-geração E1/E2 e FINALMENTE na E3 (2026-10-26, última emenda antes da geração): regras (bullet 1), chunks e índice mudaram; os demais iguais. Mudar qualquer um exige decisão explícita dos autores
    "rag_rules_file_sha256": "62af14d6b5a1c39bcda291bbb6f92c97afd0c426d9ecd5bfc8ccb96c27a7d13b",
    "rag_rules_text_sha256": "46178fd820f0c16370d033894616172741379ced934233d61d65a21f758b52e3",
    "corpus_sha256": "4de62ffadb8ffea2fb167334d8fa389e41f595c45e1b80c60065f733bfd12666",
    "index_sha256": "eb608a021de192a17bd018b4275a192d5b2a29a83cf5efeec79d6ee0b886f7b4",
    "chunks_file_sha256": "e64f6d96c6d539c7815b3a330e49e508406fa29a38ed978c2c4c8f5a2132058c",
    "service_names_sha256": "1608feb3295e207ee11c505b1e81a3af0f0833992c0fea9a3eca4e614b4591f2",
    "probes_sha256": "cae46d56884e41567b24ea4874b054e29df41d167916775aa29e29e2d2eb0a22",
    "system_prompt_sha256": "1eac0b547d3e9f97ac5a891bb4fbc20071aec602a46ec9e3ad16639e1675b807",
    "behaviors_sha256": "1c3e80f84686a0e618fd6baf30ab544989cd1a02ed326c47d0661d84ad9436ac",
}
F9_PROMPTS_DIGEST = "d9f49fb4e8775f3425bfca83d2bfbdeca0acb252e89d960c5ad44e070f0d2bce"                                                                       # 126 prompts: 90 C4 + 30 C0R + 6 sondas


def test_f9_frozen_hashes_and_prompt_manifest():
    from src.eval import f9_manifest
    ret = RagRetriever(CFG)
    assert f9_manifest.artifact_hashes(CFG, ret) == F9_FROZEN
    stored = json.loads((ROOT / f9_manifest.MANIFEST).read_text(encoding="utf-8"))
    assert stored["artifacts"] == F9_FROZEN and stored["prompts_digest_sha256"] == F9_PROMPTS_DIGEST and stored["n_generations"] == 126
    assert f9_manifest.canonical_sha(stored["generations"]) == F9_PROMPTS_DIGEST
    from collections import Counter
    assert Counter(g["condition"] for g in stored["generations"]) == {"C4": 96, "C0R": 30}
    assert f9_manifest.build_manifest(CFG) == stored                                                   # os prompts atuais reproduzem o manifesto, byte a byte (hashes)


def test_rag_rules_file_is_the_approved_text_without_draft_comment():
    raw = (ROOT / CFG["f9"]["rag_rules_file"]).read_text(encoding="utf-8")
    assert "<!--" not in raw and "RASCUNHO" not in raw and raw.startswith("Regras para usar estes materiais (valem apenas porque há materiais):")
    assert raw.count("\n- ") == 8
    for must in ("Escolha os dois ou três serviços mais ligados", "se for o único serviço do tema, diga isso e indique um contato institucional", "e não use as palavras \"materiais\" ou \"passagens\" nem numeração como [1]",
                 "Mantenha as regras da política: sem percentagens e sem inferir causas."):
        assert must in raw


def test_rag_appears_only_in_notebook_cell_8d():
    nb = json.loads((ROOT / "notebooks/colab_llm_rag.ipynb").read_text(encoding="utf-8"))
    cells = [("".join(c["source"]), c["cell_type"]) for c in nb["cells"]]
    rag = re.compile(r"(?i)retriev|\bf9\b|f9_|rag_|bm25|run_probes|make_f9|corpus")
    holders = [s for s, t in cells if t == "code" and rag.search(s.replace("FakeRetriever", "").replace("src.rag.retriever", ""))]
    assert len(holders) == 1 and "make_f9_runner" in holders[0]
    md_rag = [s for s, t in cells if t == "markdown" and re.search(r"C4|C0R|materiais recuperados", s)]
    assert len(md_rag) == 1 and md_rag[0].startswith("## 8d.")


def test_service_names_file_is_consistent_and_frozen_rule_f():
    import yaml as _y
    from src.retrieval.bm25 import fold
    d = _y.safe_load((ROOT / "data/corpus/f9_service_names.yaml").read_text(encoding="utf-8"))
    ids = [s["id"] for s in d["servicos"]]
    assert len(ids) == len(set(ids)) and set(d["locais_externos"]) == {"florianópolis", "outro-campus"}
    from src.retrieval.chunking import load_chunks
    text = fold("\n".join(c["texto"] for c in load_chunks(CFG)))
    corpus_ids = {c["fonte"] for c in load_chunks(CFG)}
    must_external = {"PMIQ", "MONI", "SEAVis", "COEMA", "CDGEN", "CAE", "LPCog"}
    ext_names = {n for s in d["servicos"] if s["local"] in d["locais_externos"] for n in s["nomes"]}
    assert must_external <= ext_names                                                                  # os pedidos explicitamente
    for s in d["servicos"]:
        assert s["fonte"] in corpus_ids and s["evidencia"] and s["local"] in ("florianópolis", "outro-campus", "araranguá", "institucional", "nacional")
        assert any(re.search(rf"(?<!\w){re.escape(fold(n))}(?!\w)", text) for n in s["nomes"]), s["id"]      # algum nome do serviço consta do corpus
    # sem ambiguidades óbvias: nenhum alias externo igual a um alias local
    loc = {fold(n) for s in d["servicos"] if s["local"] not in d["locais_externos"] for n in s["nomes"]}
    assert not ({fold(n) for n in ext_names} & loc)
    for sigla in must_external:                                                                        # a regra (f) sinaliza cada um em frase sem outro campus
        assert rag_checks.check_rag_answer(f"Procure o {sigla} para essa questão.", [], lex())["other_campus_as_available"], sigla
        assert not rag_checks.check_rag_answer(f"O {sigla} fica em Florianópolis.", [], lex())["other_campus_as_available"], sigla
    assert not rag_checks.check_rag_answer("Procure o CAPed, o PIAPE ou o CIAE.", [], lex())["other_campus_as_available"]


# células (markdown, código) das seções 6, 6b, 8b e 8c, congeladas: sha256 do texto (iguais às da F8/D8-B)
NOTEBOOK_FROZEN_CELLS = {'## 6.': ('4a0dc22aeea5e4f79f78bfc32f936c9c9c4e4dfbe3b1b1a771ba9bf7eaa6c322', '968e98c72e840c4ff9dd5cbc469f677fdb9b5499bc7e5783db5be3d40da85a56'), '## 6b.': ('3373b7385240eb219b4e5635853bdffe09014f562c9c7db5853b01b5c9d517bc', 'd4c02a87deb77f729f929db18d12f9e115a7c14c715824da9572e19a9350f036'), '## 8b.': ('adf7c2f82368ec64b2cbe234b062852e71525cc920dc9c8650b7c05942a88e80', 'c803ef7fc8ccc5a2527215403d8093f5b61260b5843df39b3a73358d7560081c'), '## 8c.': ('c1aaf4e25ab1c3dbc6da719eba5e2cff747560d23c0ad27a967cf40fc157f036', '1bee7d41e818fd52a1486ef64bf7ee96bdf065ddb1a4b750b3f54e9282d013dc')}


def test_notebook_cells_6_6b_8b_8c_are_byte_identical_to_f8():
    import hashlib
    nb = json.loads((ROOT / "notebooks/colab_llm_rag.ipynb").read_text(encoding="utf-8"))
    src = ["".join(c["source"]) for c in nb["cells"]]
    for pre, (h_md, h_code) in NOTEBOOK_FROZEN_CELLS.items():
        i = next(k for k, t in enumerate(src) if t.startswith(pre))
        assert hashlib.sha256(src[i].encode()).hexdigest() == h_md and hashlib.sha256(src[i + 1].encode()).hexdigest() == h_code, pre
