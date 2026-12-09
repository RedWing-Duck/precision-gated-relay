"""Task 5 (optional): run the Task 2 filters on a real IMU + ground-truth recording.

Usage:
    python -m src.real_data <sequence_dir> --provenance "<who recorded it / paper / URL>"

<sequence_dir> is in EuRoC (ASL) layout: mav0/imu0/data.csv plus a ground-truth file
(mav0/state_groundtruth_estimate0/data.csv, mav0/gt/data.csv or mav0/mocap0/data.csv)
whose first column is a timestamp in ns followed by position x, y, z and, when present,
an orientation quaternion (w, x, y, z).

The Section 3.3 vetting checks run first and the script stops if any fails.
The IMU stream and the motion are real; the velocity fixes are ground truth plus
injected Gaussian noise at each sigma_m, so the fix noise is controlled.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

from . import common, filters

GT_CANDIDATES = ("mav0/state_groundtruth_estimate0/data.csv", "mav0/gt/data.csv", "mav0/mocap0/data.csv")
GRAVITY = np.array([0.0, 0.0, 9.81])


class VettingError(RuntimeError):
    pass


# ------------------------------------------------------------------ loading
def _read_csv(path):
    df = pd.read_csv(path, comment=None)
    df.columns = [c.strip().lstrip("#").strip() for c in df.columns]
    return df


def load_sequence(seq_dir):
    seq_dir = Path(seq_dir)
    imu = _read_csv(seq_dir / "mav0/imu0/data.csv")
    gt_path = next((seq_dir / c for c in GT_CANDIDATES if (seq_dir / c).exists()), None)
    if gt_path is None:
        raise FileNotFoundError(f"no ground-truth file among {GT_CANDIDATES}")
    gt = _read_csv(gt_path)
    imu_t = imu.iloc[:, 0].to_numpy(np.int64) * 1e-9
    gyro = imu.iloc[:, 1:4].to_numpy(float)
    acc = imu.iloc[:, 4:7].to_numpy(float)
    gt_t = gt.iloc[:, 0].to_numpy(np.int64) * 1e-9
    pos = gt.iloc[:, 1:4].to_numpy(float)
    quat = gt.iloc[:, 4:8].to_numpy(float) if gt.shape[1] >= 8 else None
    vel = None
    vel_cols = [c for c in gt.columns if c.lower().startswith("v_") or c.lower().startswith("v_rs_r_")]
    if len(vel_cols) >= 3:
        vel = gt[vel_cols[:3]].to_numpy(float)
    return dict(imu_t=imu_t, gyro=gyro, acc=acc, gt_t=gt_t, pos=pos, quat=quat, vel=vel, gt_path=str(gt_path))


# ------------------------------------------------------------------ vetting (Section 3.3)
def lag1_autocorr(x):
    x = np.asarray(x, float) - np.mean(x)
    denom = np.dot(x, x)
    return float(np.dot(x[:-1], x[1:]) / denom) if denom > 0 else 1.0


def vet(seq, provenance, min_rate=100.0, min_autocorr=0.9, stationary=False):
    """Section 3.3 checks. Returns a list of dicts with name / passed / detail.

    With `stationary=True` the IMU part of the continuity check is not applied: on a
    still recording the IMU columns are sensor noise around a constant, so their lag-1
    autocorrelation is near 0 even for genuine data. Position continuity, the
    non-uniformity test and the other checks still apply.
    """
    checks = []

    ac_pos = [lag1_autocorr(seq["pos"][:, i]) for i in range(3)]
    ac_imu = [lag1_autocorr(c) for c in np.column_stack([seq["gyro"], seq["acc"]]).T]
    imu_ok = stationary or min(ac_imu) > min_autocorr
    checks.append(dict(name="temporal continuity", passed=bool(min(ac_pos) > min_autocorr and imu_ok),
                       detail=f"min lag-1 autocorr position {min(ac_pos):.3f}, IMU {min(ac_imu):.3f}"
                              + (" (IMU not required: stationary recording)" if stationary else "")))

    dt = np.diff(seq["gt_t"])
    fd_speed = np.linalg.norm(np.diff(seq["pos"], axis=0), axis=1) / dt
    if seq["vel"] is not None:
        rec_speed = np.linalg.norm(0.5 * (seq["vel"][1:] + seq["vel"][:-1]), axis=1)
        err = np.median(np.abs(fd_speed - rec_speed)) / max(np.median(rec_speed), 1e-3)
        ok = err < 0.2 or np.median(np.abs(fd_speed - rec_speed)) < 0.02
        detail = f"median |finite-diff speed - recorded speed| / median speed = {err:.3f}"
    else:
        ok = bool(np.percentile(fd_speed, 99) < 10.0)
        detail = f"no recorded speed; 99th pct finite-diff speed {np.percentile(fd_speed, 99):.2f} m/s (< 10)"
    checks.append(dict(name="kinematic consistency", passed=bool(ok), detail=detail))

    rate = 1 / np.median(np.diff(seq["imu_t"]))
    checks.append(dict(name="sample rate", passed=bool(rate >= min_rate), detail=f"IMU {rate:.1f} Hz"))

    uniform_cols = []
    for name, col in zip(["gx", "gy", "gz", "ax", "ay", "az", "px", "py", "pz"],
                         np.column_stack([seq["gyro"], seq["acc"]]).T.tolist() + seq["pos"].T.tolist()):
        col = np.asarray(col)
        lo, hi = col.min(), col.max()
        if hi <= lo:
            continue
        sub = col[:: max(1, len(col) // 5000)]
        p = stats.kstest((sub - lo) / (hi - lo), "uniform").pvalue
        if p > 0.01:
            uniform_cols.append(f"{name} (KS p={p:.2f})")
    checks.append(dict(name="non-uniform distributions", passed=not uniform_cols,
                       detail="uniform-looking: " + ", ".join(uniform_cols) if uniform_cols else "no column looks uniform"))

    checks.append(dict(name="provenance", passed=bool(provenance and provenance.strip()),
                       detail=provenance or "none given"))
    return checks


# ------------------------------------------------------------------ analysis
def quat_to_rot(q):
    w, x, y, z = q.T
    return np.stack([
        np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - w * z), 2 * (x * z + w * y)], -1),
        np.stack([2 * (x * y + w * z), 1 - 2 * (x * x + z * z), 2 * (y * z - w * x)], -1),
        np.stack([2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y)], -1),
    ], -2)


def prepare(seq, fs_fix=filters.FS_FIX):
    """Align streams on the IMU clock; world-frame, gravity-removed acceleration; GT velocity at 20 Hz."""
    t0, t1 = max(seq["imu_t"][0], seq["gt_t"][0]), min(seq["imu_t"][-1], seq["gt_t"][-1])
    keep = (seq["imu_t"] >= t0) & (seq["imu_t"] <= t1)
    imu_t, acc = seq["imu_t"][keep], seq["acc"][keep]
    if seq["quat"] is not None:
        q = np.column_stack([np.interp(imu_t, seq["gt_t"], seq["quat"][:, i]) for i in range(4)])
        q /= np.linalg.norm(q, axis=1, keepdims=True)
        acc_w = np.einsum("nij,nj->ni", quat_to_rot(q), acc) - GRAVITY
    else:
        acc_w = acc - acc.mean(0)  # no orientation: assume fixed attitude, remove mean (gravity + bias)
    fix_t = np.arange(t0, t1, 1 / fs_fix)
    pos_fix = np.column_stack([np.interp(fix_t, seq["gt_t"], seq["pos"][:, i]) for i in range(3)])
    vel_fix = np.gradient(pos_fix, 1 / fs_fix, axis=0)
    return dict(imu_t=imu_t, acc_w=acc_w, fix_t=fix_t, vel_fix=vel_fix)


def estimate_process_noise(prep, fs_fix=filters.FS_FIX):
    """Gauss-Markov fit to GT velocity (Filter B) and white accel noise level (Filter A)."""
    v = prep["vel_fix"]
    var = float(np.mean(np.var(v, axis=0)))
    rho = float(np.clip(np.mean([lag1_autocorr(v[:, i]) for i in range(3)]), 1e-6, 1 - 1e-9))
    q_b = var * (1 - rho * rho)
    dt_imu = float(np.median(np.diff(prep["imu_t"])))
    q_a = float(np.mean(np.var(np.diff(prep["acc_w"], axis=0), axis=0)) / 2 * dt_imu**2)
    return dict(gm_var=var, gm_a=rho, q_b=q_b, q0_a=q_a, dt_imu=dt_imu)


def run_filters(prep, noise, sigma_m=filters.SIGMA_M, scales=filters.SCALES, burn_in=5.0, n_rep=8,
                seed_name="real_data"):
    rng = common.rng(seed_name)
    sm = np.asarray(sigma_m, float)[:, None, None]
    sc = np.asarray(scales, float)[None, :, None]
    r = sm**2
    idx = np.searchsorted(prep["imu_t"], prep["fix_t"])
    v_true = prep["vel_fix"]
    out = {}
    for name in ("A", "B"):
        err2 = np.zeros((len(sigma_m), len(scales)))
        jit = np.zeros_like(err2)
        n = 0
        for _ in range(n_rep):
            x = np.zeros((len(sigma_m), len(scales), 3))
            p = np.full(x.shape[:2] + (1,), noise["gm_var"])
            fixes = v_true[:, None, None, :] + sm[None] * rng.standard_normal((len(v_true), 1, 1, 3))
            est = []
            prev = idx[0]
            for k in range(len(v_true)):
                if name == "A":
                    steps = idx[k] - prev
                    if steps > 0:
                        x = x + prep["acc_w"][prev:idx[k]].sum(0) * noise["dt_imu"]
                        p = p + sc * noise["q0_a"] * steps
                    prev = idx[k]
                else:
                    x = noise["gm_a"] * x
                    p = noise["gm_a"] ** 2 * p + sc * noise["q_b"]
                kk = p / (p + r)
                x = x + kk * (fixes[k] - x)
                p = (1 - kk) * p
                est.append(x.copy())
            est = np.array(est)
            keep = prep["fix_t"] - prep["fix_t"][0] >= burn_in
            e = est[keep] - v_true[keep][:, None, None, :]
            err2 += (e**2).mean(axis=(0, 3))
            jit += est[keep].var(axis=0).mean(-1)  # variance of the estimate around its own mean
            n += 1
        out[name] = dict(rms=np.sqrt(err2 / n), jitter=jit / n)
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("sequence_dir")
    ap.add_argument("--provenance", default="")
    ap.add_argument("--stationary", action="store_true", help="stationary recording: skip IMU continuity (see vet())")
    args = ap.parse_args(argv)
    seq = load_sequence(args.sequence_dir)
    checks = vet(seq, args.provenance, stationary=args.stationary)
    for c in checks:
        print(f"[{'PASS' if c['passed'] else 'FAIL'}] {c['name']}: {c['detail']}")
    if not all(c["passed"] for c in checks):
        failed = ", ".join(c["name"] for c in checks if not c["passed"])
        raise VettingError(f"dataset failed vetting ({failed}); analysis stopped")
    prep = prepare(seq)
    noise = estimate_process_noise(prep)
    res = run_filters(prep, noise)
    common.save_results("task5_real_data", dict(sequence=str(args.sequence_dir), provenance=args.provenance,
                                               checks=checks, noise=noise, sigma_m=filters.SIGMA_M,
                                               scales=filters.SCALES, results=res,
                                               note="IMU and motion are real; fix noise is injected"))
    return res


if __name__ == "__main__":
    try:
        main()
    except VettingError as e:
        print(f"STOP: {e}", file=sys.stderr)
        sys.exit(2)
