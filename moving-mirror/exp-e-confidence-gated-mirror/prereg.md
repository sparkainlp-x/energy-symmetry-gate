# Preregistration — Experiment E: confidence-gated moving mirror
<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->

Frozen BEFORE code (2026-12-26). Classical toy simulation ONLY. No claim about
nature, quantum mechanics, brains, optics, or living systems. Local only,
nothing pushed. Zero external replication.

## Question
Only trust a moving symmetry mirror when calibration confidence is high.
Does a confidence gate (abstain / fall back to raw when confidence is low)
remove the known danger-lag harm of an ungated moving mirror, while keeping
most of the oracle gain when calibration is good?

## Prior measured context (carried in, not re-derived here)
- Mirror-follow 8/8, centre RMSE 0.87 vs raw 9.56; signed report absorbs
  ~91.5%; wrong-calibration mirror loses lock worse than no mirror.
- Moving mirror 11/12, MM2 FAIL kept: epsilon drift MSE raw 0.0895 /
  static 0.1133 / moving oracle 0.0461; danger lag ~5-8 sites; near-miss
  calibration hurts most (wrong-way axis 16 beat static; sham ~ raw).
- Planck gate law: a gate buys abstention, a threshold is not authority,
  q ~ 0.1 protective in that toy.
Mechanism reused faithfully from `~/workspace/energy-symmetry-gate/
moving_mirror.py`: N=64 sites, symmetric Gaussian profile amp 1, width w=6,
centre 32, observer noise sigma=0.3, mirror-average estimator (each site
averaged with its mirror partner about the proposed axis; sites whose mirror
falls out of range are left unchanged), mirror residual score
s = RMS(y - mirror(y)) / sqrt(2) about the proposed axis.

## Design (paired: every arm sees the same noisy realization)
- Truth: profile(centre=32) as above. Asymmetric-truth arm adds the prior
  odd component 1.2 * u * exp(-u^2/2), u=(i-32)/6.
- Proposed mirror axis = 32 - L + delta, sweeping tracker lag
  L in {0,1,...,12} and calibration offset delta in {-4,-2,0,+2,+4}
  (65 cells). Effective misalignment m = L - delta.
- Confidence estimator: residual score s about the proposed axis (above).
  Under a correct axis s concentrates near sigma; misalignment and odd
  truth inflate s. Gate: trust the mirror iff s <= tau, tau = 1.20*sigma
  = 0.36, fixed here from sigma alone (no tuning on these seeds; sigma
  assumed known — disclosed limit).
- Arms per cell: raw (y itself), static mirror (axis 24), ungated moving
  mirror (proposed axis), confidence-gated mirror (mirror if s <= tau,
  else fall back to raw — raw, not static, because static is already
  measured worse than raw on drift), oracle mirror (axis 32).
- Seeds: fresh disjoint sets A = 47001..47128, B = 48001..48128
  (128 seeds each), M=256 realizations per seed, pooled per set
  (32768 realizations per set). Bars must hold on BOTH sets.
- Metric: MSE vs truth, pooled over realizations and sites.
  Acceptance rate = fraction of realizations with s <= tau.
  Confidence AUC: score s separating bad calibration (|m| >= 6) from
  good calibration (|m| <= 2), pooled per realization over cells.

## Hypotheses (numeric bars, both seed sets)
E1  Danger replicates: at delta=0, ungated MSE > 1.05 * raw MSE at each
    lag L in {6,7,8}.
E2  No-harm: gated MSE <= 1.05 * raw MSE in EVERY one of the 65 cells
    (max cell ratio gated/raw <= 1.05).
E3  Gain retained: at L=0, delta=0, gated retains >= 80% of oracle gain,
    (raw - gated)/(raw - oracle) >= 0.80; and at L=2, delta=0 retention
    >= 0.65.
E4  Confidence separates: AUC(s; |m|>=6 vs |m|<=2) >= 0.90.
E5  Abstention behaves: acceptance rate at m=0 >= 0.85, and mean
    acceptance over cells with |m| >= 8 <= 0.20.
E6  Gate rescues danger zone: at delta=0, mean gated MSE over L in
    {6,7,8} < 0.90 * mean ungated MSE over the same lags.
E7  Static liability replicates: static MSE > 1.10 * raw MSE.
E8  Oracle benefit replicates: oracle MSE < 0.65 * raw MSE.
E9  Near-miss hurts most: at delta=0, ungated MSE at L=8 > ungated MSE
    at L=12 (danger zone peaks, then degrades toward raw).
E10 Asymmetric truth: gated MSE < ungated MSE AND gated MSE
    <= 1.10 * raw MSE (gate abstains where the symmetry contract is false;
    axis 32, the true centre — calibration is right, symmetry is not).

## Kill / scope criteria
K1  E2 fails -> confidence gating as specified does NOT make the moving
    mirror safe; do not ship gated mirror on this estimator/tau.
K2  E4 fails -> residual score is not a usable calibration-confidence
    signal at sigma=0.3; a different estimator is required.
K3  E3 fails -> gate buys safety by giving up the gain; abstention cost
    too high at this tau.

## Exploratory (labelled, no bars, same data)
- Tau sweep tau/sigma in {1.05, 1.10, 1.20, 1.35, 1.50} at delta=0,
  L=0..12: gated MSE and acceptance per tau (threshold sensitivity;
  a threshold is not authority).
- Full 65-cell table of ratios and acceptance; acceptance vs |m|.

## Limits
1D Gaussian profile, known sigma, single fixed centre with imposed lag/
offset (no closed-loop tracker dynamics), gate uses the same realization
it judges (selection effects are part of what is measured), fallback is
raw only. FAILs kept unedited.
