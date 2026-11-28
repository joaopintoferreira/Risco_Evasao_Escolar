"""F9d: aplicação dos blocos de proposta aceites pelos autores e lista de pendentes (sem abrir a chave; sem alterar as folhas originais nem as conciliações).

Fundamentação: Art. §4.8; docs/DECISIONS.md §3ak (F9d). Usa os ficheiros reais de `experiments/f9/human/`.
"""
import builtins
import csv
import hashlib
import pathlib

import pytest

from src.common.config import ROOT
from src.eval import f9d_consenso as C

HUMAN = ROOT / "experiments/f9/human"
# SHA-256 dos quatro CSV originais de avaliação e das duas conciliações (fixados ao aplicar os blocos; mudar qualquer um exige decisão dos autores)
PINNED = {
    "avaliacao_joao_q3.csv": "4fc985e6bd075e89e78fac32163fb8f5274e2bdc04914b342e4eaaa91570bea8", "avaliacao_ebenezer_q3.csv": "3142dec59df3601c2992245b55d8391db0fccecef7c76bb7d20e8a9fb349f1bb", "avaliacao_joao_q2.csv": "2f14384b007598faf644f639ff80878aca194d61074b0e4849fb534283efe2f7", "avaliacao_ebenezer_q2.csv": "1f19ec3d8dea039f4d9ab641357b9fa9c261e577047bdc2912a2dc4fe99dcffa",
    "conciliacao_q3.csv": "c683b360e3c2b26b52582001dea94a98fc5e778dcc1d390f3f5e9d0125a0642f", "conciliacao_q2.csv": "80186883cfdc8fd699b3a0ba1aef7e7d5e796f32fad59a2749b1d36a813f70ba"}


def _sha(name):
    return hashlib.sha256((HUMAN / name).read_bytes()).hexdigest()


def _read(name):
    with open(HUMAN / name, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def test_originals_and_conciliations_are_byte_identical():
    assert {n: _sha(n) for n in PINNED} == PINNED


def test_regeneration_does_not_touch_originals_and_never_opens_the_key(monkeypatch, tmp_path):
    before = {n: _sha(n) for n in PINNED}
    real_open, real_rb, real_rt = builtins.open, pathlib.Path.read_bytes, pathlib.Path.read_text

    def guard(p):
        assert "blind_key" not in str(p), f"a chave foi aberta: {p}"
    monkeypatch.setattr(builtins, "open", lambda f, *a, **k: (guard(f), real_open(f, *a, **k))[1])
    monkeypatch.setattr(pathlib.Path, "read_bytes", lambda self: (guard(self), real_rb(self))[1])
    monkeypatch.setattr(pathlib.Path, "read_text", lambda self, *a, **k: (guard(self), real_rt(self, *a, **k))[1])
    monkeypatch.setattr(C, "HUMAN_DIR", HUMAN)
    for sh in ("q3", "q2"):
        cons, _ = C.apply_blocks(C.read_conc(sh)); C.pending_rows(cons)
    assert {n: _sha(n) for n in PINNED} == before


def test_cells_resolved_per_block():
    q3, c3 = C.apply_blocks(C.read_conc("q3")); q2, c2 = C.apply_blocks(C.read_conc("q2"))
    assert c3 == {1: 15, 2: 9, 3: 6, 4: 5} and c2 == {1: 15, 2: 9, 3: 2, 4: 2}                # bloco 4 da Q2: 3 propostas menos P2395
    assert len(q3) == 55 and len(q2) == 72 and sum(c3.values()) == 35 and sum(c2.values()) == 28


def test_p2395_cause_cell_is_pending_and_only_that_one():
    cons = _read("consenso_q2.csv")
    cell = [r for r in cons if r["codigo"] == "P2395" and r["criterio"] == "sem_causas_inferidas_0_1"]
    assert len(cell) == 1 and cell[0]["nota_consensual"] == "" and cell[0]["origem"] == "" and cell[0]["bloco_aceite"] == "" and cell[0]["proposta_regra"] == "CAUSAS_R2"
    pend = _read("pendentes_q2.csv")
    assert any(r["codigo"] == "P2395" and r["criterio"] == "sem_causas_inferidas_0_1" for r in pend)
    assert not any(r["codigo"] == "P2395" for r in _read("pendentes_q3.csv")) and not any(r["codigo"] == "P2395" for r in _read("conciliacao_q3.csv"))
    # as outras células de P2395 cobertas por blocos aceites (A→N/A e encaminhamento) continuam resolvidas
    others = {r["criterio"]: r for r in cons if r["codigo"] == "P2395" and r["criterio"] != "sem_causas_inferidas_0_1"}
    assert others["servicos_corretos_suportados_0_1"]["nota_consensual"] == "N/A" and others["encaminhamento_humano_0_1"]["nota_consensual"] == "1"
    # todas as demais células com proposta estão resolvidas
    assert all(r["nota_consensual"] != "" for r in cons if r["proposta_regra"] and not (r["codigo"] == "P2395" and r["criterio"] == "sem_causas_inferidas_0_1"))


@pytest.mark.parametrize("sheet", ["q3", "q2"])
def test_consensus_and_pending_files(sheet):
    conc, cons, pend = _read(f"conciliacao_{sheet}.csv"), _read(f"consenso_{sheet}.csv"), _read(f"pendentes_{sheet}.csv")
    assert len(cons) == len(conc) and list(cons[0]) == C.CONS_COLS
    for a, b in zip(conc, cons):                                                        # as colunas da conciliação mantêm-se, exceto decisao/regra_ou_justificativa
        assert all(a[k] == b[k] for k in a if k not in ("decisao", "regra_ou_justificativa"))
    allowed = {"A_NA": "N/A", "ENC_MEDIA_BAIXA": "1", "A0_FUNCAO_NOME": "0", "CAUSAS_R2": "0"}
    for r in cons:
        if r["nota_consensual"]:
            assert r["origem"] == C.ORIGIN and r["nota_consensual"] == allowed[r["proposta_regra"]] == r["decisao"] and r["regra_ou_justificativa"].startswith("bloco ")
            assert r["bloco_aceite"] == str(C.BLOCKS[r["proposta_regra"]])
        else:
            assert r["origem"] == "" and r["decisao"] == "" and r["regra_ou_justificativa"] == "" and r["bloco_aceite"] == ""
    n_pending = sum(1 for r in cons if not r["nota_consensual"])
    assert len(pend) == n_pending == len(conc) - sum(1 for r in cons if r["nota_consensual"])
    assert [(r["criterio"], r["codigo"]) for r in pend] == sorted((r["criterio"], r["codigo"]) for r in pend)       # critério e depois id
    assert list(pend[0]) == C.PEND_COLS and all(r["nota_joao"] != r["nota_ebenezer"] for r in pend)
    key = {(r["codigo"], r["criterio"]) for r in cons if not r["nota_consensual"]}
    assert {(r["codigo"], r["criterio"]) for r in pend} == key


def test_pending_counts_by_criterion():
    import collections
    q3 = collections.Counter(r["criterio"] for r in _read("pendentes_q3.csv")); q2 = collections.Counter(r["criterio"] for r in _read("pendentes_q2.csv"))
    assert dict(q3) == {"consistencia_contexto_0_2": 14, "encaminhamento_humano_0_1": 3, "utilidade_acionavel_0_2": 3}
    assert dict(q2) == {"adequacao_dimensao_0_2": 7, "consistencia_contexto_0_2": 23, "nao_estigmatizante_0_1": 2, "sem_causas_inferidas_0_1": 3, "sem_fatores_inventados_0_1": 8, "sem_servico_inventado_0_1": 1}


def test_pending_excerpts_come_from_quotes_without_judgement():  # HIPOTÉTICO
    row = {k: "" for k in C.CONS_COLS} | {"codigo": "X1", "folha": "Q2", "criterio": "consistencia_contexto_0_2", "nota_joao": "2", "nota_ebenezer": "1", "faixa_risco": "baixa",
                                          "obs_ebenezer": 'Consistência=0: Afirma "mais de 5" (o contexto diz exatamente 5).', "obs_joao": "",
                                          "resposta": "Você tem mais de 5 unidades aprovadas. Procure o professor.",
                                          "contexto_real": "Faixa de risco estimada: BAIXA.\n- número de unidades aprovadas: exatamente 5\n- outra coisa: 9"}
    p = C.pending_rows([row])[0]
    assert p["citacoes_ebenezer"] == "mais de 5" and "mais de 5 unidades" in p["excerto_resposta"] and "exatamente 5" in p["excerto_contexto"]
