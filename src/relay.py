"""Task 1: relay check.

Closed-form steady state of the precision-gated relay (Eqs. 2.1-2.6), its
Euler-Maruyama simulation, the optimal-gain comparison and the existence
condition for the variance bump.
"""
from __future__ import annotations

import numpy as np
from scipy.optimize import brentq, minimize_scalar
from scipy.special import erfc

from . import common

# Default parameters (Section 2 / 3.1).
LAM = 1.0        # lambda_sim
EPS = 1.0        # epsilon_Q
PI_PRIOR = 1.0   # Pi_prior
SIGMA = 0.01     # Sigma_sim
R2_BASIN = 0.05  # R^2_basin

SIM_PRECISIONS = [0.01, 0.05, 0.111, 0.3, 0.688, 1.5, 4, 10, 100]
MC = dict(trials=4000, dt=0.005, burn_in=15.0, run_length=60.0)


# ---------------------------------------------------------------- closed forms
def gain_fixed_prior(pi_s, eps=EPS, pi_prior=PI_PRIOR):
    """G = eps_Q * K_s with K_s = Pi_s / (Pi_s + Pi_prior)."""
    pi_s = np.asarray(pi_s, float)
    return eps * pi_s / (pi_s + pi_prior)


def variance_for_gain(g, pi_s, lam=LAM, sigma=SIGMA):
    """Steady-state variance for a fixed total gain G (Section 2.3)."""
    return (sigma + 0.5 * np.asarray(g) ** 2 / np.asarray(pi_s)) / (lam + np.asarray(g))


def variance(pi_s, lam=LAM, eps=EPS, pi_prior=PI_PRIOR, sigma=SIGMA):
    """Eq. 2.2: congruent steady-state variance of z."""
    return variance_for_gain(gain_fixed_prior(pi_s, eps, pi_prior), pi_s, lam, sigma)


def optimal_gain(pi_s, lam=LAM, sigma=SIGMA):
    """Eq. 2.3: G*(Pi_s)."""
    pi_s = np.asarray(pi_s, float)
    # sqrt(lam^2 + 2 Sigma Pi) - lam, rewritten to avoid cancellation at small Pi_s.
    return 2 * sigma * pi_s / (np.sqrt(lam**2 + 2 * sigma * pi_s) + lam)


def optimal_variance(pi_s, lam=LAM, sigma=SIGMA):
    """Eq. 2.3: minimum variance G*/Pi_s."""
    pi_s = np.asarray(pi_s, float)
    return optimal_gain(pi_s, lam, sigma) / pi_s


def escape_probability(var, r2_basin=R2_BASIN):
    """Eq. 2.5: stationary fraction of time with |z - z*| > R_basin."""
    return erfc(np.sqrt(r2_basin) / (np.sqrt(2) * np.sqrt(np.asarray(var))))


def incongruent_bias(pi_s, eta_minus_target, lam=LAM, eps=EPS, pi_prior=PI_PRIOR):
    """Eq. 2.6: mean offset z_bar - z* when eta != z*."""
    g = gain_fixed_prior(pi_s, eps, pi_prior)
    return g * eta_minus_target / (lam + g)


def existence_threshold(lam=LAM, eps=EPS, sigma=SIGMA):
    """Eq. 2.4: the bump exists iff Pi_prior is below this value."""
    return eps * lam / (2 * sigma)


# ---------------------------------------------------------------- analysis
def floor_and_peak(**kw):
    floor = float(variance(1e-8, **kw))
    grid = np.logspace(-8, 8, 8000)
    v = variance(grid, **kw)
    i = int(np.argmax(v))
    # Polish the grid maximum (grid spacing is ~0.5% in Pi_s).
    lo, hi = grid[max(i - 1, 0)], grid[min(i + 1, len(grid) - 1)]
    res = minimize_scalar(lambda lp: -variance(10**lp, **kw), bounds=(np.log10(lo), np.log10(hi)),
                          method="bounded", options=dict(xatol=1e-12))
    return dict(floor=floor, peak_grid=float(v[i]), peak_pi_grid=float(grid[i]),
                peak=float(-res.fun), peak_pi=float(10**res.x))


def window_edges(r2=R2_BASIN, **kw):
    """Pi_s where sigma_z^2 crosses R^2_basin (brentq on grid sign changes)."""
    grid = np.logspace(-2, 2, 1000)
    f = lambda p: variance(p, **kw) - r2
    vals = f(grid)
    idx = np.where(np.sign(vals[:-1]) != np.sign(vals[1:]))[0]
    return [brentq(f, grid[i], grid[i + 1], xtol=1e-14) for i in idx]


def rise_above_floor(eps, pi_prior, lam=LAM, sigma=SIGMA, n=200_001):
    grid = np.logspace(-8, 8, n)
    v = variance(grid, lam=lam, eps=eps, pi_prior=pi_prior, sigma=sigma)
    floor = variance(1e-8, lam=lam, eps=eps, pi_prior=pi_prior, sigma=sigma)
    return float(v.max() - floor)


def existence_check():
    rows = []
    for eps in (0.5, 1.0, 2.0):
        thr = existence_threshold(eps=eps)
        tests = [0.9 * thr, 1.1 * thr]  # for eps_Q = 1 these are 45 and 55
        for pp in tests:
            rise = rise_above_floor(eps, pp)
            rows.append(dict(eps=eps, threshold=thr, pi_prior=pp, rise=rise,
                             bump=bool(rise > 1e-12 * SIGMA / LAM),
                             predicted_bump=bool(pp < thr)))
    return rows


def brute_force_optimal_gain(pi_s, lam=LAM, sigma=SIGMA):
    """Minimise the variance over a dense grid of G, then over a fine grid around the minimum."""
    coarse = np.linspace(0, 5, 500_001)
    i = int(np.argmin(variance_for_gain(coarse, pi_s, lam, sigma)))
    step = coarse[1] - coarse[0]
    fine = np.linspace(max(coarse[i] - 2 * step, 0), coarse[i] + 2 * step, 400_001)
    return float(fine[np.argmin(variance_for_gain(fine, pi_s, lam, sigma))])


# ---------------------------------------------------------------- simulation
def simulate(precisions, gains, trials=MC["trials"], dt=MC["dt"], burn_in=MC["burn_in"],
             run_length=MC["run_length"], lam=LAM, sigma=SIGMA, r2=R2_BASIN, seed_name="relay_mc"):
    """Euler-Maruyama of Eq. 2.1 (congruent, eta = z* = 0), vectorised over trials and precisions.

    Burn-in `burn_in` time units, then statistics over `run_length` further time units.
    Returns per-precision variance, escape fraction and their standard errors (across trials).
    """
    rng = common.rng(seed_name)
    pi = np.asarray(precisions, float)[:, None]
    g = np.asarray(gains, float)[:, None]
    n_burn = int(round(burn_in / dt))
    n_rec = int(round(run_length / dt))
    r = np.sqrt(r2)
    z = np.zeros((len(pi), trials))
    s2 = np.zeros_like(z)
    esc = np.zeros_like(z)
    sens_sd = g * np.sqrt(dt / pi)
    int_sd = np.sqrt(2 * sigma * dt)
    for k in range(n_burn + n_rec):
        noise = sens_sd * rng.standard_normal(z.shape) + int_sd * rng.standard_normal(z.shape)
        z = z - (lam + g) * z * dt + noise
        if k >= n_burn:
            s2 += z * z
            esc += np.abs(z) > r
    s2 /= n_rec
    esc /= n_rec
    return dict(
        variance=s2.mean(1), variance_se=s2.std(1, ddof=1) / np.sqrt(trials),
        escape=esc.mean(1), escape_se=esc.std(1, ddof=1) / np.sqrt(trials),
    )


def run_monte_carlo():
    p = np.array(SIM_PRECISIONS, float)
    out = {}
    for label, gains, seed in (("fixed_prior", gain_fixed_prior(p), "relay_mc"),
                               ("optimal", optimal_gain(p), "relay_mc_optimal")):
        sim = simulate(p, gains, seed_name=seed)
        var_cf = variance_for_gain(gains, p)
        out[label] = dict(
            precision=p, gain=gains, variance_closed=var_cf, variance_sim=sim["variance"],
            variance_sim_se=sim["variance_se"], variance_rel_err=sim["variance"] / var_cf - 1,
            escape_closed=escape_probability(var_cf), escape_sim=sim["escape"],
            escape_sim_se=sim["escape_se"],
            escape_abs_err=sim["escape"] - escape_probability(var_cf),
        )
    return out


# ---------------------------------------------------------------- figures
def make_figures(mc, fp, edges, existence):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    grid = np.logspace(-2, 2, 1000)
    c0, c1, c2 = common.COLORS[:3]

    # Figure 1: variance and escape vs precision, window shaded, MC overlaid.
    fig, axes = plt.subplots(1, 2, figsize=(10, 4))
    ax = axes[0]
    ax.axvspan(edges[0], edges[1], color=c1, alpha=0.12, lw=0,
               label="window σ² > R²")
    ax.plot(grid, variance(grid), color=c0, lw=2, label="fixed prior")
    ax.plot(grid, optimal_variance(grid), color=c2, lw=2, label="optimal G*")
    ax.errorbar(mc["fixed_prior"]["precision"], mc["fixed_prior"]["variance_sim"],
                yerr=2 * np.asarray(mc["fixed_prior"]["variance_sim_se"]), fmt="o", ms=5,
                color=c0, mfc="white", label="simulated")
    ax.errorbar(mc["optimal"]["precision"], mc["optimal"]["variance_sim"],
                yerr=2 * np.asarray(mc["optimal"]["variance_sim_se"]), fmt="s", ms=5,
                color=c2, mfc="white")
    ax.axhline(R2_BASIN, color=common.MUTED, ls="--", lw=1)
    ax.text(0.012, R2_BASIN * 1.05, "R²_basin", color=common.MUTED, fontsize=8)
    ax.axhline(fp["floor"], color=common.MUTED, ls=":", lw=1)
    ax.text(0.012, fp["floor"] * 1.05, "floor Σ/λ", color=common.MUTED, fontsize=8)
    ax.set(xscale="log", xlabel="sensory precision Π_s", ylabel="steady-state variance σ²_z",
           title="Relay variance")
    ax.legend(fontsize=8, frameon=False, loc="upper right", bbox_to_anchor=(1.02, 1.0))
    common.style_axes(ax)

    ax = axes[1]
    ax.axvspan(edges[0], edges[1], color=c1, alpha=0.12, lw=0)
    ax.plot(grid, escape_probability(variance(grid)), color=c0, lw=2, label="fixed prior (erfc)")
    ax.plot(grid, escape_probability(optimal_variance(grid)), color=c2, lw=2, label="optimal gain (erfc)")
    ax.plot(mc["fixed_prior"]["precision"], mc["fixed_prior"]["escape_sim"], "o", ms=5, color=c0,
            mfc="white", label="simulated")
    ax.plot(mc["optimal"]["precision"], mc["optimal"]["escape_sim"], "s", ms=5, color=c2, mfc="white")
    ax.set(xscale="log", xlabel="sensory precision Π_s",
           ylabel="fraction of time outside basin", title="Escape (stationary time fraction)")
    ax.legend(fontsize=8, frameon=False)
    common.style_axes(ax)
    common.save_fig(fig, "task1_relay_variance")
    plt.close(fig)

    # Figure 2: fixed-prior curves vs optimal.
    fig, ax = plt.subplots(figsize=(6, 4))
    g2 = np.logspace(-2, 3, 1000)
    for c, pp in zip(common.COLORS, (1, 10, 30)):
        ax.plot(g2, variance(g2, pi_prior=pp), color=c, lw=2, label=f"Π_prior = {pp}")
    ax.plot(g2, optimal_variance(g2), color=common.INK, lw=2, ls="--", label="optimal G*(Π_s)")
    ax.set(xscale="log", yscale="log", xlabel="sensory precision Π_s", ylabel="σ²_z",
           title="Fixed-prior gates vs optimal gain")
    ax.legend(fontsize=8, frameon=False)
    common.style_axes(ax)
    common.save_fig(fig, "task1_fixed_vs_optimal")
    plt.close(fig)

    # Figure 3: peak/floor ratio vs Pi_prior, threshold marked.
    fig, ax = plt.subplots(figsize=(6, 4))
    pps = np.logspace(-1, 2.5, 300)
    for c, eps in zip(common.COLORS, (0.5, 1.0, 2.0)):
        grid8 = np.logspace(-8, 8, 8000)
        ratio = [variance(grid8, eps=eps, pi_prior=pp).max() / variance(1e-8, eps=eps, pi_prior=pp)
                 for pp in pps]
        ax.plot(pps, ratio, color=c, lw=2, label=f"ε_Q = {eps}")
        thr = existence_threshold(eps=eps)
        ax.axvline(thr, color=c, ls=":", lw=1.2)
        ax.text(thr * 1.04, 1.0 + 0.4 * eps, f"{thr:g}", color=common.INK, fontsize=8)
    ax.set(xscale="log", yscale="log", xlabel="prior precision Π_prior",
           ylabel="peak / floor of σ²_z", title="Bump size; dotted = threshold ε_Qλ/(2Σ)")
    ax.legend(fontsize=8, frameon=False)
    common.style_axes(ax)
    common.save_fig(fig, "task1_peak_floor_ratio")
    plt.close(fig)


def main():
    fp = floor_and_peak()
    edges = window_edges()
    special = {
        "true_floor_pi_1e-8": float(escape_probability(fp["floor"])),
        "pi_0.01": float(escape_probability(variance(0.01))),
        "peak": float(escape_probability(fp["peak"])),
        "pi_100": float(escape_probability(variance(100.0))),
    }
    opt_grid = np.logspace(-8, 2, 10_000)
    ov = optimal_variance(opt_grid)
    optimal = dict(strictly_decreasing=bool(np.all(np.diff(ov) < 0)),
                   at_pi_1e_8=float(ov[0]), at_100=float(optimal_variance(100.0)))
    brute = [dict(pi_s=p, closed=float(optimal_gain(p)), brute=brute_force_optimal_gain(p))
             for p in (0.01, 0.688, 4, 100)]
    existence = existence_check()
    mc = run_monte_carlo()
    make_figures(mc, fp, edges, existence)
    res = dict(params=dict(lam=LAM, eps=EPS, pi_prior=PI_PRIOR, sigma=SIGMA, r2_basin=R2_BASIN, mc=MC,
                           seeds={k: common.SEEDS[k] for k in ("relay_mc", "relay_mc_optimal")}),
               floor_peak=fp, window_edges=edges, escape_special=special, optimal=optimal,
               brute_force=brute, existence=existence, monte_carlo=mc)
    common.save_results("task1_relay", res)
    return res


if __name__ == "__main__":
    import json
    r = main()
    print(json.dumps({k: v for k, v in r.items() if k != "monte_carlo"}, indent=1, default=common._to_builtin))
    for lab, m in r["monte_carlo"].items():
        print(lab)
        for i, p in enumerate(m["precision"]):
            print(f"  {p:7.3f} var {m['variance_sim'][i]:.5f} vs {m['variance_closed'][i]:.5f} "
                  f"({100*m['variance_rel_err'][i]:+.2f}%)  esc {m['escape_sim'][i]:.4f} vs {m['escape_closed'][i]:.4f}")
