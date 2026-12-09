"""Task 4C: pre-registered analytic predictions and the analysis machinery (run before training)."""
import numpy as np
import pytest

from src import gru_weak_prior as c


@pytest.mark.parametrize("row", c.check_prediction_table(), ids=lambda r: f"k{r['k']:g}-{r['quantity']}")
def test_prediction_table(row):
    # Each exact value rounds to the printed figure (the table is printed to 3-4 significant figures).
    assert row["match"], row


def test_k1_gain_is_optimal_gain():
    p = np.logspace(-2, 2, 50)
    np.testing.assert_allclose(c.gain_k(p, 1.0), c.relay.optimal_gain(p), rtol=1e-12)


def _linear_filter(g, lam=1.0, dt=0.05, pi=1.0, b=64, t=2000, seed=0):
    """Discrete fixed-gain estimator of an OU latent; returns error and injected noise."""
    rng = np.random.default_rng(seed)
    sigma = 0.01
    a = np.exp(-lam * dt)
    x = np.zeros((b, t))
    xk = np.sqrt(sigma / lam) * rng.standard_normal(b)
    for k in range(t):
        if k:
            xk = a * xk + np.sqrt(sigma / lam * (1 - a * a)) * rng.standard_normal(b)
        x[:, k] = xk
    nu = rng.standard_normal((b, t)) / np.sqrt(pi * dt)
    s = x + nu
    zh = np.zeros((b, t))
    z = np.zeros(b)
    for k in range(t):
        z = z + dt * (-lam * z + g * (s[:, k] - z))
        zh[:, k] = z
    return zh - x, nu


def test_noise_probe_recovers_linear_gain():
    g = 0.5
    e, nu = _linear_filter(g)
    h = c.noise_impulse_response(e, nu, lags=300)
    _, g_noise = c.noise_gain(h)
    assert g_noise == pytest.approx(g, rel=0.1)
    assert c.linear_noise_fraction(e, nu, h) > 0.8


def test_amended_guard_clean_for_every_arm():
    for k in c.ARMS.values():
        assert not any(r["flag"] for r in c.guard(k))


def test_as_written_pooled_guard_flags_lowest_precisions():
    # Documents why the guard was amended: the pooled tail sits below single-precision tails at Pi_s <= 0.019.
    pooled = c.pooled_training_percentiles(1.0, n=400_000)[-1]
    tails = [c.abs_gauss_percentiles(c.input_sd(p, 0.01))[-1] for p in c.TEST_PIS]
    flagged = [p for p, t in zip(c.TEST_PIS, tails) if t > pooled]
    assert flagged and max(flagged) < 0.02


def _rows(y, se=1e-5):
    return [dict(variance=v, variance_se=se) for v in y]


def test_classify_detects_consistent_bump():
    y = c.variance_k(c.TEST_PIS, 10)
    res = c.classify_arm([_rows(y), _rows(y * 1.001)])
    assert res["bump"] and res["criterion1"] and res["criterion2"] and res["criterion3"]


def test_classify_rejects_monotone_and_small_bump():
    assert not c.classify_arm([_rows(c.variance_k(c.TEST_PIS, 1))] * 2)["bump"]
    # k = 3 peaks only ~7% above the Pi_s = 0.01 value: fails criterion 3 even when resolved.
    res = c.classify_arm([_rows(c.variance_k(c.TEST_PIS, 3))] * 2)
    assert res["criterion1"] and not res["criterion3"] and not res["bump"]


def test_outcome_rules():
    def arm(bump, ok=True, flag=False):
        return dict(classification=dict(bump=bump), comparison=dict(within_tolerance=ok), guard=[dict(flag=flag)])
    assert c.outcome(dict(C1=arm(False), C3=arm(False), C10=arm(True), C100=arm(True))) == "Confirmed"
    assert c.outcome(dict(C1=arm(False), C3=arm(False), C10=arm(True, ok=False), C100=arm(True))) == "Partially confirmed"
    assert c.outcome(dict(C1=arm(False), C3=arm(False), C10=arm(False), C100=arm(False))) == "Not confirmed"
    assert c.outcome(dict(C1=arm(True), C3=arm(False), C10=arm(True), C100=arm(True))) == "Invalid"
