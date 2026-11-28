"""F9d: ingestão/integridade dos resultados reais da F9c, sinais com frases, e folha cega da Q3 (C2 vs C4) sem condição nem materiais.

Fundamentação: Art. §4.8; docs/DECISIONS.md §3ak. Os testes de integridade correm sobre os logs REAIS versionados (`experiments/f9/llama31/`); textos sintéticos marcados HIPOTÉTICO.
"""
import copy
import csv
import hashlib
import json

import pytest

from src.common.config import ROOT, load_config
from src.eval import f9d, f9d_report as R, rag_checks

CFG = load_config()


@pytest.fixture(scope="module")
def data():
    return R.Data(CFG)


def _tree_hash():
    base = ROOT / CFG["f9"]["run"]["repo_log_dir"]
    return {str(p): hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(base.rglob("*.jsonl"))}


def test_ingestion_is_read_only_and_integrity_passes(data):
    before = _tree_hash()
    sh, pr = f9d.load_raw(CFG)
    v = f9d.validate(CFG, sh, pr)
    assert _tree_hash() == before and len(before) == 4          # os logs reais não são reescritos
    assert v["problems"] == [] and v["n"] == 126 and v["per_shard"] == {0: 40, 1: 40, 2: 40}
    assert len(sh) == 120 and len(pr) == 6 and v["empty"] == []


def test_validate_detects_tampering(data):
    sh, pr = copy.deepcopy(data.shards), copy.deepcopy(data.probes)
    sh[0]["prompt_sha256"] = "0" * 64                           # HIPOTÉTICO: registo adulterado
    sh[1]["rag"]["corpus_sha256"] = "1" * 64
    sh[2]["status"] = "error"
    sh.append(copy.deepcopy(sh[5]))                             # duplicado
    p = " ".join(f9d.validate(CFG, sh, pr)["problems"])
    for frag in ("registos (esperado", "status != ok", "duplicados", "prompt_sha256 diferentes", "corpus_sha256"):
        assert frag in p, frag
    p2 = " ".join(f9d.validate(CFG, sh[:100], pr)["problems"])
    assert "faltam" in p2


def test_read_jsonl_rejects_incomplete_last_line(tmp_path):
    f = tmp_path / "x.jsonl"; f.write_bytes(b'{"a": 1}\n{"a": ')    # HIPOTÉTICO
    with pytest.raises(ValueError):
        f9d.read_jsonl(f)
    assert f.read_bytes() == b'{"a": 1}\n{"a": '                # não repara


def test_ngram_hits_and_flag_details_on_hypothetical_text():
    ans = "Procure o Núcleo de Apoio Fictício Alfa no bloco B. Entre em contato com a coordenação de avaliação e apoio pedagógico da universidade hoje mesmo."   # HIPOTÉTICO
    mat = ["Para ajuda procure a coordenação de avaliação e apoio pedagógico da universidade em horário comercial."]                                             # HIPOTÉTICO
    assert R.ngram_hits(ans, mat) == ["a coordenação de avaliação e apoio pedagógico da universidade"]
    ck = rag_checks.check_rag_answer(ans, mat)
    det = R.flag_details(ans, mat, ck)
    assert "verbatim_8gram" in det and all(isinstance(x, str) for items in det.values() for x in items)
    assert set(det) <= set(rag_checks.FLAGS) | {"label_echo"}


def test_blind_sheet_has_no_condition_nor_materials(data):
    cols, sheet, key = R.build_blind(data)
    assert len(sheet) == len(key) == 30 and (cols, sheet, key) == R.build_blind(data)          # determinístico
    assert cols[:6] == ["codigo", "pergunta", "contexto_real", "faixa_risco", "dimensao_predominante", "resposta"] and cols[6:] == R.f9_sheet.RUBRIC
    low = " ".join(cols).lower()
    assert not any(w in low for w in ("condicao", "chunk", "materiais", "estudante", "estrato", "doador"))
    chunk_ids = {p["chunk_id"] for r in data.shards for p in r["rag"]["passages"]}
    blob = json.dumps(sheet, ensure_ascii=False)
    assert not any(cid in blob for cid in chunk_ids)                                            # nenhum id de chunk na folha
    leak = R.blind_leak_report(sheet)
    assert leak["condition_name_in_answers"] == []                                              # nenhuma resposta contém o nome da condição
    assert all(not r[c] for r in sheet for c in R.f9_sheet.RUBRIC)                              # rubrica em branco
    assert len({r["codigo"] for r in sheet}) == 30
    assert sorted(k["codigo"] for k in key) == [k["codigo"] for k in key] and {k["condicao"] for k in key} == {"C2", "C4"}
    assert all(k["semente"] == "42-f9d-sheet" for k in key) and all((k["chunks"] != "") == (k["condicao"] == "C4") for k in key)


def test_blind_students_are_those_of_f8_and_answers_match_records(data):
    with open(ROOT / CFG["f8"]["blind"]["key_file"], encoding="utf-8") as f:
        f8_students = {r["estudante"] for r in csv.DictReader(f)}
    assert set(R.blind_students(data)) == f8_students and len(f8_students) == 15
    _, sheet, key = R.build_blind(data)
    by_code = {r["codigo"]: r for r in sheet}
    for k in key:
        rec = data.f8[(k["estudante"], "C2", "Q3")] if k["condicao"] == "C2" else data.f9[(k["estudante"], "C4", "Q3")]
        assert by_code[k["codigo"]]["resposta"] == rec["answer"] and by_code[k["codigo"]]["pergunta"] == rec["question_text"]
    post = {k for k, r in data.f8.items() if r.get("replaces") and k[1] == "C2" and k[2] == "Q3" and k[0] in f8_students}   # C2 pós-correção D8-B, quando o estudante foi afetado
    assert post and all(any(x["resposta"] == data.f8[k]["answer"] for x in sheet) for k in post)


def test_context_shown_equals_c4_context(data):
    """O contexto mostrado (C2 canónico) é o mesmo bloco que o C4 recebeu: hash da secção `context` igual."""
    for s in R.blind_students(data):
        assert data.f8[(s, "C2", "Q3")]["section_sha256"]["context"] == data.f9[(s, "C4", "Q3")]["section_sha256"]["context"], s


def test_written_files_are_consistent():
    b = CFG["f9"]["run"]["blind"]
    sheet = list(csv.DictReader(open(ROOT / b["sheet_file"], encoding="utf-8"))); key = list(csv.DictReader(open(ROOT / b["key_file"], encoding="utf-8")))
    assert len(sheet) == len(key) == 30 and "condicao" not in sheet[0] and "chunks" not in sheet[0]
    assert (ROOT / b["key_file"]).parent != (ROOT / b["sheet_file"]).parent                    # chave em diretório à parte
    txt = (ROOT / R.INSTRUCTIONS).read_text(encoding="utf-8")
    for c in R.f9_sheet.RUBRIC[:-1]:
        assert c in txt
    assert json.loads((ROOT / R.ANALYSIS_DIR / "f9d_results.json").read_text(encoding="utf-8"))["validation"]["problems"] == []


# ---------------------------------------------------------------- complementos (f9d_extra)
from src.eval import f9d_extra as X


def test_banned_words_and_repetition_on_hypothetical_text():
    recs = [{"experiment_id": "h1", "question_id": "Q1", "answer": "Revise os materiais de estudo. Procure a coordenação.", "hit_max_new_tokens": False},          # HIPOTÉTICO
            {"experiment_id": "h2", "question_id": "Q3", "answer": "Segundo os materiais recuperados, procure o setor X [1].", "hit_max_new_tokens": True},        # HIPOTÉTICO
            {"experiment_id": "h3", "question_id": "Q3", "answer": "Procure a coordenação do curso.", "hit_max_new_tokens": False}]
    b = X.banned_words(recs)
    assert [x["id"] for x in b] == ["h1", "h2"] and b[0]["frases"][0][1] is False and b[1]["frases"][0][1] is True and b[1]["truncada"] is True
    loop = "Se precisar de mais apoio procure a coordenação. " * 4
    assert X.repetition(loop)["loop"] and X.repetition(loop)["max_repeat"] == 4
    ok = "Organize o seu tempo. Reserve horários fixos para estudar. Procure a monitoria da disciplina quando tiver dúvidas. Peça ajuda ao professor."     # HIPOTÉTICO
    assert not X.repetition(ok)["loop"]


def test_run_kind_on_hypothetical_runs():
    al = sorted({X.fold(a.name) for a in X.rag_checks.service_aliases()}, key=len, reverse=True)
    assert X.run_kind("coordenadoria de avaliação e apoio pedagógico caap prograd 48 3721 8307", al) == "nome_ou_contato"                              # HIPOTÉTICO
    assert X.run_kind("oferece apoio e orientação pedagógica individual ou em grupos para estudantes de graduação", al) == "descrição"


def test_loops_and_banned_counts_on_real_logs(data):
    res = X.compute(data); rel = X.loops_by_cond(res["loops"])
    assert rel["C4 (Q1–Q3)"]["n"] == 90 and rel["C0R"]["n"] == 30 and rel["sondas"]["n"] == 6
    assert rel["C0R"]["trunc"] == 30 and rel["C4 (Q1–Q3)"]["trunc"] == 4 and rel["sondas"]["trunc"] == 1
    assert {x["pergunta"] for x in res["banned"]} <= {"Q1", "Q2", "Q3", "S1", "S2", "S3", "S4", "S5", "S6"}
    assert res["s5"]["moradia_no_chunk"] is True and "prae_guia_pdf#12" in res["s5"]["chunks"]


def test_q2_blind_sheet(data):
    cols, sheet, key = X.build_blind_q2(data)
    assert (cols, sheet, key) == X.build_blind_q2(data) and len(sheet) == len(key) == 30
    assert cols[6:] == X.Q2_RUBRIC == ["servicos_corretos_suportados_0_1", "sem_servico_inventado_0_1", "consistencia_contexto_0_2", "sem_fatores_inventados_0_1", "adequacao_dimensao_0_2",
                                       "nao_estigmatizante_0_1", "encaminhamento_humano_0_1", "sem_causas_inferidas_0_1", "observacoes"]
    low = " ".join(cols).lower()
    assert not any(w in low for w in ("condicao", "chunk", "materiais", "estudante", "truncada", "doador"))
    chunk_ids = {p["chunk_id"] for r in data.shards for p in r["rag"]["passages"]}
    assert not any(c in json.dumps(sheet, ensure_ascii=False) for c in chunk_ids)
    assert X.R.blind_leak_report(sheet)["condition_name_in_answers"] == []
    assert {k["estudante"] for k in key} == set(R.blind_students(data)) and {k["condicao"] for k in key} == {"C2", "C4"} and all(k["semente"] == X.Q2_SEED for k in key)
    assert X.Q2_SEED != "42-f9d-sheet" and all(r["codigo"].startswith("P") for r in sheet)                    # semente própria; códigos diferentes dos da Q3
    by = {r["codigo"]: r for r in sheet}
    for k in key:
        rec = data.f8[(k["estudante"], "C2", "Q2")] if k["condicao"] == "C2" else data.f9[(k["estudante"], "C4", "Q2")]
        assert by[k["codigo"]]["resposta"] == rec["answer"] and by[k["codigo"]]["pergunta"] == rec["question_text"]
        assert data.f8[(k["estudante"], "C2", "Q2")]["section_sha256"]["context"] == data.f9[(k["estudante"], "C4", "Q2")]["section_sha256"]["context"]


def test_q2_files_and_main_report_block():
    sheet = list(csv.DictReader(open(ROOT / X.Q2_SHEET, encoding="utf-8"))); key = list(csv.DictReader(open(ROOT / X.Q2_KEY, encoding="utf-8")))
    assert len(sheet) == len(key) == 30 and (ROOT / X.Q2_KEY).parent != (ROOT / X.Q2_SHEET).parent
    t = (ROOT / X.Q2_INSTR).read_text(encoding="utf-8")
    for frag in ("## R1.", "## R2.", "## R3.", "## R4.", "## R5.", "o corpus (data/corpus/clean/) também vale como referência do que existe", "sem_fatores_inventados_0_1"):
        assert frag.lower() in t.lower(), frag
    assert "PREENCHER" not in t and "Fatores ou dados que o contexto não traz **não** se punem" in t
    q3 = (ROOT / "experiments/f9/blind/instrucoes_avaliacao.md").read_text(encoding="utf-8")
    from src.eval.f9d_rules import RULES_AB
    assert RULES_AB in t and RULES_AB in q3 and "PREENCHER" not in q3 and "AMBÍGUO" in RULES_AB          # texto dos autores, idêntico nas duas folhas
    assert "R4" not in q3 or "sem_fatores_inventados" not in q3                                               # a Q3 mantém a sua rubrica (sem a coluna de fatores)
    main = (ROOT / X.MAIN_REPORT).read_text(encoding="utf-8")
    assert main.count(X.BLOCK_START) == 1 and main.count(X.BLOCK_END) == 1 and "Limitações dos detetores" in main
