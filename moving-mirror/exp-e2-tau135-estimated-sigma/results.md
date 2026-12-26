# Experiment E2 — tau=1.35 estimated-sigma confidence-gated mirror
<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->

**10/11 preregistered on both seed sets, E2-10 FAIL kept, tests 8/8,
local only, nothing pushed. Classical toy only** (1D Gaussian profile,
mirror averaging, residual-ratio gate; no nature/quantum/brain claim,
zero external replication). Prereg frozen+hashed before code
(`8838f53f…`, re-verified before the run). Fresh seeds A 67001–67128,
B 68001–68128 (disjoint from exp-e), M=256/seed, 32768 realizations/set,
paired arms, lag L=0..24 × offset δ∈{−4,−2,0,+2,+4} = 125 cells.
Gate: trust mirror iff s ≤ 1.35·σ̂(y), σ̂ = RMS(first differences)/√2
from the judged realization alone — no truth, centre, axis, or oracle σ
in the gate (unit-tested: signature and scale-invariance).

## Answer
The exp-e exploratory hypothesis survives its harder test on safety and
retention, and loses the exact-zero false-symmetry property. No-harm
holds over the expanded 125-cell grid (max gated/raw 1.030/1.031, bar
1.05) and lag-2 retention recovers from exp-e's 0.449 to 0.659/0.656
(bar 0.65) — but that margin is thin (+0.009/+0.006), against a measured
ungated ceiling of 0.700/0.698 at lag 2. The extended lag sweep finds
the peak exp-e could not see: ungated MSE peaks at L=13 (1.347× raw)
and returns below raw by L=24 (0.875×). But where exp-e's τ=1.20σ gate
accepted exactly 0 of 32768 asymmetric-truth realizations, τ=1.35·σ̂
accepts 105 (A) / 89 (B), rate 0.0032/0.0027 — **E2-10 FAIL**, kill
criterion K3 triggered in scoped form: the exact-zero refusal property
is lost at τ=1.35, even though the harm is negligible (gated asym MSE
1.002–1.002× raw, vs ungated 1.85×).

## Measured (A/B replicate)
- Baselines: raw MSE 0.0899/0.0900, static (axis 24) 0.1132/0.1133
  (1.259× raw, E2-7 ✓), oracle 0.0464/0.0464 (0.516× raw, E2-8 ✓).
- Danger replicates (E2-1 ✓): ungated/raw at δ=0 = 1.158 (L6),
  1.219 (L7), 1.259 (L8); crosses raw between L4 (0.947) and L5 (1.069).
- No-harm (E2-2 ✓): max gated/raw over all 125 cells = 1.030/1.031,
  worst cell misalignment m=16 (axis 16; e.g. L12 δ−4), where acceptance
  rebounds to 0.222/0.226 — the residual score is non-monotone in lag
  once the axis is far off-centre and pairs fewer sites. Gated is still
  ~1.02–1.03× raw through the danger band (selection effect, as exp-e).
- Retention (E2-3 ✓, thin): L0 0.999/0.999 (bar 0.80), L2 0.659/0.656
  (bar 0.65), ungated ceiling at L2 0.700/0.698. Acceptance at L2, δ=0
  is 0.950 — the gate now abstains only ~5% where exp-e abstained ~26%.
- Confidence separates (E2-4 ✓): AUC of r=s/σ̂, 6≤|m|≤12 vs |m|≤2
  = 0.989/0.989. Acceptance (E2-5 ✓): 0.999 at m=0; 0.070/0.070 mean
  at 8≤|m|≤12. Acceptance by lag (δ=0): L0 0.999, L2 0.950, L4 0.51,
  L6 0.19, L8 0.10, L13 0.043, then rebounding L16 0.222, L24 0.96
  (extreme-lag mirror is mostly identity + tail averaging, s small,
  and ungated there is 0.875× raw, so trusting it is harmless here).
- Gate rescues danger (E2-6 ✓): mean MSE L6–8 gated 0.0924/0.0926 vs
  ungated 0.1090/0.1091 (0.848×).
- Peak (E2-9 ✓): argmax ungated at δ=0 is L=13, 1.347/1.346× raw;
  L24 ungated 0.875× raw (below raw: tail-pair averaging reduces noise
  where truth ≈ 0). Danger is a bounded band peaking at lag ~13 in this
  geometry, not monotone worsening; part of the return is mechanical
  support shrinkage, as preregistered. Exp-e's E9 FAIL stands for
  L=0..12 — the peak was simply outside its sweep.
- **E2-10 FAIL kept:** asymmetric truth, axis 32: acceptance
  105/32768 (0.0032) A, 89/32768 (0.0027) B, bar exactly 0. Gated MSE
  0.0901/0.0902 vs raw 0.0899/0.0901 (≤1.10× ✓) and ungated 0.1660
  (1.85×) — refusal is 99.7% effective, not exact.
- Sigma estimator (E2-11 ✓): median σ̂/σ = 0.999/1.001 (gradient bias
  negligible at w=6), IQR/median 0.145, p5–p95 ratio 0.83–1.18 — the
  per-realization jitter floor is real and measured.

## Exploratory (labelled, no bars, same data — mechanism decomposition)
- Oracle-σ arm (τ=1.35·0.3): max gated/raw 1.038/1.037, retention L2
  0.643/0.639 (**below** the 0.65 bar), asym acceptance 16/12.
- Calibration-pooled σ̂ (16 disjoint frames/seed): max 1.039/1.041,
  retention L2 0.642/0.645 (below bar), asym acceptance 20/17;
  pooled σ̂ IQR/median 0.034/0.029.
Reading: (1) Exact-zero loss is primarily a τ effect, not an
estimated-σ effect — even oracle σ at τ=1.35 accepts a nonzero tail;
per-realization σ̂ jitter amplifies that tail ~6× (105 vs 16).
Exact-zero is a tail property of the per-realization statistic s:
its jitter, not its mean separation, is the limiting factor.
(2) Per-realization σ̂ is not a retention cost here, it is a small
benefit (+0.016/+0.017 retention vs oracle arm, paired same data):
σ̂ correlates with the realization's noise energy, so the threshold
loosens exactly on realizations where mirror averaging helps most.
A lower-jitter σ estimate (pooled) removes that benefit and would
have failed retention. Estimated σ must not leak ground truth — it
doesn't — but its correlation with the judged realization is part of
the mechanism, for better (retention) and worse (asym tail).

## Law (toy scope)
Raising τ from 1.20σ to 1.35σ̂ trades an exact property for a
statistical one: safety (≤1.031× raw everywhere) and retention
(0.66 at lag 2, near the 0.70 hard-gate ceiling) both hold, but
false-symmetry refusal drops from exactly 0 to 99.7%. Whoever sets τ
sets where on that trade the system sits; a per-realization statistic
cannot give exact-zero tails at a τ that also retains moderate-lag
gain, because both are controlled by the same jitter.

## Limits / next mechanism
Imposed lag (no closed-loop tracker; deferred in prereg to keep
attribution), gate judges the same realization it gates, raw-only
fallback, σ̂ assumes smooth profile. Measured mechanism for E3: the
binding constraint is per-realization statistic jitter (s tail),
not σ̂ bias and not mean separation (AUC 0.989). Pooling the
confidence statistic over a short window of realizations sharing an
axis shrinks that jitter without moving τ — testable under fresh
prereg/seeds, with latency + within-window stationarity as disclosed
costs. FAILs kept; exp-e E3/E9 and E2 E2-10 remain on record.
