# Experiment E3 — windowed-confidence gated mirror
<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->

**11/11 preregistered on both seed sets, tests 8/8, local only, nothing
pushed. Classical toy only** (1D Gaussian profile, mirror averaging,
block-pooled residual-ratio gate; no nature/quantum/brain claim, zero
external replication). Prereg frozen+hashed before code (`f67bb2df…`,
re-verified before the run). Fresh seeds A 77001–77128, B 78001–78128
(disjoint from exp-e and exp-e2), M=256/seed, 32768 realizations /
4096 blocks of K=8 per set, paired arms, 125 lag×offset cells
(L=0..24, δ∈{−4,−2,0,+2,+4}). Gate: accept a whole block iff pooled
r_block = s_block/σ̂_block ≤ 1.35 — τ unmoved from exp-e2, σ̂ from
first differences, no truth/axis/oracle σ in the gate.

## Answer
Pooling confidence over an 8-frame window restores everything the
per-realization gate traded away, at the disclosed costs of 8-frame
latency and within-window stationarity. False-symmetry acceptance is
exactly 0/4096 blocks on both sets (rate 0.000; exp-e2 per-realization
was 105/32768 and 89/32768), lag-2 retention rises to the ungated
ceiling itself (0.698/0.699 vs ceiling 0.698/0.699, bar 0.65), and
no-harm margin widens (max gated/raw 1.005/1.005 over 125 cells, bar
1.05; exp-e2 was 1.030/1.031). This confirms exp-e2's measured
mechanism: the binding constraint was jitter of the per-realization
confidence statistic, and shrinking that jitter ~√K — without moving
τ — removes the tail that broke exact-zero refusal. Scope is exactly
what was preregistered: stationary-within-window block gating at K=8.
It does not claim single-frame exact-zero, within-window drift
robustness, or closed-loop tracking.

## Measured (A/B replicate)
- Baselines: raw 0.0899/0.0901, static 1.260/1.258× raw (E3-7 ✓),
  oracle 0.515/0.516× raw (E3-8 ✓). Danger replicates (E3-1 ✓):
  ungated/raw δ=0 = 1.159/1.158 (L6), 1.220/1.219 (L7), 1.260/1.258 (L8).
- No-harm (E3-2 ✓): max gated/raw = 1.0050/1.0050, worst misalignment
  m=5 (ungated 1.069/1.066, block acceptance 0.071/0.070). Through the
  danger band gated ≈ raw exactly (L7–L15 gated/raw 1.000–1.002):
  the block gate simply abstains there (acceptance 0.000 at L7–L15, δ=0).
- Retention (E3-3 ✓): L0 1.000/1.000 (acceptance 1.000), L2
  0.698/0.699 = ungated ceiling (acceptance 1.000 at L2, δ=0 — pooling
  removes the ~5% abstention exp-e2 still paid at lag 2).
- Confidence (E3-4 ✓): AUC(r_block; 6≤|m|≤12 vs |m|≤2) = 1.000
  (≥0.99995) both sets. Acceptance (E3-5 ✓): 1.000 at m=0,
  0.000 mean at 8≤|m|≤12.
- Danger rescue (E3-6 ✓): mean gated L6–8 = 0.825/0.826 × ungated.
- Peak (E3-9 ✓): argmax ungated L=13, 1.347/1.345× raw; L24 ungated
  0.875× raw. Same bounded danger band as exp-e2; acceptance rebounds
  at extreme lag (L24: 1.000) where the mirror is mostly identity +
  tail averaging and ungated beats raw — trusting it is harmless here,
  gated/raw at L24 = 0.875.
- False symmetry (E3-10 ✓): asym acceptance 0/4096 blocks both sets,
  gated = raw exactly (0.0900/0.0899), ungated 0.1660 (1.85× raw).
  Decision-count caveat as preregistered: 4096 block decisions, not
  32768 realization decisions; the 0.000 rate bar is met, the evidence
  count is the block count.
- Block σ̂ (E3-11 ✓): median σ̂_block/σ = 1.008/1.008 (mean-square
  pooling surfaces the ~+0.8% gradient bias), IQR/median 0.050/0.050
  (vs 0.145 per-realization in exp-e2), p5–p95 0.95–1.07.

## Exploratory (labelled, no bars, same data)
Window sweep: K=1 (exp-e2 gate on fresh seeds) max 1.031/1.031,
retention L2 0.656/0.658, asym acceptance 67/69 per 32768 — exp-e2
replicates. K=2: max 1.018/1.019, retention 0.689/0.691, asym 1/16384
and 0/16384. K=4: max 1.011/1.011, retention 0.697/0.698, asym
0/8192 both. K=16: max 1.001/1.002, retention = ceiling, asym 0/2048.
The trade is monotone in K on every axis; K=8 was preregistered, not
selected from this sweep, and K=4's exploratory zero cannot be claimed
without its own prereg. Latency is the price: each doubling of K
halves statistic jitter variance and doubles decision delay.

## Law (toy scope)
A confidence gate's exactness is set by statistic jitter, not by mean
separation: AUC was already 0.989 per-frame in exp-e2, yet exact-zero
refusal failed on the tail. Pooling evidence over a window — the way a
tracker actually accumulates confidence — converts the gate from
"99.7% refusal, 0.66 retention, 1.03× worst-case" to "exact refusal
over block decisions, ceiling retention, 1.005× worst-case", paid for
in latency and a stationarity assumption. τ sets the trade; window
length sets how sharp the trade can be.

## Ceiling / limits / next
This design is at its ceiling: retention equals the ungated ceiling,
danger-zone gated equals raw, asym refusal is exact over blocks.
Remaining unmeasured scope, in order: (1) within-window drift —
centre/axis moving inside the 8-frame block (expected abstention,
unmeasured); (2) closed-loop endogenous-lag tracker using block
confidence to update the axis; (3) external replication with withheld
seeds by someone else — still zero, still the bottleneck. Imposed
lag, fixed centre, raw-only fallback, smooth-profile σ̂. Exp-e E3/E9
FAILs and exp-e2 E2-10 FAIL remain on record, unedited.
