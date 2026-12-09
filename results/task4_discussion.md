
### Task 4 discussion

**Condition A (trained only at Π_s = 10): no bump. Its error rises steeply and monotonically as precision falls
below the training value.** At and above Π_s = 10 its error is near the optimum; final training loss is 0.94×
the floor, and the Bayes optimum at Π_s = 10 is 0.95×. Below Π_s ≈ 4 the error rises past the floor and keeps
rising, reaching about 0.21 at Π_s = 0.01. That is 20× the floor, 14× the fixed-prior relay (0.0148) and 21× the
optimum there. Condition A does not fall back to its prior when the input gets noisy.

Its gain has the *shape* of a fixed-prior gate but not the relay's scale. The behavioural gain G_eff rises with
Π_s and saturates near 0.10, roughly G_max·Π_s/(Π_s + Π_p) with G_max ≈ 0.1 and Π_p ≈ 0.1–0.2. That is close
to G* at the training precision (0.10) and far below ε_Q K_s (0.9). Taken as a fixed-prior gate, this gain
predicts a *bounded* error of at most about 0.012, and a bump, because Π_p ≪ ε λ/(2Σ) when ε ≈ 0.1. The
measured error is an order of magnitude larger and has no bump. So a linear gain does not describe A's failure
at low precision. Inputs there are 30× larger than anything seen in training, and they pass noise through the
network's nonlinearity: the small-offset probe measures a modest gain while the noise is transmitted far more
strongly. **Conclusion for A:** a network trained at a single precision is not a fixed-prior gate in the
relay's sense. Outside its training noise it degrades monotonically and without bound, rather than showing the
bounded bump that Eq. 2.2 predicts.

**Condition B (trained across Π_s ∈ [0.01, 100]): no bump. It is close to calibrated.** G_eff tracks G*(Π_s)
within about 20% (0.82–1.08×) from Π_s = 0.1 to 10, and stays below it at the highest precisions (0.40 vs 0.73 at
Π_s = 100). The error variance stays within about 5% of the optimum G*/Π_s everywhere. It is flat at the floor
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
