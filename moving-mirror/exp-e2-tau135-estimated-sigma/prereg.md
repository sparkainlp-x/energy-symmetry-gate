# Preregistration — Experiment E2: tau=1.35 estimated-sigma confidence-gated mirror
<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->

Frozen BEFORE code (2026-12-26). Classical toy simulation ONLY. No claim about
nature, quantum mechanics, brains, optics, or living systems. Local only,
nothing pushed. Zero external replication. Old exp-e bars are not moved and
its FAILs stay kept; this is a NEW preregistration on FRESH disjoint seeds.

## Question
Exp-e (tau=1.20*sigma, oracle sigma known) scored 8/10 on both sets:
gated max 1.011x raw over 65 cells, confidence AUC 0.991, false-symmetry
acceptance exactly 0.000, but lag-2 retention 0.449 < 0.65 bar (E3 FAIL)
and no near-miss peak within lag 0..12, ungated MSE still rising at lag 12
(1.34x raw, E9 FAIL). Exp-e exploratory tau sweep (same data, labelled,
not a result) suggested tau=1.35*sigma might recover moderate-lag
retention while keeping no-harm, and tau=1.50*sigma breaks safety
(1.083x raw at lag 8). E2 tests that hypothesis under two harder
conditions at once: (a) tau = 1.35 * sigma_hat where sigma is ESTIMATED
from the judged realization itself (no oracle sigma in the gate), and
(b) the lag range is extended to 24 so the near-miss peak claim is
tested where a peak can actually exist, over a larger 125-cell grid.

Honest ceiling, stated before running: in exp-e the UNGATED mirror at
lag 2 retained only ~0.70 of oracle gain ((0.0900-0.0595)/(0.0900-0.0464)).
The retention bar 0.65 is therefore ~93% of the hard-gate ceiling at
lag 2 — any abstention at lag 2 spends from a 0.05 margin. A FAIL here
is a plausible, informative outcome, not a defect to be tuned away.
Per-realization sigma estimation from 64 sites also has an irreducible
jitter floor (~9-11% relative std for any estimator using one
realization), so the effective threshold tau/sigma jitters per
realization; that cost is part of what is measured.

## Mechanism (reused faithfully from exp-e / energy-symmetry-gate)
N=64 sites, symmetric Gaussian profile amp 1, width w=6, centre 32,
observer noise sigma=0.3 (true value used ONLY to generate data and to
score the sigma estimator in E11; never inside the gate). Mirror-average
estimator: each site averaged with its mirror partner about the proposed
axis; sites whose mirror falls out of range are left unchanged. Mirror
residual score s = RMS(y - mirror(y)) / sqrt(2) about the proposed axis.

## Estimated sigma (no ground-truth leak)
sigma_hat(y) = RMS(first differences of y) / sqrt(2), computed per
realization from the judged realization y alone. It uses no truth, no
centre, no axis, and no true sigma. Rationale fixed a priori: first
differences suppress a smooth profile (gradient energy is small next to
2*sigma^2) while noise differences have variance 2*sigma^2. Known
disclosed bias: profile gradient inflates sigma_hat slightly (expected
order +1%); E11 measures it. Gate: trust the mirror iff
s <= 1.35 * sigma_hat(y), else fall back to raw. Equivalently the
confidence ratio r = s / sigma_hat(y) <= 1.35.

## Design (paired: every arm sees the same noisy realization)
- Truth: profile(centre=32). Asymmetric-truth arm adds the prior odd
  component 1.2 * u * exp(-u^2/2), u=(i-32)/6, axis 32 (calibration
  right, symmetry contract false).
- Proposed axis = 32 - L + delta, lag L in {0,1,...,24}, calibration
  offset delta in {-4,-2,0,+2,+4} (125 cells, vs 65 in exp-e).
  Effective misalignment m = L - delta.
- Arms per cell: raw, static mirror (axis 24), ungated moving mirror
  (proposed axis), confidence-gated mirror (primary, estimated sigma),
  oracle mirror (axis 32).
- Seeds: FRESH disjoint sets A = 67001..67128, B = 68001..68128
  (128 seeds each; disjoint from exp-e 47001..47128 / 48001..48128 and
  from exp-a/b/d seed ranges), M=256 realizations per seed, pooled per
  set (32768 realizations per set). Bars must hold on BOTH sets.
- Metric: MSE vs truth pooled over realizations and sites. Acceptance
  rate = fraction with r <= 1.35. Confidence AUC: ratio r separating
  bad calibration (6 <= |m| <= 12) from good (|m| <= 2), pooled per
  realization over cells. (Bad band capped at |m|<=12 so the extended
  grid cannot dilute AUC/abstention bars with trivially-huge lags;
  this is at least as demanding as exp-e in spirit.)

## Endogenous-lag tracker: deliberately NOT in E2
Changing tau, the sigma estimator, and adding closed-loop tracker
dynamics in one experiment would destroy attribution: a FAIL could not
be assigned to threshold, estimator jitter, or tracker lag. E2 isolates
tau + estimated sigma. A closed-loop tracker (lag endogenous) is the
candidate E3 only if E2's measured mechanism justifies it, under its
own fresh preregistration and seeds.

## Hypotheses (numeric bars, BOTH seed sets; at least as demanding as exp-e)
E2-1  Danger replicates: at delta=0, ungated MSE > 1.05 * raw MSE at
      each lag L in {6,7,8}.
E2-2  No-harm: gated MSE <= 1.05 * raw MSE in EVERY one of the 125
      lag x offset cells (max cell ratio gated/raw <= 1.05).
E2-3  Gain retained: retention (raw-gated)/(raw-oracle) >= 0.80 at
      L=0, delta=0 AND >= 0.65 at L=2, delta=0.
E2-4  Confidence separates: AUC(r; 6<=|m|<=12 vs |m|<=2) >= 0.90.
E2-5  Abstention behaves: acceptance at m=0 >= 0.85, and mean
      acceptance over cells with 8 <= |m| <= 12 <= 0.20.
E2-6  Gate rescues danger zone: at delta=0, mean gated MSE over
      L in {6,7,8} < 0.90 * mean ungated MSE over the same lags.
E2-7  Static liability replicates: static MSE > 1.10 * raw MSE.
E2-8  Oracle benefit replicates: oracle MSE < 0.65 * raw MSE.
E2-9  Near-miss peak exists in extended range: at delta=0, argmax of
      ungated MSE over L=0..24 lies in [5,23], peak ungated MSE
      >= 1.10 * ungated MSE at L=24, AND ungated MSE at L=24
      <= 1.10 * raw MSE (danger is a bounded band, returning toward
      raw at extreme lag). Disclosed geometry: at extreme lag the
      mirror pairs fewer sites (support shrinkage), so part of the
      return-to-raw is mechanical; the peak LOCATION and height are
      the measured content, not a psychological near-miss claim.
E2-10 False symmetry refused: asymmetric truth, axis 32: acceptance
      count exactly 0 (rate 0.000) on each set, gated MSE < ungated
      MSE, and gated MSE <= 1.10 * raw MSE.
E2-11 Sigma estimator sane (scored against true sigma=0.3 for
      evaluation only; the gate never sees it): median sigma_hat/0.3
      in [0.97, 1.04] and IQR(sigma_hat)/median(sigma_hat) <= 0.20,
      pooled over judged realizations.

## Kill / scope criteria
K1  E2-2 fails -> tau=1.35 with per-realization estimated sigma does
    NOT make the moving mirror safe; do not ship this gate.
K2  E2-3 fails while E2-2 passes -> safety is bought by abstention at
    this tau/estimator; the hard gate's retention ceiling at lag 2
    (~0.70 ungated) leaves too little margin. A soft/blended gate or a
    lower-jitter sigma estimate would need its own fresh prereg.
K3  E2-10 acceptance > 0 -> the estimated-sigma gate no longer refuses
    a false symmetry contract exactly; that exp-e property is lost at
    tau=1.35 and must be reported as such.
K4  E2-4 fails -> ratio r is not a usable confidence signal with
    estimated sigma at this noise level.

## Exploratory (labelled, NO bars, same data — mechanism decomposition)
- Oracle-sigma arm at tau=1.35*0.3 (isolates estimated-sigma cost).
- Calibration-pooled estimated-sigma arm: sigma_hat pooled from 16
  disjoint calibration realizations per seed (same profile+noise
  generation, no truth used in the estimate), tau=1.35*sigma_hat_cal
  applied to judged realizations (isolates per-realization jitter).
  For both: max gated/raw over 125 cells, retention L0/L2, acceptance
  at m=0 and 8<=|m|<=12, asymmetric-truth acceptance.
- Acceptance and gated/raw by lag at delta=0; ungated/raw by lag
  delta=0 over L=0..24 (peak shape); sigma_hat distribution summary.
Exploratory arms cannot rescue a preregistered FAIL; they only inform
whether an E3 mechanism is justified, on fresh seeds.

## Limits
1D Gaussian profile w=6, single fixed centre with imposed lag/offset
(no closed-loop tracker), gate judges the same realization it gates
(selection effects measured, as in exp-e), raw-only fallback, sigma
estimator assumes a smooth profile (gradient bias disclosed, E11).
FAILs kept unedited. Bounded compute: 2 sets x 32768 realizations x
125 cells, paired.
