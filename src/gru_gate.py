"""Task 4: learned gate (GRU).

Task construction
-----------------
Eq. 2.2 is exactly the steady-state error variance of a fixed-gain estimator
    dz_hat = -lam (z_hat - z*) dt + G (s - z_hat) dt
tracking a latent state x that is held near z* by the relay's own internal dynamics,
    dx = -lam (x - z*) dt + sqrt(2 Sigma) dW,     s dt = x dt + dW_s / sqrt(Pi_s),
and G*(Pi_s)/Pi_s (Eq. 2.3) is the Kalman-Bucy optimum for the same problem.  So the
GRU is trained as that estimator: per sequence z* ~ U(-1, 1); the network sees
(s_k, z*) at each step and outputs an estimate of x_k.  Readout error
e = z_hat - x plays the role of z - z* in the relay; we report its variance,
the stationary fraction of time with |e| > R_basin, the mean update-gate
activation, and a behavioural effective gain obtained from Eq. 2.6: feeding
s with an offset delta gives mean error b*delta with b = G/(lam + G), so
G_eff = lam * b / (1 - b).
"""
from __future__ import annotations

import time

import numpy as np

from . import common, relay

DT = 0.05
SEQ_LEN = 400          # 20 time units (relaxation time <= 1)
WARMUP = 100           # steps excluded from loss and statistics
HIDDEN = 32
BATCH = 128
TRAIN_STEPS = 3000
LR = 3e-3
TRAIN_PI_A = 10.0
PI_RANGE = (1e-2, 1e2)
TEST_PIS = np.logspace(-2, 2, 30)
TEST_SEQS = 512
PROBE_DELTA = 0.1


def _torch():
    import torch
    torch.set_num_threads(4)
    return torch


def make_batch(torch, gen, pis, seq_len=SEQ_LEN, dt=DT, delta=0.0, lam=relay.LAM, sigma=relay.SIGMA,
               return_noise=False):
    """Sequences of (s, z*) inputs and latent targets x. `pis` has one precision per sequence.

    With return_noise=True also returns the injected observation noise (s = x + delta + noise).
    """
    b = len(pis)
    pis = torch.as_tensor(pis, dtype=torch.float32)[:, None]
    zstar = torch.rand(b, 1, generator=gen) * 2 - 1
    a = float(np.exp(-lam * dt))
    step_sd = float(np.sqrt(sigma / lam * (1 - a * a)))
    w = torch.randn(b, seq_len, generator=gen)
    x = torch.empty(b, seq_len)
    xk = zstar[:, 0] + np.sqrt(sigma / lam) * w[:, 0]
    for k in range(seq_len):
        if k:
            xk = zstar[:, 0] + a * (xk - zstar[:, 0]) + step_sd * w[:, k]
        x[:, k] = xk
    noise = torch.randn(b, seq_len, generator=gen) / torch.sqrt(pis * dt)
    s = x + delta + noise
    inputs = torch.stack([s, zstar.expand(b, seq_len)], dim=-1)
    if return_noise:
        return inputs, x, noise
    return inputs, x


class GateNet:
    """Single-layer GRU with linear readout; manual cell for gate logging."""

    def __init__(self, torch, hidden=HIDDEN):
        self.torch = torch
        self.gru = torch.nn.GRU(2, hidden, batch_first=True)
        self.readout = torch.nn.Linear(hidden, 1)

    def parameters(self):
        return list(self.gru.parameters()) + list(self.readout.parameters())

    def __call__(self, inputs):
        h, _ = self.gru(inputs)
        return self.readout(h)[..., 0]

    def forward_with_gates(self, inputs):
        """Same computation as __call__, unrolled to expose the update gate.

        PyTorch convention: h' = (1 - u) * n + u * h, so the fraction of new
        information admitted per step ("gate openness") is 1 - u.
        """
        torch = self.torch
        g = self.gru
        w_ir, w_iz, w_in = g.weight_ih_l0.chunk(3)
        w_hr, w_hz, w_hn = g.weight_hh_l0.chunk(3)
        b_ir, b_iz, b_in = g.bias_ih_l0.chunk(3)
        b_hr, b_hz, b_hn = g.bias_hh_l0.chunk(3)
        b, t, _ = inputs.shape
        h = torch.zeros(b, g.hidden_size)
        hs, us = [], []
        for k in range(t):
            xk = inputs[:, k]
            r = torch.sigmoid(xk @ w_ir.T + b_ir + h @ w_hr.T + b_hr)
            u = torch.sigmoid(xk @ w_iz.T + b_iz + h @ w_hz.T + b_hz)
            n = torch.tanh(xk @ w_in.T + b_in + r * (h @ w_hn.T + b_hn))
            h = (1 - u) * n + u * h
            hs.append(h)
            us.append(u)
        hs = torch.stack(hs, 1)
        return self.readout(hs)[..., 0], torch.stack(us, 1)


def train(condition, steps=TRAIN_STEPS, batch=BATCH, log_every=250, verbose=True, seed=None,
          sigma=relay.SIGMA):
    """Train one GRU. Condition "A" uses Pi_s = TRAIN_PI_A; any other condition draws Pi_s
    log-uniformly per sequence. `sigma` is the latent process noise used to generate training data."""
    torch = _torch()
    seed = common.SEEDS["gru"] if seed is None else seed
    torch.manual_seed(seed)
    net = GateNet(torch)
    opt = torch.optim.Adam(net.parameters(), lr=LR)
    sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, steps)
    gen = torch.Generator().manual_seed(seed + 1)
    lo, hi = np.log(PI_RANGE[0]), np.log(PI_RANGE[1])
    history = []
    t0 = time.time()
    for step in range(steps):
        if condition == "A":
            pis = np.full(batch, TRAIN_PI_A)
        else:
            pis = np.exp(lo + (hi - lo) * torch.rand(batch, generator=gen).numpy())
        inputs, x = make_batch(torch, gen, pis, sigma=sigma)
        out = net(inputs)
        # Loss in units of the training process's floor Sigma/lambda.
        loss = ((out[:, WARMUP:] - x[:, WARMUP:]) ** 2).mean() / (sigma / relay.LAM)
        opt.zero_grad()
        loss.backward()
        torch.nn.utils.clip_grad_norm_(net.parameters(), 1.0)
        opt.step()
        sched.step()
        if step % log_every == 0 or step == steps - 1:
            history.append(dict(step=step, loss=loss.item()))
            if verbose:
                print(f"[{condition}] step {step:5d} loss/floor {loss.item():.4f} ({time.time()-t0:.0f}s)",
                      flush=True)
    return net, history


def evaluate(net, pis=TEST_PIS, n_seqs=TEST_SEQS, delta=PROBE_DELTA, seed_base=1000):
    torch = _torch()
    r = np.sqrt(relay.R2_BASIN)
    rows = []
    with torch.no_grad():
        for i, p in enumerate(pis):
            stats = {}
            for sign in (0.0, +1.0, -1.0):
                # Same seed for all three: the offset probe uses common random numbers.
                gen = torch.Generator().manual_seed(common.SEEDS["gru"] + seed_base + i)
                inputs, x = make_batch(torch, gen, np.full(n_seqs, p), delta=sign * delta)
                if sign == 0.0:
                    out, u = net.forward_with_gates(inputs)
                    e = (out - x)[:, WARMUP:].numpy()
                    ms_seq = (e**2).mean(1)
                    stats.update(
                        variance=float(ms_seq.mean()), variance_se=float(ms_seq.std(ddof=1) / np.sqrt(n_seqs)),
                        escape=float((np.abs(e) > r).mean()),
                        gate_open=float((1 - u[:, WARMUP:]).mean()),
                        mean_error=float(e.mean()),
                    )
                else:
                    out = net(inputs)
                    stats[sign] = float((out - x)[:, WARMUP:].mean())
            b = (stats[1.0] - stats[-1.0]) / (2 * delta)
            g_eff = relay.LAM * b / (1 - b) if b < 1 else float("inf")
            rows.append(dict(pi_s=float(p), variance=stats["variance"], variance_se=stats["variance_se"],
                             escape=stats["escape"], gate_open=stats["gate_open"], bias_ratio=b, g_eff=g_eff,
                             g_star=float(relay.optimal_gain(p)), g_fixed_prior=float(relay.gain_fixed_prior(p)),
                             optimal_variance=float(relay.optimal_variance(p)),
                             fixed_prior_variance=float(relay.variance(p))))
    return rows


EVAL_SEED_BASES = (1000, 5000)  # two independent evaluation replicates


def pool(reps):
    """Average per-precision metrics over independent evaluation replicates."""
    out = []
    for rows in zip(*reps):
        row = {k: float(np.mean([r[k] for r in rows])) for k in rows[0]}
        row["variance_se"] = float(np.sqrt(sum(r["variance_se"] ** 2 for r in rows)) / len(rows))
        out.append(row)
    return out


def classify(rows):
    """Bump = a rise in error variance as Pi_s increases that exceeds sampling error.

    Primary criterion: z = Bonferroni threshold over all pairwise comparisons.
    The uncorrected 2-SE criterion is reported alongside.
    """
    y = np.array([r["variance"] for r in rows])
    e = np.array([r["variance_se"] for r in rows])
    floor = relay.SIGMA / relay.LAM
    i = int(np.argmax(y))
    zb = common.bonferroni_z(len(y))
    return dict(bump=bool(common.has_bump(y, e, z=zb)), z_threshold=zb,
                max_excess_rise=float(common.max_rise(y, e, z=zb)),
                bump_uncorrected_2se=bool(common.has_bump(y, e)),
                max_excess_rise_uncorrected_2se=float(common.max_rise(y, e)),
                peak_variance=float(y[i]), peak_pi=float(rows[i]["pi_s"]),
                variance_at_lowest_pi=float(y[0]), above_floor_anywhere=bool(np.any(y - 2 * e > floor)))


def evaluate_all(net):
    reps = [evaluate(net, seed_base=sb) for sb in EVAL_SEED_BASES]
    rows = pool(reps)
    return dict(eval=rows, summary=classify(rows),
                replicates=[dict(seed_base=sb, eval=r, summary=classify(r)) for sb, r in zip(EVAL_SEED_BASES, reps)])


def load_net(cond):
    torch = _torch()
    net = GateNet(torch)
    state = torch.load(common.RES_DIR / f"task4_gru_{cond}.pt")
    net.gru.load_state_dict(state["gru"])
    net.readout.load_state_dict(state["readout"])
    return net


def make_figures(res):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(1, 3, figsize=(15, 4.2))
    pis = np.logspace(-2, 2, 400)
    labels = {"A": f"GRU A (trained at Π_s = {TRAIN_PI_A:g})", "B": "GRU B (trained on Π_s ∈ [0.01, 100])"}
    ax = axes[0]
    ax.plot(pis, relay.variance(pis), color=common.MUTED, lw=1.5, ls="--", label="fixed-prior relay (Eq. 2.2)")
    ax.plot(pis, relay.optimal_variance(pis), color=common.INK, lw=1.5, ls=":", label="optimal G* (Eq. 2.3)")
    ax.axvline(TRAIN_PI_A, color=common.COLORS[0], lw=0.8, ls=":")
    for c, cond in zip(common.COLORS, ("A", "B")):
        rows = res[cond]["eval"]
        x = [r["pi_s"] for r in rows]
        y = np.array([r["variance"] for r in rows])
        e = np.array([r["variance_se"] for r in rows])
        ax.plot(x, y, "o-", color=c, ms=3.5, lw=1.6, label=labels[cond])
        ax.fill_between(x, y - 2 * e, y + 2 * e, color=c, alpha=0.18, lw=0)
    ax.set(xscale="log", yscale="log", xlabel="test precision Π_s", ylabel="readout error variance",
           title="Error variance")
    ax.legend(fontsize=7, frameon=False)
    common.style_axes(ax)

    ax = axes[1]
    ax.plot(pis, relay.escape_probability(relay.variance(pis)), color=common.MUTED, lw=1.5, ls="--",
            label="fixed-prior relay")
    ax.plot(pis, relay.escape_probability(relay.optimal_variance(pis)), color=common.INK, lw=1.5, ls=":",
            label="optimal G*")
    for c, cond in zip(common.COLORS, ("A", "B")):
        rows = res[cond]["eval"]
        ax.plot([r["pi_s"] for r in rows], [r["escape"] for r in rows], "o-", color=c, ms=3.5, lw=1.6,
                label=f"GRU {cond}")
    ax.set(xscale="log", xlabel="test precision Π_s", ylabel="fraction of time |e| > R_basin",
           title="Escape (time fraction)")
    ax.legend(fontsize=7, frameon=False)
    common.style_axes(ax)

    ax = axes[2]
    ax.plot(pis, relay.optimal_gain(pis), color=common.INK, lw=1.5, ls=":", label="G*(Π_s)")
    ax.plot(pis, relay.gain_fixed_prior(pis), color=common.MUTED, lw=1.5, ls="--", label="ε_Q K_s (Π_prior = 1)")
    for c, cond in zip(common.COLORS, ("A", "B")):
        rows = res[cond]["eval"]
        x = [r["pi_s"] for r in rows]
        ax.plot(x, [max(r["g_eff"], 1e-4) for r in rows], "o-", color=c, ms=3.5, lw=1.6,
                label=f"GRU {cond}: effective gain (Eq. 2.6 probe)")
        ax.plot(x, [r["gate_open"] / DT for r in rows], "s", color=c, ms=3, mfc="white",
                label=f"GRU {cond}: mean gate openness / dt")
    ax.set(xscale="log", yscale="log", xlabel="test precision Π_s", ylabel="gain",
           title="Gain: learned vs optimal vs fixed prior")
    ax.legend(fontsize=7, frameon=False)
    common.style_axes(ax)
    common.save_fig(fig, "task4_gru_gate")
    plt.close(fig)


def main(steps=TRAIN_STEPS):
    res = dict(params=dict(eval_seed_bases=EVAL_SEED_BASES, dt=DT, seq_len=SEQ_LEN, warmup=WARMUP, hidden=HIDDEN, batch=BATCH, steps=steps,
                           lr=LR, train_pi_a=TRAIN_PI_A, pi_range=PI_RANGE, test_seqs=TEST_SEQS,
                           probe_delta=PROBE_DELTA, seed=common.SEEDS["gru"]))
    torch = _torch()
    for cond in ("A", "B"):
        t0 = time.time()
        net, hist = train(cond, steps=steps)
        train_s = time.time() - t0
        torch.save({"gru": net.gru.state_dict(), "readout": net.readout.state_dict()},
                   common.RES_DIR / f"task4_gru_{cond}.pt")
        res[cond] = dict(history=hist, train_seconds=train_s, **evaluate_all(net))
    make_figures(res)
    common.save_results("task4_gru", res)
    return res


if __name__ == "__main__":
    import sys
    r = main(int(sys.argv[1]) if len(sys.argv) > 1 else TRAIN_STEPS)
    for cond in ("A", "B"):
        print(cond, r[cond]["summary"])
        for row in r[cond]["eval"]:
            print(f"  Π={row['pi_s']:8.3f} var={row['variance']:.5f} esc={row['escape']:.3f} "
                  f"gate={row['gate_open']:.3f} Geff={row['g_eff']:.4f} G*={row['g_star']:.4f} "
                  f"Kfix={row['g_fixed_prior']:.3f}")
