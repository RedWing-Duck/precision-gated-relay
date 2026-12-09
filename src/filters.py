"""Task 2: Kalman filter check.

Part 1 evaluates the exact steady-state error of a scalar Kalman filter whose
assumed process noise q_a differs from the true q (Eq. 2.7).  Part 2 runs a
time-domain velocity-estimation simulation with a random-walk filter driven by
an IMU (Filter A) and a Gauss-Markov filter (Filter B), both with the true fix
noise in their gain and a mistuned process-noise scale.
"""
from __future__ import annotations

import numpy as np

from . import common

# ------------------------------------------------------------------ parameters
TAU = 2.0            # truth velocity time constant (s)
SIGMA_V = 0.5        # truth velocity std per axis (m/s)
FS_IMU = 200.0       # Hz
FS_FIX = 20.0        # Hz
ACC_NOISE = 2.0e-3   # accel noise density, m/s^2/sqrt(Hz)
BIAS_RW = 3.0e-3     # accel bias random walk, m/s^3/sqrt(Hz)
SIGMA_M = np.logspace(-3, 3, 37)
SCALES = (1.0, 10.0, 100.0)
N_RUNS, N_AXES = 48, 3
DURATION, BURN_IN = 300.0, 30.0

EXACT_A = (1.0, 0.99, 0.9, 0.5)
EXACT_QRATIO = (1e-3, 0.1, 1.0, 10.0, 1e3)
EXACT_R = np.logspace(-5, 5, 2001)
EXACT_R_WIDE = np.logspace(-5, 10, 3001)  # supplementary: bumps can sit beyond r = 1e5


# ------------------------------------------------------------------ exact formula
def steady_state_gain(a, q_a, r, tol=1e-14, max_iter=5_000_000):
    """Iterate the scalar Riccati recursion (assumed process noise q_a) to steady state.

    Vectorised over broadcastable a, q_a, r. Returns the steady-state Kalman gain K.
    """
    a, q_a, r = np.broadcast_arrays(*(np.asarray(x, float) for x in (a, q_a, r)))
    p = np.array(q_a, copy=True)  # posterior variance
    for _ in range(max_iter):
        pm = a * a * p + q_a
        p_new = pm * r / (pm + r)
        done = np.all(np.abs(p_new - p) <= tol * np.abs(p_new))
        p = p_new
        if done:
            break
    else:  # pragma: no cover
        raise RuntimeError("Riccati recursion did not converge")
    pm = a * a * p + q_a
    return pm / (pm + r)


def steady_state_gain_closed(a, q_a, r):
    """Closed-form root of the scalar DARE (used to cross-check the iteration)."""
    b = r * (1 - a * a) - q_a
    pm = (-b + np.sqrt(b * b + 4 * q_a * r)) / 2
    return pm / (pm + r)


def true_error_variance(a, q, q_a, r, k=None):
    """Eq. 2.7: true steady-state posterior error variance of the mistuned filter."""
    if k is None:
        k = steady_state_gain(a, q_a, r)
    return ((1 - k) ** 2 * q + k**2 * r) / (1 - ((1 - k) * a) ** 2)


def exact_sweep():
    """Error vs r for each (a, q_a/q), q = 1; classify as monotone or bump in precision 1/r."""
    rows = []
    for a in EXACT_A:
        for ratio in EXACT_QRATIO:
            p = true_error_variance(a, 1.0, ratio, EXACT_R)
            p_by_precision = p[::-1]  # r descending -> precision ascending
            rise = common.max_rise(p_by_precision, rel_tol=1e-9)
            # The iteration converges too slowly at r ~ 1e10; use the closed-form DARE root,
            # which matches the iteration to ~1e-14 on the main range (see main()).
            k_wide = steady_state_gain_closed(a, ratio, EXACT_R_WIDE)
            p_wide = true_error_variance(a, 1.0, ratio, EXACT_R_WIDE, k=k_wide)
            rise_wide = common.max_rise(p_wide[::-1], rel_tol=1e-9)
            rows.append(dict(a=a, q_ratio=ratio, bump=bool(rise > 0), max_rise=rise,
                             bump_wide_range=bool(rise_wide > 0),
                             peak_r_wide=float(EXACT_R_WIDE[np.argmax(p_wide)]) if rise_wide > 0 else None,
                             error=p))
    return rows


# ------------------------------------------------------------------ time-domain sim
def discrete_gm(dt):
    a = np.exp(-dt / TAU)
    return a, SIGMA_V**2 * (1 - a * a)


def simulate(n_runs=N_RUNS, duration=DURATION, burn_in=BURN_IN, sigma_m=SIGMA_M, scales=SCALES,
             seed_name="filters_sim"):
    """Run Filters A and B on a shared truth/IMU/fix-noise realisation for every (sigma_m, scale).

    The same truth, IMU stream and standardized fix noise are reused across the sweep
    (common random numbers), so differences between sweep points are not sampling noise.
    Errors are posterior errors at the 20 Hz update instants after burn-in.
    Returns RMS error per axis, shape (len(sigma_m), len(scales)), with standard errors
    computed across the n_runs*3 independent axis series.
    """
    rng = common.rng(seed_name)
    dt = 1 / FS_IMU
    n_steps = int(round(duration * FS_IMU))
    decim = int(round(FS_IMU / FS_FIX))
    n_burn_fix = int(round(burn_in * FS_FIX))
    m = n_runs * N_AXES

    a_f, q_f = discrete_gm(dt)            # truth at 200 Hz
    a_s, q_s = discrete_gm(1 / FS_FIX)    # Filter B model at 20 Hz
    q0 = ACC_NOISE**2 * dt                # Filter A: velocity variance added per IMU step

    sm = np.asarray(sigma_m, float)[:, None]          # (S, 1)
    sc = np.asarray(scales, float)[None, :]           # (1, C)
    r = sm**2

    v = SIGMA_V * rng.standard_normal(m)
    bias = np.zeros(m)
    xa = np.zeros((m,) + np.broadcast(sm, sc).shape)
    xb = np.zeros_like(xa)
    pa = np.full(xa.shape[1:], SIGMA_V**2)
    pb = np.full(xa.shape[1:], SIGMA_V**2)
    se_a = np.zeros_like(xa)
    se_b = np.zeros_like(xa)
    n_rec = 0

    for k in range(1, n_steps + 1):
        v_next = a_f * v + np.sqrt(q_f) * rng.standard_normal(m)
        acc = (v_next - v) / dt + bias + ACC_NOISE / np.sqrt(dt) * rng.standard_normal(m)
        bias = bias + BIAS_RW * np.sqrt(dt) * rng.standard_normal(m)
        v = v_next
        # Filter A: IMU strapdown prediction at 200 Hz.
        xa += (acc * dt)[:, None, None]
        pa = pa + sc * q0
        if k % decim:
            continue
        y = v[:, None, None] + sm * rng.standard_normal(m)[:, None, None]
        ka = pa / (pa + r)
        xa += ka * (y - xa)
        pa = (1 - ka) * pa
        # Filter B: Gauss-Markov prediction at 20 Hz, then update.
        xb *= a_s
        pb = a_s * a_s * pb + sc * q_s
        kb = pb / (pb + r)
        xb += kb * (y - xb)
        pb = (1 - kb) * pb
        if k // decim > n_burn_fix:
            ea = xa - v[:, None, None]
            eb = xb - v[:, None, None]
            se_a += ea * ea
            se_b += eb * eb
            n_rec += 1

    out = {}
    for name, acc_sq in (("A", se_a), ("B", se_b)):
        ms_series = acc_sq / n_rec                   # (m, S, C) mean-square per axis series
        ms = ms_series.mean(0)
        ms_se = ms_series.std(0, ddof=1) / np.sqrt(m)
        rms = np.sqrt(ms)
        out[name] = dict(rms=rms, rms_se=ms_se / (2 * rms))
    out["sigma_m"] = np.asarray(sigma_m, float)
    out["scales"] = np.asarray(scales, float)
    return out


def exact_filter_b(sigma_m=SIGMA_M, scales=SCALES):
    a_s, q_s = discrete_gm(1 / FS_FIX)
    sm = np.asarray(sigma_m, float)[:, None]
    sc = np.asarray(scales, float)[None, :]
    return np.sqrt(true_error_variance(a_s, q_s, sc * q_s, sm**2))


def exact_filter_b_peak(scale):
    """Location and height of the exact Filter B RMS peak on a fine sigma_m grid."""
    sm = np.logspace(-1, 3, 4001)
    e = exact_filter_b(sm, (scale,))[:, 0]
    i = int(np.argmax(e))
    return dict(scale=scale, peak=float(e[i]), peak_sigma_m=float(sm[i]))


def summarize(sim):
    sm = sim["sigma_m"]
    order = np.argsort(sm)[::-1]  # decreasing sigma_m == increasing precision
    rows = []
    for name in ("A", "B"):
        for j, s in enumerate(sim["scales"]):
            y = sim[name]["rms"][:, j]
            e = sim[name]["rms_se"][:, j]
            i = int(np.argmax(y))
            yp, ep = y[order], e[order]
            consecutive = np.diff(yp) / yp[:-1]
            usable = sm[order] <= 3.0
            rows.append(dict(
                filter=name, scale=float(s), peak=float(y[i]), peak_sigma_m=float(sm[i]),
                max_consecutive_rise=float(consecutive.max()),
                bump=bool(common.has_bump(yp, ep)),
                bump_usable=bool(common.has_bump(yp[usable], ep[usable])),
                max_excess_rise_usable=float(common.max_rise(yp[usable], ep[usable])),
            ))
    return rows


# ------------------------------------------------------------------ figures
def make_figures(exact_rows, sim):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    # Exact formula panel grid.
    fig, axes = plt.subplots(1, len(EXACT_A), figsize=(14, 3.6), sharey=False)
    for ax, a in zip(axes, EXACT_A):
        for c, ratio in zip(common.COLORS, EXACT_QRATIO):
            row = next(r for r in exact_rows if r["a"] == a and r["q_ratio"] == ratio)
            ax.plot(1 / EXACT_R, row["error"], color=c, lw=1.8,
                    label=f"q_a/q = {ratio:g}" + (" (bump)" if row["bump"] else ""))
        ax.set(xscale="log", yscale="log", xlabel="measurement precision 1/r",
               title=f"a = {a}" + (" (random walk)" if a == 1 else ""))
        common.style_axes(ax)
        ax.legend(fontsize=7, frameon=False)
    axes[0].set_ylabel("true error variance P_true")
    common.save_fig(fig, "task2_exact_formula")
    plt.close(fig)

    # Time-domain: two panels, x reversed so precision increases to the right.
    sm = sim["sigma_m"]
    exact_b = exact_filter_b(sm, sim["scales"])
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.2))
    for ax, name, title in ((axes[0], "B", "Filter B (Gauss–Markov, λ > 0)"),
                            (axes[1], "A", "Filter A (random walk + IMU, λ = 0)")):
        for j, (c, s) in enumerate(zip(common.COLORS, sim["scales"])):
            y, e = sim[name]["rms"][:, j], sim[name]["rms_se"][:, j]
            ax.plot(sm, y, "o-", color=c, ms=3.5, lw=1.6, label=f"process noise {s:g}×")
            ax.fill_between(sm, y - 2 * e, y + 2 * e, color=c, alpha=0.15, lw=0)
            if name == "B":
                ax.plot(sm, exact_b[:, j], color=common.INK, lw=0.8, ls=":")
        if name == "B":
            ax.axhline(SIGMA_V, color=common.MUTED, ls="--", lw=1)
            ax.text(1e-2, SIGMA_V * 1.12, "no-sensor baseline 0.5 m/s", color=common.MUTED,
                    fontsize=8, ha="center")
            ax.plot([], [], color=common.INK, lw=0.8, ls=":", label="exact (Eq. 2.7)")
        else:
            ax.axvspan(3, 1e3, color=common.GRID, alpha=0.4, lw=0)
            ax.text(900, 0.25, "no steady state\n(σ_m > 3 m/s)", color=common.MUTED, fontsize=8)
        ax.set(xscale="log", yscale="log", xlabel="fix noise σ_m (m/s)  →  higher precision",
               ylabel="RMS velocity error per axis (m/s)", title=title)
        ax.invert_xaxis()
        ax.legend(fontsize=8, frameon=False, loc="lower left")
        common.style_axes(ax)
    common.save_fig(fig, "task2_filters_time_domain")
    plt.close(fig)


def main():
    exact_rows = exact_sweep()
    # Cross-check the Riccati iteration against the closed-form DARE root.
    a, qa, r = np.meshgrid(EXACT_A, EXACT_QRATIO, EXACT_R[::50], indexing="ij")
    riccati_max_abs_diff = float(np.max(np.abs(steady_state_gain(a, qa, r) - steady_state_gain_closed(a, qa, r))))
    sim = simulate()
    summary = summarize(sim)
    make_figures(exact_rows, sim)
    res = dict(
        params=dict(tau=TAU, sigma_v=SIGMA_V, fs_imu=FS_IMU, fs_fix=FS_FIX, acc_noise=ACC_NOISE,
                    bias_rw=BIAS_RW, n_runs=N_RUNS, duration=DURATION, burn_in=BURN_IN,
                    seed=common.SEEDS["filters_sim"]),
        riccati_max_abs_diff=riccati_max_abs_diff,
        exact=[{k: v for k, v in r.items() if k != "error"} for r in exact_rows],
        sim=dict(sigma_m=sim["sigma_m"], scales=sim["scales"],
                 A=sim["A"], B=sim["B"], exact_B=exact_filter_b()),
        summary=summary,
        exact_B_peaks=[exact_filter_b_peak(s) for s in SCALES[1:]],
    )
    common.save_results("task2_filters", res)
    return res


if __name__ == "__main__":
    r = main()
    print("riccati diff", r["riccati_max_abs_diff"])
    for row in r["exact"]:
        print(row)
    for row in r["summary"]:
        print(row)
