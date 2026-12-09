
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
