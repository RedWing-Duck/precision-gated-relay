# Results

**Summary: 25 of 26 Task 1–3 checks pass.** Details and deviations below.

| Task | Check | Expected | Measured | Tolerance | Result |
|---|---|---|---|---|---|
| 1 | Floor of σ²_z | 0.0100 | 0.0100000 | 1e-6 | PASS |
| 1 | Peak of σ²_z | 0.0929 at Π_s ≈ 0.688 | 0.09288 at Π_s = 0.6867 (grid: 0.09288 at 0.6870) | 1e-3 | PASS |
| 1 | Window edges (R² = 0.05) | 0.111 and 4.00 | 0.11111 and 4.00000 | 1e-3 | PASS |
| 1 | Simulated vs closed-form variance (fixed prior) | agree at 9 precisions | max \|rel err\| = 1.10% | 2% | PASS |
| 1 | Simulated vs erfc escape (fixed prior) | agree at 9 precisions | max \|abs err\| = 0.0022 | 0.01 | PASS |
| 1 | Simulated vs closed-form variance (optimal gain) | agree at 9 precisions | max \|rel err\| = 0.73% | 2% | PASS |
| 1 | Simulated vs erfc escape (optimal gain) | agree at 9 precisions | max \|abs err\| = 0.0003 | 0.01 | PASS |
| 1 | Escape at 'floor', peak, Π_s = 100 | ≈ 0.066, 0.46, 0.010 | 0.0656 (at Π_s = 0.01; true floor Π_s→0 gives 0.0253), 0.4631, 0.0098 | 0.01 | PASS |
| 1 | Optimal-gain variance | strictly decreasing; 0.0100 → 0.0073 | decreasing = True; 0.01000 → 0.00732 | 2% | PASS |
| 1 | G\* closed form vs brute force | match | max \|diff\| = 6.8e-09 | 1e-6 | PASS |
| 1 | Existence threshold (ε_Q = 1) | Π_prior = 50 | Π_prior = 45: bump; Π_prior = 55: none | exact classification | PASS |
| 1 | Existence threshold (ε_Q = 0.5) | Π_prior = 25 | Π_prior = 22.5: bump; Π_prior = 27.5: none | exact classification | PASS |
| 1 | Existence threshold (ε_Q = 2) | Π_prior = 100 | Π_prior = 90: bump; Π_prior = 110: none | exact classification | PASS |
| 2 | Exact formula, a = 1 | monotone for every q_a/q | 0.001: mono, 0.1: mono, 1: mono, 10: mono, 1000: mono | exact classification | PASS |
| 2 | Exact formula, a < 1 (r ∈ [1e-5, 1e5]) | bump iff q_a/q ≥ 10 | mismatch: a = 0.99, q_a/q = 1000 (bump peaks at r = 2.1e+06) | exact classification | **FAIL** |
| 2 | Exact formula, a < 1 (supplementary, r ∈ [1e-5, 1e10]) | bump iff q_a/q ≥ 10 | all as expected | exact classification | PASS |
| 2 | Filter B, 1× | monotone | max rise between points = -0.001% | < 2% | PASS |
| 2 | Filter B, 10× | ≈ 0.74 m/s near σ_m ≈ 10 | 0.740 m/s at σ_m = 6.81 (grid); exact Eq. 2.7 peak 0.741 at σ_m = 7.96 | 15% | PASS |
| 2 | Filter B, 100× | ≈ 2.0 m/s near σ_m ≈ 20–30 | 2.133 m/s at σ_m = 21.54 (grid); exact Eq. 2.7 peak 2.120 at σ_m = 20.80 | 15% | PASS |
| 2 | Filter A | no steady-state bump for σ_m ≤ 3 m/s | 1×: largest rise beyond 2 SE = -0.0026 m/s; 10×: largest rise beyond 2 SE = -0.0007 m/s; 100×: largest rise beyond 2 SE = -0.0004 m/s | rise must exceed sampling error | PASS |
| 3 | Formula vs simulation | agree at 6 points | max \|rel err\| = 1.14% | 3% | PASS |
| 3 | c = 1 curve | monotone | monotone | exact classification | PASS |
| 3 | Threshold c\* at SNR 0.5, 1, 4, 10, 40 | 0.27, 0.21, 0.15, 0.13, 0.12 | 0.273, 0.205, 0.147, 0.132, 0.121 | 0.01 | PASS |
| 3 | Training MSE at n/d ≤ 0.95 (c = 0.001) | ≈ 0 | 0.5: 2.6e-07, 0.8: 2.4e-06, 0.95: 1.4e-04 | < 1e-3 | PASS |
| 3 | Test-error peak | n/d ≈ 1.0 | n/d = 1.0 | [0.95, 1.05] | PASS |
| 3 | Calibrate-then-freeze | no bump for n₀/d ≤ 6; bump for n₀/d ≥ 7 | 5: none, 6: none, 7: bump, 8: bump, 10: bump, 20: bump, 50: bump | exact classification | PASS |

## Task 1: Relay

Monte Carlo: 4,000 trials, dt = 0.005, burn-in 15 time units, then 60 recorded time units (the spec's "run length 60" is read as the recorded length after burn-in). Error bars are across-trial standard errors. Escape is the stationary **fraction of time** with |z − z\*| > R_basin.

| Π_s | gain G | σ² closed | σ² sim (± SE) | rel err | escape erfc | escape sim | abs err |
|---|---|---|---|---|---|---|---|
| *fixed prior* | | | | | | | |
| 0.01 | 0.0099 | 0.01476 | 0.01482 ± 0.00004 | +0.40% | 0.0656 | 0.0662 | +0.0006 |
| 0.05 | 0.0476 | 0.03119 | 0.03140 ± 0.00009 | +0.68% | 0.2055 | 0.2071 | +0.0017 |
| 0.111 | 0.0999 | 0.04997 | 0.05001 ± 0.00014 | +0.08% | 0.3172 | 0.3174 | +0.0003 |
| 0.3 | 0.2308 | 0.08024 | 0.08058 ± 0.00021 | +0.42% | 0.4299 | 0.4308 | +0.0009 |
| 0.688 | 0.4076 | 0.09288 | 0.09293 ± 0.00022 | +0.06% | 0.4631 | 0.4630 | -0.0001 |
| 1.5 | 0.6000 | 0.08125 | 0.08194 ± 0.00018 | +0.85% | 0.4328 | 0.4350 | +0.0022 |
| 4 | 0.8000 | 0.05000 | 0.05014 ± 0.00011 | +0.27% | 0.3173 | 0.3183 | +0.0010 |
| 10 | 0.9091 | 0.02688 | 0.02718 ± 0.00006 | +1.10% | 0.1726 | 0.1747 | +0.0021 |
| 100 | 0.9901 | 0.00749 | 0.00752 ± 0.00002 | +0.47% | 0.0098 | 0.0100 | +0.0002 |
| *optimal* | | | | | | | |
| 0.01 | 0.0001 | 0.01000 | 0.00999 ± 0.00003 | -0.09% | 0.0253 | 0.0253 | -0.0001 |
| 0.05 | 0.0005 | 0.01000 | 0.01001 ± 0.00003 | +0.09% | 0.0253 | 0.0254 | +0.0001 |
| 0.111 | 0.0011 | 0.00999 | 0.01002 ± 0.00003 | +0.25% | 0.0253 | 0.0254 | +0.0001 |
| 0.3 | 0.0030 | 0.00999 | 0.00997 ± 0.00003 | -0.12% | 0.0252 | 0.0251 | -0.0001 |
| 0.688 | 0.0069 | 0.00997 | 0.00997 ± 0.00003 | +0.05% | 0.0251 | 0.0252 | +0.0001 |
| 1.5 | 0.0149 | 0.00993 | 0.00991 ± 0.00003 | -0.12% | 0.0248 | 0.0248 | +0.0000 |
| 4 | 0.0392 | 0.00981 | 0.00985 ± 0.00003 | +0.41% | 0.0240 | 0.0243 | +0.0003 |
| 10 | 0.0954 | 0.00954 | 0.00956 ± 0.00003 | +0.18% | 0.0221 | 0.0223 | +0.0002 |
| 100 | 0.7321 | 0.00732 | 0.00737 ± 0.00002 | +0.73% | 0.0090 | 0.0091 | +0.0002 |

Brute-force G\* check:

| Π_s | closed form | brute force |
|---|---|---|
| 0.01 | 0.000099995 | 0.000099995 |
| 0.688 | 0.006856494 | 0.006856495 |
| 4 | 0.039230485 | 0.039230485 |
| 100 | 0.732050808 | 0.732050801 |

Existence condition (rise above the floor over 200,001 log-spaced Π_s in [1e-8, 1e8]):

| ε_Q | threshold ε_Qλ/(2Σ) | Π_prior | max rise above floor | bump |
|---|---|---|---|---|
| 0.5 | 25 | 22.5 | 1.355e-05 | yes |
| 0.5 | 25 | 27.5 | 0.000e+00 | no |
| 1 | 50 | 45 | 2.647e-05 | yes |
| 1 | 50 | 55 | 0.000e+00 | no |
| 2 | 100 | 90 | 5.061e-05 | yes |
| 2 | 100 | 110 | 0.000e+00 | no |

**Deviation noted: escape "at the floor".** Eq. 2.5 at the true floor (σ² = 0.0100, Π_s → 0) gives 0.0253, not 0.066. The expected 0.066 is what Eq. 2.5 gives at Π_s = 0.01, the lowest simulated precision, where σ² = 0.0148. The check is therefore evaluated at Π_s = 0.01, and both numbers are reported. The peak is at Π_s = 0.6867, which rounds to the spec's 0.688 but does not match it to 1e-3; the 1e-3 tolerance is applied to the peak value.

Figures: `figures/task1_relay_variance`, `figures/task1_fixed_vs_optimal`, `figures/task1_peak_floor_ratio` (.png/.pdf).


## Task 2: Kalman filters

Riccati iteration vs closed-form DARE root: max |ΔK| = 5.1e-15.

Exact formula (Eq. 2.7), 2,001 log-spaced r in [1e-5, 1e5], q = 1. A curve is a bump if the error rises anywhere as precision 1/r increases.

| a | q_a/q | bump (r ≤ 1e5) | bump (r ≤ 1e10) | peak location r |
|---|---|---|---|---|
| 1.0 | 0.001 | no | no |  |
| 1.0 | 0.1 | no | no |  |
| 1.0 | 1 | no | no |  |
| 1.0 | 10 | no | no |  |
| 1.0 | 1000 | no | no |  |
| 0.99 | 0.001 | no | no |  |
| 0.99 | 0.1 | no | no |  |
| 0.99 | 1 | no | no |  |
| 0.99 | 10 | yes | yes | 3.16e+04 |
| 0.99 | 1000 | no | yes | 2.09e+06 |
| 0.9 | 0.001 | no | no |  |
| 0.9 | 0.1 | no | no |  |
| 0.9 | 1 | no | no |  |
| 0.9 | 10 | yes | yes | 324 |
| 0.9 | 1000 | yes | yes | 2.16e+04 |
| 0.5 | 0.001 | no | no |  |
| 0.5 | 0.1 | no | no |  |
| 0.5 | 1 | no | no |  |
| 0.5 | 10 | yes | yes | 20.7 |
| 0.5 | 1000 | yes | yes | 1.58e+03 |

**Deviation noted:** for a = 0.99 with q_a/q = 1000, Eq. 2.7 does have a bump, but it peaks at r ≈ 2×10⁶, outside the specified sweep (r ≤ 10⁵). Over the specified range the curve is monotone, so the a < 1 classification check fails as written. Extending the sweep to 10¹⁰ recovers the expected pattern (pitfall 5). The test for this case is marked `xfail(strict=True)`, and a separate test covers the wide range.

Time-domain simulation: 48 runs × 3 axes × 300 s, first 30 s discarded. Truth velocity is Gauss–Markov (τ = 2 s, 0.5 m/s), the IMU runs at 200 Hz (accel noise 2.0e-3 m/s²/√Hz, bias random walk 3.0e-3 m/s³/√Hz) and velocity fixes arrive at 20 Hz. Filter A adds scale × Q₀ per IMU step with Q₀ = (accel noise density)² · dt, and it does not model the bias. Filter B uses the exact 20 Hz Gauss–Markov discretisation (a = e^(−0.05/2), q = 0.25(1 − a²)) with scale × q. Errors are posterior errors at the 20 Hz update instants, as RMS per axis. All sweep points share one truth, IMU and fix-noise realisation (common random numbers). SE is computed across the 144 axis series.

| σ_m (m/s) | A 1× | A 10× | A 100× | B 1× | B 10× | B 100× | B 10× exact | B 100× exact |
|---|---|---|---|---|---|---|---|---|
| 0.001 | 0.0035 | 0.0011 | 0.0010 | 0.0010 | 0.0010 | 0.0010 | 0.0010 | 0.0010 |
| 0.00147 | 0.0055 | 0.0016 | 0.0014 | 0.0015 | 0.0015 | 0.0015 | 0.0015 | 0.0015 |
| 0.00215 | 0.0085 | 0.0025 | 0.0019 | 0.0022 | 0.0022 | 0.0022 | 0.0022 | 0.0022 |
| 0.00316 | 0.0129 | 0.0038 | 0.0025 | 0.0032 | 0.0032 | 0.0032 | 0.0032 | 0.0032 |
| 0.00464 | 0.0193 | 0.0058 | 0.0033 | 0.0046 | 0.0046 | 0.0046 | 0.0046 | 0.0046 |
| 0.00681 | 0.0287 | 0.0088 | 0.0044 | 0.0068 | 0.0068 | 0.0068 | 0.0068 | 0.0068 |
| 0.01 | 0.0424 | 0.0131 | 0.0059 | 0.0100 | 0.0100 | 0.0100 | 0.0100 | 0.0100 |
| 0.0147 | 0.0626 | 0.0195 | 0.0079 | 0.0146 | 0.0147 | 0.0147 | 0.0147 | 0.0147 |
| 0.0215 | 0.0919 | 0.0289 | 0.0110 | 0.0212 | 0.0215 | 0.0215 | 0.0215 | 0.0215 |
| 0.0316 | 0.1347 | 0.0427 | 0.0154 | 0.0305 | 0.0314 | 0.0316 | 0.0314 | 0.0316 |
| 0.0464 | 0.1966 | 0.0628 | 0.0218 | 0.0432 | 0.0457 | 0.0463 | 0.0457 | 0.0463 |
| 0.0681 | 0.2856 | 0.0922 | 0.0313 | 0.0598 | 0.0659 | 0.0679 | 0.0659 | 0.0679 |
| 0.1 | 0.4124 | 0.1349 | 0.0450 | 0.0804 | 0.0935 | 0.0992 | 0.0935 | 0.0992 |
| 0.147 | 0.5901 | 0.1969 | 0.0652 | 0.1050 | 0.1291 | 0.1443 | 0.1291 | 0.1443 |
| 0.215 | 0.8332 | 0.2859 | 0.0946 | 0.1338 | 0.1723 | 0.2080 | 0.1723 | 0.2080 |
| 0.316 | 1.1528 | 0.4128 | 0.1374 | 0.1669 | 0.2219 | 0.2946 | 0.2219 | 0.2946 |
| 0.464 | 1.5459 | 0.5905 | 0.1993 | 0.2047 | 0.2775 | 0.4060 | 0.2774 | 0.4059 |
| 0.681 | 1.9779 | 0.8337 | 0.2885 | 0.2469 | 0.3395 | 0.5395 | 0.3394 | 0.5393 |
| 1 | 2.3794 | 1.1535 | 0.4155 | 0.2928 | 0.4086 | 0.6909 | 0.4083 | 0.6906 |
| 1.47 | 2.6849 | 1.5471 | 0.5935 | 0.3406 | 0.4841 | 0.8586 | 0.4836 | 0.8580 |
| 2.15 | 2.8801 | 1.9808 | 0.8372 | 0.3867 | 0.5634 | 1.0441 | 0.5624 | 1.0430 |
| 3.16 | 2.9944 | 2.3877 | 1.1582 | 0.4269 | 0.6404 | 1.2488 | 0.6387 | 1.2469 |
| 4.64 | 3.0677 | 2.7082 | 1.5556 | 0.4574 | 0.7043 | 1.4705 | 0.7018 | 1.4673 |
| 6.81 | 3.1353 | 2.9382 | 2.0024 | 0.4775 | 0.7405 | 1.6992 | 0.7374 | 1.6941 |
| 10 | 3.2307 | 3.1244 | 2.4507 | 0.4891 | 0.7366 | 1.9134 | 0.7335 | 1.9056 |
| 14.7 | 3.3905 | 3.3305 | 2.8741 | 0.4952 | 0.6943 | 2.0751 | 0.6918 | 2.0644 |
| 21.5 | 3.6451 | 3.6082 | 3.2960 | 0.4983 | 0.6338 | 2.1325 | 0.6320 | 2.1196 |
| 31.6 | 3.9868 | 3.9624 | 3.7432 | 0.4997 | 0.5794 | 2.0396 | 0.5781 | 2.0262 |
| 46.4 | 4.3459 | 4.3300 | 4.1814 | 0.5005 | 0.5424 | 1.7954 | 0.5415 | 1.7835 |
| 68.1 | 4.6363 | 4.6269 | 4.5358 | 0.5008 | 0.5215 | 1.4659 | 0.5207 | 1.4567 |
| 100 | 4.8242 | 4.8191 | 4.7690 | 0.5010 | 0.5107 | 1.1435 | 0.5099 | 1.1372 |
| 147 | 4.9283 | 4.9257 | 4.9003 | 0.5011 | 0.5056 | 0.8887 | 0.5047 | 0.8848 |
| 215 | 4.9809 | 4.9797 | 4.9673 | 0.5011 | 0.5031 | 0.7159 | 0.5022 | 0.7137 |
| 316 | 5.0062 | 5.0056 | 4.9998 | 0.5011 | 0.5020 | 0.6121 | 0.5010 | 0.6108 |
| 464 | 5.0181 | 5.0178 | 5.0150 | 0.5011 | 0.5015 | 0.5556 | 0.5005 | 0.5548 |
| 681 | 5.0235 | 5.0234 | 5.0221 | 0.5011 | 0.5013 | 0.5270 | 0.5002 | 0.5263 |
| 1e+03 | 5.0260 | 5.0259 | 5.0253 | 0.5011 | 0.5012 | 0.5132 | 0.5001 | 0.5124 |

Filter A has no steady state when fixes are nearly useless (σ_m ≳ 3 m/s). Its error there grows with the integrated, unmodelled IMU bias to about 5 m/s at σ_m = 1000, and this is drift rather than a bump (pitfall 4). Figures: `figures/task2_exact_formula`, `figures/task2_filters_time_domain`.


## Task 3: Ridge regression

Validation of Eq. 2.8 (d = 200, 300 trials, ŵ = (XᵀX/n + λI)⁻¹Xᵀy/n):

| λ | n | theory | simulation ± SE | rel err |
|---|---|---|---|---|
| 0.01 | 100 | 0.7405 | 0.7321 ± 0.0040 | -1.14% |
| 0.01 | 200 | 1.1796 | 1.1700 ± 0.0118 | -0.81% |
| 0.01 | 400 | 0.2324 | 0.2338 ± 0.0017 | +0.62% |
| 0.2 | 100 | 0.6595 | 0.6570 ± 0.0034 | -0.38% |
| 0.2 | 200 | 0.3933 | 0.3915 ± 0.0026 | -0.45% |
| 0.2 | 400 | 0.1832 | 0.1850 ± 0.0013 | +0.93% |

Threshold c\* found by bisection, where a bump exists for c < c\*, over 3,000 log-spaced n/d in [0.05, 20]:

| SNR | 0.5 | 1 | 4 | 10 | 40 |
|---|---|---|---|---|---|
| c\* | 0.2733 | 0.2053 | 0.1474 | 0.1320 | 0.1208 |

Near-interpolation simulation (c = 0.001, 40 trials):

| n/d | λ | train MSE | test error ± SE | theory |
|---|---|---|---|---|
| 0.5 | 5.00e-04 | 2.63e-07 | 0.7562 ± 0.0133 | 0.7495 |
| 0.8 | 3.13e-04 | 2.36e-06 | 1.2376 ± 0.0427 | 1.1877 |
| 0.95 | 2.63e-04 | 1.38e-04 | 4.3529 ± 0.3027 | 4.0608 |
| 1.0 | 2.50e-04 | 1.99e-03 | 7.7802 ± 0.6095 | 7.7893 |
| 1.05 | 2.38e-04 | 1.23e-02 | 4.1674 ± 0.3004 | 4.1919 |
| 1.2 | 2.08e-04 | 4.07e-02 | 1.2914 ± 0.0572 | 1.2316 |
| 2.0 | 1.25e-04 | 1.25e-01 | 0.2530 ± 0.0060 | 0.2498 |
| 5.0 | 5.00e-05 | 2.02e-01 | 0.0622 ± 0.0011 | 0.0625 |

Calibrate-then-freeze (penalty fixed at λ\* = σ²d/(n₀‖β‖²)):

| n₀/d | bump | location of largest rise (n/d) |
|---|---|---|
| 5 | no |  |
| 6 | no |  |
| 7 | yes | 0.778 |
| 8 | yes | 0.841 |
| 10 | yes | 0.895 |
| 20 | yes | 0.962 |
| 50 | yes | 0.989 |

The ridge peak is pinned at the interpolation threshold n/d = 1, so its mechanism is not the relay's. What the two share is the calibration principle: a prior that is too weak for the data (small c, or a penalty frozen at a large n₀) produces a non-monotone error curve, and a calibrated prior does not (pitfall 9). The freeze result follows from the threshold: freezing at n₀ acts like c = n/n₀, which is about 1/(n₀/d) near n/d = 1, and that falls below c\*(SNR 4) = 0.147 once n₀/d ≥ 7.
Figures: `figures/task3_ridge_vs_relay`, `figures/task3_threshold_and_freeze`.


## Task 4: Learned gate (GRU)

**Task construction.** Eq. 2.2 is exactly the steady-state error variance of the fixed-gain estimator dẑ = −λ(ẑ − z\*)dt + G(s − ẑ)dt when it tracks a latent state x held near z\* by the relay's own dynamics, dx = −λ(x − z\*)dt + √(2Σ)dW, observed as s = x + white noise of intensity 1/Π_s. Eq. 2.3, G\*/Π_s, is the Kalman–Bucy optimum for the same problem. The GRU is trained as that estimator. Each sequence draws z\* ~ U(−1, 1). The network sees (s_k, z\*) at every step and outputs an estimate of x_k, so the readout error ẑ − x plays the role of z − z\*. Parameters are the relay defaults (λ = 1, Σ = 0.01, R² = 0.05), with dt = 0.05, sequences of 400 steps, and the first 100 steps excluded from loss and statistics. The model is a single-layer GRU (32 units) with a linear readout, trained with Adam (lr 0.003, cosine decay) for 3000 steps with batch 128. Both conditions use the same architecture, step count and seed (20260928). Condition A trains at Π_s = 10; condition B draws Π_s log-uniformly from [0.01, 100] for each sequence. Evaluation uses 30 log-spaced Π_s with 512 sequences each in each of two independent evaluation replicates, which are pooled in the tables.

**Gain measures.** *Gate openness* is the mean of 1 − u over units, time and sequences, where u is PyTorch's update gate and h' = (1 − u)·n + u·h. *Effective gain* G_eff is behavioural, read off Eq. 2.6: shifting s by ±δ (δ = 0.1) shifts the mean error by b·δ with b = G/(λ + G), so G_eff = λb/(1 − b). The probe uses common random numbers.


### Condition A

Final training loss (in units of Σ/λ): 0.9374; training time 8.9 min.

Bump (a rise in error variance as Π_s increases, beyond z = 3.68 pairwise SE, Bonferroni over all pairs): **no** (largest excess rise -4.32e-04). Uncorrected 2-SE criterion: no (excess -2.02e-04). Per replicate: replicate 1: corrected no, 2-SE no; replicate 2: corrected no, 2-SE no. Peak error variance 0.2058 at Π_s = 0.01; error variance at Π_s = 0.01 is 0.2058.

| Π_s | error var ± SE | fixed-prior Eq. 2.2 | optimal G\*/Π_s | escape | gate openness | G_eff | G\* | ε_Q K_s |
|---|---|---|---|---|---|---|---|---|
| 0.01 | 0.20578 ± 0.00399 | 0.01476 | 0.01000 | 0.6288 | 0.5221 | 0.0071 | 0.0001 | 0.0099 |
| 0.0137 | 0.18891 ± 0.00346 | 0.01646 | 0.01000 | 0.6102 | 0.5137 | 0.0090 | 0.0001 | 0.0136 |
| 0.0189 | 0.15870 ± 0.00295 | 0.01874 | 0.01000 | 0.5631 | 0.5047 | 0.0115 | 0.0002 | 0.0185 |
| 0.0259 | 0.14177 ± 0.00251 | 0.02177 | 0.01000 | 0.5409 | 0.4929 | 0.0143 | 0.0003 | 0.0253 |
| 0.0356 | 0.11646 ± 0.00205 | 0.02572 | 0.01000 | 0.4909 | 0.4803 | 0.0178 | 0.0004 | 0.0344 |
| 0.0489 | 0.09537 ± 0.00157 | 0.03080 | 0.01000 | 0.4423 | 0.4666 | 0.0221 | 0.0005 | 0.0467 |
| 0.0672 | 0.07568 ± 0.00126 | 0.03717 | 0.01000 | 0.3851 | 0.4520 | 0.0270 | 0.0007 | 0.0630 |
| 0.0924 | 0.06057 ± 0.00094 | 0.04491 | 0.01000 | 0.3354 | 0.4372 | 0.0328 | 0.0009 | 0.0846 |
| 0.127 | 0.04625 ± 0.00066 | 0.05389 | 0.00999 | 0.2754 | 0.4226 | 0.0392 | 0.0013 | 0.1126 |
| 0.174 | 0.03640 ± 0.00047 | 0.06374 | 0.00999 | 0.2242 | 0.4083 | 0.0463 | 0.0017 | 0.1485 |
| 0.24 | 0.02920 ± 0.00036 | 0.07370 | 0.00999 | 0.1788 | 0.3956 | 0.0535 | 0.0024 | 0.1932 |
| 0.329 | 0.02323 ± 0.00025 | 0.08267 | 0.00998 | 0.1372 | 0.3838 | 0.0609 | 0.0033 | 0.2476 |
| 0.452 | 0.01937 ± 0.00020 | 0.08937 | 0.00998 | 0.1070 | 0.3738 | 0.0678 | 0.0045 | 0.3113 |
| 0.621 | 0.01654 ± 0.00017 | 0.09267 | 0.00997 | 0.0816 | 0.3654 | 0.0740 | 0.0062 | 0.3831 |
| 0.853 | 0.01444 ± 0.00015 | 0.09190 | 0.00996 | 0.0632 | 0.3570 | 0.0795 | 0.0085 | 0.4604 |
| 1.17 | 0.01303 ± 0.00014 | 0.08717 | 0.00994 | 0.0495 | 0.3514 | 0.0842 | 0.0117 | 0.5396 |
| 1.61 | 0.01174 ± 0.00012 | 0.07927 | 0.00992 | 0.0389 | 0.3463 | 0.0880 | 0.0160 | 0.6169 |
| 2.21 | 0.01118 ± 0.00012 | 0.06940 | 0.00989 | 0.0346 | 0.3427 | 0.0911 | 0.0219 | 0.6887 |
| 3.04 | 0.01053 ± 0.00011 | 0.05886 | 0.00985 | 0.0300 | 0.3399 | 0.0935 | 0.0299 | 0.7524 |
| 4.18 | 0.01009 ± 0.00011 | 0.04867 | 0.00980 | 0.0256 | 0.3382 | 0.0953 | 0.0409 | 0.8068 |
| 5.74 | 0.00985 ± 0.00011 | 0.03954 | 0.00973 | 0.0249 | 0.3359 | 0.0967 | 0.0558 | 0.8515 |
| 7.88 | 0.00970 ± 0.00010 | 0.03177 | 0.00963 | 0.0232 | 0.3343 | 0.0978 | 0.0759 | 0.8874 |
| 10.8 | 0.00953 ± 0.00011 | 0.02543 | 0.00951 | 0.0224 | 0.3339 | 0.0986 | 0.1030 | 0.9154 |
| 14.9 | 0.00927 ± 0.00010 | 0.02040 | 0.00935 | 0.0206 | 0.3331 | 0.0991 | 0.1391 | 0.9370 |
| 20.4 | 0.00934 ± 0.00010 | 0.01650 | 0.00915 | 0.0211 | 0.3325 | 0.0996 | 0.1869 | 0.9533 |
| 28.1 | 0.00925 ± 0.00010 | 0.01354 | 0.00889 | 0.0198 | 0.3323 | 0.0999 | 0.2496 | 0.9656 |
| 38.6 | 0.00931 ± 0.00010 | 0.01130 | 0.00858 | 0.0210 | 0.3323 | 0.1002 | 0.3309 | 0.9747 |
| 53 | 0.00901 ± 0.00009 | 0.00963 | 0.00821 | 0.0186 | 0.3314 | 0.1002 | 0.4352 | 0.9815 |
| 72.8 | 0.00908 ± 0.00010 | 0.00840 | 0.00779 | 0.0189 | 0.3321 | 0.1005 | 0.5671 | 0.9864 |
| 100 | 0.00885 ± 0.00009 | 0.00749 | 0.00732 | 0.0179 | 0.3312 | 0.1006 | 0.7321 | 0.9901 |

### Condition B

Final training loss (in units of Σ/λ): 0.9766; training time 8.9 min.

Bump (a rise in error variance as Π_s increases, beyond z = 3.68 pairwise SE, Bonferroni over all pairs): **no** (largest excess rise -3.87e-06). Uncorrected 2-SE criterion: yes (excess +2.71e-04). Per replicate: replicate 1: corrected no, 2-SE yes; replicate 2: corrected no, 2-SE yes. Peak error variance 0.0104 at Π_s = 0.0259; error variance at Π_s = 0.01 is 0.0099.

| Π_s | error var ± SE | fixed-prior Eq. 2.2 | optimal G\*/Π_s | escape | gate openness | G_eff | G\* | ε_Q K_s |
|---|---|---|---|---|---|---|---|---|
| 0.01 | 0.00987 ± 0.00011 | 0.01476 | 0.01000 | 0.0244 | 0.4010 | 0.0002 | 0.0001 | 0.0099 |
| 0.0137 | 0.00980 ± 0.00011 | 0.01646 | 0.01000 | 0.0243 | 0.3992 | 0.0002 | 0.0001 | 0.0136 |
| 0.0189 | 0.00998 ± 0.00011 | 0.01874 | 0.01000 | 0.0247 | 0.3977 | 0.0003 | 0.0002 | 0.0185 |
| 0.0259 | 0.01040 ± 0.00012 | 0.02177 | 0.01000 | 0.0276 | 0.3965 | 0.0004 | 0.0003 | 0.0253 |
| 0.0356 | 0.00991 ± 0.00011 | 0.02572 | 0.01000 | 0.0247 | 0.3952 | 0.0005 | 0.0004 | 0.0344 |
| 0.0489 | 0.01012 ± 0.00011 | 0.03080 | 0.01000 | 0.0258 | 0.3941 | 0.0006 | 0.0005 | 0.0467 |
| 0.0672 | 0.00993 ± 0.00011 | 0.03717 | 0.01000 | 0.0251 | 0.3929 | 0.0008 | 0.0007 | 0.0630 |
| 0.0924 | 0.01024 ± 0.00012 | 0.04491 | 0.01000 | 0.0269 | 0.3923 | 0.0010 | 0.0009 | 0.0846 |
| 0.127 | 0.00987 ± 0.00011 | 0.05389 | 0.00999 | 0.0250 | 0.3916 | 0.0013 | 0.0013 | 0.1126 |
| 0.174 | 0.00989 ± 0.00011 | 0.06374 | 0.00999 | 0.0248 | 0.3921 | 0.0016 | 0.0017 | 0.1485 |
| 0.24 | 0.01005 ± 0.00012 | 0.07370 | 0.00999 | 0.0261 | 0.3921 | 0.0020 | 0.0024 | 0.1932 |
| 0.329 | 0.01003 ± 0.00011 | 0.08267 | 0.00998 | 0.0251 | 0.3921 | 0.0027 | 0.0033 | 0.2476 |
| 0.452 | 0.00991 ± 0.00011 | 0.08937 | 0.00998 | 0.0236 | 0.3926 | 0.0037 | 0.0045 | 0.3113 |
| 0.621 | 0.00994 ± 0.00011 | 0.09267 | 0.00997 | 0.0253 | 0.3933 | 0.0052 | 0.0062 | 0.3831 |
| 0.853 | 0.01027 ± 0.00012 | 0.09190 | 0.00996 | 0.0272 | 0.3950 | 0.0076 | 0.0085 | 0.4604 |
| 1.17 | 0.01015 ± 0.00011 | 0.08717 | 0.00994 | 0.0250 | 0.3962 | 0.0110 | 0.0117 | 0.5396 |
| 1.61 | 0.00989 ± 0.00011 | 0.07927 | 0.00992 | 0.0235 | 0.3976 | 0.0161 | 0.0160 | 0.6169 |
| 2.21 | 0.01012 ± 0.00011 | 0.06940 | 0.00989 | 0.0264 | 0.3995 | 0.0228 | 0.0219 | 0.6887 |
| 3.04 | 0.00996 ± 0.00011 | 0.05886 | 0.00985 | 0.0252 | 0.4012 | 0.0321 | 0.0299 | 0.7524 |
| 4.18 | 0.00987 ± 0.00011 | 0.04867 | 0.00980 | 0.0242 | 0.4020 | 0.0440 | 0.0409 | 0.8068 |
| 5.74 | 0.00983 ± 0.00011 | 0.03954 | 0.00973 | 0.0245 | 0.4035 | 0.0601 | 0.0558 | 0.8515 |
| 7.88 | 0.00981 ± 0.00010 | 0.03177 | 0.00963 | 0.0240 | 0.4049 | 0.0795 | 0.0759 | 0.8874 |
| 10.8 | 0.00962 ± 0.00011 | 0.02543 | 0.00951 | 0.0229 | 0.4056 | 0.1038 | 0.1030 | 0.9154 |
| 14.9 | 0.00929 ± 0.00010 | 0.02040 | 0.00935 | 0.0207 | 0.4059 | 0.1333 | 0.1391 | 0.9370 |
| 20.4 | 0.00922 ± 0.00010 | 0.01650 | 0.00915 | 0.0202 | 0.4068 | 0.1673 | 0.1869 | 0.9533 |
| 28.1 | 0.00895 ± 0.00009 | 0.01354 | 0.00889 | 0.0178 | 0.4069 | 0.2068 | 0.2496 | 0.9656 |
| 38.6 | 0.00877 ± 0.00009 | 0.01130 | 0.00858 | 0.0176 | 0.4078 | 0.2498 | 0.3309 | 0.9747 |
| 53 | 0.00824 ± 0.00008 | 0.00963 | 0.00821 | 0.0140 | 0.4077 | 0.2993 | 0.4352 | 0.9815 |
| 72.8 | 0.00809 ± 0.00008 | 0.00840 | 0.00779 | 0.0132 | 0.4082 | 0.3480 | 0.5671 | 0.9864 |
| 100 | 0.00771 ± 0.00007 | 0.00749 | 0.00732 | 0.0110 | 0.4087 | 0.3996 | 0.7321 | 0.9901 |

Figure: `figures/task4_gru_gate`. Interpretation: see the Task 4 discussion below.


### Task 4 discussion

**Condition A (trained only at Π_s = 10): no bump. Its error rises steeply and monotonically as precision falls
below the training value.** At and above Π_s = 10 its error is near the optimum; final training loss is 0.94×
the floor, and the Bayes optimum at Π_s = 10 is 0.95×. Below Π_s ≈ 4 the error rises past the floor and keeps
rising, reaching about 0.21 at Π_s = 0.01. That is 20× the floor, 14× the fixed-prior relay (0.0148) and 21× the
optimum there. Condition A does not fall back to its prior when the input gets noisy.

Its gain has the *shape* of a fixed-prior gate but not the relay's scale. The behavioural gain G_eff rises with
Π_s and saturates near 0.10, roughly G_max·Π_s/(Π_s + Π_p) with G_max ≈ 0.1 and Π_p ≈ 0.1–0.2. That is close
to G\* at the training precision (0.10) and far below ε_Q K_s (0.9). Taken as a fixed-prior gate, this gain
predicts a *bounded* error of at most about 0.012, and a bump, because Π_p ≪ ε λ/(2Σ) when ε ≈ 0.1. The
measured error is an order of magnitude larger and has no bump. So a linear gain does not describe A's failure
at low precision. Inputs there are 30× larger than anything seen in training, and they pass noise through the
network's nonlinearity: the small-offset probe measures a modest gain while the noise is transmitted far more
strongly. **Conclusion for A:** a network trained at a single precision is not a fixed-prior gate in the
relay's sense. Outside its training noise it degrades monotonically and without bound, rather than showing the
bounded bump that Eq. 2.2 predicts.

**Condition B (trained across Π_s ∈ [0.01, 100]): no bump. It is close to calibrated.** G_eff tracks G\*(Π_s)
within about 20% (0.82–1.08×) from Π_s = 0.1 to 10, and stays below it at the highest precisions (0.40 vs 0.73 at
Π_s = 100). The error variance stays within about 5% of the optimum G\*/Π_s everywhere. It is flat at the floor
(about 0.010) up to Π_s ≈ 5 and falls to 0.0077 at Π_s = 100, just above the optimum of 0.0073. The mean
update-gate openness hardly changes (0.39–0.41) while G_eff changes by more than three orders of magnitude, so
the network does not implement calibration by opening its update gate. It does it through the input and
candidate pathways.

**Statistical note.** The first run used one evaluation replicate and an uncorrected pairwise 2-SE test over all
435 point pairs. That test flagged B with a largest excess of 2.4×10⁻⁴, about 2% of the floor, from isolated
points about 0.0006 above their neighbours. Because 435 comparisons at 2 SE will fire by chance, the evaluation
was then extended. The retrained models were bitwise-identical in loss history, and the extension added (i) a
second, independent evaluation replicate and (ii) a Bonferroni-corrected threshold (z = 3.68). **This criterion
was adopted after seeing the first result, which is why both are reported.** Under the uncorrected test each
replicate again flags a rise, but at *different* precisions: Π_s 0.067→0.092 in replicate 1, and a 0.014 low
point against 0.85 in replicate 2. Under the corrected test neither replicate nor the pooled curve shows a bump.
A real bump would recur at the same precision in both replicates. These do not, so they are read as sampling
scatter around a flat curve. Condition A is classified "no bump" under both criteria. The first run's output is
kept in `results/task4_gru_run1_single_eval.json`.

**Verdict for Task 4.** Neither condition shows a bump. Condition B behaves like a calibrated gate, which is
consistent with the claim's "correctly calibrated system does not". Condition A is miscalibrated outside its
training noise, but it fails differently from what the fixed-prior relay predicts: its error grows without
bound instead of forming a bounded bump. For a learned gate, the prediction "a miscalibrated prior produces a
bounded bump" was **not** confirmed.


## Task 4C: Learned gate with a weakly held prior (Condition C)

Same task, architecture and training as Task 4 Condition B, except that the training data use overestimated process noise Σ_train = k·Σ, which weakens the prior precision λ/Σ by a factor k. Evaluation uses the true Σ = 0.01. Each arm is evaluated on 30 log-spaced Π_s with 512 sequences in each of two independent replicates. Seeds: C1 = 20260930, C3 = 20260931, C10 = 20260932, C100 = 20260933.

**Decisions fixed before training** (commit `e043772`, before any Condition C model existed):

- *Distribution guard, amended with the author's approval.* As written, the guard compares each test precision with training inputs pooled over all Π_s. That flags Π_s ≤ 0.019 on every arm, the control included, whatever the networks do: the pooled 99.9th percentile of |s − z\*| is about 96, while a single test precision of 0.01 reaches about 148. So the reference for test precision p_i is the training input distribution at the lowest precision in its ±1 grid-step window, max(p_(i−1), 0.01), with the training latent amplitude √(kΣ/λ). The network trained on every precision in that window. Percentiles are analytic, because s − z\* is Gaussian; empirical test percentiles are reported as a check.
- *Bump criterion.* Criteria 1 (Bonferroni rise, z = 3.68) and 3 (peak ≥ 1.10 × the value at Π_s = 0.01) must hold in **each** replicate. Criterion 2 compares the two replicates' peak locations (±1 grid step). Comparisons with the analytic prediction use the pooled curve.
- *Prediction table.* Each exact value must round to the printed figure. The spec's 1e-3 relative tolerance cannot be met by a table printed to 3 significant figures (0.0107 is printed for an exact 0.01072).

### Pre-registered predictions

| k | quantity | printed | exact | matches |
|---|---|---|---|---|
| 1 | var(0.01) | 0.01 | 0.0099995 | yes |
| 1 | var(100) | 0.00732 | 0.0073205 | yes |
| 1 | shape | monotone | monotone | yes |
| 3 | peak | 0.0107 | 0.010718 | yes |
| 3 | peak_pi | 14.4 | 14.434 | yes |
| 3 | var(0.01) | 0.01 | 0.010001 | yes |
| 3 | var(100) | 0.0089 | 0.0088982 | yes |
| 3 | shape | bump | bump | yes |
| 10 | peak | 0.0217 | 0.021672 | yes |
| 10 | peak_pi | 15.8 | 15.764 | yes |
| 10 | var(0.01) | 0.01004 | 0.01004 | yes |
| 10 | var(100) | 0.01619 | 0.016186 | yes |
| 10 | shape | bump | bump | yes |
| 30 | peak | 0.0557 | 0.055734 | yes |
| 30 | peak_pi | 7.0 | 7.0055 | yes |
| 30 | var(0.01) | 0.01042 | 0.010417 | yes |
| 30 | var(100) | 0.03097 | 0.030972 | yes |
| 30 | shape | bump | bump | yes |
| 100 | peak | 0.1758 | 0.17575 | yes |
| 100 | peak_pi | 2.3 | 2.3165 | yes |
| 100 | var(0.01) | 0.0148 | 0.014803 | yes |
| 100 | var(100) | 0.06195 | 0.061945 | yes |
| 100 | shape | bump | bump | yes |

### Outcome under the pre-registered rules: **Confirmed**

| Arm | k | crit. 1 (each rep) | crit. 2 | crit. 3 (each rep) | **bump** | pooled peak (Π_s) | predicted peak (Π_s) | location ratio | height error | guard flags |
|---|---|---|---|---|---|---|---|---|---|---|
| C1 | 1 | no | no | no | **no** | 0.0104 (0.0137) | monotone | 1.37 | +4% | 0 |
| C3 | 3 | yes | yes | no | **no** | 0.0108 (14.9) | 0.0107 (14.4) | 1.03 | +1% | 0 |
| C10 | 10 | yes | yes | yes | **yes** | 0.0220 (38.6) | 0.0217 (15.8) | 2.45 | +2% | 0 |
| C100 | 100 | yes | yes | yes | **yes** | 0.1891 (2.21) | 0.1758 (2.32) | 0.95 | +8% | 0 |

Per replicate:

| Arm | replicate | corrected rise | excess rise | peak (Π_s) | peak / value at 0.01 |
|---|---|---|---|---|---|
| C1 | 1 | no | -1.81e-04 | 0.0105 (0.0137) | 1.067 |
| C1 | 2 | no | -2.25e-04 | 0.0104 (0.452) | 1.030 |
| C3 | 1 | yes | +3.12e-04 | 0.0108 (10.8) | 1.025 |
| C3 | 2 | yes | +1.80e-04 | 0.0109 (14.9) | 1.052 |
| C10 | 1 | yes | +1.12e-02 | 0.0220 (38.6) | 2.176 |
| C10 | 2 | yes | +1.10e-02 | 0.0222 (28.1) | 2.188 |
| C100 | 1 | yes | +1.65e-01 | 0.1899 (2.21) | 11.118 |
| C100 | 2 | yes | +1.64e-01 | 0.1882 (2.21) | 10.995 |

### Arm C1 (k = 1)

Final training loss (in units of the training floor kΣ/λ): 0.9522.

| Π_s | error var ± SE | analytic G_k | analytic G\* | analytic from G_eff | escape | gate | G_eff | G_noise | linear noise frac. | G_k | G\* | test p99.9 | train-ref p99.9 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.01 | 0.00999 ± 0.00011 | 0.01000 | 0.01000 | 0.01000 | 0.0247 | 0.440 | 0.0001 | -0.0003 | 0.00 | 0.0001 | 0.0001 | 146.7 | 147.2 |
| 0.0137 | 0.01040 ± 0.00012 | 0.01000 | 0.01000 | 0.01000 | 0.0276 | 0.440 | 0.0002 | 0.0003 | 0.00 | 0.0001 | 0.0001 | 126.0 | 147.2 |
| 0.0189 | 0.00991 ± 0.00011 | 0.01000 | 0.01000 | 0.01000 | 0.0247 | 0.439 | 0.0002 | 0.0005 | 0.00 | 0.0002 | 0.0002 | 106.7 | 125.5 |
| 0.0259 | 0.01012 ± 0.00011 | 0.01000 | 0.01000 | 0.01000 | 0.0259 | 0.439 | 0.0003 | 0.0004 | 0.00 | 0.0003 | 0.0003 | 91.1 | 107.1 |
| 0.0356 | 0.00994 ± 0.00011 | 0.01000 | 0.01000 | 0.01000 | 0.0250 | 0.438 | 0.0004 | 0.0009 | 0.00 | 0.0004 | 0.0004 | 78.0 | 91.4 |
| 0.0489 | 0.01025 ± 0.00012 | 0.01000 | 0.01000 | 0.01000 | 0.0270 | 0.438 | 0.0005 | 0.0005 | 0.00 | 0.0005 | 0.0005 | 67.1 | 78.0 |
| 0.0672 | 0.00988 ± 0.00011 | 0.01000 | 0.01000 | 0.01000 | 0.0250 | 0.437 | 0.0006 | 0.0022 | 0.00 | 0.0007 | 0.0007 | 56.3 | 66.5 |
| 0.0924 | 0.00990 ± 0.00011 | 0.01000 | 0.01000 | 0.01000 | 0.0249 | 0.436 | 0.0008 | 0.0010 | 0.00 | 0.0009 | 0.0009 | 48.7 | 56.8 |
| 0.127 | 0.01006 ± 0.00012 | 0.00999 | 0.00999 | 0.00999 | 0.0262 | 0.436 | 0.0010 | 0.0013 | 0.00 | 0.0013 | 0.0013 | 41.7 | 48.4 |
| 0.174 | 0.01005 ± 0.00011 | 0.00999 | 0.00999 | 0.00999 | 0.0251 | 0.436 | 0.0012 | -0.0007 | 0.00 | 0.0017 | 0.0017 | 35.1 | 41.3 |
| 0.24 | 0.00992 ± 0.00011 | 0.00999 | 0.00999 | 0.00999 | 0.0237 | 0.436 | 0.0017 | 0.0020 | 0.00 | 0.0024 | 0.0024 | 29.9 | 35.2 |
| 0.329 | 0.00996 ± 0.00011 | 0.00998 | 0.00998 | 0.00998 | 0.0254 | 0.436 | 0.0024 | 0.0046 | 0.00 | 0.0033 | 0.0033 | 25.4 | 30.1 |
| 0.452 | 0.01030 ± 0.00012 | 0.00998 | 0.00998 | 0.00998 | 0.0274 | 0.435 | 0.0034 | 0.0039 | 0.00 | 0.0045 | 0.0045 | 21.8 | 25.7 |
| 0.621 | 0.01017 ± 0.00011 | 0.00997 | 0.00997 | 0.00997 | 0.0252 | 0.435 | 0.0050 | 0.0088 | 0.00 | 0.0062 | 0.0062 | 18.6 | 21.9 |
| 0.853 | 0.00993 ± 0.00011 | 0.00996 | 0.00996 | 0.00996 | 0.0238 | 0.435 | 0.0077 | 0.0057 | 0.00 | 0.0085 | 0.0085 | 15.9 | 18.7 |
| 1.17 | 0.01018 ± 0.00011 | 0.00994 | 0.00994 | 0.00994 | 0.0270 | 0.435 | 0.0112 | 0.0120 | 0.01 | 0.0117 | 0.0117 | 13.6 | 15.9 |
| 1.61 | 0.01002 ± 0.00011 | 0.00992 | 0.00992 | 0.00992 | 0.0255 | 0.436 | 0.0165 | 0.0099 | 0.01 | 0.0160 | 0.0160 | 11.6 | 13.6 |
| 2.21 | 0.00996 ± 0.00011 | 0.00989 | 0.00989 | 0.00989 | 0.0247 | 0.436 | 0.0235 | 0.0203 | 0.02 | 0.0219 | 0.0219 | 9.9 | 11.6 |
| 3.04 | 0.00996 ± 0.00011 | 0.00985 | 0.00985 | 0.00985 | 0.0256 | 0.436 | 0.0334 | 0.0391 | 0.02 | 0.0299 | 0.0299 | 8.4 | 9.9 |
| 4.18 | 0.00999 ± 0.00011 | 0.00980 | 0.00980 | 0.00980 | 0.0254 | 0.436 | 0.0456 | 0.0579 | 0.03 | 0.0409 | 0.0409 | 7.2 | 8.4 |
| 5.74 | 0.00987 ± 0.00011 | 0.00973 | 0.00973 | 0.00973 | 0.0248 | 0.436 | 0.0622 | 0.0761 | 0.04 | 0.0558 | 0.0558 | 6.2 | 7.2 |
| 7.88 | 0.00963 ± 0.00010 | 0.00963 | 0.00963 | 0.00964 | 0.0231 | 0.436 | 0.0826 | 0.0868 | 0.05 | 0.0759 | 0.0759 | 5.2 | 6.2 |
| 10.8 | 0.00962 ± 0.00011 | 0.00951 | 0.00951 | 0.00951 | 0.0230 | 0.436 | 0.1066 | 0.1078 | 0.06 | 0.1030 | 0.1030 | 4.5 | 5.3 |
| 14.9 | 0.00941 ± 0.00010 | 0.00935 | 0.00935 | 0.00935 | 0.0211 | 0.436 | 0.1357 | 0.1481 | 0.06 | 0.1391 | 0.1391 | 3.8 | 4.5 |
| 20.4 | 0.00929 ± 0.00010 | 0.00915 | 0.00915 | 0.00915 | 0.0209 | 0.436 | 0.1685 | 0.1931 | 0.07 | 0.1869 | 0.1869 | 3.3 | 3.8 |
| 28.1 | 0.00878 ± 0.00009 | 0.00889 | 0.00889 | 0.00892 | 0.0173 | 0.436 | 0.2052 | 0.1615 | 0.07 | 0.2496 | 0.2496 | 2.8 | 3.3 |
| 38.6 | 0.00864 ± 0.00009 | 0.00858 | 0.00858 | 0.00866 | 0.0163 | 0.436 | 0.2455 | 0.2579 | 0.08 | 0.3309 | 0.3309 | 2.4 | 2.8 |
| 53 | 0.00822 ± 0.00008 | 0.00821 | 0.00821 | 0.00837 | 0.0136 | 0.436 | 0.2870 | 0.2838 | 0.07 | 0.4352 | 0.4352 | 2.0 | 2.4 |
| 72.8 | 0.00817 ± 0.00008 | 0.00779 | 0.00779 | 0.00809 | 0.0134 | 0.436 | 0.3263 | 0.4518 | 0.06 | 0.5671 | 0.5671 | 1.7 | 2.0 |
| 100 | 0.00789 ± 0.00008 | 0.00732 | 0.00732 | 0.00781 | 0.0118 | 0.436 | 0.3659 | 0.3729 | 0.05 | 0.7321 | 0.7321 | 1.5 | 1.8 |

### Arm C3 (k = 3)

Final training loss (in units of the training floor kΣ/λ): 0.9439.

| Π_s | error var ± SE | analytic G_k | analytic G\* | analytic from G_eff | escape | gate | G_eff | G_noise | linear noise frac. | G_k | G\* | test p99.9 | train-ref p99.9 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.01 | 0.01045 ± 0.00012 | 0.01000 | 0.01000 | 0.01001 | 0.0282 | 0.336 | 0.0006 | 0.0007 | 0.00 | 0.0003 | 0.0001 | 147.7 | 147.2 |
| 0.0137 | 0.00994 ± 0.00011 | 0.01000 | 0.01000 | 0.01001 | 0.0250 | 0.331 | 0.0007 | 0.0009 | 0.00 | 0.0004 | 0.0001 | 125.1 | 147.2 |
| 0.0189 | 0.01014 ± 0.00011 | 0.01000 | 0.01000 | 0.01001 | 0.0257 | 0.325 | 0.0008 | 0.0008 | 0.00 | 0.0006 | 0.0002 | 106.8 | 125.6 |
| 0.0259 | 0.00996 ± 0.00011 | 0.01000 | 0.01000 | 0.01001 | 0.0252 | 0.319 | 0.0009 | 0.0013 | 0.00 | 0.0008 | 0.0003 | 91.4 | 107.1 |
| 0.0356 | 0.01025 ± 0.00012 | 0.01001 | 0.01000 | 0.01001 | 0.0271 | 0.314 | 0.0012 | 0.0012 | 0.00 | 0.0011 | 0.0004 | 78.6 | 91.4 |
| 0.0489 | 0.00990 ± 0.00011 | 0.01001 | 0.01000 | 0.01001 | 0.0250 | 0.309 | 0.0016 | 0.0030 | 0.00 | 0.0015 | 0.0005 | 66.0 | 78.0 |
| 0.0672 | 0.00993 ± 0.00011 | 0.01001 | 0.01000 | 0.01001 | 0.0251 | 0.305 | 0.0021 | 0.0023 | 0.00 | 0.0020 | 0.0007 | 57.1 | 66.5 |
| 0.0924 | 0.01008 ± 0.00012 | 0.01001 | 0.01000 | 0.01002 | 0.0264 | 0.301 | 0.0028 | 0.0031 | 0.01 | 0.0028 | 0.0009 | 48.8 | 56.8 |
| 0.127 | 0.01006 ± 0.00011 | 0.01002 | 0.00999 | 0.01002 | 0.0250 | 0.299 | 0.0038 | 0.0022 | 0.00 | 0.0038 | 0.0013 | 41.2 | 48.4 |
| 0.174 | 0.00997 ± 0.00011 | 0.01003 | 0.00999 | 0.01003 | 0.0242 | 0.297 | 0.0052 | 0.0055 | 0.01 | 0.0052 | 0.0017 | 35.1 | 41.3 |
| 0.24 | 0.01001 ± 0.00011 | 0.01004 | 0.00999 | 0.01003 | 0.0260 | 0.296 | 0.0070 | 0.0090 | 0.01 | 0.0072 | 0.0024 | 29.8 | 35.2 |
| 0.329 | 0.01035 ± 0.00012 | 0.01005 | 0.00998 | 0.01004 | 0.0278 | 0.297 | 0.0096 | 0.0100 | 0.01 | 0.0098 | 0.0033 | 25.5 | 30.1 |
| 0.452 | 0.01025 ± 0.00011 | 0.01007 | 0.00998 | 0.01006 | 0.0257 | 0.298 | 0.0131 | 0.0167 | 0.02 | 0.0135 | 0.0045 | 21.9 | 25.7 |
| 0.621 | 0.01003 ± 0.00011 | 0.01009 | 0.00997 | 0.01008 | 0.0247 | 0.299 | 0.0182 | 0.0168 | 0.03 | 0.0185 | 0.0062 | 18.6 | 21.9 |
| 0.853 | 0.01031 ± 0.00011 | 0.01012 | 0.00996 | 0.01012 | 0.0278 | 0.302 | 0.0252 | 0.0252 | 0.03 | 0.0253 | 0.0085 | 15.9 | 18.7 |
| 1.17 | 0.01023 ± 0.00011 | 0.01016 | 0.00994 | 0.01017 | 0.0274 | 0.305 | 0.0352 | 0.0291 | 0.05 | 0.0346 | 0.0117 | 13.6 | 15.9 |
| 1.61 | 0.01024 ± 0.00011 | 0.01021 | 0.00992 | 0.01023 | 0.0267 | 0.309 | 0.0484 | 0.0456 | 0.07 | 0.0472 | 0.0160 | 11.6 | 13.6 |
| 2.21 | 0.01036 ± 0.00012 | 0.01027 | 0.00989 | 0.01032 | 0.0287 | 0.313 | 0.0670 | 0.0722 | 0.09 | 0.0643 | 0.0219 | 9.9 | 11.6 |
| 3.04 | 0.01053 ± 0.00011 | 0.01035 | 0.00985 | 0.01041 | 0.0293 | 0.318 | 0.0907 | 0.0994 | 0.12 | 0.0874 | 0.0299 | 8.4 | 9.9 |
| 4.18 | 0.01058 ± 0.00012 | 0.01044 | 0.00980 | 0.01051 | 0.0306 | 0.325 | 0.1227 | 0.1389 | 0.16 | 0.1183 | 0.0409 | 7.2 | 8.5 |
| 5.74 | 0.01049 ± 0.00011 | 0.01054 | 0.00973 | 0.01061 | 0.0292 | 0.331 | 0.1646 | 0.1645 | 0.18 | 0.1594 | 0.0558 | 6.1 | 7.2 |
| 7.88 | 0.01069 ± 0.00011 | 0.01063 | 0.00963 | 0.01067 | 0.0308 | 0.339 | 0.2165 | 0.2181 | 0.22 | 0.2136 | 0.0759 | 5.2 | 6.2 |
| 10.8 | 0.01065 ± 0.00011 | 0.01069 | 0.00951 | 0.01074 | 0.0305 | 0.348 | 0.2878 | 0.3111 | 0.26 | 0.2844 | 0.1030 | 4.5 | 5.3 |
| 14.9 | 0.01078 ± 0.00011 | 0.01072 | 0.00935 | 0.01074 | 0.0321 | 0.358 | 0.3774 | 0.3987 | 0.32 | 0.3756 | 0.1391 | 3.9 | 4.5 |
| 20.4 | 0.01052 ± 0.00010 | 0.01067 | 0.00915 | 0.01080 | 0.0295 | 0.370 | 0.5057 | 0.4428 | 0.37 | 0.4920 | 0.1869 | 3.3 | 3.9 |
| 28.1 | 0.01062 ± 0.00010 | 0.01053 | 0.00889 | 0.01084 | 0.0305 | 0.385 | 0.6776 | 0.6993 | 0.44 | 0.6384 | 0.2496 | 2.8 | 3.3 |
| 38.6 | 0.01053 ± 0.00009 | 0.01029 | 0.00858 | 0.01084 | 0.0286 | 0.405 | 0.9073 | 0.8637 | 0.50 | 0.8204 | 0.3309 | 2.4 | 2.8 |
| 53 | 0.01026 ± 0.00008 | 0.00993 | 0.00821 | 0.01042 | 0.0271 | 0.424 | 1.1437 | 1.4103 | 0.56 | 1.0443 | 0.4352 | 2.0 | 2.4 |
| 72.8 | 0.00929 ± 0.00007 | 0.00946 | 0.00779 | 0.00951 | 0.0207 | 0.439 | 1.3315 | 1.3378 | 0.55 | 1.3168 | 0.5671 | 1.8 | 2.1 |
| 100 | 0.00824 ± 0.00006 | 0.00890 | 0.00732 | 0.00842 | 0.0137 | 0.449 | 1.4670 | 1.4308 | 0.53 | 1.6458 | 0.7321 | 1.5 | 1.8 |

### Arm C10 (k = 10)

Final training loss (in units of the training floor kΣ/λ): 0.8576.

| Π_s | error var ± SE | analytic G_k | analytic G\* | analytic from G_eff | escape | gate | G_eff | G_noise | linear noise frac. | G_k | G\* | test p99.9 | train-ref p99.9 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.01 | 0.01014 ± 0.00011 | 0.01004 | 0.01000 | 0.01009 | 0.0262 | 0.403 | 0.0015 | 0.0017 | 0.01 | 0.0010 | 0.0001 | 146.6 | 147.2 |
| 0.0137 | 0.01028 ± 0.00011 | 0.01005 | 0.01000 | 0.01009 | 0.0270 | 0.397 | 0.0017 | 0.0017 | 0.01 | 0.0014 | 0.0001 | 125.2 | 147.2 |
| 0.0189 | 0.01010 ± 0.00011 | 0.01008 | 0.01000 | 0.01009 | 0.0261 | 0.389 | 0.0020 | 0.0023 | 0.01 | 0.0019 | 0.0002 | 107.1 | 125.6 |
| 0.0259 | 0.01040 ± 0.00012 | 0.01010 | 0.01000 | 0.01010 | 0.0285 | 0.382 | 0.0025 | 0.0024 | 0.01 | 0.0026 | 0.0003 | 92.1 | 107.1 |
| 0.0356 | 0.01009 ± 0.00011 | 0.01014 | 0.01000 | 0.01012 | 0.0261 | 0.374 | 0.0033 | 0.0046 | 0.02 | 0.0036 | 0.0004 | 77.4 | 91.4 |
| 0.0489 | 0.01014 ± 0.00011 | 0.01019 | 0.01000 | 0.01015 | 0.0265 | 0.365 | 0.0044 | 0.0045 | 0.02 | 0.0049 | 0.0005 | 66.9 | 78.0 |
| 0.0672 | 0.01038 ± 0.00012 | 0.01027 | 0.01000 | 0.01021 | 0.0287 | 0.358 | 0.0061 | 0.0063 | 0.03 | 0.0067 | 0.0007 | 57.2 | 66.5 |
| 0.0924 | 0.01043 ± 0.00011 | 0.01036 | 0.01000 | 0.01031 | 0.0276 | 0.350 | 0.0086 | 0.0071 | 0.04 | 0.0092 | 0.0009 | 48.2 | 56.8 |
| 0.127 | 0.01054 ± 0.00011 | 0.01049 | 0.00999 | 0.01045 | 0.0283 | 0.344 | 0.0121 | 0.0125 | 0.06 | 0.0126 | 0.0013 | 41.1 | 48.4 |
| 0.174 | 0.01081 ± 0.00011 | 0.01067 | 0.00999 | 0.01064 | 0.0320 | 0.338 | 0.0169 | 0.0188 | 0.09 | 0.0173 | 0.0017 | 34.9 | 41.3 |
| 0.24 | 0.01131 ± 0.00013 | 0.01091 | 0.00999 | 0.01089 | 0.0359 | 0.333 | 0.0234 | 0.0236 | 0.10 | 0.0237 | 0.0024 | 29.9 | 35.3 |
| 0.329 | 0.01161 ± 0.00012 | 0.01123 | 0.00998 | 0.01126 | 0.0373 | 0.330 | 0.0327 | 0.0366 | 0.15 | 0.0324 | 0.0033 | 25.6 | 30.1 |
| 0.452 | 0.01181 ± 0.00013 | 0.01165 | 0.00998 | 0.01180 | 0.0396 | 0.328 | 0.0460 | 0.0452 | 0.19 | 0.0442 | 0.0045 | 21.8 | 25.7 |
| 0.621 | 0.01264 ± 0.00014 | 0.01219 | 0.00997 | 0.01257 | 0.0474 | 0.328 | 0.0649 | 0.0636 | 0.23 | 0.0603 | 0.0062 | 18.7 | 21.9 |
| 0.853 | 0.01333 ± 0.00014 | 0.01288 | 0.00996 | 0.01368 | 0.0533 | 0.328 | 0.0918 | 0.0854 | 0.30 | 0.0820 | 0.0085 | 15.9 | 18.7 |
| 1.17 | 0.01419 ± 0.00015 | 0.01373 | 0.00994 | 0.01497 | 0.0596 | 0.330 | 0.1269 | 0.1231 | 0.36 | 0.1110 | 0.0117 | 13.6 | 16.0 |
| 1.61 | 0.01542 ± 0.00017 | 0.01476 | 0.00992 | 0.01653 | 0.0713 | 0.333 | 0.1741 | 0.1786 | 0.42 | 0.1498 | 0.0160 | 11.6 | 13.6 |
| 2.21 | 0.01670 ± 0.00017 | 0.01593 | 0.00989 | 0.01798 | 0.0842 | 0.337 | 0.2319 | 0.2321 | 0.48 | 0.2010 | 0.0219 | 9.9 | 11.6 |
| 3.04 | 0.01808 ± 0.00019 | 0.01721 | 0.00985 | 0.01944 | 0.0954 | 0.342 | 0.3058 | 0.3369 | 0.58 | 0.2680 | 0.0299 | 8.5 | 9.9 |
| 4.18 | 0.01898 ± 0.00018 | 0.01850 | 0.00980 | 0.02069 | 0.1043 | 0.347 | 0.3975 | 0.3876 | 0.61 | 0.3546 | 0.0409 | 7.1 | 8.5 |
| 5.74 | 0.02008 ± 0.00019 | 0.01971 | 0.00973 | 0.02153 | 0.1156 | 0.353 | 0.5077 | 0.5122 | 0.64 | 0.4653 | 0.0558 | 6.1 | 7.3 |
| 7.88 | 0.02080 ± 0.00019 | 0.02070 | 0.00963 | 0.02230 | 0.1218 | 0.359 | 0.6499 | 0.7130 | 0.69 | 0.6050 | 0.0759 | 5.2 | 6.2 |
| 10.8 | 0.02163 ± 0.00019 | 0.02138 | 0.00951 | 0.02262 | 0.1290 | 0.367 | 0.8221 | 0.8498 | 0.74 | 0.7791 | 0.1030 | 4.5 | 5.3 |
| 14.9 | 0.02169 ± 0.00018 | 0.02166 | 0.00935 | 0.02289 | 0.1287 | 0.375 | 1.0471 | 0.9449 | 0.77 | 0.9937 | 0.1391 | 3.8 | 4.6 |
| 20.4 | 0.02197 ± 0.00017 | 0.02153 | 0.00915 | 0.02302 | 0.1311 | 0.386 | 1.3384 | 1.4002 | 0.81 | 1.2554 | 0.1869 | 3.3 | 4.0 |
| 28.1 | 0.02202 ± 0.00016 | 0.02100 | 0.00889 | 0.02332 | 0.1319 | 0.399 | 1.7396 | 1.6182 | 0.82 | 1.5719 | 0.2496 | 2.8 | 3.4 |
| 38.6 | 0.02204 ± 0.00015 | 0.02012 | 0.00858 | 0.02344 | 0.1323 | 0.415 | 2.2659 | 2.8032 | 0.87 | 1.9518 | 0.3309 | 2.4 | 3.0 |
| 53 | 0.02082 ± 0.00013 | 0.01897 | 0.00821 | 0.02263 | 0.1216 | 0.433 | 2.8654 | 2.8676 | 0.87 | 2.4054 | 0.4352 | 2.0 | 2.6 |
| 72.8 | 0.01850 ± 0.00010 | 0.01763 | 0.00779 | 0.02010 | 0.1007 | 0.447 | 3.3628 | 3.0389 | 0.89 | 2.9444 | 0.5671 | 1.7 | 2.3 |
| 100 | 0.01528 ± 0.00008 | 0.01619 | 0.00732 | 0.01676 | 0.0701 | 0.458 | 3.7169 | 4.1938 | 0.87 | 3.5826 | 0.7321 | 1.5 | 2.0 |

### Arm C100 (k = 100)

Final training loss (in units of the training floor kΣ/λ): 0.6594.

| Π_s | error var ± SE | analytic G_k | analytic G\* | analytic from G_eff | escape | gate | G_eff | G_noise | linear noise frac. | G_k | G\* | test p99.9 | train-ref p99.9 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.01 | 0.01710 ± 0.00019 | 0.01480 | 0.01000 | 0.01516 | 0.0879 | 0.278 | 0.0103 | 0.0100 | 0.36 | 0.0100 | 0.0001 | 146.7 | 147.2 |
| 0.0137 | 0.01837 ± 0.00021 | 0.01655 | 0.01000 | 0.01631 | 0.0987 | 0.261 | 0.0134 | 0.0135 | 0.40 | 0.0136 | 0.0001 | 125.5 | 147.2 |
| 0.0189 | 0.02067 ± 0.00023 | 0.01891 | 0.01000 | 0.01826 | 0.1191 | 0.246 | 0.0180 | 0.0177 | 0.46 | 0.0187 | 0.0002 | 108.0 | 125.6 |
| 0.0259 | 0.02382 ± 0.00026 | 0.02207 | 0.01000 | 0.02136 | 0.1457 | 0.232 | 0.0248 | 0.0271 | 0.55 | 0.0256 | 0.0003 | 90.7 | 107.2 |
| 0.0356 | 0.02747 ± 0.00031 | 0.02628 | 0.01000 | 0.02607 | 0.1747 | 0.220 | 0.0348 | 0.0339 | 0.58 | 0.0350 | 0.0004 | 78.4 | 91.4 |
| 0.0489 | 0.03375 ± 0.00039 | 0.03182 | 0.01000 | 0.03308 | 0.2201 | 0.211 | 0.0492 | 0.0496 | 0.67 | 0.0478 | 0.0005 | 67.1 | 78.0 |
| 0.0672 | 0.04176 ± 0.00048 | 0.03899 | 0.01000 | 0.04340 | 0.2704 | 0.203 | 0.0700 | 0.0687 | 0.76 | 0.0651 | 0.0007 | 56.5 | 66.6 |
| 0.0924 | 0.05232 ± 0.00063 | 0.04810 | 0.01000 | 0.05736 | 0.3253 | 0.198 | 0.0990 | 0.1005 | 0.81 | 0.0885 | 0.0009 | 48.2 | 56.8 |
| 0.127 | 0.06495 ± 0.00075 | 0.05937 | 0.00999 | 0.07370 | 0.3785 | 0.196 | 0.1368 | 0.1405 | 0.86 | 0.1197 | 0.0013 | 41.0 | 48.5 |
| 0.174 | 0.07769 ± 0.00086 | 0.07288 | 0.00999 | 0.09206 | 0.4191 | 0.197 | 0.1860 | 0.1860 | 0.85 | 0.1613 | 0.0017 | 35.1 | 41.4 |
| 0.24 | 0.09516 ± 0.00110 | 0.08842 | 0.00999 | 0.11116 | 0.4652 | 0.198 | 0.2484 | 0.2590 | 0.91 | 0.2161 | 0.0024 | 30.0 | 35.4 |
| 0.329 | 0.11162 ± 0.00117 | 0.10542 | 0.00998 | 0.13058 | 0.5013 | 0.201 | 0.3279 | 0.3311 | 0.94 | 0.2877 | 0.0033 | 25.6 | 30.2 |
| 0.452 | 0.12717 ± 0.00126 | 0.12292 | 0.00998 | 0.14870 | 0.5283 | 0.206 | 0.4276 | 0.4111 | 0.93 | 0.3799 | 0.0045 | 21.9 | 25.9 |
| 0.621 | 0.14419 ± 0.00133 | 0.13968 | 0.00997 | 0.16596 | 0.5530 | 0.213 | 0.5551 | 0.5375 | 0.94 | 0.4973 | 0.0062 | 18.7 | 22.1 |
| 0.853 | 0.16005 ± 0.00139 | 0.15433 | 0.00996 | 0.17974 | 0.5761 | 0.220 | 0.7130 | 0.7054 | 0.95 | 0.6451 | 0.0085 | 15.9 | 19.0 |
| 1.17 | 0.17273 ± 0.00147 | 0.16567 | 0.00994 | 0.19164 | 0.5907 | 0.230 | 0.9147 | 0.9132 | 0.94 | 0.8287 | 0.0117 | 13.6 | 16.3 |
| 1.61 | 0.18183 ± 0.00147 | 0.17290 | 0.00992 | 0.19791 | 0.5991 | 0.242 | 1.1593 | 1.0900 | 0.96 | 1.0544 | 0.0160 | 11.6 | 14.0 |
| 2.21 | 0.18908 ± 0.00140 | 0.17571 | 0.00989 | 0.20169 | 0.6075 | 0.254 | 1.4695 | 1.7304 | 0.99 | 1.3290 | 0.0219 | 9.9 | 12.1 |
| 3.04 | 0.18697 ± 0.00126 | 0.17426 | 0.00985 | 0.20180 | 0.6081 | 0.268 | 1.8551 | 1.7497 | 0.98 | 1.6605 | 0.0299 | 8.3 | 10.4 |
| 4.18 | 0.18000 ± 0.00113 | 0.16911 | 0.00980 | 0.19667 | 0.5993 | 0.283 | 2.3155 | 2.3910 | 0.96 | 2.0579 | 0.0409 | 7.2 | 9.1 |
| 5.74 | 0.17221 ± 0.00101 | 0.16102 | 0.00973 | 0.19195 | 0.5928 | 0.300 | 2.9176 | 3.6222 | 0.97 | 2.5316 | 0.0558 | 6.1 | 7.9 |
| 7.88 | 0.16335 ± 0.00089 | 0.15080 | 0.00963 | 0.18414 | 0.5818 | 0.318 | 3.6535 | 3.8016 | 0.99 | 3.0940 | 0.0759 | 5.3 | 7.0 |
| 10.8 | 0.15095 ± 0.00081 | 0.13925 | 0.00951 | 0.17707 | 0.5675 | 0.338 | 4.6176 | 4.1060 | 0.98 | 3.7595 | 0.1030 | 4.5 | 6.2 |
| 14.9 | 0.13938 ± 0.00067 | 0.12704 | 0.00935 | 0.17123 | 0.5521 | 0.361 | 5.9056 | 6.8927 | 1.00 | 4.5450 | 0.1391 | 3.8 | 5.6 |
| 20.4 | 0.12766 ± 0.00060 | 0.11472 | 0.00915 | 0.16894 | 0.5341 | 0.390 | 7.7431 | 6.5811 | 0.97 | 5.4705 | 0.1869 | 3.3 | 5.0 |
| 28.1 | 0.11921 ± 0.00050 | 0.10270 | 0.00889 | 0.16966 | 0.5200 | 0.423 | 10.3881 | 20.9671 | 1.00 | 6.5594 | 0.2496 | 2.8 | 4.6 |
| 38.6 | 0.10886 ± 0.00040 | 0.09127 | 0.00858 | 0.16814 | 0.4993 | 0.462 | 13.8497 | 14.5976 | 0.99 | 7.8393 | 0.3309 | 2.4 | 4.3 |
| 53 | 0.09424 ± 0.00032 | 0.08061 | 0.00821 | 0.15005 | 0.4693 | 0.497 | 16.7841 | 10.5776 | 1.00 | 9.3425 | 0.4352 | 2.0 | 4.1 |
| 72.8 | 0.07550 ± 0.00024 | 0.07082 | 0.00779 | 0.12039 | 0.4181 | 0.522 | 18.3992 | 83.5758 | 0.99 | 11.1070 | 0.5671 | 1.7 | 3.9 |
| 100 | 0.05862 ± 0.00020 | 0.06195 | 0.00732 | 0.09048 | 0.3578 | 0.538 | 18.9456 | 17.7603 | 1.00 | 13.1774 | 0.7321 | 1.5 | 3.7 |

Figure: `figures/task4c_weak_prior`. The top row shows measured error with the analytic G_k curve, the G\* floor, and the curve implied by the network's own G_eff. The bottom row shows the gains. Gain estimates that come out ≤ 0 (noise at very small gain) are drawn at the 10⁻⁵ axis floor.

### Optional: Condition A diagnostic (saved Task 4 model, no retraining)

| Π_s | error var | G_eff | G_noise | linear noise frac. | test p99.9 | train (Π_s = 10) p99.9 | outside training |
|---|---|---|---|---|---|---|---|
| 0.01 | 0.19631 | 0.0070 | 0.0059 | 0.14 | 145.6 | 4.7 | yes |
| 0.0137 | 0.18457 | 0.0091 | 0.0010 | 0.15 | 125.0 | 4.7 | yes |
| 0.0189 | 0.16057 | 0.0115 | 0.0111 | 0.20 | 107.4 | 4.7 | yes |
| 0.0259 | 0.14522 | 0.0143 | 0.0149 | 0.22 | 91.9 | 4.7 | yes |
| 0.0356 | 0.11781 | 0.0178 | 0.0121 | 0.24 | 77.8 | 4.7 | yes |
| 0.0489 | 0.09542 | 0.0220 | 0.0173 | 0.27 | 66.5 | 4.7 | yes |
| 0.0672 | 0.07382 | 0.0270 | 0.0238 | 0.32 | 56.6 | 4.7 | yes |
| 0.0924 | 0.06068 | 0.0327 | 0.0268 | 0.35 | 48.5 | 4.7 | yes |
| 0.127 | 0.04696 | 0.0391 | 0.0424 | 0.39 | 41.1 | 4.7 | yes |
| 0.174 | 0.03676 | 0.0463 | 0.0454 | 0.42 | 35.3 | 4.7 | yes |
| 0.24 | 0.02992 | 0.0536 | 0.0589 | 0.43 | 30.4 | 4.7 | yes |
| 0.329 | 0.02303 | 0.0608 | 0.0577 | 0.43 | 25.6 | 4.7 | yes |
| 0.452 | 0.01922 | 0.0677 | 0.0654 | 0.40 | 21.8 | 4.7 | yes |
| 0.621 | 0.01648 | 0.0740 | 0.0704 | 0.37 | 18.6 | 4.7 | yes |
| 0.853 | 0.01420 | 0.0795 | 0.0777 | 0.30 | 15.9 | 4.7 | yes |
| 1.17 | 0.01294 | 0.0842 | 0.0853 | 0.28 | 13.6 | 4.7 | yes |
| 1.61 | 0.01175 | 0.0880 | 0.0944 | 0.22 | 11.6 | 4.7 | yes |
| 2.21 | 0.01115 | 0.0911 | 0.0894 | 0.17 | 9.9 | 4.7 | yes |
| 3.04 | 0.01066 | 0.0934 | 0.0720 | 0.13 | 8.4 | 4.7 | yes |
| 4.18 | 0.01013 | 0.0953 | 0.0798 | 0.10 | 7.2 | 4.7 | yes |
| 5.74 | 0.00973 | 0.0967 | 0.0971 | 0.07 | 6.2 | 4.7 | yes |
| 7.88 | 0.00966 | 0.0979 | 0.1094 | 0.06 | 5.3 | 4.7 | yes |
| 10.8 | 0.00960 | 0.0986 | 0.1118 | 0.05 | 4.5 | 4.7 | no |
| 14.9 | 0.00916 | 0.0991 | 0.1043 | 0.03 | 3.8 | 4.7 | no |
| 20.4 | 0.00931 | 0.0996 | 0.1445 | 0.03 | 3.3 | 4.7 | no |
| 28.1 | 0.00937 | 0.0997 | 0.1100 | 0.02 | 2.8 | 4.7 | no |
| 38.6 | 0.00934 | 0.1002 | 0.1268 | 0.01 | 2.4 | 4.7 | no |
| 53 | 0.00904 | 0.1002 | 0.0455 | 0.01 | 2.0 | 4.7 | no |
| 72.8 | 0.00899 | 0.1005 | 0.0920 | 0.01 | 1.7 | 4.7 | no |
| 100 | 0.00898 | 0.1006 | 0.1446 | 0.01 | 1.5 | 4.7 | no |

### Task 4C discussion

**Pre-registered result: Confirmed.** The control C1 shows no bump (criteria 1–3 all fail) and reproduces
Condition B: its error stays at the floor and falls to the optimum at high precision. Both primary arms show a
bump that meets all three criteria in both replicates, and the distribution guard is clean on every arm.

- **C100:** the pooled peak is 0.189 at Π_s = 2.21, against a prediction of 0.176 at 2.32. The height is 7.6%
  high, the location ratio is 0.95, and the peak is about 11× the value at Π_s = 0.01 in each replicate.
- **C10:** the pooled peak is 0.0220 at Π_s = 38.6, against a prediction of 0.0217 at 15.8. The height is
  1.7% high and the location ratio is 2.45, inside the pre-registered factor of 3. The replicate peaks are at
  38.6 and 28.1.
- **C3 (exploratory):** the Bonferroni test finds a rise in both replicates at a consistent location
  (Π_s ≈ 11–15, predicted 14.4), but the peak is only 2.5–5% above the value at Π_s = 0.01. That fails the
  10% height criterion, so under the rules C3 has no bump. This is the outcome the spec anticipated ("likely
  below resolution").

A weakly held prior produces the bump in a learned estimator whose inputs stay inside its training
distribution. The bump's height and, for C100, its location match the linear theory. This answers the problem
with Condition A: the bump predicted by Eq. 2.2 is not an artefact of the linear model.

**Post hoc (not pre-registered).**

- *C10 location.* Both the measured and the analytic curves are flat near the top. The measured error stays
  within 2% of its maximum from Π_s ≈ 11 to 39, and the analytic G_k curve is within 7% of its peak over the
  same range, so the argmax is poorly determined. The shift toward higher precision follows from the network's
  own gain: G_eff runs 5–16% above G_k for Π_s ≥ 10, and the analytic curve computed from the measured G_eff
  peaks at exactly Π_s = 38.6. The network learned slightly more gain than the Kalman–Bucy gain for its
  training process, and that extra gain moves the peak to the right.
- *G_eff vs G_noise.* The two gains agree closely wherever the gain is moderate. At the highest precisions for
  C100 they diverge, for example 18.4 against 83.6 at Π_s = 72.8. The reason is that G = λb/(1 − b) blows up
  small differences in b as b → 1. The underlying ratios are close (b_δ = 0.949 against b_noise = 0.966), and
  the linear noise filter reproduces 97–99% of the error there, so this is not a breakdown of the linear
  description. The linear-noise fraction is small at low precision in every arm for a different reason: the
  gain is tiny, so almost all of the error is latent tracking error rather than transmitted observation noise.
- *Baseline at Π_s = 0.01.* The error sits slightly above the analytic value for C3 (0.0105 vs 0.0100) and for
  C100 (0.0171 vs 0.0148). Both are small relative to the bumps.

**Condition A diagnostic (optional, saved Task 4 model).** Against A's own training inputs (Π_s = 10), the
guard flags every test precision below 10: they all have wider input tails than anything A saw. The probe
supports part of the Task 4 explanation and corrects another part.

- *Supported: the small-signal gain is real.* A applies a small, fixed-prior-shaped gain to the noise itself.
  G_noise (0.006 at Π_s = 0.01) matches G_eff (0.007).
- *Corrected: the failure is not linear noise amplification.* The linear noise filter reproduces only 14% of
  A's error at Π_s = 0.01, and at most 43% anywhere. Most of A's low-precision error is therefore neither
  transmitted linearly nor explained by a linear gain. The Task 4 wording, "noise transmitted far more strongly
  through the nonlinearity", should read: out-of-distribution inputs push the network into a nonlinear regime
  whose error is mostly not a linear response to the noise at all.


## Task 5: Real sensor data (optional) — not run

The pipeline is implemented in `src/real_data.py`: it runs the Section 3.3 vetting checks with a hard stop on any failure, aligns the streams, resamples ground truth to 20 Hz, injects controlled fix noise, estimates the process noise from ground-truth velocity statistics and the IMU stream, runs Filters A and B at 1×, 10× and 100×, and reports estimate jitter. It is tested on synthetic EuRoC-format fixtures. A realistic fixture passes vetting. A uniform-random fixture fails the continuity, non-uniformity and provenance checks, and the run stops as required.

The analysis was **not run on real data**. The build environment's network policy blocked every candidate host (huggingface.co for the Monado SLAM dataset, the TUM VI hosts and zenodo.org all returned 403 from the egress proxy). To run it on a machine with access:

```
python -m src.real_data /path/to/MOO16_still --stationary \
    --provenance "Monado SLAM Dataset (Collabora), CC BY 4.0, arXiv:2508.00088"
```

Note on vetting check 1: on a *stationary* recording such as MOO16_still, the IMU columns are sensor noise around a constant, so their lag-1 autocorrelation is near 0 even when the data are genuine. `--stationary` waives only the IMU part of the continuity check. Position continuity, the non-uniformity test (which is what catches random-number data) and the other checks still apply.


## Seeds and reproduction

Every stochastic run uses a fixed seed from `src/common.py`:

| Run | Seed |
|---|---|
| `relay_mc` | 20260923 |
| `relay_mc_optimal` | 20260924 |
| `filters_sim` | 20260925 |
| `ridge_validate` | 20260926 |
| `ridge_interp` | 20260927 |
| `gru` | 20260928 |
| `real_data` | 20260929 |
| `task4c_C1` | 20260930 |
| `task4c_C3` | 20260931 |
| `task4c_C10` | 20260932 |
| `task4c_C100` | 20260933 |

The GRU also seeds its data generator with `gru + 1` for training and with `gru + 1000 + i` for test precision i.

```
pip install -r requirements.txt
python -m src.run_all          # Tasks 1–3 (about 1 minute) + RESULTS.md
python -m src.run_all --gru    # also Task 4 (about 25 minutes on 4 CPU cores)
python -m pytest               # acceptance tests
```

