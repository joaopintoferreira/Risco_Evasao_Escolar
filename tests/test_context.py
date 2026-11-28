import dataclasses
import re

import numpy as np
import pytest

from src.common.config import ROOT, load_config
from src.context.builder import BLOCKS, ActionableFactor, build_context
from src.context.templates import ProtectedAttributeError, count_condition, fmt_num, grade_condition, verbalize_condition
from src.context.validate import CAUSAL, RECOMMEND, ContextValidationError, protected_patterns, validate_context
from src.data.catalog import load_catalog
from src.data.loader import load_raw
from src.explain.path import Condition, StudentPath, extract_path, load_band_rates, record_id
from src.explain.tree import build_final_tree

PROTECTED = {"Marital status", "Nacionality", "Gender", "International", "Educational special needs", "Age at enrollment"}


@pytest.fixture(scope="module")
def env():
    cfg = load_config(); df = load_raw(cfg); ft = build_final_tree(cfg, df)
    cat = {f["nome"]: f for f in load_catalog(cfg)}
    eps, cuts = cfg["f3"]["eps"], cfg["bands"]["cuts"]
    leaves = ft.model.apply(ft.X_train)
    paths = {int(lf): extract_path(ft, ft.X_train[int(np.flatnonzero(leaves == lf)[0])], "x", eps, cuts) for lf in sorted(set(leaves.tolist()))}
    return {"cfg": cfg, "df": df, "ft": ft, "cat": cat, "eps": eps, "cuts": cuts, "rates": load_band_rates(cfg), "paths": paths}


def _ctx(env, sp):
    return build_context(sp, env["cat"], env["rates"], env["eps"])


def _cond(feature, op, thr, klass="neutro"):
    # HIPOTÉTICO: condição sintética só para testar o construtor.
    return Condition(0, 1, feature, thr, op, 0.0, 100, 0.3, 50, 0.3, 0.0, klass)


def _sp(conds, band="média", frac=0.5):
    # HIPOTÉTICO
    return StudentPath("UCI-9999", tuple(range(len(conds) + 1)), tuple(conds), len(conds), 50, frac, band)


def test_01_determinism(env):
    sps = list(env["paths"].values())
    a = [_ctx(env, sp).to_dict() for sp in sps]
    b = [_ctx(env, sp).to_dict() for sp in reversed(sps)][::-1]  # ordem de execução invertida
    assert a == b
    assert [_ctx(env, sp).render() for sp in sps] == [_ctx(env, sp).render() for sp in sps]


def test_02_no_protected_attribute_or_value_in_any_block(env):
    pats = protected_patterns(env["cat"])
    for sp in env["paths"].values():
        txt = _ctx(env, sp).render().lower()
        assert not any(re.search(p, txt) for p in pats)
    for name in PROTECTED:  # nenhum atributo protegido pode ser verbalizado
        with pytest.raises(ProtectedAttributeError):
            verbalize_condition(name, "<=", 0.5, env["cat"][name])
    # HIPOTÉTICO: caminho com atributo protegido injetado é rejeitado
    bad = _sp([_cond("Gender", "<=", 0.5)])
    with pytest.raises(ProtectedAttributeError):
        _ctx(env, bad)
    # valores dos protegidos dos estudantes do exemplo não aparecem como texto de atributo
    row = env["df"].iloc[int(env["ft"].train_pos[0])]
    txt = _ctx(env, extract_path(env["ft"], env["ft"].X_train[0], "x", env["eps"], env["cuts"])).render()
    for name in PROTECTED:
        assert name not in txt


def test_03_traceability_every_factor_is_in_the_real_path(env):
    for sp in env["paths"].values():
        ctx = _ctx(env, sp)
        feats = {c.feature for c in sp.conditions}
        assert [c.feature for c in ctx.conditions] == [c.feature for c in sp.conditions]
        assert {c.feature for c in ctx.actionable} <= feats
        lines = [l for l in ctx.blocks["CAMINHO"].splitlines() if re.match(r"\d+\) ", l)]
        assert len(lines) == len(sp.conditions)
        for i, (l, c) in enumerate(zip(lines, ctx.conditions), 1):
            assert l.startswith(f"{i}) {c.text} ")


def test_04_non_actionable_in_path_but_never_in_actionable_block(env):
    seen = False
    for sp in env["paths"].values():
        ctx = _ctx(env, sp)
        for c in (c for c in ctx.conditions if not c.acionavel):
            seen = True
            assert c.text in ctx.blocks["CAMINHO"] and c.text not in ctx.blocks["FATORES ACIONÁVEIS"]
        assert all(env["cat"][f.feature]["acionavel"] for f in ctx.actionable)
    assert seen  # existe pelo menos um caminho real com fator não acionável (credited)
    # o validador rejeita um contexto que ponha um não acionável no bloco de acionáveis
    sp = next(s for s in env["paths"].values() if any("credited" in c.feature for c in s.conditions))
    ctx = _ctx(env, sp)
    bad = dataclasses.replace(ctx, actionable=ctx.actionable + (ActionableFactor("Curricular units 1st sem (credited)", "x", "risco", 0.1),))
    with pytest.raises(ContextValidationError, match="não acionável"):
        validate_context(bad, sp, env["cat"])


def test_05_semantics_flags_verified_and_unverified_stay_literal(env):
    cat = env["cat"]
    assert verbalize_condition("Tuition fees up to date", "<=", 0.5, cat["Tuition fees up to date"]) == "mensalidades em dia: não"
    assert verbalize_condition("Tuition fees up to date", ">", 0.5, cat["Tuition fees up to date"]) == "mensalidades em dia: sim"
    assert verbalize_condition("Debtor", ">", 0.5, cat["Debtor"]) == "devedor: sim"
    assert verbalize_condition("Scholarship holder", "<=", 0.5, cat["Scholarship holder"]) == "bolsista: não"
    # flags confirmadas sem template explícito usam a codificação confirmada
    assert verbalize_condition("Daytime/evening attendance", ">", 0.5, cat["Daytime/evening attendance"]).endswith(": diurno")
    assert verbalize_condition("Daytime/evening attendance", "<=", 0.5, cat["Daytime/evening attendance"]).endswith(": noturno")
    # códigos [?]: texto literal, sem categoria inventada
    t = verbalize_condition("Course", "<=", 9119.5, cat["Course"])
    assert "significado não validado" in t and "9119,50" in t
    # notas [?]: sem escala nem juízo de valor
    g = verbalize_condition("Curricular units 1st sem (grade)", ">", 12.1834, cat["Curricular units 1st sem (grade)"])
    assert g == "nota média do 1º semestre: acima de 12,18"
    assert not re.search(r"\b(alta|baixa|boa|ruim|bom|mau)\b", g)


def test_06_prediction_block_uses_band_and_oof_rate_without_raw_score(env):
    for sp in env["paths"].values():
        ctx = _ctx(env, sp); b1 = ctx.blocks["PREDIÇÃO"]; r = env["rates"][sp.band]
        assert sp.band.upper() in b1.upper() and f"n = {r['n']}" in b1
        assert (f"{100 * r['taxa_observada']:.1f}".replace(".", ",") + "%") in b1
        assert "probabilidade individual calibrada" in b1 and "estimativa" in b1
        # mudar a fração da folha, mantendo a faixa, não altera o texto: o score bruto não é exposto
        other = dataclasses.replace(sp, frac_leaf=0.123456 if sp.band == "baixa" else 0.456789 if sp.band == "média" else 0.987654)
        assert _ctx(env, other).render() == ctx.render()
        assert "0,123" not in ctx.render() and "98,7" not in b1


def test_07_bands_and_rates_come_from_config_and_oof_artifact_only(env):
    assert env["cuts"] == [0.3, 0.7]
    for sp in env["paths"].values():
        assert sp.band == ("baixa" if sp.frac_leaf < 0.3 else "média" if sp.frac_leaf < 0.7 else "alta")
    src = "\n".join(p.read_text(encoding="utf-8") for p in (ROOT / "src" / "context").glob("*.py"))
    assert not any(w in src for w in ("holdout_indices", "load_split", "final=True", "f2_holdout"))
    assert set(env["rates"]) == {"baixa", "média", "alta"}


def test_08_no_invention_numbers_and_wording(env):
    for sp in env["paths"].values():
        ctx = _ctx(env, sp)
        allowed = set()
        for c in sp.conditions:
            thr = c.threshold
            allowed |= {str(int(np.floor(thr))), str(int(np.floor(thr)) + 1), fmt_num(thr)}
        for line in ctx.blocks["CAMINHO"].splitlines():
            if re.match(r"\d+\) ", line):
                body = re.sub(r"\[(risco|protetor|neutra)\]", "", line.split(") ", 1)[1].split(" [")[0])
                nums = re.findall(r"\d+(?:,\d+)?", body.rsplit(":", 1)[-1])  # números depois do rótulo
                assert set(nums) <= allowed, (line, nums, allowed)
        for b in ("CAMINHO", "FATORES ACIONÁVEIS"):
            assert not RECOMMEND.search(ctx.blocks[b]) and not CAUSAL.search(ctx.blocks[b])
        assert not CAUSAL.search(ctx.blocks["PREDIÇÃO"])
        assert "[DIMENSÃO" not in ctx.render() and "[COMPORTAMENTO" not in ctx.render()  # F5/F6 não existem aqui


def test_09_empty_actionable_block_is_valid_and_neutral(env):
    # HIPOTÉTICO: caminho só com atributo não acionável (credited)
    sp = _sp([_cond("Curricular units 1st sem (credited)", "<=", 0.5)], band="baixa", frac=0.1)
    ctx = _ctx(env, sp)
    assert ctx.actionable == ()
    assert "Nenhum fator acionável elegível" in ctx.blocks["FATORES ACIONÁVEIS"] and "não fundamenta nenhuma ação" in ctx.blocks["FATORES ACIONÁVEIS"]
    assert list(ctx.blocks) == list(BLOCKS)


def test_10_credited_described_in_path_but_never_as_action(env):
    n = 0
    for sp in env["paths"].values():
        if not any("credited" in c.feature for c in sp.conditions):
            continue
        n += 1; ctx = _ctx(env, sp)
        assert "credit" in ctx.blocks["CAMINHO"] and "credit" not in ctx.blocks["FATORES ACIONÁVEIS"]
        line = next(l for l in ctx.blocks["CAMINHO"].splitlines() if "credit" in l)
        assert "apenas explicativo (não acionável)" in line
        assert not RECOMMEND.search(line)
    assert n >= 1


def test_11_f3_f4_integration_uses_real_path_per_student(env):
    ft, df = env["ft"], env["df"]
    for i in range(0, len(ft.X_train), 97):
        sp = extract_path(ft, ft.X_train[i], record_id(ft.train_pos[i]), env["eps"], env["cuts"])
        ctx = _ctx(env, sp)
        assert ctx.record_id == sp.record_id == f"UCI-{ft.train_pos[i]:04d}" and ctx.band == sp.band
        assert [c.klass for c in ctx.conditions] == [c.klass for c in sp.conditions]
        assert len(ctx.conditions) == len(ft.model.decision_path(ft.X_train[i:i + 1]).indices) - 1


def test_12_holdout_registry_untouched_by_context_building(env):
    reg = ROOT / env["cfg"]["paths"]["holdout_registry"]
    before = reg.read_text(encoding="utf-8")
    for sp in env["paths"].values():
        _ctx(env, sp)
    assert reg.read_text(encoding="utf-8") == before
    from src.data.split import train_indices

    assert set(env["ft"].train_pos.tolist()) == set(train_indices(env["cfg"])) and len(env["ft"].train_pos) == 3539


def test_13_threshold_conversion_counts_and_grades():
    assert count_condition("<=", 4.5) == "até 4" and count_condition(">", 4.5) == "5 ou mais"
    assert count_condition("<=", 0.5) == "até 0" and count_condition(">", 0.5) == "1 ou mais"
    assert count_condition("<=", 11.5) == "até 11" and count_condition(">", 11.5) == "12 ou mais"
    with pytest.raises(ValueError):
        count_condition("<=", 4.0)  # limiar que não é x,5 não é convertido em silêncio
    assert grade_condition("<=", 10.5) == "até 10,50" and grade_condition(">", 12.1834) == "acima de 12,18"
    assert fmt_num(0.5) == "0,50" and fmt_num(13) == "13,00"


def test_all_real_thresholds_of_count_features_are_half_integers(env):
    for sp in env["paths"].values():
        for c in sp.conditions:
            tpl = env["cat"][c.feature]["template_verbalizacao"]
            if tpl["tipo"] in ("contagem", "binario_sim_nao"):
                assert abs(c.threshold - np.floor(c.threshold) - 0.5) < 1e-9


# ---------------------------------------------------------------- correções da F4 (2026-10-24)
from src.context.templates import interval_text, is_zero_count, reading_note  # noqa: E402
from src.explain.aggregate import aggregate_by_variable  # noqa: E402


def _c(feature, op, thr, fp, fc, parent, child, eps=0.05):
    # HIPOTÉTICO: condição sintética com frações conhecidas
    from src.explain.path import classify
    return Condition(parent, child, feature, thr, op, 0.0, 100, fp, 50, fc, fc - fp, classify(fc - fp, eps))


APP = "Curricular units 1st sem (approved)"
ENR = "Curricular units 1st sem (enrolled)"
TUI = "Tuition fees up to date"
GRD = "Curricular units 1st sem (grade)"


def test_14_legend_text_and_eps(env):
    b2 = _ctx(env, next(iter(env["paths"].values()))).blocks["CAMINHO"]
    assert ("[protetor] = menor fração de evasão observada no treino em relação ao ponto anterior da árvore; "
            "descreve o grupo e não significa que a condição seja benéfica") in b2
    assert "[risco] = a fração de evasão observada no treino aumentou mais de 5 pontos percentuais" in b2
    assert "[neutra] = variação absoluta de até 5 pontos percentuais" in b2
    assert "não efeitos causais, benefícios comprovados nem orientação de ação" in b2
    assert env["eps"] == 0.05


def test_15_intervals_are_the_effective_intersection(env):
    cat = env["cat"]
    assert interval_text(cat[APP], None, 2.5) == "número de unidades curriculares aprovadas no 1º semestre: até 2"      # até 4 e até 2
    assert interval_text(cat[APP], 4.5, 5.5) == "número de unidades curriculares aprovadas no 1º semestre: exatamente 5"  # 5 ou mais e até 5
    assert interval_text(cat[APP], 2.5, 4.5) == "número de unidades curriculares aprovadas no 1º semestre: entre 3 e 4"   # 3 ou mais e até 4
    assert interval_text(cat[APP], 4.5, None) == "número de unidades curriculares aprovadas no 1º semestre: 5 ou mais"
    assert interval_text(cat[GRD], 10.5, 14.2) == "nota média do 1º semestre: acima de 10,50 e até 14,20"  # nota contínua, sem escala
    assert interval_text(cat[GRD], None, 14.2) == "nota média do 1º semestre: até 14,20"
    assert interval_text(cat[TUI], 0.5, None) == "mensalidades em dia: sim" and interval_text(cat[TUI], None, 0.5) == "mensalidades em dia: não"
    with pytest.raises(ValueError):
        interval_text(cat[APP], 5.5, 4.5)  # intervalo vazio: condições incompatíveis
    # a interseção das condições do caminho real = compactação de aggregate_by_variable
    sp = _sp([_c(APP, "<=", 4.5, 0.3, 0.6, 0, 1), _c(APP, "<=", 2.5, 0.6, 0.8, 1, 2)])
    (agg,) = aggregate_by_variable(sp, 0.05)
    assert (agg.lower, agg.upper) == (None, 2.5) and agg.n_conditions == 2


def test_16_net_delta_is_final_minus_initial_not_sum_of_intermediates(env):
    # HIPOTÉTICO: approved (0,32 -> 0,60), mensalidades (0,60 -> 0,40), approved (0,40 -> 0,70)
    sp = _sp([_c(APP, "<=", 4.5, 0.32, 0.60, 0, 1), _c(TUI, ">", 0.5, 0.60, 0.40, 1, 2), _c(APP, "<=", 2.5, 0.40, 0.70, 2, 3)])
    a = aggregate_by_variable(sp, 0.05)
    app = next(x for x in a if x.feature == APP)
    assert app.delta_net == pytest.approx(0.70 - 0.32) and (app.first_parent, app.last_child) == (0, 3) and not app.contiguous
    assert app.delta_net != pytest.approx((0.60 - 0.32) + (0.70 - 0.40))
    assert app.klass == "risco" and next(x for x in a if x.feature == TUI).klass == "protetor"
    # fronteiras do eps: |delta| = 0,05 é neutro
    for d, k in ((0.05, "neutro"), (0.0501, "risco"), (-0.05, "neutro"), (-0.0501, "protetor")):
        (x,) = aggregate_by_variable(_sp([_c(APP, "<=", 4.5, 0.30, 0.30 + d, 0, 1)]), 0.05)
        assert x.klass == k


def test_17_neutral_aggregates_and_zero_counts_are_omitted_from_actionable(env):
    # HIPOTÉTICO: approved neutro (+0,03) e enrolled "até 0" (protetor): nenhum entra no bloco de acionáveis
    sp = _sp([_c(APP, "<=", 4.5, 0.30, 0.33, 0, 1), _c(ENR, "<=", 0.5, 0.33, 0.10, 1, 2)], band="baixa", frac=0.1)
    ctx = _ctx(env, sp)
    assert ctx.actionable == () and "Nenhum fator acionável elegível" in ctx.blocks["FATORES ACIONÁVEIS"]
    assert "número de unidades curriculares aprovadas" in ctx.blocks["CAMINHO"] and "nenhuma unidade curricular inscrita" in ctx.blocks["CAMINHO"]
    assert is_zero_count(env["cat"][ENR], None, 0.5) and not is_zero_count(env["cat"][ENR], 0.5, None)
    assert not is_zero_count(env["cat"][TUI], None, 0.5)


def test_18_actionable_block_has_two_lists_one_line_per_variable(env):
    n_both = 0
    for sp in env["paths"].values():
        ctx = _ctx(env, sp); b2, b3 = ctx.blocks["CAMINHO"], ctx.blocks["FATORES ACIONÁVEIS"]
        assert len([l for l in b2.splitlines() if re.match(r"\d+\) ", l)]) == len(sp.conditions)  # CAMINHO completo, sem compactação
        feats = [f.feature for f in ctx.actionable]
        assert len(feats) == len(set(feats))  # no máximo uma linha por variável
        if ctx.actionable:
            assert "com fração de evasão maior [risco]:" in b3 and "com fração de evasão menor [protetor]:" in b3
            n_both += 1
        assert all(f.klass in ("risco", "protetor") for f in ctx.actionable)
        lines = [l for l in b3.splitlines() if l.startswith("- ")]
        assert len(lines) == len(ctx.actionable) + sum(1 for l in lines if l == "- nenhum")
    assert n_both >= 1


def test_19_zero_count_verbalization_and_reading_note(env):
    cat = env["cat"]
    assert verbalize_condition(ENR, "<=", 0.5, cat[ENR]) == "nenhuma unidade curricular inscrita no 1º semestre"
    assert verbalize_condition(ENR, ">", 0.5, cat[ENR]) == "número de unidades curriculares inscritas no 1º semestre: 1 ou mais"
    assert "favorável" in reading_note(cat[ENR], "<=", 0.5, "protetor") and "menor fração" in reading_note(cat[ENR], "<=", 0.5, "protetor")
    assert "maior fração" in reading_note(cat[ENR], "<=", 0.5, "risco")  # a nota não afirma "menor" quando a classe é risco
    assert reading_note(cat[ENR], ">", 0.5, "protetor") is None and reading_note(cat[ENR], "<=", 4.5, "protetor") is None
    assert reading_note(cat[GRD], "<=", 0.5, "protetor") is None and reading_note(cat[TUI], "<=", 0.5, "protetor") is None
    sp = _sp([_c(ENR, "<=", 0.5, 0.77, 0.43, 0, 1)], band="baixa", frac=0.1)
    b2 = _ctx(env, sp).blocks["CAMINHO"]
    assert "   Nota: Esta divisão separa um grupo com menor fração de evasão; isso descreve o grupo e não indica que a condição seja favorável." in b2


def test_20_examples_are_the_same_six_training_students(env):
    from src.context.build_f4 import FIXED_EXAMPLES
    txt = (ROOT / env["cfg"]["f4"]["examples_file"]).read_text(encoding="utf-8")
    ids = re.findall(r"^## Exemplo \d — .* — (UCI-\d{4})$", txt, re.M)
    assert ids == ["UCI-3023", "UCI-2050", "UCI-3854", "UCI-3586", "UCI-0284", "UCI-4326"]
    assert ids == [record_id(p) for _, p, _ in FIXED_EXAMPLES]
    ft = env["ft"]
    for _, pos, leaf in FIXED_EXAMPLES:
        idx = int(np.flatnonzero(ft.train_pos == pos)[0])
        assert int(ft.model.apply(ft.X_train[idx:idx + 1])[0]) == leaf  # são registos de treino, nas mesmas folhas
    low = txt.lower()
    assert not any(re.search(p, low) for p in protected_patterns(env["cat"]))


def test_21_human_contact_line_only_in_high_band_without_citations(env):
    for sp in env["paths"].values():
        b4 = _ctx(env, sp).blocks["LIMITAÇÕES E POLÍTICA"]
        assert ("encaminhamento a contato humano" in b4) == (sp.band == "alta")
        assert "Art." not in b4 and "§" not in b4
