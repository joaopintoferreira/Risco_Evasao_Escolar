import pytest

from src.common.config import load_config
from src.data.catalog import load_catalog, select_columns
from src.data.loader import load_raw

PROTECTED = {"Marital status", "Nacionality", "Gender", "International", "Educational special needs", "Age at enrollment"}


@pytest.fixture(scope="module")
def cfg():
    return load_config()


@pytest.fixture(scope="module")
def cat(cfg):
    return load_catalog(cfg)


@pytest.fixture(scope="module")
def df(cfg):
    return load_raw(cfg)


def test_catalog_covers_exactly_the_36_attributes(cat, df):
    assert {f["nome"] for f in cat} == set(df.columns) - {"Target"}
    assert len(cat) == 36


def test_protected_match_claude_md_section_5(cat):
    assert {f["nome"] for f in cat if f["protegido"]} == PROTECTED


def test_protected_never_in_context_nor_in_m1_m2(cat):
    assert not any(f["entra_no_contexto"] for f in cat if f["protegido"])
    for sc in ("S1", "S2", "S3"):
        for m in ("M1", "M2"):
            assert not PROTECTED & set(select_columns(cat, sc, m))


def test_explanation_and_action_are_independent_concepts(cat):
    # acionavel => entra_no_contexto => entra_no_caminho_explicativo; protegido => nenhum dos três (decisão de 2026-10-24).
    for f in cat:
        if f["acionavel"]:
            assert f["entra_no_contexto"]
        if f["entra_no_contexto"]:
            assert f["entra_no_caminho_explicativo"]
        if f["protegido"]:
            assert not (f["acionavel"] or f["entra_no_contexto"] or f["entra_no_caminho_explicativo"])
        else:
            assert f["entra_no_caminho_explicativo"]  # todo atributo não protegido pode ser descrito se percorrido
    assert not all(f["acionavel"] == f["entra_no_contexto"] for f in cat)  # não são sinónimos


def test_scenario_s1_has_no_sem_attributes(cat):
    for m in ("M0", "M1", "M2"):
        assert not any("sem" in c for c in select_columns(cat, "S1", m))


def test_scenario_s2_has_no_2nd_sem_attributes(cat):
    for m in ("M0", "M1", "M2"):
        cols = select_columns(cat, "S2", m)
        assert not any("2nd sem" in c for c in cols)
        assert any("1st sem" in c for c in select_columns(cat, "S2", "M0"))


def test_catalog_momento_agrees_with_column_names(cat):
    for f in cat:
        expected = "1sem" if "1st sem" in f["nome"] else "2sem" if "2nd sem" in f["nome"] else "matricula"
        assert f["momento"] == expected


def test_s1_m2_has_only_the_three_financial_attributes(cat):
    # Consequência de D1+D5 documentada em DECISIONS.md.
    assert set(select_columns(cat, "S1", "M2")) == {"Debtor", "Tuition fees up to date", "Scholarship holder"}


def test_s2_m2_is_academic_1st_sem_plus_financial(cat):
    cols = select_columns(cat, "S2", "M2")
    assert len(cols) == 9
    assert sum("1st sem" in c for c in cols) == 6


def test_binary_flags_confirmed_with_coding(cat):
    # [V] confirmado pelo utilizador (Realinho et al. 2022, apêndice A8–A10).
    esperado = {"Daytime/evening attendance": "1 = diurno; 0 = noturno", "Gender": "1 = masculino; 0 = feminino"}
    for f in cat:
        if f["binario_01"]:
            assert f["flag_01_confirmada"] is True
            assert f["codificacao_01"] == esperado.get(f["nome"], "1 = sim; 0 = não")
        else:
            assert f["codificacao_01"] is None


def test_templates_exist_only_for_academic_and_financial_unprotected(cat):
    # F4: templates explícitos só para os 15 atributos acadêmicos/financeiros (M2); protegidos nunca têm template.
    with_tpl = {f["nome"] for f in cat if f["template_verbalizacao"] is not None}
    assert with_tpl == {f["nome"] for f in cat if f["dimensao"] in ("academica", "financeira")} and len(with_tpl) == 15
    assert not any(f["template_verbalizacao"] for f in cat if f["protegido"])
    for f in cat:
        if f["template_verbalizacao"]:
            keys = set(f["template_verbalizacao"])
            assert keys == ({"tipo", "rotulo", "rotulo_zero"} if f["template_verbalizacao"]["tipo"] == "contagem" else {"tipo", "rotulo"})
            assert f["template_verbalizacao"]["tipo"] in ("contagem", "nota", "binario_sim_nao")


def test_binary_flag_in_catalog_matches_data(cat, df):
    empirical = {c for c in df.columns if c != "Target" and set(df[c].unique()) <= {0, 1}}
    assert {f["nome"] for f in cat if f["binario_01"]} == empirical


def test_credited_units_are_explanatory_but_not_actionable(cat):
    cred = [f for f in cat if "(credited)" in f["nome"]]
    assert len(cred) == 2
    assert all(not f["acionavel"] and f["entra_no_contexto"] and f["entra_no_caminho_explicativo"] for f in cred)


def test_course_and_application_mode_explanatory_only(cat):
    for n in ("Course", "Application mode"):
        f = next(x for x in cat if x["nome"] == n)
        assert not f["acionavel"] and f["entra_no_caminho_explicativo"] and not f["protegido"]


def test_m2_unchanged_by_credited_decision(cat):
    # M2 é definido pela dimensão (acadêmica + financeira), não pela acionabilidade.
    assert len(select_columns(cat, "S2", "M2")) == 9
    assert "Curricular units 1st sem (credited)" in select_columns(cat, "S2", "M2")


def test_reading_note_only_on_count_attributes(cat):
    for f in cat:
        has = bool(f.get("nota_de_leitura"))
        is_count = bool(f["template_verbalizacao"]) and f["template_verbalizacao"]["tipo"] == "contagem"
        assert has == is_count
        if has:
            assert set(f["nota_de_leitura"]) == {"protetor", "risco", "neutro"}
            assert f["template_verbalizacao"]["rotulo_zero"].startswith("nenhuma ")
