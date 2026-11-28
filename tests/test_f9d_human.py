"""F9d: concordância e planilha de conciliação das folhas cegas Q3 e Q2 (sem abrir a chave).

Fundamentação: Art. §4.8; docs/DECISIONS.md §3ak (F9d). Os testes sobre as folhas dos autores usam os ficheiros reais de `experiments/f9/human/`; textos sintéticos marcados HIPOTÉTICO.
"""
import builtins
import csv
import hashlib
import pathlib

import pytest

from src.common.config import ROOT
from src.eval import f9d_human as H

HUMAN = ROOT / "experiments/f9/human"
INPUTS = [HUMAN / f"avaliacao_{r}_{s}.csv" for r in ("joao", "ebenezer") for s in ("q3", "q2")]


def _hashes():
    return {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in INPUTS}


@pytest.fixture(scope="module")
def built():
    data = H.load_all()
    return data, H.build(data)


def test_never_opens_the_key_and_leaves_inputs_untouched(monkeypatch):
    before = _hashes()
    real_open, real_rb, real_rt = builtins.open, pathlib.Path.read_bytes, pathlib.Path.read_text

    def guard(p):
        assert "blind_key" not in str(p), f"a chave foi aberta: {p}"
    monkeypatch.setattr(builtins, "open", lambda f, *a, **k: (guard(f), real_open(f, *a, **k))[1])
    monkeypatch.setattr(pathlib.Path, "read_bytes", lambda self: (guard(self), real_rb(self))[1])
    monkeypatch.setattr(pathlib.Path, "read_text", lambda self, *a, **k: (guard(self), real_rt(self, *a, **k))[1])
    data = H.load_all(); H.build(data)
    assert _hashes() == before


def test_sheets_load_and_divergence_counts(built):
    data, b = built
    assert all(len(d["codes"]) == 30 for d in data.values())
    assert len(b["q3"]["rows"]) == 55 and len(b["q2"]["rows"]) == 72                         # 127 células divergentes
    for sh, d in data.items():
        n = sum(d["items"][k]["joao"]["scores"][c] != d["items"][k]["ebenezer"]["scores"][c] for k in d["codes"] for c in H.CRITERIA[sh])
        assert n == len(b[sh]["rows"])


def test_conciliation_rows_decisions_only_in_proposal_blocks(built):
    _, b = built
    allowed = {"A_NA": "N/A", "ENC_MEDIA_BAIXA": "1", "A0_FUNCAO_NOME": "0", "CAUSAS_R2": "0"}
    for sh, blk in b.items():
        for r in blk["rows"]:
            assert r["nota_joao"] != r["nota_ebenezer"] and list(r) == H.CONC_COLS
            if r["proposta_regra"]:
                assert r["decisao"] == allowed[r["proposta_regra"]] and r["regra_ou_justificativa"].startswith("PROPOSTA") and r["proposta_evidencia"]
            else:
                assert r["decisao"] == "" and r["regra_ou_justificativa"] == ""
            if r["proposta_regra"] == "A_NA":
                assert r["criterio"] == "servicos_corretos_suportados_0_1" and r["servicos_detectados"] == ""
            if r["proposta_regra"] == "A0_FUNCAO_NOME":
                assert r["criterio"] == "servicos_corretos_suportados_0_1" and r["servicos_detectados"] != ""
            if r["proposta_regra"] == "ENC_MEDIA_BAIXA":
                assert r["criterio"] == "encaminhamento_humano_0_1" and r["faixa_risco"] in ("média", "baixa")
            if r["proposta_regra"] == "CAUSAS_R2":
                assert r["criterio"] == "sem_causas_inferidas_0_1" and "cita «" in r["proposta_evidencia"]
            if r["criterio"] == "encaminhamento_humano_0_1" and r["faixa_risco"] == "alta":
                assert r["decisao"] == ""                                                       # faixa alta: ler caso a caso
            if r["criterio"] not in ("servicos_corretos_suportados_0_1", "encaminhamento_humano_0_1", "sem_causas_inferidas_0_1"):
                assert r["proposta_regra"] == ""
            assert r["regra_aplicavel"]


def test_contradiction_context_only_for_consistency(built):
    _, b = built
    for blk in b.values():
        for r in blk["rows"]:
            if r["criterio"] != "consistencia_contexto_0_2":
                assert r["frase_resposta"] == "" and r["trecho_contexto"] == ""
            elif r["frase_resposta"]:
                assert r["trecho_contexto"] and "«" in r["frase_resposta"] and not r["decisao"]


def test_audit_and_no_service_files_are_consistent(built):
    _, b = built
    audit = list(csv.DictReader(open(HUMAN / "respostas_servicos_detectados.csv", encoding="utf-8")))
    none = list(csv.DictReader(open(HUMAN / "respostas_sem_servico_nomeado.csv", encoding="utf-8")))
    assert len(audit) == 60 and len(none) == sum(int(a["sem_servico_nomeado"]) for a in audit) == sum(len(blk["no_service"]) for blk in b.values())
    for sh in ("q3", "q2"):
        on_disk = list(csv.DictReader(open(HUMAN / f"conciliacao_{sh}.csv", encoding="utf-8")))
        assert on_disk == [{k: str(v) for k, v in r.items()} for r in b[sh]["rows"]]           # ficheiros em disco = regeneração (determinístico)


def test_agreement_kappa_not_computable_when_a_rater_is_constant(built):
    data, _ = built
    ag = H.agreement(data["q3"]["items"], "q3")
    assert ag["sem_servico_inventado_0_1"]["kappa"] is None and ag["consistencia_contexto_0_2"]["kappa"] is None and ag["encaminhamento_humano_0_1"]["kappa"] is None
    assert ag["utilidade_acionavel_0_2"]["kappa"] is not None and ag["utilidade_acionavel_0_2"]["kind"].startswith("κ ponderado")
    assert ag["sem_servico_inventado_0_1"]["exact"] == 1.0
    txt = (HUMAN / "f9_human_report.md").read_text(encoding="utf-8")
    assert "não calculável" in txt and "A chave não foi aberta" in txt


def test_detectors_on_hypothetical_text():  # HIPOTÉTICO
    assert H.named_services("Procure professores e a coordenação do curso. Peça ajuda aos colegas.") == []
    n = H.named_services("Procure o PIAPE ou o Programa de Apoio Pedagógico (PAP). A faixa é BAIXA e a RESPOSTA segue.")
    assert "PIAPE" in n and "PAP" in n and "BAIXA" not in n and "RESPOSTA" not in n
    ev = H.a0_evidence("A CAAP/PROGRAD oferece apoio psicológico. Ligue para o CTS (Centro de Trabalho Social). Procure a monitoria.")
    assert [e[0].split(" ")[0] for e in ev] == ["CAAP/PROGRAD", "«Centro"]
    assert H.a0_evidence("O PIAPE oferece apoio pedagógico.") == []
    assert H.enc_proposal("Procure o professor.", "alta") is None
    assert H.enc_proposal("Procure o professor.", "média")[0] == "1"
    assert H.enc_proposal("Isso é urgente, procure ajuda imediatamente.", "baixa")[0] == "NAO_PROPOR"
    assert H.enc_proposal("Garantimos atendimento no PIAPE.", "baixa")[0] == "NAO_PROPOR"
    q = H.quotes('A=0: "apoio emocional" é inventado; Causas=0: «você está sobrecarregado» e “não sabe”.')
    assert q == ["apoio emocional", "você está sobrecarregado"] or "você está sobrecarregado" in q
    ans = "Você está sobrecarregado com o curso. Procure ajuda."
    assert H.causas_proposal("Causas=0: «Você está sobrecarregado»", ans, "Como me organizar?")[0] == "Você está sobrecarregado"
    q2 = "Estou com dificuldade em acompanhar o curso. O que você me sugere fazer?"
    assert H.causas_proposal("Causas=0: «dificuldade em acompanhar o curso»", "Você relatou dificuldade em acompanhar o curso.", q2) is None      # repete o que o estudante disse: não é inferência (R2)
    assert H.causas_proposal("Estilo ruim «Você está sobrecarregado»", ans, "x") is None                                          # observação sem palavra de causa
    ctx = "Faixa de risco estimada: BAIXA.\n1) número de unidades aprovadas no 1º semestre: até 5 [risco]\nLegenda: aprovadas aprovadas aprovadas"
    ex = H.context_excerpt(ctx, "tem mais de 5 unidades aprovadas")
    assert "até 5" in ex and "Legenda" not in ex
    assert "unidades" in H.approx_sentence("Outra frase. Você tem uma boa quantidade de unidades inscritas no semestre.", "boa quantidade de inscritas")
    assert H.cohen_kappa([0, 1, 0, 1], [0, 1, 0, 1], 2) == 1.0 and H.cohen_kappa([1, 1, 1, 1], [0, 1, 0, 1], 2) is None


# ---------------------------------------------------------------- verificação independente das afirmações do relatório (lê os CSV brutos, sem passar por load_all)
def _raw(rater, sheet):
    with open(HUMAN / f"avaliacao_{rater}_{sheet}.csv", encoding="utf-8", newline="") as f:
        return {r["codigo"]: r for r in csv.DictReader(f)}


@pytest.mark.parametrize("sheet", ["q3", "q2"])
def test_report_claims_match_raw_csvs(sheet):
    A = "servicos_corretos_suportados_0_1"
    j, e = _raw("joao", sheet), _raw("ebenezer", sheet)
    none = {r["codigo"] for r in csv.DictReader(open(HUMAN / "respostas_sem_servico_nomeado.csv", encoding="utf-8")) if r["folha"] == sheet.upper()}
    assert len(none) == 15
    cross = {lab: {(a, b): 0 for a in (0, 1) for b in (0, 1)} for lab in ("com", "sem")}
    for k in j:
        cross["sem" if k in none else "com"][(int(j[k][A]), int(e[k][A]))] += 1
    rep = (HUMAN / "f9_human_report.md").read_text(encoding="utf-8")
    part = rep.split("## Folha Q2")[1] if sheet == "q2" else rep.split("## Folha Q2")[0]
    for lab, name in (("com", "com serviço nomeado"), ("sem", "sem serviço nomeado")):
        c = cross[lab]
        assert f"| {name} | 15 | {c[(1, 1)]} | {c[(1, 0)]} | {c[(0, 1)]} | {c[(0, 0)]} |" in part
    if sheet == "q3":
        assert cross["com"] == {(1, 1): 9, (1, 0): 6, (0, 1): 0, (0, 0): 0} and cross["sem"][(0, 1)] == 15       # João sempre 1 nas nomeadas; os 15 zeros de João são todos sem serviço nomeado
        assert "avaliador constante nesse subconjunto: joao sempre 1" in part
    else:
        assert cross["com"] == {(1, 1): 12, (1, 0): 1, (0, 1): 1, (0, 0): 1} and cross["sem"][(0, 1)] == 15
    assert f"João marcou 0 e Ebenézer 1 em **{cross['sem'][(0, 1)]}**" in part
    # as proposta N/A da folha de conciliação coincidem com as respostas sem serviço nomeado em que as notas divergem (aqui, todas)
    conc = list(csv.DictReader(open(HUMAN / f"conciliacao_{sheet}.csv", encoding="utf-8")))
    na_rows = {r["codigo"] for r in conc if r["proposta_regra"] == "A_NA"}
    assert na_rows == {k for k in none if j[k][A] != e[k][A]} == none
    # cada «avaliador constante» do relatório é verdadeiro nos CSV brutos (e nenhum constante ficou por declarar)
    crit = [c for c in list(j.values())[0] if c.endswith(("_0_1", "_0_2"))]
    for c in crit:
        for who, d in (("joao", j), ("ebenezer", e)):
            vals = {int(r[c]) for r in d.values()}
            claimed = any(f"{who} sempre {v}" in line for line in part.splitlines() if H.SHORT[c] in line for v in vals) and len(vals) == 1
            line = next(l for l in part.splitlines() if l.startswith(f"| {H.SHORT[c]}"))
            assert (f"{who} sempre " in line) == (len(vals) == 1), (sheet, c, who)
            if len(vals) == 1:
                assert f"{who} sempre {next(iter(vals))}" in line and claimed
