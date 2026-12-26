<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->
# Results: Mirror Follow Wave — Observer Report to Calibrator

Classical toy only. "Mirror" = even/odd template pair; "calibrator"
switches on a tapered damping region only on a signed observer
report. No physics / optics / quantum / real-energy claim.
Preregistered in `prereg_mirror_follow.md` (frozen + hashed before
code, sha256 `005de91d...`, re-verified after; pilot disclosed
there). Seed sets A 25270000+j / B 25270100+j, n=32 each, direction
balanced. Zero external replication. Local only, nothing pushed.

## Score: 8/8 preregistered on both seed sets, tests 5/5

Answer: **yes — the mirror follows the wave, the observer report
tells the calibrator where to act, and the calibrator absorbs
~91.5% of the wave energy. A flipped (mirror-image) report sends
the calibrator to the wrong side and absorbs ~0.03%.**

- MF1 Centre accuracy: mirror RMSE 0.87/0.89 sites vs raw-centroid
  9.56/9.08 at sigma_obs=0.08 — ~11x better, bar was 3x.
- MF2 Direction: mirror-follow (slope over t=0..30) accuracy 1.000
  both sets. Snapshot-only classifier 0.635/0.594. Correction to
  the prereg identity note: a single snapshot is not pure chance
  here, because centre displacement from the known launch point
  itself carries direction information; without a known launch
  centre, snapshot direction is unidentifiable. Following over
  time removes the ambiguity either way.
- MF3 Mirror pair helps: even-template-only RMSE 1.70/1.71 vs
  pair 0.87/0.89 — the odd mirror partner halves the error
  (phase invariance), bar was 1.2x.
- MF4 Absorption: mirror-report energy ratio 0.0849/0.0850
  (oracle report 0.0847 — mirror is at oracle level);
  flipped-direction report 0.99973 both sets; no absorber 1.000.
- MF5 Authority + ledger: unauthorized (forged) report refused,
  state diff vs no-absorber exactly 0.0, ledger exactly 0.0.
  Authorized ledger closure max 4.0e-5 relative (bar 0.01):
  E_final + dissipated = E_decision. Absorbed energy is ledgered
  dissipation, not disappearance.
- MF6 Sham mirror (k_template=2.2): RMSE 147.4/147.6 sites —
  peak is essentially random over the lattice. Wrong mirror,
  no following at all.
- MF7 Noise scaling: RMSE sigma_obs 0.04 -> 0.50/0.50,
  0.08 -> 0.87/0.89, 0.16 -> 1.70/1.69; direction accuracy at
  0.16 still 1.000. Graceful, roughly linear in sigma.
- MF8 Mirror calibration matters: mismatched template k=1.2
  RMSE 155.2/141.6 — total loss of lock, not graceful
  degradation. The mirror must be calibrated to the wave it
  follows; a wrong-calibration mirror is worse than no mirror
  (raw centroid RMSE ~9).

Kill criteria K-MF1..K-MF3 not triggered.

## Honest surprises (exploratory, unscored)
- Raw-centroid report absorption ratio 0.061/0.062 — *better*
  than mirror/oracle 0.085 on this fixed-horizon metric. The raw
  centroid is biased toward the lattice centre, i.e. behind the
  packet, so its absorber sits closer and intercepts earlier;
  final-energy-at-T=110 rewards early interception, not accurate
  intercept prediction. Mirror wins estimation and direction by
  ~11x and matches oracle placement, but this closed-loop metric
  does not reward accuracy beyond "close enough, correct side".
  A sharper metric (fixed absorber budget, narrower width, or
  energy-vs-time area) is needed to price report accuracy.
- Sham/mismatch RMSE ~147 is the uniform-random-peak floor:
  template mismatch destroys lock completely rather than
  degrading it. Confidence (mean peak 5.37/5.32 matched) should
  gate the report — untested here, next prereg candidate.

## Limits
Packet deterministic apart from amplitude/centre jitter and
observer noise; seeds vary those only. Seed bases coincide with
the parallel noise-wave run (streams differ by draw order).
Observer read-only by construction. HMAC toy key assumed.
Absorber is a damping calibration, not a physical device.
README/REPORT/MANIFEST sections not merged (parallel Planck /
noise-wave / mirror-follow merges pending).

Run: `python3 mirror_follow.py` (~3.5 min) ·
`python3 -m unittest test_mirror_follow -v`

Next falsifiable: confidence-gated report (abstain when peak low,
esp. mismatched mirror); narrower absorber / fixed-budget metric
to price accuracy; delayed report with velocity extrapolation;
external withheld-seed run (still the bottleneck).
