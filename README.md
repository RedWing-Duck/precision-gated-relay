# Precision-Gated Relay

> **Where this sits:** This was the first hands-on test in the line of work that became the failure-set classification published in the Bounded-Failure-Window repo. The bounded error "bump" tested here is an early form of the bounded failure window: a miscalibrated system does not fail everywhere, it fails inside a bounded region, and the region has edges you can compute. Tasks 1-3 verify the linear theory, Task 4 tests whether a learned gate behaves the same way (it does not, in the single-precision case), and Task 4C confirms the bump in a learned estimator under a pre-registered test. Published as a clean export of the original private working repo, Dec 2026; content unmodified except for this note and the LICENSE.

This project tests one claim. A precision-gated system whose gain is set by a miscalibrated prior should show a
bounded error "bump" as input precision improves, and a correctly calibrated system should not. It was built
from the *Precision-Gated Relay: Build Spec*. The measured numbers and pass/fail for each acceptance check are in
[`RESULTS.md`](RESULTS.md).

| Task | Module | What it does |
|---|---|---|
| 1 Relay | `src/relay.py` | Closed forms (Eqs. 2.2–2.6), Euler–Maruyama Monte Carlo, optimal gain, existence condition |
| 2 Filters | `src/filters.py` | Exact mistuned-Kalman error (Eq. 2.7); time-domain IMU + velocity-fix simulation (Filters A/B) |
| 3 Ridge | `src/ridge.py` | Asymptotic ridge risk (Eq. 2.8), double descent, threshold c*, calibrate-then-freeze |
| 4 GRU gate | `src/gru_gate.py` | Single-layer GRU trained at one precision (A) or across precisions (B) |
| 4C Weak prior | `src/gru_weak_prior.py` | GRU trained with overestimated process noise (Condition C), pre-registered bump test |
| 5 Real data | `src/real_data.py` | Vetting checks + Filters A/B on a EuRoC-format recording (optional; not run here) |

Shared helpers are in `src/common.py`: seeds, figure style, bump classification and JSON I/O.
`src/report.py` builds `RESULTS.md` from `results/*.json`.

```
pip install -r requirements.txt
python -m src.run_all          # Tasks 1–3 + RESULTS.md (about 1 minute)
python -m src.run_all --gru    # also Task 4 (about 25 minutes on 4 CPU cores)
python -m src.gru_weak_prior   # Task 4C, Condition C (about 40 minutes); --eval-only reuses saved weights
python -m pytest               # acceptance tests (about 3 minutes)
python -m src.make_pdf         # RESULTS.md -> RESULTS.pdf with figures inline (needs markdown, playwright)
```

Figures are written to `figures/` as both PNG and PDF.
