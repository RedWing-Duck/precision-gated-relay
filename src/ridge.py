"""Task 3: ridge regression comparison.

Asymptotic ridge risk with isotropic features (Eq. 2.8), validated by direct
simulation; sample-wise double descent under a miscalibrated prior, the
threshold prior fraction c*, and the calibrate-then-freeze experiment.
"""
from __future__ import annotations

import numpy as np

from . import common, relay

D = 200
R2 = 1.0          # ||beta||^2
NOISE = 0.25      # sigma^2
ND_GRID = np.logspace(np.log10(0.05), np.log10(20), 3000)
C_FIGURE = (0.01, 0.1, 1.0)
SNRS = (0.5, 1.0, 4.0, 10.0, 40.0)
INTERP_ND = (0.5, 0.8, 0.95, 1.0, 1.05, 1.2, 2.0, 5.0)
FREEZE_N0 = (5, 6, 7, 8, 10, 20, 50)


# ------------------------------------------------------------------ theory
def stieltjes(z, gamma):
    """Marchenko-Pastur Stieltjes transform m(z) for aspect ratio gamma (real z < 0)."""
    t = 1 - gamma - z
    return (t - np.sqrt(t * t - 4 * gamma * z)) / (2 * gamma * z)


def risk(gamma, lam, r2=R2, noise=NOISE):
    """Eq. 2.8: asymptotic E||w_hat - beta||^2 with m' by central finite difference."""
    gamma = np.asarray(gamma, float)
    lam = np.asarray(lam, float)
    h = 1e-5 * lam
    m = stieltjes(-lam, gamma)
    dm = (stieltjes(-lam + h, gamma) - stieltjes(-lam - h, gamma)) / (2 * h)
    return r2 * lam**2 * dm + noise * gamma * (m - lam * dm)


def lam_for_prior(c, gamma, r2=R2, noise=NOISE):
    """Per-sample penalty for a prior at fraction c of the true precision."""
    return c * gamma * noise / r2


def risk_curve(c, nd=ND_GRID, r2=R2, noise=NOISE):
    gamma = 1 / np.asarray(nd)
    return risk(gamma, lam_for_prior(c, gamma, r2, noise), r2, noise)


def curve_has_bump(err_by_nd):
    """Risk ordered by increasing n/d (more data = more precision); any rise is a bump."""
    return common.max_rise(err_by_nd, rel_tol=1e-9) > 0


def threshold_c(snr, tol=1e-6):
    """Largest c with a bump, by bisection (bump exists for c below c*)."""
    r2, noise = 1.0, 1.0 / snr
    bump = lambda c: curve_has_bump(risk_curve(c, r2=r2, noise=noise))
    lo, hi = 1e-4, 1.0
    assert bump(lo) and not bump(hi)
    while hi - lo > tol:
        mid = 0.5 * (lo + hi)
        lo, hi = (mid, hi) if bump(mid) else (lo, mid)
    return 0.5 * (lo + hi)


def frozen_penalty_curve(n0_over_d, nd=ND_GRID, r2=R2, noise=NOISE):
    """Penalty tuned optimally at n0 (lambda* = gamma0 sigma^2 / r^2) then held fixed while n varies."""
    lam0 = (1 / n0_over_d) * noise / r2
    return risk(1 / np.asarray(nd), np.full(len(nd), lam0), r2, noise)


# ------------------------------------------------------------------ simulation
def fit_ridge(x, y, lam):
    n, d = x.shape
    if n >= d:
        w = np.linalg.solve(x.T @ x / n + lam * np.eye(d), x.T @ y / n)
    else:  # equivalent dual form, better conditioned when n < d
        w = x.T @ np.linalg.solve(x @ x.T / n + lam * np.eye(n), y / n)
    return w


def simulate_risk(n, lam, trials, rng, d=D, r2=R2, noise=NOISE):
    errs, train = [], []
    for _ in range(trials):
        beta = rng.standard_normal(d)
        beta *= np.sqrt(r2) / np.linalg.norm(beta)
        x = rng.standard_normal((n, d))
        y = x @ beta + np.sqrt(noise) * rng.standard_normal(n)
        w = fit_ridge(x, y, lam)
        errs.append(np.sum((w - beta) ** 2))
        train.append(np.mean((y - x @ w) ** 2))
    errs, train = np.array(errs), np.array(train)
    return dict(test=errs.mean(), test_se=errs.std(ddof=1) / np.sqrt(trials),
                train=train.mean(), train_se=train.std(ddof=1) / np.sqrt(trials))


def validate(trials=300):
    rng = common.rng("ridge_validate")
    rows = []
    for lam in (0.01, 0.2):
        for n in (100, 200, 400):
            sim = simulate_risk(n, lam, trials, rng)
            th = float(risk(D / n, lam))
            rows.append(dict(lam=lam, n=n, theory=th, sim=sim["test"], sim_se=sim["test_se"],
                             rel_err=sim["test"] / th - 1))
    return rows


def interpolation_sim(c=0.001, trials=40):
    rng = common.rng("ridge_interp")
    rows = []
    for nd in INTERP_ND:
        n = int(round(nd * D))
        gamma = D / n
        lam = float(lam_for_prior(c, gamma))
        sim = simulate_risk(n, lam, trials, rng)
        rows.append(dict(n_over_d=nd, n=n, lam=lam, theory=float(risk(gamma, lam)), **sim))
    return rows


# ------------------------------------------------------------------ figures
def make_figures(res):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(1, 2, figsize=(11, 4.2))
    ax = axes[0]
    for col, c in zip(common.COLORS, C_FIGURE):
        ax.plot(ND_GRID, risk_curve(c), color=col, lw=2, label=f"c = {c:g}")
    for r in res["interpolation"]:
        ax.errorbar(r["n_over_d"], r["test"], yerr=2 * r["test_se"], fmt="o", ms=4, color=common.MUTED,
                    mfc="white")
    ax.plot(ND_GRID, risk_curve(0.001), color=common.MUTED, lw=1, ls=":")
    ax.plot([], [], "o:", color=common.MUTED, mfc="white", lw=1, label="c = 0.001: theory / simulated")
    ax.set(xscale="log", yscale="log", xlabel="samples per dimension n/d  →  more data",
           ylabel="test error ||ŵ − β||²", title="Ridge: prior at fraction c of true precision")
    ax.legend(fontsize=8, frameon=False)
    common.style_axes(ax)

    ax = axes[1]
    pis = np.logspace(-2, 2, 1000)
    for col, c in zip(common.COLORS, C_FIGURE):
        pp = c * relay.LAM / relay.SIGMA
        ax.plot(pis, relay.variance(pis, pi_prior=pp), color=col, lw=2, label=f"Π_prior = {pp:g}")
    ax.plot(pis, relay.optimal_variance(pis), color=common.INK, ls="--", lw=1.5, label="optimal G*")
    ax.set(xscale="log", xlabel="sensory precision Π_s", ylabel="σ²_z",
           title="Relay with Π_prior = c · λ_sim/Σ_sim")
    ax.legend(fontsize=8, frameon=False)
    common.style_axes(ax)
    common.save_fig(fig, "task3_ridge_vs_relay")
    plt.close(fig)

    fig, axes = plt.subplots(1, 2, figsize=(11, 4.2))
    ax = axes[0]
    ax.plot(res["snr"], res["c_star"], "o-", color=common.COLORS[0], lw=2, ms=6)
    for s, c in zip(res["snr"], res["c_star"]):
        ax.annotate(f"{c:.3f}", (s, c), textcoords="offset points", xytext=(4, 6), fontsize=8)
    ax.set(xscale="log", xlabel="SNR ||β||²/σ²", ylabel="threshold c*",
           title="Bump exists for c < c*")
    common.style_axes(ax)
    ax = axes[1]
    for col, n0 in zip(common.COLORS, FREEZE_N0):
        ax.plot(ND_GRID, frozen_penalty_curve(n0), color=col, lw=1.6, label=f"n₀/d = {n0}")
    ax.set(xscale="log", yscale="log", xlabel="n/d", ylabel="test error",
           title="Calibrate at n₀, then freeze the penalty")
    ax.legend(fontsize=8, frameon=False, ncol=2)
    common.style_axes(ax)
    common.save_fig(fig, "task3_threshold_and_freeze")
    plt.close(fig)


def main():
    res = dict(params=dict(d=D, r2=R2, noise=NOISE, seeds={k: common.SEEDS[k] for k in
                                                          ("ridge_validate", "ridge_interp")}))
    res["validation"] = validate()
    res["curve_bumps"] = {str(c): bool(curve_has_bump(risk_curve(c))) for c in C_FIGURE}
    res["snr"] = list(SNRS)
    res["c_star"] = [threshold_c(s) for s in SNRS]
    interp = interpolation_sim()
    res["interpolation"] = interp
    res["interp_peak_nd"] = max(interp, key=lambda r: r["test"])["n_over_d"]
    freeze = []
    for n0 in FREEZE_N0:
        e = frozen_penalty_curve(n0)
        bump = bool(curve_has_bump(e))
        freeze.append(dict(n0_over_d=n0, bump=bump,
                           peak_nd=float(ND_GRID[np.argmax(e - np.minimum.accumulate(e))]) if bump else None))
    res["freeze"] = freeze
    make_figures(res)
    common.save_results("task3_ridge", res)
    return res


if __name__ == "__main__":
    import json
    print(json.dumps(main(), indent=1, default=common._to_builtin))
