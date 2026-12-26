<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->
# Preregistration — Experiment N3: noise-assisted confidence for the
# E-family gate at K=2 (candidate b), vs matched deterministic tau

FROZEN BEFORE ANY N1/N2/N3 CODE WAS WRITTEN OR RUN. Classical toy
simulation ONLY. No claim about nature, quantum mechanics, brains,
optics, consciousness, or living systems. Zero external replication.
Bars never moved; FAILs kept. Candidate selection: see N1 prereg
(a=N1, c=N2, b=this, d=rejected with reason).

## Measured mechanism carried in (E3, 11/11 both sets)

E3 pooled confidence over K=8 blocks at tau=1.35: false-symmetry
acceptance exactly 0/4096 blocks, lag-2 retention 0.698 = ungated
ceiling, max gated/raw 1.005, price 8-frame latency. E3 exploratory
window sweep: K=4 asym 0/8192, retention 0.697; K=2 asym 1/16384 and
0/16384, retention 0.689/0.691, max 1.018/1.019; K=1 asym 67/69 per
32768. E2's measured diagnosis: statistic JITTER is the binding
constraint on exact refusal. Jean's candidate (b): can injected noise
shorten the window below 8 — specifically K=2 — while keeping exact
refusal and retention? Analytic rival, preregistered: (i) noise in
the FRAMES dilutes the asymmetry signal in s relative to sigma_hat
(r_asym falls toward 1) and taxes the estimate — false acceptance
should RISE; (ii) noise added to the STATISTIC, s'^2 = s^2+(c*sh*z)^2,
only raises r randomly — in expectation a tau reduction
(sqrt(1.35^2-c^2); c=0.5 gives tau_eff=1.254), plus jitter, which E2
identified as the enemy. The matched deterministic control tau=1.25
at K=2 must therefore dominate or equal statistic noise. Both the
weak claim (noise fixes K=2) and the strong claim (noise beats the
matched free move) are scored separately; split verdicts reported.

Design: IDENTICAL to E3 (N=64, Gaussian profile amp 1, w=6, centre
32, sigma=0.3 generation/scoring only, mirror-average estimator,
residual score s, sigma_hat from first differences, asymmetric-truth
odd component 1.2*u*exp(-u^2/2), axis=32-L+delta, L in 0..24,
delta in {-4,-2,0,2,4}, 125 cells, M=256 realizations/seed) except
arms and seeds. Block decisions at K=2 unless stated (16384 blocks
per set). Retention and max gated/raw use CLEAN raw/oracle
denominators for every arm, so frame-noise tax cannot hide inside its
own raw. Statistic-noise z: paired unit normal per realization,
reused across axes; dose c in {0.25, 0.50 (PRIMARY), 1.00} as
s' = sqrt(s^2 + (c*sigma_hat*z)^2) per realization, then E3 block
pooling at tau=1.35. Sham (wrong channel): same noise in the
DENOMINATOR, sh' = sqrt(sh^2 + (c*sh*z)^2) c=0.5, s clean — lowers r.
Frame noise: y' = y + 0.15*N(0,1) (eta=0.5 sigma) before gate,
estimate, and raw fallback. Matched control: K=2, tau=1.25, no noise.

Arms: k8_std [reference], k4_std [reference], k2_std, k2_stat025,
k2_stat05 (PRIMARY), k2_stat10, k2_matched (tau=1.25), k2_sham,
k2_frame05. Each also on the asymmetric-truth arm (acceptance count
over blocks, gated MSE).
Metrics per arm: max gated/clean-raw over 125 cells; retention
(raw-gated)/(raw-oracle) at L=0 and L=2, delta=0; asym acceptance
count/rate; acceptance at m=0 and mean 8<=|m|<=12 [exploratory].

Seed sets (fresh, disjoint from exp-e 47001.., E2 67001.., E3 77001..,
and N1/N2 ranges):
- Primary:    seeds 85001..85128 inclusive (128 seeds, M=256).
- Robustness: seeds 86001..86128 inclusive (128 seeds, M=256).
Identical protocol and bars on both sets; scored separately.

## Claims and numeric bars (frozen; per set independently)
N3-1  K=2 standard sanity: retention_L2_k2std >= 0.60 AND
      max_gated_over_raw_k2std <= 1.05.
N3-2  Statistic noise exact refusal at K=2: asym_accept_k2stat05 == 0
      (count over 16384 blocks; rate 0.000).
N3-3  Statistic noise retention: retention_L2_k2stat05 >= 0.65
      (E3's lag-2 bar, unmoved).
N3-4  Statistic noise no-harm: max_gated_over_raw_k2stat05 <= 1.05.
N3-5  Statistic noise DOMINATES matched tau (joint):
      retention_L2_stat05 >= retention_L2_matched AND
      asym_accept_stat05 <= asym_accept_matched AND
      max_stat05 <= max_matched. (Rival prediction: FAIL.)
N3-6  Matched tau free move works: asym_accept_matched == 0 AND
      retention_L2_matched >= 0.65.
N3-7  Harm, frame noise dilutes refusal: asym_accept_k2frame05 > 0.
N3-8  Harm, frame noise retention tax: retention_L2_k2frame05 <= 0.60.
N3-9  Sham wrong channel: asym_accept_k2sham > asym_accept_k2std.
N3-10 Dose trade monotone: asym_stat10 <= asym_stat05 <= asym_stat025
      AND retention_L2_stat10 <= retention_L2_stat05.
Score X/10 per set.

Kill criteria:
- K1: N3-5 passes BOTH sets -> rival wrong; statistic noise earns one
  iteration (N3b). If it fails both, noise-assisted confidence
  superiority is retired for this gate; tau/window are the free moves.
- K2: N3-2 fails BOTH sets -> even weak K=2 exact-refusal-by-noise
  retired; K=8 (or K=4 under its own prereg) stands.
- K3: N3-7/N3-8 are harm claims: if they fail (frame noise harmless),
  the dilution/tax law is wrong at eta=0.5 sigma and must be rescoped,
  not silently dropped.
Exploratory (no bars): k8/k4 references on fresh seeds, acceptance
profiles, L0 retention, asym gated MSE, per-lag tables.

## Limits
Classical toy only; stationary-within-window blocks as E3; imposed
lag; raw-only fallback. Exact-zero is over 16384 K=2 block decisions.
Zero external replication.
