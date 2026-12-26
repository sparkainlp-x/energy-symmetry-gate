# Experiment E — confidence-gated moving mirror
<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->

**8/10 preregistered on both seed sets, E3 + E9 FAILs kept, tests 5/5,
local only, nothing pushed. Classical toy only** (1D Gaussian profile,
mirror averaging, residual-score gate; no nature/quantum/brain claim, zero
external replication). Prereg frozen+hashed before code
(`374a88dc…`, re-verified after the run). Seeds A 47001–47128,
B 48001–48128, M=256/seed, 32768 realizations/set, paired arms.
Gate: trust mirror iff residual score s = RMS(y−mirror(y))/√2 ≤ τ=0.36
(=1.20σ, σ=0.3 known), else fall back to raw. Axis = 32 − L + δ,
L=0..12, δ∈{−4,−2,0,+2,+4}, 65 cells.

## Answer
The gate does the safety job it was preregistered for and charges for it
in the moderate-lag zone. Ungated mirror in the danger lag (L=6–8, δ=0)
runs 1.16–1.26× raw MSE; gated never exceeds 1.011× raw in any of the
65 cells on either set, and at perfect calibration it keeps ~93% of the
oracle gain. But at L=2 — where the ungated mirror is still clearly good
(0.66× raw) — the gate abstains on ~26% of realizations and retention of
oracle gain drops to ~45%, below the preregistered 65% bar (**E3 FAIL**).
And the danger does not peak inside the sweep: ungated MSE keeps rising
to L=12 (1.34× raw), so the near-miss-peak prediction is not replicated
in L=0..12 (**E9 FAIL**).

## Measured (A/B replicate)
- Baselines: raw MSE 0.0900/0.0899, static (axis 24) 0.1133/0.1132
  (1.26× raw, E7 ✓), oracle 0.0464/0.0464 (0.52× raw, E8 ✓) — prior
  moving-mirror numbers replicate.
- Danger replicates (E1 ✓): ungated/raw at δ=0 = 1.158/1.159 (L6),
  1.219/1.220 (L7), 1.260/1.260 (L8); crosses raw between L4 (0.948)
  and L5 (1.069).
- No-harm (E2 ✓): max gated/raw over all 65 cells = 1.011 (A, worst
  L1 δ−4) / 1.010 (B, worst L12 δ−4), bar 1.05. Note gated is still
  slightly *above* raw (≈1.003–1.011) in the danger zone: the rare
  accepted realizations are ones where noise cancels the asymmetry
  signal, and the mirror is still mildly harmful on exactly those —
  selection effect, measured, small.
- Gate rescues danger (E6 ✓): mean MSE L6–8 gated 0.0904/0.0903 vs
  ungated 0.1091/0.1090 (0.83×).
- Confidence separates (E4 ✓): AUC of s, |m|≥6 vs |m|≤2 = 0.991/0.991.
  Acceptance (E5 ✓): 0.955/0.954 at m=0; 0.009/0.009 mean at |m|≥8.
  Acceptance by lag (δ=0): L0 0.95, L2 0.74, L3 0.42, L4 0.18,
  L6 0.03, L8 0.01.
- **E3 FAIL kept:** retention at L0 = 0.928/0.926 (bar 0.80 ✓) but at
  L2 = 0.449/0.446 (bar 0.65 ✗). Gated MSE at L2 0.0704 vs ungated
  0.0595 vs oracle 0.0464. Kill criterion K3 is triggered in scoped
  form: at τ=1.20σ the abstention cost is too high in the moderate-lag
  zone, even though it is fine at perfect calibration. K1/K2 not
  triggered (no-harm and AUC both pass with margin).
- **E9 FAIL kept:** ungated MSE at L8 0.1133/0.1132 < L12 0.1205/0.1204.
  No peak within L=0..12; the earlier near-miss observation (wrong-way
  axis 16, i.e. misalignment 16; sham ≈ raw) is not contradicted, but
  the peak, if any, lies beyond lag 12 in this geometry. Danger zone
  here is "lag ≥5, still worsening at 12", not a bounded 5–8 band.
- Asymmetric truth (E10 ✓): axis correct (32), symmetry false. Ungated
  0.1660 (1.85× raw 0.0899); acceptance exactly 0.000 on both sets, so
  gated = raw exactly. The residual gate abstains on every realization
  where the symmetry contract itself is false — calibration confidence
  and symmetry-class confidence are the same signal here.

## Exploratory (labelled, no bars, same data — not a retune)
Tau sweep at δ=0 (gated MSE / acceptance):
- L0: τ=1.05σ → 0.0631/0.71; 1.20σ → 0.0495/0.95; 1.35σ → 0.0466/1.00;
  1.50σ → 0.0464/1.00.
- L4: 1.20σ → 0.0905/0.18; 1.35σ → 0.0901/0.51; 1.50σ → 0.0879/0.83.
- L8: 1.20σ → 0.0903/0.01; 1.35σ → 0.0921/0.07 (1.024× raw);
  1.50σ → 0.0975/0.27 (1.083× raw — would break the no-harm bar).
Reading: τ=1.35σ looks like it might keep the no-harm property while
recovering moderate-lag retention, and τ=1.50σ breaks safety. That is a
hypothesis for a fresh prereg on fresh seeds, not a result here.
A threshold buys abstention; it is not authority — the τ choice *is*
the safety/retention trade, and it must be set before seeing the sweep
it will be judged on.

## Law (toy scope)
A residual-confidence gate converts a moving mirror from "excellent when
calibrated, harmful when not" into "never much worse than raw anywhere
in the lag/offset grid, near-oracle when calibrated" — at the price of
abstaining through part of the zone where the mirror would still have
helped. Whoever sets τ sets where on that trade the system sits.

## Limits
Known σ, single fixed centre with imposed lag/offset (no closed-loop
tracker), gate judges the same realization it gates (selection effect
measured above), raw-only fallback, Gaussian profile w=6. Next
falsifiable: τ=1.35σ prereg on fresh seeds; estimated-σ gate;
closed-loop tracker where lag is endogenous; peak location beyond L=12.
