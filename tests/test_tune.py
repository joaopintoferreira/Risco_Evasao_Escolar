import numpy as np

from src.models import tune
from src.models.band_rates import band_of


def test_candidates_are_deterministic_and_bounded():
    for kind, n in (("RF", tune.N_RF), ("XGB", tune.N_XGB)):
        a, b = tune.candidates(kind, 42), tune.candidates(kind, 42)
        assert a == b
        assert 1 < len(a) <= n + 1  # configuração anterior + no máximo n sorteadas


def test_previous_config_is_first_candidate_and_space_is_respected():
    for kind, space, prev in (("RF", tune.RF_SPACE, tune.RF_PREVIOUS), ("XGB", tune.XGB_SPACE, tune.XGB_PREVIOUS)):
        cands = tune.candidates(kind, 42)
        assert cands[0] == prev
        for c in cands:
            assert set(c) == set(space)
            assert all(c[k] in space[k] for k in c)


def test_budget_constants_were_declared_before_running():
    assert (tune.N_RF, tune.N_XGB, tune.TIME_BUDGET_S) == (15, 25, 900)


def test_band_of_boundaries():
    cuts = [0.3, 0.7]
    assert band_of(0.2999, cuts) == "baixa" and band_of(0.3, cuts) == "média"
    assert band_of(0.6999, cuts) == "média" and band_of(0.7, cuts) == "alta" and band_of(1.0, cuts) == "alta"
