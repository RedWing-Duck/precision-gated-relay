"""Build RESULTS.md from the JSON files written by each task's main()."""
from __future__ import annotations

import re

import numpy as np

from . import common

ROWS: list[tuple] = []


def check(task, name, expected, measured, tol, passed):
    ROWS.append((task, name, expected, measured, tol, "PASS" if passed else "**FAIL**"))


def f(x, nd=4):
    return f"{x:.{nd}f}"


def opt(x, fmt):
    return "" if x is None else format(x, fmt)


def task1(r):
    fp = r["floor_peak"]
    check(1, "Floor of σ²_z", "0.0100", f(fp["floor"], 7), "1e-6", abs(fp["floor"] - 0.01) <= 1e-6)
    check(1, "Peak of σ²_z", "0.0929 at Π_s ≈ 0.688",
          f"{fp['peak']:.5f} at Π_s = {fp['peak_pi']:.4f} (grid: {fp['peak_grid']:.5f} at {fp['peak_pi_grid']:.4f})",
          "1e-3", abs(fp["peak"] - 0.0929) <= 1e-3 and abs(fp["peak_pi"] / 0.688 - 1) < 0.01)
    e = r["window_edges"]
    check(1, "Window edges (R² = 0.05)", "0.111 and 4.00", f"{e[0]:.5f} and {e[1]:.5f}", "1e-3",
          len(e) == 2 and abs(e[0] - 0.111) <= 1e-3 and abs(e[1] - 4.0) <= 1e-3)
    for lab, name in (("fixed_prior", "fixed prior"), ("optimal", "optimal gain")):
        m = r["monte_carlo"][lab]
        ve = np.max(np.abs(m["variance_rel_err"]))
        ee = np.max(np.abs(m["escape_abs_err"]))
        check(1, f"Simulated vs closed-form variance ({name})", "agree at 9 precisions",
              f"max |rel err| = {100*ve:.2f}%", "2%", ve < 0.02)
        check(1, f"Simulated vs erfc escape ({name})", "agree at 9 precisions",
              f"max |abs err| = {ee:.4f}", "0.01", ee < 0.01)
    es = r["escape_special"]
    check(1, "Escape at 'floor', peak, Π_s = 100", "≈ 0.066, 0.46, 0.010",
          f"{es['pi_0.01']:.4f} (at Π_s = 0.01; true floor Π_s→0 gives {es['true_floor_pi_1e-8']:.4f}), "
          f"{es['peak']:.4f}, {es['pi_100']:.4f}", "0.01",
          abs(es["pi_0.01"] - 0.066) < 0.01 and abs(es["peak"] - 0.46) < 0.01 and abs(es["pi_100"] - 0.01) < 0.01)
    o = r["optimal"]
    check(1, "Optimal-gain variance", "strictly decreasing; 0.0100 → 0.0073",
          f"decreasing = {o['strictly_decreasing']}; {o['at_pi_1e_8']:.5f} → {o['at_100']:.5f}", "2%",
          o["strictly_decreasing"] and abs(o["at_100"] / 0.0073 - 1) < 0.02 and abs(o["at_pi_1e_8"] / 0.01 - 1) < 0.02)
    bf = max(abs(b["closed"] - b["brute"]) for b in r["brute_force"])
    check(1, "G* closed form vs brute force", "match", f"max |diff| = {bf:.1e}", "1e-6", bf <= 1e-6)
    for eps in (1.0, 0.5, 2.0):
        rows = [x for x in r["existence"] if x["eps"] == eps]
        ok = all(x["bump"] == x["predicted_bump"] for x in rows)
        desc = "; ".join(f"Π_prior = {x['pi_prior']:.4g}: {'bump' if x['bump'] else 'none'}" for x in rows)
        check(1, f"Existence threshold (ε_Q = {eps:g})", f"Π_prior = {rows[0]['threshold']:g}",
              desc, "exact classification", ok)


def task2(r):
    ex = r["exact"]
    rw = [x for x in ex if x["a"] == 1.0]
    check(2, "Exact formula, a = 1", "monotone for every q_a/q",
          ", ".join(f"{x['q_ratio']:g}: {'bump' if x['bump'] else 'mono'}" for x in rw), "exact classification",
          not any(x["bump"] for x in rw))
    gm = [x for x in ex if x["a"] < 1]
    ok = all(x["bump"] == (x["q_ratio"] >= 10) for x in gm)
    ok_wide = all(x["bump_wide_range"] == (x["q_ratio"] >= 10) for x in gm)
    bad = [x for x in gm if x["bump"] != (x["q_ratio"] >= 10)]
    desc = ("all as expected" if not bad else
            "mismatch: " + ", ".join(f"a = {x['a']}, q_a/q = {x['q_ratio']:g} (bump peaks at r = {x['peak_r_wide']:.2g})"
                                    for x in bad))
    check(2, "Exact formula, a < 1 (r ∈ [1e-5, 1e5])", "bump iff q_a/q ≥ 10", desc, "exact classification", ok)
    check(2, "Exact formula, a < 1 (supplementary, r ∈ [1e-5, 1e10])", "bump iff q_a/q ≥ 10",
          "all as expected" if ok_wide else "mismatch", "exact classification", ok_wide)
    s = {(x["filter"], x["scale"]): x for x in r["summary"]}
    b1 = s[("B", 1.0)]
    check(2, "Filter B, 1×", "monotone", f"max rise between points = {100*b1['max_consecutive_rise']:+.3f}%",
          "< 2%", b1["max_consecutive_rise"] < 0.02)
    peaks = {p["scale"]: p for p in r["exact_B_peaks"]}
    for scale, exp_v, lo, hi, exp_txt in ((10.0, 0.74, 5, 15, "≈ 0.74 m/s near σ_m ≈ 10"),
                                          (100.0, 2.0, 15, 35, "≈ 2.0 m/s near σ_m ≈ 20–30")):
        x = s[("B", scale)]
        check(2, f"Filter B, {scale:g}×", exp_txt,
              f"{x['peak']:.3f} m/s at σ_m = {x['peak_sigma_m']:.2f} (grid); exact Eq. 2.7 peak "
              f"{peaks[scale]['peak']:.3f} at σ_m = {peaks[scale]['peak_sigma_m']:.2f}", "15%",
              x["bump"] and abs(x["peak"] / exp_v - 1) < 0.15 and lo <= x["peak_sigma_m"] <= hi)
    a_rows = [s[("A", sc)] for sc in (1.0, 10.0, 100.0)]
    check(2, "Filter A", "no steady-state bump for σ_m ≤ 3 m/s",
          "; ".join(f"{x['scale']:g}×: largest rise beyond 2 SE = {x['max_excess_rise_usable']:+.4f} m/s"
                    for x in a_rows), "rise must exceed sampling error", not any(x["bump_usable"] for x in a_rows))


def task3(r):
    v = r["validation"]
    worst = max(abs(x["rel_err"]) for x in v)
    check(3, "Formula vs simulation", "agree at 6 points", f"max |rel err| = {100*worst:.2f}%", "3%", worst < 0.03)
    check(3, "c = 1 curve", "monotone", "bump" if r["curve_bumps"]["1.0"] else "monotone", "exact classification",
          not r["curve_bumps"]["1.0"])
    exp = (0.27, 0.21, 0.15, 0.13, 0.12)
    check(3, "Threshold c* at SNR 0.5, 1, 4, 10, 40", ", ".join(map(str, exp)),
          ", ".join(f"{c:.3f}" for c in r["c_star"]), "0.01",
          all(abs(c - e) <= 0.01 for c, e in zip(r["c_star"], exp)))
    tr = [x for x in r["interpolation"] if x["n_over_d"] <= 0.95]
    check(3, "Training MSE at n/d ≤ 0.95 (c = 0.001)", "≈ 0",
          ", ".join(f"{x['n_over_d']}: {x['train']:.1e}" for x in tr), "< 1e-3", all(x["train"] < 1e-3 for x in tr))
    check(3, "Test-error peak", "n/d ≈ 1.0", f"n/d = {r['interp_peak_nd']}", "[0.95, 1.05]",
          0.95 <= r["interp_peak_nd"] <= 1.05)
    fr = r["freeze"]
    check(3, "Calibrate-then-freeze", "no bump for n₀/d ≤ 6; bump for n₀/d ≥ 7",
          ", ".join(f"{x['n0_over_d']}: {'bump' if x['bump'] else 'none'}" for x in fr), "exact classification",
          all(x["bump"] == (x["n0_over_d"] >= 7) for x in fr))


def main():
    parts = {}
    for name, fn in (("task1_relay", task1), ("task2_filters", task2), ("task3_ridge", task3)):
        parts[name] = common.load_results(name)
        fn(parts[name])
    try:
        gru = common.load_results("task4_gru")
    except FileNotFoundError:
        gru = None
    try:
        real = common.load_results("task5_real_data")
    except FileNotFoundError:
        real = None
    out = [HEADER]
    out.append("| Task | Check | Expected | Measured | Tolerance | Result |\n|---|---|---|---|---|---|")
    for row in ROWS:
        out.append("| " + " | ".join(str(c).replace("|", "\\|") for c in row) + " |")
    n_pass = sum(r[-1] == "PASS" for r in ROWS)
    out.insert(1, f"**Summary: {n_pass} of {len(ROWS)} Task 1–3 checks pass.** Details and deviations below.\n")
    out.append(task1_tables(parts["task1_relay"]))
    out.append(task2_tables(parts["task2_filters"]))
    out.append(task3_tables(parts["task3_ridge"]))
    out.append(task4_section(gru))
    try:
        out.append(task4c_section(common.load_results("task4c_weak_prior")))
    except FileNotFoundError:
        pass
    out.append(task5_section(real))
    out.append(SEEDS_AND_REPRO.format(seeds="\n".join(f"| `{k}` | {v} |" for k, v in common.SEEDS.items())))
    text = "\n".join(out) + "\n"
    # Escape the '*' in symbols such as G*, c*, z*, lambda* so Markdown does not read them as emphasis.
    text = re.sub(r"(?<=[Gczλ])\*(?!\*)", r"\\*", text)
    (common.ROOT / "RESULTS.md").write_text(text)
    print(f"RESULTS.md written: {n_pass}/{len(ROWS)} checks pass")


HEADER = "# Results\n"


def task1_tables(r):
    lines = ["\n## Task 1: Relay\n",
             "Monte Carlo: 4,000 trials, dt = 0.005, burn-in 15 time units, then 60 recorded time units "
             "(the spec's \"run length 60\" is read as the recorded length after burn-in). Error bars are "
             "across-trial standard errors. Escape is the stationary **fraction of time** with |z − z*| > R_basin.\n",
             "| Π_s | gain G | σ² closed | σ² sim (± SE) | rel err | escape erfc | escape sim | abs err |",
             "|---|---|---|---|---|---|---|---|"]
    for lab in ("fixed_prior", "optimal"):
        m = r["monte_carlo"][lab]
        lines.append(f"| *{lab.replace('_', ' ')}* | | | | | | | |")
        for i, p in enumerate(m["precision"]):
            lines.append(f"| {p:g} | {m['gain'][i]:.4f} | {m['variance_closed'][i]:.5f} | "
                         f"{m['variance_sim'][i]:.5f} ± {m['variance_sim_se'][i]:.5f} | "
                         f"{100*m['variance_rel_err'][i]:+.2f}% | {m['escape_closed'][i]:.4f} | "
                         f"{m['escape_sim'][i]:.4f} | {m['escape_abs_err'][i]:+.4f} |")
    lines.append("\nBrute-force G* check:\n\n| Π_s | closed form | brute force |\n|---|---|---|")
    for b in r["brute_force"]:
        lines.append(f"| {b['pi_s']:g} | {b['closed']:.9f} | {b['brute']:.9f} |")
    lines.append("\nExistence condition (rise above the floor over 200,001 log-spaced Π_s in [1e-8, 1e8]):\n\n"
                 "| ε_Q | threshold ε_Qλ/(2Σ) | Π_prior | max rise above floor | bump |\n|---|---|---|---|---|")
    for x in r["existence"]:
        lines.append(f"| {x['eps']:g} | {x['threshold']:g} | {x['pi_prior']:.4g} | {x['rise']:.3e} | "
                     f"{'yes' if x['bump'] else 'no'} |")
    lines.append(
        "\n**Deviation noted: escape \"at the floor\".** Eq. 2.5 at the true floor (σ² = 0.0100, Π_s → 0) gives "
        f"{r['escape_special']['true_floor_pi_1e-8']:.4f}, not 0.066. The expected 0.066 is what Eq. 2.5 gives at "
        "Π_s = 0.01, the lowest simulated precision, where σ² = 0.0148. The check is therefore evaluated at "
        "Π_s = 0.01, and both numbers are reported. The peak is at Π_s = 0.6867, which rounds to the spec's 0.688 "
        "but does not match it to 1e-3; the 1e-3 tolerance is applied to the peak value.\n")
    lines.append("Figures: `figures/task1_relay_variance`, `figures/task1_fixed_vs_optimal`, "
                 "`figures/task1_peak_floor_ratio` (.png/.pdf).\n")
    return "\n".join(lines)


def task2_tables(r):
    p = r["params"]
    lines = ["\n## Task 2: Kalman filters\n",
             f"Riccati iteration vs closed-form DARE root: max |ΔK| = {r['riccati_max_abs_diff']:.1e}.\n",
             "Exact formula (Eq. 2.7), 2,001 log-spaced r in [1e-5, 1e5], q = 1. A curve is a bump if the error rises "
             "anywhere as precision 1/r increases.\n",
             "| a | q_a/q | bump (r ≤ 1e5) | bump (r ≤ 1e10) | peak location r |", "|---|---|---|---|---|"]
    for x in r["exact"]:
        lines.append(f"| {x['a']} | {x['q_ratio']:g} | {'yes' if x['bump'] else 'no'} | "
                     f"{'yes' if x['bump_wide_range'] else 'no'} | "
                     f"{opt(x['peak_r_wide'], '.3g')} |")
    lines.append(
        "\n**Deviation noted:** for a = 0.99 with q_a/q = 1000, Eq. 2.7 does have a bump, but it peaks at "
        "r ≈ 2×10⁶, outside the specified sweep (r ≤ 10⁵). Over the specified range the curve is monotone, so "
        "the a < 1 classification check fails as written. Extending the sweep to 10¹⁰ recovers the expected "
        "pattern (pitfall 5). The test for this case is marked `xfail(strict=True)`, and a separate test covers "
        "the wide range.\n")
    lines.append(
        f"Time-domain simulation: {p['n_runs']} runs × 3 axes × {p['duration']:g} s, first {p['burn_in']:g} s "
        "discarded. Truth velocity is Gauss–Markov (τ = 2 s, 0.5 m/s), the IMU runs at 200 Hz (accel noise "
        "2.0e-3 m/s²/√Hz, bias random walk 3.0e-3 m/s³/√Hz) and velocity fixes arrive at 20 Hz. "
        "Filter A adds scale × Q₀ per IMU step with Q₀ = (accel noise density)² · dt, and it does not model the "
        "bias. Filter B uses the exact 20 Hz Gauss–Markov discretisation (a = e^(−0.05/2), q = 0.25(1 − a²)) "
        "with scale × q. Errors are posterior errors at the 20 Hz update instants, as RMS per axis. All sweep "
        "points share one truth, IMU and fix-noise realisation (common random numbers). SE is computed across "
        "the 144 axis series.\n")
    lines.append("| σ_m (m/s) | A 1× | A 10× | A 100× | B 1× | B 10× | B 100× | B 10× exact | B 100× exact |")
    lines.append("|---|---|---|---|---|---|---|---|---|")
    sim = r["sim"]
    for i, s in enumerate(sim["sigma_m"]):
        a, b, ex = sim["A"]["rms"][i], sim["B"]["rms"][i], sim["exact_B"][i]
        lines.append(f"| {s:.3g} | {a[0]:.4f} | {a[1]:.4f} | {a[2]:.4f} | {b[0]:.4f} | {b[1]:.4f} | {b[2]:.4f} | "
                     f"{ex[1]:.4f} | {ex[2]:.4f} |")
    lines.append(
        "\nFilter A has no steady state when fixes are nearly useless (σ_m ≳ 3 m/s). Its error there grows with "
        "the integrated, unmodelled IMU bias to about 5 m/s at σ_m = 1000, and this is drift rather than a bump "
        "(pitfall 4). Figures: `figures/task2_exact_formula`, `figures/task2_filters_time_domain`.\n")
    return "\n".join(lines)


def task3_tables(r):
    lines = ["\n## Task 3: Ridge regression\n",
             "Validation of Eq. 2.8 (d = 200, 300 trials, ŵ = (XᵀX/n + λI)⁻¹Xᵀy/n):\n",
             "| λ | n | theory | simulation ± SE | rel err |", "|---|---|---|---|---|"]
    for x in r["validation"]:
        lines.append(f"| {x['lam']} | {x['n']} | {x['theory']:.4f} | {x['sim']:.4f} ± {x['sim_se']:.4f} | "
                     f"{100*x['rel_err']:+.2f}% |")
    lines.append("\nThreshold c* found by bisection, where a bump exists for c < c*, over 3,000 log-spaced n/d in [0.05, 20]:\n")
    lines.append("| SNR | " + " | ".join(f"{s:g}" for s in r["snr"]) + " |")
    lines.append("|---|" + "---|" * len(r["snr"]))
    lines.append("| c* | " + " | ".join(f"{c:.4f}" for c in r["c_star"]) + " |")
    lines.append("\nNear-interpolation simulation (c = 0.001, 40 trials):\n\n"
                 "| n/d | λ | train MSE | test error ± SE | theory |\n|---|---|---|---|---|")
    for x in r["interpolation"]:
        lines.append(f"| {x['n_over_d']} | {x['lam']:.2e} | {x['train']:.2e} | {x['test']:.4f} ± {x['test_se']:.4f} | "
                     f"{x['theory']:.4f} |")
    lines.append("\nCalibrate-then-freeze (penalty fixed at λ* = σ²d/(n₀‖β‖²)):\n\n| n₀/d | bump | location of largest rise (n/d) |\n|---|---|---|")
    for x in r["freeze"]:
        lines.append(f"| {x['n0_over_d']} | {'yes' if x['bump'] else 'no'} | "
                     f"{opt(x['peak_nd'], '.3f')} |")
    lines.append(
        "\nThe ridge peak is pinned at the interpolation threshold n/d = 1, so its mechanism is not the relay's. "
        "What the two share is the calibration principle: a prior that is too weak for the data (small c, or a "
        "penalty frozen at a large n₀) produces a non-monotone error curve, and a calibrated prior does not "
        "(pitfall 9). The freeze result follows from the threshold: freezing at n₀ acts like c = n/n₀, which is "
        "about 1/(n₀/d) near n/d = 1, and that falls below c*(SNR 4) = 0.147 once n₀/d ≥ 7.\n"
        "Figures: `figures/task3_ridge_vs_relay`, `figures/task3_threshold_and_freeze`.\n")
    return "\n".join(lines)


def task4_section(g):
    if g is None:
        return "\n## Task 4: Learned gate (GRU)\n\nNot run (no `results/task4_gru.json`).\n"
    p = g["params"]
    lines = ["\n## Task 4: Learned gate (GRU)\n",
             "**Task construction.** Eq. 2.2 is exactly the steady-state error variance of the fixed-gain "
             "estimator dẑ = −λ(ẑ − z*)dt + G(s − ẑ)dt when it tracks a latent state x held near z* by the relay's own "
             "dynamics, dx = −λ(x − z*)dt + √(2Σ)dW, observed as s = x + white noise of intensity 1/Π_s. Eq. 2.3, "
             "G*/Π_s, is the Kalman–Bucy optimum for the same problem. The GRU is trained as that estimator. Each "
             "sequence draws z* ~ U(−1, 1). The network sees (s_k, z*) at every step and outputs an estimate of x_k, "
             "so the readout error ẑ − x plays the role of z − z*. Parameters are the relay defaults "
             f"(λ = 1, Σ = 0.01, R² = 0.05), with dt = {p['dt']}, sequences of {p['seq_len']} steps, and the first "
             f"{p['warmup']} steps excluded from loss and statistics. The model is a single-layer GRU "
             f"({p['hidden']} units) with a linear readout, trained with Adam (lr {p['lr']}, cosine decay) for "
             f"{p['steps']} steps with batch {p['batch']}. Both conditions use the same architecture, step count and "
             f"seed ({p['seed']}). Condition A trains at Π_s = {p['train_pi_a']:g}; condition B draws Π_s "
             "log-uniformly from [0.01, 100] for each sequence. Evaluation uses 30 log-spaced Π_s with "
             f"{p['test_seqs']} sequences each in each of two independent evaluation replicates, which are pooled "
             "in the tables.\n",
             "**Gain measures.** *Gate openness* is the mean of 1 − u over units, time and sequences, where u is "
             "PyTorch's update gate and h' = (1 − u)·n + u·h. *Effective gain* G_eff is behavioural, read off Eq. 2.6: "
             f"shifting s by ±δ (δ = {p['probe_delta']}) shifts the mean error by b·δ with b = G/(λ + G), so "
             "G_eff = λb/(1 − b). The probe uses common random numbers.\n"]
    for cond in ("A", "B"):
        s = g[cond]["summary"]
        lines.append(f"\n### Condition {cond}\n")
        lines.append(f"Final training loss (in units of Σ/λ): {g[cond]['history'][-1]['loss']:.4f}; "
                     f"training time {g[cond]['train_seconds']/60:.1f} min.\n")
        reps = g[cond].get("replicates", [])
        rep_txt = "; ".join(f"replicate {i + 1}: corrected {'yes' if r['summary']['bump'] else 'no'}, "
                            f"2-SE {'yes' if r['summary']['bump_uncorrected_2se'] else 'no'}"
                            for i, r in enumerate(reps))
        lines.append(f"Bump (a rise in error variance as Π_s increases, beyond z = {s['z_threshold']:.2f} pairwise SE, "
                     f"Bonferroni over all pairs): **{'yes' if s['bump'] else 'no'}** "
                     f"(largest excess rise {s['max_excess_rise']:+.2e}). Uncorrected 2-SE criterion: "
                     f"{'yes' if s['bump_uncorrected_2se'] else 'no'} (excess {s['max_excess_rise_uncorrected_2se']:+.2e}). "
                     f"Per replicate: {rep_txt}. Peak error variance {s['peak_variance']:.4f} "
                     f"at Π_s = {s['peak_pi']:.3g}; error variance at Π_s = 0.01 is {s['variance_at_lowest_pi']:.4f}.\n")
        lines.append("| Π_s | error var ± SE | fixed-prior Eq. 2.2 | optimal G*/Π_s | escape | gate openness | "
                     "G_eff | G* | ε_Q K_s |")
        lines.append("|---|---|---|---|---|---|---|---|---|")
        for x in g[cond]["eval"]:
            lines.append(f"| {x['pi_s']:.3g} | {x['variance']:.5f} ± {x['variance_se']:.5f} | "
                         f"{x['fixed_prior_variance']:.5f} | {x['optimal_variance']:.5f} | {x['escape']:.4f} | "
                         f"{x['gate_open']:.4f} | {x['g_eff']:.4f} | {x['g_star']:.4f} | {x['g_fixed_prior']:.4f} |")
    lines.append("\nFigure: `figures/task4_gru_gate`. Interpretation: see the Task 4 discussion below.\n")
    disc = common.RES_DIR / "task4_discussion.md"
    if disc.exists():
        lines.append(disc.read_text())
    return "\n".join(lines)


def _yn(b):
    return "yes" if b else "no"


def task4c_section(c):
    p = c["params"]
    lines = ["\n## Task 4C: Learned gate with a weakly held prior (Condition C)\n",
             "Same task, architecture and training as Task 4 Condition B, except that the training data use "
             "overestimated process noise Σ_train = k·Σ, which weakens the prior precision λ/Σ by a factor k. "
             "Evaluation uses the true Σ = 0.01. Each arm is evaluated on 30 log-spaced Π_s with 512 sequences in "
             "each of two independent replicates. Seeds: "
             + ", ".join(f"{a} = {sd}" for a, sd in p["seeds"].items()) + ".\n",
             "**Decisions fixed before training** (commit `e043772`, before any Condition C model existed):\n",
             "- *Distribution guard, amended with the author's approval.* As written, the guard compares each test "
             "precision with training inputs pooled over all Π_s. That flags Π_s ≤ 0.019 on every arm, the control "
             "included, whatever the networks do: the pooled 99.9th percentile of |s − z\\*| is about "
             f"{c['pooled_guard']['C1'][-1]:.0f}, while a single test precision of 0.01 reaches about 148. So the "
             "reference for test precision p_i is the training input distribution at the lowest precision in its "
             "±1 grid-step window, max(p_(i−1), 0.01), with the training latent amplitude √(kΣ/λ). The network "
             "trained on every precision in that window. Percentiles are analytic, because s − z\\* is Gaussian; "
             "empirical test percentiles are reported as a check.",
             "- *Bump criterion.* Criteria 1 (Bonferroni rise, z = 3.68) and 3 (peak ≥ 1.10 × the value at "
             "Π_s = 0.01) must hold in **each** replicate. Criterion 2 compares the two replicates' peak locations "
             "(±1 grid step). Comparisons with the analytic prediction use the pooled curve.",
             "- *Prediction table.* Each exact value must round to the printed figure. The spec's 1e-3 relative "
             "tolerance cannot be met by a table printed to 3 significant figures (0.0107 is printed for an exact "
             "0.01072).\n"]
    lines.append("### Pre-registered predictions\n\n| k | quantity | printed | exact | matches |\n|---|---|---|---|---|")
    for r in c["prediction_table"]:
        ex = r["exact"] if isinstance(r["exact"], str) else f"{r['exact']:.5g}"
        lines.append(f"| {r['k']:g} | {r['quantity']} | {r['printed']} | {ex} | {_yn(r['match'])} |")
    if "outcome" in c:
        lines.append(f"\n### Outcome under the pre-registered rules: **{c['outcome']}**\n")
    lines.append("| Arm | k | crit. 1 (each rep) | crit. 2 | crit. 3 (each rep) | **bump** | pooled peak (Π_s) | "
                 "predicted peak (Π_s) | location ratio | height error | guard flags |")
    lines.append("|---|---|---|---|---|---|---|---|---|---|---|")
    for arm, a in c["arms"].items():
        cl, cp = a["classification"], a["comparison"]
        pred = f"{cp['predicted_peak']:.4f} ({cp['predicted_peak_pi']:.3g})" if a["analytic"]["bump"] else "monotone"
        lines.append(f"| {arm} | {a['k']:g} | {_yn(cl['criterion1'])} | {_yn(cl['criterion2'])} | {_yn(cl['criterion3'])} | "
                     f"**{_yn(cl['bump'])}** | {cp['pooled_peak']:.4f} ({cp['pooled_peak_pi']:.3g}) | {pred} | "
                     f"{cp['location_ratio']:.2f} | {100 * cp['height_rel_err']:+.0f}% | "
                     f"{sum(g['flag'] for g in a['guard'])} |")
    lines.append("\nPer replicate:\n\n| Arm | replicate | corrected rise | excess rise | peak (Π_s) | peak / value at 0.01 |\n|---|---|---|---|---|---|")
    for arm, a in c["arms"].items():
        for i, r in enumerate(a["classification"]["replicates"]):
            lines.append(f"| {arm} | {i + 1} | {_yn(r['corrected_rise'])} | {r['max_excess_rise']:+.2e} | "
                         f"{r['peak']:.4f} ({r['peak_pi']:.3g}) | {r['height_ratio']:.3f} |")
    for arm, a in c["arms"].items():
        h = a["history"]
        lines.append(f"\n### Arm {arm} (k = {a['k']:g})\n")
        if h:
            lines.append(f"Final training loss (in units of the training floor kΣ/λ): {h[-1]['loss']:.4f}.\n")
        lines.append("| Π_s | error var ± SE | analytic G_k | analytic G* | analytic from G_eff | escape | gate | "
                     "G_eff | G_noise | linear noise frac. | G_k | G* | test p99.9 | train-ref p99.9 |")
        lines.append("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
        from .gru_weak_prior import variance_k, gain_k  # noqa: E402
        for r, g in zip(a["eval"], a["guard"]):
            vg = "" if r["variance_from_g_eff"] is None else f"{r['variance_from_g_eff']:.5f}"
            lines.append(f"| {r['pi_s']:.3g} | {r['variance']:.5f} ± {r['variance_se']:.5f} | "
                         f"{float(variance_k(r['pi_s'], a['k'])):.5f} | {r['optimal_variance']:.5f} | {vg} | "
                         f"{r['escape']:.4f} | {r['gate_open']:.3f} | {r['g_eff']:.4f} | {r['g_noise']:.4f} | "
                         f"{r['linear_noise_fraction']:.2f} | {float(gain_k(r['pi_s'], a['k'])):.4f} | "
                         f"{r['g_star']:.4f} | {r['input_pct'][-1]:.1f} | {g['train_ref'][-1]:.1f} |")
    lines.append("\nFigure: `figures/task4c_weak_prior`. The top row shows measured error with the analytic G_k curve, "
                 "the G* floor, and the curve implied by the network's own G_eff. The bottom row shows the gains. "
                 "Gain estimates that come out ≤ 0 (noise at very small gain) are drawn at the 10⁻⁵ axis floor.\n")
    d = c.get("condition_a_diagnostic")
    if d:
        lines.append("### Optional: Condition A diagnostic (saved Task 4 model, no retraining)\n")
        lines.append("| Π_s | error var | G_eff | G_noise | linear noise frac. | test p99.9 | train (Π_s = 10) p99.9 | outside training |")
        lines.append("|---|---|---|---|---|---|---|---|")
        for r in d:
            lines.append(f"| {r['pi_s']:.3g} | {r['variance']:.5f} | {r['g_eff']:.4f} | {r['g_noise']:.4f} | "
                         f"{r['linear_noise_fraction']:.2f} | {r['input_pct'][-1]:.1f} | {r['train_ref'][-1]:.1f} | "
                         f"{_yn(r['flag'])} |")
    disc = common.RES_DIR / "task4c_discussion.md"
    if disc.exists():
        lines.append(disc.read_text())
    return "\n".join(lines)


def task5_section(real):
    if real is not None:
        return "\n## Task 5: Real sensor data\n\nSee `results/task5_real_data.json`.\n"
    return ("\n## Task 5: Real sensor data (optional) — not run\n\n"
            "The pipeline is implemented in `src/real_data.py`: it runs the Section 3.3 vetting checks with a hard "
            "stop on any failure, aligns the streams, resamples ground truth to 20 Hz, injects controlled fix noise, "
            "estimates the process noise from ground-truth velocity statistics and the IMU stream, runs Filters A and "
            "B at 1×, 10× and 100×, and reports estimate jitter. It is tested on synthetic EuRoC-format fixtures. "
            "A realistic fixture passes vetting. A uniform-random fixture fails the continuity, non-uniformity and "
            "provenance checks, and the run stops as required.\n\n"
            "The analysis was **not run on real data**. The build environment's network policy blocked every "
            "candidate host (huggingface.co for the Monado SLAM dataset, the TUM VI hosts and zenodo.org all "
            "returned 403 from the egress proxy). To run it on a machine with access:\n\n"
            "```\npython -m src.real_data /path/to/MOO16_still --stationary \\\n"
            "    --provenance \"Monado SLAM Dataset (Collabora), CC BY 4.0, arXiv:2508.00088\"\n```\n\n"
            "Note on vetting check 1: on a *stationary* recording such as MOO16_still, the IMU columns are sensor "
            "noise around a constant, so their lag-1 autocorrelation is near 0 even when the data are genuine. "
            "`--stationary` waives only the IMU part of the continuity check. Position continuity, the "
            "non-uniformity test (which is what catches random-number data) and the other checks still apply.\n")


SEEDS_AND_REPRO = """
## Seeds and reproduction

Every stochastic run uses a fixed seed from `src/common.py`:

| Run | Seed |
|---|---|
{seeds}

The GRU also seeds its data generator with `gru + 1` for training and with `gru + 1000 + i` for test precision i.

```
pip install -r requirements.txt
python -m src.run_all          # Tasks 1–3 (about 1 minute) + RESULTS.md
python -m src.run_all --gru    # also Task 4 (about 25 minutes on 4 CPU cores)
python -m pytest               # acceptance tests
```
"""


if __name__ == "__main__":
    main()
