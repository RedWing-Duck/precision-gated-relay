"""Task 3 acceptance checks (Section 5)."""
from functools import lru_cache

import numpy as np
import pytest

from src import ridge


@lru_cache
def interp():
    return {r["n_over_d"]: r for r in ridge.interpolation_sim()}


def test_formula_matches_simulation():
    rows = ridge.validate()
    assert len(rows) == 6
    for r in rows:
        assert abs(r["rel_err"]) < 0.03, r


def test_stieltjes_matches_empirical_spectrum():
    rng = np.random.default_rng(1)
    d, n, lam = 400, 800, 0.3
    x = rng.standard_normal((n, d))
    ev = np.linalg.eigvalsh(x.T @ x / n)
    assert np.mean(1 / (ev + lam)) == pytest.approx(ridge.stieltjes(-lam, d / n), rel=0.01)


def test_c1_curve_monotone():
    assert not ridge.curve_has_bump(ridge.risk_curve(1.0))


@pytest.mark.parametrize("c", [0.01, 0.1])
def test_small_c_curves_bump(c):
    assert ridge.curve_has_bump(ridge.risk_curve(c))


@pytest.mark.parametrize("snr,expected", list(zip(ridge.SNRS, (0.27, 0.21, 0.15, 0.13, 0.12))))
def test_threshold_c_star(snr, expected):
    assert ridge.threshold_c(snr) == pytest.approx(expected, abs=0.01)


def test_training_mse_interpolates():
    for nd in (0.5, 0.8, 0.95):
        assert interp()[nd]["train"] < 1e-3


def test_test_error_peak_at_interpolation_threshold():
    rows = interp()
    peak = max(rows.values(), key=lambda r: r["test"])["n_over_d"]
    assert 0.95 <= peak <= 1.05


@pytest.mark.parametrize("n0", ridge.FREEZE_N0)
def test_calibrate_then_freeze(n0):
    assert ridge.curve_has_bump(ridge.frozen_penalty_curve(n0)) == (n0 >= 7)
