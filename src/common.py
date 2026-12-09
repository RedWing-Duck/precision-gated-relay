"""Shared helpers: paths, seeds, figure style/saving, JSON results, bump classification."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
FIG_DIR = ROOT / "figures"
RES_DIR = ROOT / "results"

# Fixed seeds, one per stochastic run (recorded in RESULTS.md).
SEEDS = {
    "relay_mc": 20260923,
    "relay_mc_optimal": 20260924,
    "filters_sim": 20260925,
    "ridge_validate": 20260926,
    "ridge_interp": 20260927,
    "gru": 20260928,
    "real_data": 20260929,
    "task4c_C1": 20260930,
    "task4c_C3": 20260931,
    "task4c_C10": 20260932,
    "task4c_C100": 20260933,
}

# Categorical palette (fixed order) + neutral for reference lines.
COLORS = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#e87ba4", "#4a3aa7"]
INK = "#0b0b0b"
MUTED = "#52514e"
GRID = "#d9d8d4"


def rng(name: str) -> np.random.Generator:
    return np.random.default_rng(SEEDS[name])


def style_axes(ax):
    ax.grid(True, which="major", color=GRID, lw=0.6)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(MUTED)
    ax.tick_params(colors=MUTED, labelcolor=INK)


def save_fig(fig, name: str):
    FIG_DIR.mkdir(exist_ok=True)
    fig.tight_layout()
    for ext in ("png", "pdf"):
        fig.savefig(FIG_DIR / f"{name}.{ext}", dpi=150)


def save_results(name: str, data: dict):
    RES_DIR.mkdir(exist_ok=True)
    with open(RES_DIR / f"{name}.json", "w") as f:
        json.dump(data, f, indent=2, default=_to_builtin)


def load_results(name: str) -> dict:
    with open(RES_DIR / f"{name}.json") as f:
        return json.load(f)


def _to_builtin(o):
    if isinstance(o, np.generic):
        return o.item()
    if isinstance(o, np.ndarray):
        return o.tolist()
    raise TypeError(type(o))


def max_rise(y, err=None, rel_tol: float = 0.0, z: float = 2.0) -> float:
    """Largest increase y[j] - min(y[:j]) along the array (ordered by increasing precision).

    If `err` (per-point standard error) is given, a rise only counts beyond
    z*sqrt(err_i^2 + err_j^2); returns the largest excess rise (<= 0 means none).
    """
    y = np.asarray(y, float)
    if err is None:
        run_min = np.minimum.accumulate(y)
        return float(np.max(y - run_min - rel_tol * np.abs(run_min)))
    err = np.asarray(err, float)
    best = -np.inf
    for j in range(1, len(y)):
        excess = y[j] - y[:j] - z * np.sqrt(err[j] ** 2 + err[:j] ** 2)
        best = max(best, float(excess.max()))
    return best


def has_bump(y, err=None, rel_tol: float = 1e-9, z: float = 2.0) -> bool:
    """True if the curve (ordered by increasing precision) ever rises above an earlier value."""
    return max_rise(y, err, rel_tol if err is None else 0.0, z) > 0


def bonferroni_z(n_points: int, alpha: float = 0.05) -> float:
    """One-sided z threshold for all n(n-1)/2 pairwise rise comparisons at family-wise level alpha."""
    from scipy.stats import norm
    return float(norm.isf(alpha / (n_points * (n_points - 1) / 2)))
