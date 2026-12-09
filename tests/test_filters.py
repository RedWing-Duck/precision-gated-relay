"""Task 2 acceptance checks (Section 5)."""
from functools import lru_cache

import numpy as np
import pytest

from src import filters


@lru_cache
def exact():
    return {(r["a"], r["q_ratio"]): r for r in filters.exact_sweep()}


@lru_cache
def sim_summary():
    sim = filters.simulate()
    return sim, {(r["filter"], r["scale"]): r for r in filters.summarize(sim)}


def test_riccati_iteration_matches_closed_form():
    a, qa, r = np.meshgrid(filters.EXACT_A, filters.EXACT_QRATIO, filters.EXACT_R[::100], indexing="ij")
    np.testing.assert_allclose(filters.steady_state_gain(a, qa, r),
                               filters.steady_state_gain_closed(a, qa, r), atol=1e-12)


@pytest.mark.parametrize("ratio", filters.EXACT_QRATIO)
def test_exact_random_walk_monotone(ratio):
    assert not exact()[(1.0, ratio)]["bump"]


@pytest.mark.parametrize("a", [0.99, 0.9, 0.5])
@pytest.mark.parametrize("ratio", [1e-3, 0.1, 1.0])
def test_exact_gauss_markov_monotone_when_not_overestimated(a, ratio):
    assert not exact()[(a, ratio)]["bump"]


BUMP_CASES = [(a, q) for a in (0.99, 0.9, 0.5) for q in (10.0, 1e3)]


@pytest.mark.parametrize("a,ratio", [
    pytest.param(a, q, marks=pytest.mark.xfail(strict=True, reason=(
        "Known deviation: for a=0.99, q_a/q=1000 the bump peaks at r ~ 2e6, outside the "
        "specified sweep r <= 1e5; see test_exact_gauss_markov_bump_wide_range")))
    if (a, q) == (0.99, 1e3) else (a, q)
    for a, q in BUMP_CASES])
def test_exact_gauss_markov_bump_when_overestimated(a, ratio):
    assert exact()[(a, ratio)]["bump"]


@pytest.mark.parametrize("a,ratio", BUMP_CASES)
def test_exact_gauss_markov_bump_wide_range(a, ratio):
    assert exact()[(a, ratio)]["bump_wide_range"]


def test_filter_b_1x_monotone():
    _, s = sim_summary()
    assert s[("B", 1.0)]["max_consecutive_rise"] < 0.02


def test_filter_b_10x_peak():
    _, s = sim_summary()
    r = s[("B", 10.0)]
    assert r["bump"]
    assert r["peak"] == pytest.approx(0.74, rel=0.15)
    assert 5 <= r["peak_sigma_m"] <= 15


def test_filter_b_100x_peak():
    _, s = sim_summary()
    r = s[("B", 100.0)]
    assert r["bump"]
    assert r["peak"] == pytest.approx(2.0, rel=0.15)
    assert 15 <= r["peak_sigma_m"] <= 35


@pytest.mark.parametrize("scale", filters.SCALES)
def test_filter_a_no_bump_in_usable_range(scale):
    _, s = sim_summary()
    assert not s[("A", scale)]["bump_usable"]


def test_filter_b_sim_matches_exact_formula():
    sim, _ = sim_summary()
    exact_b = filters.exact_filter_b(sim["sigma_m"], sim["scales"])
    np.testing.assert_allclose(sim["B"]["rms"], exact_b, rtol=0.05)
