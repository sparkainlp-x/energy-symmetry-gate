# Moving symmetry mirror + observer + noise — transfer to other repos
<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->

**11/12 preregistered on both seed sets, MM2 FAIL kept, tests 3/3, pushed to energy-symmetry-gate. Classical toy only** (1D Gaussian profiles, mirror averaging,
residual scores; no physics/optics/brain/medical/quantum claim, zero external
replication). Prereg frozen+hashed before code (`1d6b43ba…`, re-verified after).

## Answer
Yes — a mirror that moves with the signal upgrades the observer in every repo
archetype tested, **provided the truth is symmetric around the moving axis,
the tracker lag stays under ~4 sites, and the axis schedule stays secret
where it is used as a challenge.** Noise does not kill the benefit; a
plausible-but-wrong mirror is the dangerous case, not a totally wrong one.

## Measured (A/B replicate)
- **Epsilon drift (MM1):** centre drifts 24→32, sigma=0.3. MSE raw 0.0895,
  static mirror 0.1133 (worse than raw!), moving oracle 0.0461 (~0.52× raw).
  A static mirror on a drifting signal is a liability, not a neutral tool.
- **MM2 FAIL kept:** wrong-way mirror (axis 16) MSE 0.1006 *beat* static
  0.1133, and sham random axis 0.0920 ≈ raw. Near-miss calibration hurts
  most; total mismatch degrades toward raw/abstention because mirror partners
  fall out of range or onto near-zero field. The danger zone is lag 5–8
  sites, not infinity.
- **Asymmetric harm transfers (MM3):** odd truth component, moving mirror
  MSE 0.166 vs raw 0.090 (1.85×). Moving does not cure the epsilon law:
  symmetry class is a contract, not a discovery.
- **Tracker feasible (MM4):** centroid-estimated axis (mean |err| ~1.0 site)
  MSE 0.0522 — worse than oracle 0.0461, far better than static 0.1133.
  K3 not triggered: no oracle needed.
- **Seam trojan (MM5):** moving-axis AUC 1.000 vs static-axis 0.536/0.522
  (chance). When the honest centre moves, a static seam cannot tell honest
  drift from a trojan; the moving mirror restores the door. K2 not triggered.
- **Governance cost (MM6):** legit-asymmetric honest FPR = 1.000 at the
  symmetric-honest 95th-percentile threshold. The moving mirror quarantines
  every legitimately asymmetric community. Quarantine-only, never a gate —
  same law as the seam B-probe.
- **Rotating axis mimicry (MM7/MM8):** static-axis mimicry pass 1.000,
  secret rotating axis pass 0.000, leaked schedule pass 1.000. Rotation
  protects only while the schedule is secret; geometry never decides.
- **Null pumping (MM9/MM10/MM11):** read-only var exactly 0; single-reading
  write-back var 4.52e-4; mirror-pair average 2.28e-4 (ratio 0.50 — pair
  halves the pumping, does not stop it); pair + Planck gate q=0.10 var
  3.9e-7 (<0.002× ungated). Forged report diff exactly 0.0.
- **Noise sweep (MM12):** oracle moving MSE < raw at sigma 0.1/0.6/1.0,
  ratio ~0.51–0.52 throughout; static mirror worse than raw at sigma=0.1
  (0.063 vs 0.010, 6.3×) — at low noise, calibration error dominates and a
  stale mirror is pure damage.
- **Exploratory lag sweep:** MSE 0.046 (lag0) → 0.059 (2) → 0.085 (4) →
  0.113 (8); crosses raw near lag 4–5 sites (~0.7× profile width). Tracker
  budget: keep lag under ~half the profile width.

## Law
A moving mirror is a tracking contract: it pays ~2× observer accuracy and
restores seam detection while the axis follows the truth, and it charges
full price — erased asymmetric truth, quarantined legit asymmetry, pumped
null if written back ungated — when the contract is wrong. Whoever holds
the axis tracker/schedule holds the authority.

## Per-repo verdict
- epsilon-membrane-frame: ADD moving axis + estimated tracker; keep
  asymmetric-harm scope line. Biggest clean win.
- microtubule-seam-door-audit: ADD moving seam axis; quarantine-only,
  legit-asymmetry cost must be in the README.
- infinity/SETIE: ADD secret rotating axis as one challenge axis; leaked
  schedule = no protection, adaptive mimicry still the real test.
- noise-observatory/Planck: pair-average halves pumping; gate q~3.3 sigma
  still required for write-back. Read-only stays exactly 0.
- tau-balance / kuramoto: not tested here; ratio/phase mirrors are the
  next prereg candidates, no claim carried over.

Limits: Gaussian profiles, oracle axis in seam arm, centroid tracker only
in epsilon arm, HMAC toy key assumed, local seeds. Next falsifiable:
tracker lag vs drift-rate frontier, adaptive mimicry vs rotation rate,
seam AUC with estimated (not oracle) axis, external withheld-seed run.
