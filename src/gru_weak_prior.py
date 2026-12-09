"""Task 4C: learned gate with a weakly held prior (Condition C).

Same task, architecture and training setup as Task 4 Condition B, except that the
training data are generated with overestimated process noise Sigma_train = k * Sigma.
That weakens the prior precision lambda / Sigma by a factor k. Evaluation uses the true
Sigma = 0.01. Arms: k = 1 (control), 3 (exploratory), 10 and 100 (primary).

Decisions fixed before any training (see RESULTS.md, Task 4C):
  * Distribution guard (amended from the spec with the author's approval, before training).
    For each test precision p_i the reference is the training input distribution at the
    lowest precision in the +/-1 grid-step window, max(p_{i-1}, 0.01), with the training
    latent amplitude sqrt(k Sigma / lambda). The network trained on every precision in that
    window. The spec's pooled-training guard is also reported: it flags
    Pi_s <= 0.019 on every arm, the control included, whatever the networks do.
  * Bump criterion: criteria 1 (Bonferroni rise) and 3 (peak >= 1.10 x value at
    Pi_s = 0.01) must hold in *each* replicate; criterion 2 compares the two replicates'
    peak locations. Comparisons with the analytic prediction use the pooled curve.
  * The pre-registered table is compared at its printed precision, i.e. each exact value
    must round to the printed figure. A 1e-3 relative tolerance fails on rounding alone:
    0.0107 is printed for an exact 0.01072.
"""
from __future__ import annotations

import time

import numpy as np
from scipy.stats import norm

from . import common, gru_gate, relay

ARMS = {"C1": 1.0, "C3": 3.0, "C10": 10.0, "C100": 100.0}
PRIMARY = ("C10", "C100")
TEST_PIS = gru_gate.TEST_PIS
EVAL_SEED_BASES = gru_gate.EVAL_SEED_BASES
NOISE_LAGS = 200          # impulse-response length for the noise-transmission probe (10 time units)
GUARD_Q = (50.0, 99.0, 99.9)

# Pre-registered analytic predictions (spec table): k -> (peak, peak_pi, var(0.01), var(100)); None = monotone.
PREDICTIONS = {
    1: (None, None, 0.01000, 0.00732),
    3: (0.0107, 14.4, 0.01000, 0.00890),
    10: (0.0217, 15.8, 0.01004, 0.01619),
    30: (0.0557, 7.0, 0.01042, 0.03097),
    100: (0.1758, 2.3, 0.01480, 0.06195),
}

BUMP_REL_HEIGHT = 1.10     # criterion 3
CONFIRM_PI_FACTOR = 3.0    # outcome: peak location within a factor 3 of the prediction
CONFIRM_HEIGHT_REL = 0.30  # outcome: peak height within 30% of the prediction


# ------------------------------------------------------------------ analytic
def gain_k(pi_s, k, lam=relay.LAM, sigma=relay.SIGMA):
    """Kalman-Bucy gain for assumed process noise k*Sigma: -lam + sqrt(lam^2 + 2 k Sigma Pi_s)."""
    pi_s = np.asarray(pi_s, float)
    return 2 * k * sigma * pi_s / (np.sqrt(lam**2 + 2 * k * sigma * pi_s) + lam)


def variance_k(pi_s, k, lam=relay.LAM, sigma=relay.SIGMA):
    """Stationary error variance under the true process for the gain G_k."""
    return relay.variance_for_gain(gain_k(pi_s, k, lam, sigma), pi_s, lam, sigma)


def analytic_summary(k, n=200_001):
    p = np.logspace(-2, 2, n)
    v = variance_k(p, k)
    rise = common.max_rise(v, rel_tol=1e-9)
    i = int(np.argmax(v))
    return dict(k=k, bump=bool(rise > 0), peak=float(v[i]), peak_pi=float(p[i]),
                var_lo=float(v[0]), var_hi=float(v[-1]))


def _decimals(x):
    s = f"{x}"
    return len(s.split(".")[1]) if "." in s else 0


def check_prediction_table():
    """Each exact value must round to the printed figure; the shape must match."""
    rows = []
    for k, (peak, peak_pi, lo, hi) in PREDICTIONS.items():
        a = analytic_summary(k)
        ok = a["bump"] == (peak is not None)
        for name, printed, exact in (("peak", peak, a["peak"]), ("peak_pi", peak_pi, a["peak_pi"]),
                                     ("var(0.01)", lo, a["var_lo"]), ("var(100)", hi, a["var_hi"])):
            if printed is None:
                continue
            match = round(exact, _decimals(printed)) == printed
            ok &= match
            rows.append(dict(k=k, quantity=name, printed=printed, exact=exact, match=bool(match),
                             rel_diff=exact / printed - 1))
        rows.append(dict(k=k, quantity="shape", printed="bump" if peak is not None else "monotone",
                         exact="bump" if a["bump"] else "monotone", match=bool(a["bump"] == (peak is not None)),
                         rel_diff=0.0))
    return rows


# ------------------------------------------------------------------ probes
def noise_impulse_response(e, noise, lags=NOISE_LAGS, warmup=gru_gate.WARMUP):
    """Least-squares impulse response of the error on the injected (white) observation noise.

    e: (B, T) readout error; noise: (B, T) injected observation noise. Because the noise is
    white and independent of the latent, h_j = E[e_t nu_{t-j}] / Var(nu).
    """
    t = np.arange(warmup, e.shape[1])
    var_nu = float(np.mean(noise**2))
    h = np.empty(lags + 1)
    for j in range(lags + 1):
        h[j] = float(np.mean(e[:, t] * noise[:, t - j])) / var_nu
    return h


def noise_gain(h, lam=relay.LAM):
    """DC gain b = sum h_j = G/(lam + G) for a linear estimator, hence G_noise = lam b / (1 - b)."""
    b = float(np.sum(h))
    return b, (lam * b / (1 - b) if b < 1 else float("inf"))


def linear_noise_fraction(e, noise, h, warmup=gru_gate.WARMUP):
    """Fraction of mean-square error reproduced by the linear noise filter h."""
    pred = np.zeros_like(e)
    for j, hj in enumerate(h):
        pred[:, j:] += hj * noise[:, : noise.shape[1] - j]
    t = slice(warmup, None)
    return float(np.mean(pred[:, t] ** 2) / np.mean(e[:, t] ** 2))


# ------------------------------------------------------------------ distribution guard
def abs_gauss_percentiles(sd, qs=GUARD_Q):
    """Percentiles of |N(0, sd^2)|."""
    return [float(sd * norm.ppf(0.5 + q / 200)) for q in qs]


def input_sd(pi_s, latent_var, dt=gru_gate.DT):
    """sd of s - z* = (x - z*) + noise for a stationary latent of variance latent_var."""
    return float(np.sqrt(latent_var + 1 / (pi_s * dt)))


def guard(k, pis=TEST_PIS, lam=relay.LAM, sigma=relay.SIGMA):
    """Amended guard: test tail at p_i vs the training tail at max(p_{i-1}, lowest training precision)."""
    rows = []
    lo = gru_gate.PI_RANGE[0]
    for i, p in enumerate(pis):
        p_ref = max(pis[i - 1] if i else p, lo)
        test = abs_gauss_percentiles(input_sd(p, sigma / lam))
        ref = abs_gauss_percentiles(input_sd(p_ref, k * sigma / lam))
        rows.append(dict(pi_s=float(p), pi_ref=float(p_ref), test=test, train_ref=ref,
                         flag=bool(test[-1] > ref[-1] * (1 + 1e-9))))
    return rows


def pooled_training_percentiles(k, n=2_000_000, seed=0, lam=relay.LAM, sigma=relay.SIGMA):
    """The spec's as-written guard reference: |s - z*| pooled over log-uniform Pi_s (Monte Carlo)."""
    rng = np.random.default_rng(seed)
    lo, hi = np.log(gru_gate.PI_RANGE[0]), np.log(gru_gate.PI_RANGE[1])
    pis = np.exp(rng.uniform(lo, hi, n))
    s = np.sqrt(k * sigma / lam) * rng.standard_normal(n) + rng.standard_normal(n) / np.sqrt(pis * gru_gate.DT)
    return [float(v) for v in np.percentile(np.abs(s), GUARD_Q)]


# ------------------------------------------------------------------ evaluation
def evaluate(net, seed, seed_base, pis=TEST_PIS, n_seqs=gru_gate.TEST_SEQS, delta=gru_gate.PROBE_DELTA):
    """Task 4 metrics plus the noise-transmission probe and empirical |s - z*| percentiles (true Sigma)."""
    torch = gru_gate._torch()
    r = np.sqrt(relay.R2_BASIN)
    rows = []
    with torch.no_grad():
        for i, p in enumerate(pis):
            stats = {}
            for sign in (0.0, +1.0, -1.0):
                gen = torch.Generator().manual_seed(seed + seed_base + i)  # common random numbers
                inputs, x, noise = gru_gate.make_batch(torch, gen, np.full(n_seqs, p), delta=sign * delta,
                                                       return_noise=True)
                if sign == 0.0:
                    out, u = net.forward_with_gates(inputs)
                    e_full = (out - x).numpy()
                    nu = noise.numpy()
                    e = e_full[:, gru_gate.WARMUP:]
                    ms_seq = (e**2).mean(1)
                    h = noise_impulse_response(e_full, nu)
                    b_noise, g_noise = noise_gain(h)
                    dev = np.abs((inputs[..., 0] - inputs[..., 1]).numpy()[:, gru_gate.WARMUP:])
                    stats.update(variance=float(ms_seq.mean()), variance_se=float(ms_seq.std(ddof=1) / np.sqrt(n_seqs)),
                                 escape=float((np.abs(e) > r).mean()),
                                 gate_open=float((1 - u[:, gru_gate.WARMUP:]).mean()),
                                 b_noise=b_noise, g_noise=g_noise,
                                 linear_noise_fraction=linear_noise_fraction(e_full, nu, h),
                                 input_pct=[float(v) for v in np.percentile(dev, GUARD_Q)])
                else:
                    out = net(inputs)
                    stats[sign] = float((out - x)[:, gru_gate.WARMUP:].mean())
            b = (stats[1.0] - stats[-1.0]) / (2 * delta)
            g_eff = relay.LAM * b / (1 - b) if b < 1 else float("inf")
            row = dict(pi_s=float(p), bias_ratio=b, g_eff=g_eff,
                       variance_from_g_eff=float(relay.variance_for_gain(g_eff, p)) if np.isfinite(g_eff) else None,
                       g_star=float(relay.optimal_gain(p)), optimal_variance=float(relay.optimal_variance(p)),
                       **{k: v for k, v in stats.items() if k not in (1.0, -1.0)})
            rows.append(row)
    return rows


def classify_arm(reps):
    """Pre-registered bump criterion; reps = list of per-replicate eval rows."""
    zb = common.bonferroni_z(len(TEST_PIS))
    per_rep = []
    for rows in reps:
        y = np.array([r["variance"] for r in rows])
        e = np.array([r["variance_se"] for r in rows])
        i = int(np.argmax(y))
        per_rep.append(dict(corrected_rise=bool(common.has_bump(y, e, z=zb)),
                            max_excess_rise=float(common.max_rise(y, e, z=zb)),
                            peak_index=i, peak_pi=float(TEST_PIS[i]), peak=float(y[i]),
                            height_ratio=float(y[i] / y[0])))
    c1 = all(r["corrected_rise"] for r in per_rep)
    c2 = abs(per_rep[0]["peak_index"] - per_rep[1]["peak_index"]) <= 1
    c3 = all(r["height_ratio"] >= BUMP_REL_HEIGHT for r in per_rep)
    return dict(z_threshold=zb, criterion1=c1, criterion2=c2, criterion3=c3, bump=bool(c1 and c2 and c3),
                replicates=per_rep)


def compare_to_prediction(rows, k):
    a = analytic_summary(k)
    y = np.array([r["variance"] for r in rows])
    i = int(np.argmax(y))
    peak_pi, peak = float(TEST_PIS[i]), float(y[i])
    return dict(pooled_peak=peak, pooled_peak_pi=peak_pi, predicted_peak=a["peak"], predicted_peak_pi=a["peak_pi"],
                location_ratio=peak_pi / a["peak_pi"], height_rel_err=peak / a["peak"] - 1,
                within_tolerance=bool(1 / CONFIRM_PI_FACTOR <= peak_pi / a["peak_pi"] <= CONFIRM_PI_FACTOR
                                      and abs(peak / a["peak"] - 1) <= CONFIRM_HEIGHT_REL))


def outcome(arms):
    """Apply the spec's outcome rules."""
    guard_flag = any(any(g["flag"] for g in arms[a]["guard"]) for a in arms)
    if arms["C1"]["classification"]["bump"] or guard_flag:
        return "Invalid"
    prim = [arms[a] for a in PRIMARY]
    if not any(p["classification"]["bump"] for p in prim):
        return "Not confirmed"
    if all(p["classification"]["bump"] and p["comparison"]["within_tolerance"] for p in prim):
        return "Confirmed"
    return "Partially confirmed"


def pool(reps):
    out = []
    for rows in zip(*reps):
        row = {}
        for key, val in rows[0].items():
            vals = [r[key] for r in rows]
            if isinstance(val, list):
                row[key] = [float(np.mean(v)) for v in zip(*vals)]
            elif val is None or any(v is None for v in vals):
                row[key] = None
            else:
                row[key] = float(np.mean(vals))
        row["variance_se"] = float(np.sqrt(sum(r["variance_se"] ** 2 for r in rows)) / len(rows))
        out.append(row)
    return out


# ------------------------------------------------------------------ Condition A diagnostic
def condition_a_diagnostic():
    """Noise-transmission probe and guard for the saved Task 4 Condition A model (no retraining)."""
    net = gru_gate.load_net("A")
    rows = evaluate(net, common.SEEDS["gru"], EVAL_SEED_BASES[0])
    ref = abs_gauss_percentiles(input_sd(gru_gate.TRAIN_PI_A, relay.SIGMA / relay.LAM))
    for r in rows:
        r["train_ref"] = ref
        r["flag"] = bool(r["input_pct"][-1] > ref[-1])
    return rows


# ------------------------------------------------------------------ figure
def make_figure(res):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(2, len(ARMS), figsize=(16, 7.6), sharex=True)
    grid = np.logspace(-2, 2, 400)
    for col, (arm, k) in enumerate(ARMS.items()):
        a = res["arms"][arm]
        rows = a["eval"]
        x = np.array([r["pi_s"] for r in rows])
        y = np.array([r["variance"] for r in rows])
        e = np.array([r["variance_se"] for r in rows])
        c = common.COLORS[0]
        ax = axes[0, col]
        ax.plot(grid, variance_k(grid, k), color=common.COLORS[1], lw=1.8, label=f"analytic, gain G_k (k = {k:g})")
        ax.plot(grid, relay.optimal_variance(grid), color=common.INK, lw=1.2, ls=":", label="optimal G* (true Σ)")
        vg = [r["variance_from_g_eff"] for r in rows]
        ax.plot(x, [np.nan if v is None else v for v in vg], color=common.MUTED, lw=1, ls="--",
                label="analytic from network's G_eff")
        ax.plot(x, y, "o-", color=c, ms=3.2, lw=1.4, label="GRU (pooled, ±2 SE)")
        ax.fill_between(x, y - 2 * e, y + 2 * e, color=c, alpha=0.18, lw=0)
        verdict = "bump" if a["classification"]["bump"] else "no bump"
        ax.set(xscale="log", yscale="log", title=f"{arm}: Σ_train = {k:g}Σ  ({verdict})")
        if col == 0:
            ax.set_ylabel("readout error variance")
            ax.legend(fontsize=7, frameon=False, loc="lower left")
        common.style_axes(ax)

        ax = axes[1, col]
        ax.plot(grid, gain_k(grid, k), color=common.COLORS[1], lw=1.8, label="G_k (trained-for gain)")
        ax.plot(grid, relay.optimal_gain(grid), color=common.INK, lw=1.2, ls=":", label="G* (true Σ)")
        ax.plot(x, [max(r["g_eff"], 1e-5) for r in rows], "o-", color=c, ms=3.2, lw=1.4, label="G_eff (±δ probe)")
        ax.plot(x, [max(r["g_noise"], 1e-5) for r in rows], "s", color=common.COLORS[2], ms=3.2, mfc="white",
                label="G_noise (noise-transmission probe)")
        ax.set(xscale="log", yscale="log", xlabel="test precision Π_s")
        if col == 0:
            ax.set_ylabel("gain")
            ax.legend(fontsize=7, frameon=False, loc="upper left")
        common.style_axes(ax)
    common.save_fig(fig, "task4c_weak_prior")
    plt.close(fig)


# ------------------------------------------------------------------ main
def main(arms=tuple(ARMS), eval_only=False, steps=gru_gate.TRAIN_STEPS):
    torch = gru_gate._torch()
    res = dict(params=dict(arms=ARMS, seeds={a: common.SEEDS[f"task4c_{a}"] for a in ARMS}, steps=steps,
                           eval_seed_bases=EVAL_SEED_BASES, noise_lags=NOISE_LAGS, sigma=relay.SIGMA, lam=relay.LAM),
               prediction_table=check_prediction_table(),
               pooled_guard={a: pooled_training_percentiles(k) for a, k in ARMS.items()},
               arms={})
    for arm in arms:
        k, seed = ARMS[arm], common.SEEDS[f"task4c_{arm}"]
        path = common.RES_DIR / f"task4c_{arm}.pt"
        t0 = time.time()
        if eval_only:
            net = gru_gate.GateNet(torch)
            state = torch.load(path)
            net.gru.load_state_dict(state["gru"])
            net.readout.load_state_dict(state["readout"])
            hist = state.get("history", [])
        else:
            net, hist = gru_gate.train(arm, steps=steps, seed=seed, sigma=k * relay.SIGMA)
            torch.save({"gru": net.gru.state_dict(), "readout": net.readout.state_dict(), "history": hist}, path)
        train_s = time.time() - t0
        reps = [evaluate(net, seed, sb) for sb in EVAL_SEED_BASES]
        rows = pool(reps)
        res["arms"][arm] = dict(k=k, history=hist, train_seconds=train_s, eval=rows,
                                replicates=[dict(seed_base=sb, eval=r) for sb, r in zip(EVAL_SEED_BASES, reps)],
                                classification=classify_arm(reps), comparison=compare_to_prediction(rows, k),
                                guard=guard(k), analytic=analytic_summary(k))
        c = res["arms"][arm]["classification"]
        print(f"{arm}: bump={c['bump']} (c1={c['criterion1']} c2={c['criterion2']} c3={c['criterion3']}) "
              f"{res['arms'][arm]['comparison']}", flush=True)
    if set(res["arms"]) == set(ARMS):
        res["outcome"] = outcome(res["arms"])
        print("OUTCOME:", res["outcome"])
    res["condition_a_diagnostic"] = condition_a_diagnostic()
    make_figure(res) if set(res["arms"]) == set(ARMS) else None
    common.save_results("task4c_weak_prior", res)
    return res


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--eval-only", action="store_true", help="reuse saved weights in results/task4c_*.pt")
    ap.add_argument("--arms", nargs="*", default=list(ARMS))
    args = ap.parse_args()
    main(tuple(args.arms), eval_only=args.eval_only)
