"""Task 1 acceptance checks (Section 5)."""
from functools import lru_cache

import numpy as np
import pytest

from src import relay


@lru_cache
def mc():
    return relay.run_monte_carlo()


def test_floor():
    assert relay.floor_and_peak()["floor"] == pytest.approx(0.0100, abs=1e-6)


def test_peak():
    fp = relay.floor_and_peak()
    assert fp["peak_grid"] == pytest.approx(0.0929, abs=1e-3)
    assert fp["peak"] == pytest.approx(0.0929, abs=1e-3)
    assert fp["peak_pi"] == pytest.approx(0.688, rel=0.01)


def test_window_edges():
    edges = relay.window_edges()
    assert len(edges) == 2
    assert edges[0] == pytest.approx(0.111, abs=1e-3)
    assert edges[1] == pytest.approx(4.00, abs=1e-3)


@pytest.mark.parametrize("label", ["fixed_prior", "optimal"])
def test_simulated_variance_matches_closed_form(label):
    m = mc()[label]
    assert np.all(np.abs(m["variance_rel_err"]) < 0.02), m["variance_rel_err"]


@pytest.mark.parametrize("label", ["fixed_prior", "optimal"])
def test_simulated_escape_matches_erfc(label):
    m = mc()[label]
    assert np.all(np.abs(m["escape_abs_err"]) < 0.01), m["escape_abs_err"]


def test_escape_special_points():
    # The spec's "floor" value 0.066 is reproduced at Pi_s = 0.01, the lowest simulated
    # precision (sigma^2 = 0.0148 there). At the true floor Pi_s -> 0 it is 0.025.
    assert relay.escape_probability(relay.variance(0.01)) == pytest.approx(0.066, abs=0.01)
    assert relay.escape_probability(relay.floor_and_peak()["peak"]) == pytest.approx(0.46, abs=0.01)
    assert relay.escape_probability(relay.variance(100.0)) == pytest.approx(0.010, abs=0.01)
    assert relay.escape_probability(relay.floor_and_peak()["floor"]) == pytest.approx(0.0253, abs=1e-3)


def test_optimal_gain_variance_decreasing():
    grid = np.logspace(-8, 2, 10_000)
    ov = relay.optimal_variance(grid)
    assert np.all(np.diff(ov) < 0)
    assert ov[0] == pytest.approx(0.0100, rel=0.02)
    assert relay.optimal_variance(100.0) == pytest.approx(0.0073, rel=0.02)


@pytest.mark.parametrize("pi_s", [0.01, 0.688, 4, 100])
def test_optimal_gain_brute_force(pi_s):
    assert relay.brute_force_optimal_gain(pi_s) == pytest.approx(float(relay.optimal_gain(pi_s)), abs=1e-6)


def test_existence_threshold_values():
    assert relay.existence_threshold(eps=1.0) == 50
    assert relay.existence_threshold(eps=0.5) == 25
    assert relay.existence_threshold(eps=2.0) == 100


def test_existence_classification():
    rows = relay.existence_check()
    assert len(rows) == 6
    for r in rows:
        assert r["bump"] == r["predicted_bump"], r
    assert relay.rise_above_floor(1.0, 45.0) > 0
    assert relay.rise_above_floor(1.0, 55.0) <= 0


def test_incongruent_bias():
    # Mean offset from a short simulation with eta != z* matches Eq. 2.6.
    rng = np.random.default_rng(0)
    pi, d, dt = 1.0, 0.3, 0.005
    g = float(relay.gain_fixed_prior(pi))
    z = np.zeros(2000)
    acc = 0.0
    n = 0
    for k in range(6000):
        z = z - relay.LAM * z * dt + g * (d - z) * dt + g * np.sqrt(dt / pi) * rng.standard_normal(z.size) \
            + np.sqrt(2 * relay.SIGMA * dt) * rng.standard_normal(z.size)
        if k > 2000:
            acc += z.mean()
            n += 1
    assert acc / n == pytest.approx(float(relay.incongruent_bias(pi, d)), abs=0.005)
