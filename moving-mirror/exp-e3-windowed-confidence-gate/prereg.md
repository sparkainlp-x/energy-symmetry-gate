# Preregistration — Experiment E3: windowed-confidence gated mirror
<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->

Frozen BEFORE code (2026-12-26). Classical toy simulation ONLY. No claim about
nature, quantum mechanics, brains, optics, or living systems. Local only,
nothing pushed. Zero external replication. Exp-e and exp-e2 bars are not
moved and their FAILs stay kept; this is a NEW preregistration on FRESH
disjoint seeds, justified by exp-e2's measured mechanism (below).

## Measured mechanism carried in (exp-e2, 10/11 both sets)
Tau=1.35 with per-realization estimated sigma kept no-harm (max
1.030/1.031x raw over 125 cells) and lag-2 retention (0.659/0.656,
bar 0.65, ungated ceiling 0.700/0.698), AUC 0.989 — but false-symmetry
acceptance was 105/32768 and 89/32768, not the exact 0.000 exp-e had
at tau=1.20 sigma (E2-10 FAIL). Exploratory decomposition on the same
data: oracle-sigma tau=1.35 still accepted 16/12 asymmetric-truth
realizations and calibration-pooled sigma_hat accepted 20/17, while
both would have FAILED lag-2 retention (0.64). Conclusion measured,
not assumed: the binding constraint is jitter of the per-realization
confidence statistic s itself (a tail property), not sigma-estimator
bias (median sigma_hat/sigma = 0.999/1.001) and not mean separation
(AUC 0.989). No per-realization threshold can simultaneously sit high
enough to retain lag-2 gain and low enough for an exact-zero
asymmetry tail, because both are set by the same jitter.

## E3 mechanism: pool confidence over a window, do not move tau
A tracker does not judge one frame in isolation; it accumulates
evidence. E3 keeps tau_mult = 1.35 exactly (no retune) and changes
only the unit of decision: realizations are grouped in consecutive
blocks of K=8 sharing the proposed axis; the block confidence ratio
r_block = s_block / sigma_hat_block pools the residual score and the
first-difference sigma estimate over the block
(s_block^2 = mean over block of s^2, sigma_hat_block^2 = mean over
block of sigma_hat^2, since both are mean-square statistics). Accept
the whole block (mirror) iff r_block <= 1.35, else raw for the block.
Pooling shrinks statistic jitter ~sqrt(K) if frames are independent,
attacking the measured tail mechanism directly.
Disclosed costs, part of the claim's scope: (a) latency — a decision
uses 8 frames; (b) within-window stationarity — axis and truth are
held fixed over the block in this design; drift inside the window is
NOT tested here and would inflate s_block (abstention, the safe
direction, but unmeasured); (c) exact-zero is now over 4096 block
decisions per set, not 32768 realization decisions — the acceptance
RATE bar (0.000) is retained, the decision count is smaller and is
reported alongside. A closed-loop endogenous-lag tracker remains a
separate future prereg; E3 isolates windowed confidence, as exp-e2
isolated tau + estimated sigma.

## Design (paired arms, identical to exp-e2 except block gate + seeds)
- N=64, Gaussian profile amp 1, w=6, centre 32, noise sigma=0.3
  (generation + E3-11 scoring only; never inside the gate).
  Mirror-average estimator and residual score s as exp-e/e2.
  sigma_hat(y) = RMS(first differences)/sqrt(2), per realization,
  no truth/centre/axis/oracle sigma.
- Asymmetric-truth arm: odd component 1.2*u*exp(-u^2/2), u=(i-32)/6,
  axis 32, block gate as above.
- Axis = 32 - L + delta, L in {0,...,24}, delta in {-4,-2,0,+2,+4}
  (125 cells). Misalignment m = L - delta.
- Arms: raw, static (axis 24), ungated, block-gated (primary, K=8),
  oracle (axis 32).
- Seeds: FRESH disjoint A = 77001..77128, B = 78001..78128 (disjoint
  from exp-e 47001/48001 and exp-e2 67001/68001 ranges), M=256
  realizations/seed = 32 blocks of 8 per seed, 32768 realizations /
  4096 blocks per set. Bars must hold on BOTH sets.
- Metric: MSE vs truth pooled over realizations and sites (block
  decision applied to each realization in the block). Acceptance rate
  = fraction of BLOCKS accepted. AUC: r_block separating
  6 <= |m| <= 12 from |m| <= 2, pooled over blocks and cells.

## Hypotheses (numeric bars, BOTH sets; same bars as exp-e2, unmoved)
E3-1  Danger replicates: delta=0, ungated > 1.05*raw at L in {6,7,8}.
E3-2  No-harm: block-gated MSE <= 1.05*raw in EVERY one of 125 cells.
E3-3  Retention (raw-gated)/(raw-oracle) >= 0.80 at L=0 AND >= 0.65
      at L=2 (delta=0).
E3-4  AUC(r_block; 6<=|m|<=12 vs |m|<=2) >= 0.90.
E3-5  Block acceptance at m=0 >= 0.85; mean over 8<=|m|<=12 <= 0.20.
E3-6  Danger rescue: mean gated L6-8 < 0.90 * mean ungated L6-8.
E3-7  Static > 1.10*raw.   E3-8  Oracle < 0.65*raw.
E3-9  Peak: argmax ungated (delta=0, L0..24) in [5,23], peak
      >= 1.10*ungated_L24, ungated_L24 <= 1.10*raw.
E3-10 False symmetry refused: asymmetric-truth block acceptance count
      exactly 0 (rate 0.000) each set, gated < ungated,
      gated <= 1.10*raw.
E3-11 Block sigma estimator sane: median sigma_hat_block/0.3 in
      [0.97,1.04], IQR/median <= 0.20 (pooled blocks; evaluation only).

## Kill / scope criteria
K1  E3-2 fails -> windowed gate at tau=1.35 is not safe; do not ship.
K2  E3-10 acceptance > 0 -> window pooling K=8 does not restore
    exact-zero refusal; the tail mechanism claim is wrong or K too
    small, and no larger-K rescue may be claimed from this data
    (exploratory K sweep is labelled, fresh prereg required).
K3  E3-3 fails -> pooling buys refusal by abstention; retention
    ceiling argument fails.
Scope: a pass claims ONLY stationary-within-window block gating at
K=8, tau=1.35, this geometry. It does not claim closed-loop tracking,
within-window drift robustness, or single-frame exact-zero.

## Exploratory (labelled, NO bars, same data)
- Window sweep K in {1,2,4,16} (K=1 replicates exp-e2's per-realization
  gate on fresh seeds): max gated/raw, retention L0/L2, asym acceptance
  count/rate, acceptance m=0 and 8<=|m|<=12. This traces the
  jitter-vs-window trade; it cannot rescue a K=8 FAIL.
- Acceptance / gated-over-raw / ungated-over-raw by lag at delta=0;
  block sigma_hat distribution.

## Limits
Imposed lag, fixed centre, stationary blocks, raw-only fallback,
smooth-profile sigma estimator, latency 8 frames. FAILs kept.
Bounded compute as exp-e2.
