<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->

# Cascade inside a wave + symmetry flash + traceable holographic recording

Sparky flips one switch, the wave itself flips the next ones, a mirror flash
keeps the symmetric part, and every recording carries a seal anyone can check.

Classical toy only (1D lattice wave, parity projection, Fourier
phase-shifting hologram analog). No physics, optics-hardware, real-energy,
consciousness, or brain claim. Zero external replication.
Preregistration frozen before code (`prereg_cascade_flash.md`, sha256 `4f1f0a5e…`,
re-verified after). Tests 5/5. Runtime ~20 s.

## Score: A 6/8, B 5/8 — FAILs kept, bars not moved

### Cascade inside the wave
- **CF1 FAIL (both sets):** probe peak ratio **1.12** vs frozen bar >1.5.
  The cascade fired ~440 of 512 sites (packet spread + reflections eventually
  cross theta=0.35 almost everywhere) but each boost at |u|≈0.35 is small.
  Ledger closure passed inside CF1: max relative residual **0.0025** < 0.02 —
  every unit of cascade energy is accounted; the switch pays, as before.
- **CF2 PASS:** subthreshold (theta=2.0) triggers 0, state diff exactly 0.0.
- **CF3 PASS:** downstream probe-energy gain per ledgered injected energy:
  cascade **22.6** vs sham random-site/same-count **2.0** (~11x). Place and
  timing matter — a cascade is not just paid injection (K-CF2 not triggered).
- Exploratory (not scored): raising theta to 0.6 (boost 0.25) gives peak
  ratio **1.88**, ledger 1.85; theta=0.8/boost 0.5 → **2.99**, ledger 7.16;
  theta=0.6/boost 1.0 → **4.45**, ledger 20.9. Cascade amplification is real
  but bought: peak grows with ledgered work, and trigger count saturates the
  lattice — a spatially/temporally windowed cascade region is the next design.

### Symmetry flash
- **CF4 PASS on A, FAIL on B:** static flash removes odd energy >0.99 and
  preserves even >0.99 (identity, disclosed). Dynamic single flash odd ratio
  0.0 = continuous projection (parity is conserved by linear dynamics — one
  flash is enough). B failed on the sham arm: snapshot even-energy ratio 18.3
  vs bar <0.9. Diagnosis: the dynamic metric used snapshot potential energy
  only; kinetic↔potential conversion makes snapshot ratios meaningless.
  Metric flaw in the preregistration, kept unedited; correct metric is total
  parity energy (u and v together).
- **CF5 FAIL (both sets):** symmetric-truth MSE ratio **0.497/0.501** (theory
  0.5, inside bar) but odd-truth harm ratio **1.38** vs bar >2 at sigma=0.3.
  Exploratory: harm ratio is noise-dependent — sigma=0.1 → **8.5**,
  sigma=0.03 → **89**. At high noise the flash's odd-erasure is masked by the
  noise it removes; at low noise it destroys odd truth almost completely.
  Scope law stands, bar was set at the wrong sigma.

### Traceable holographic recording
- **CF6 PASS:** 4-phase reconstruction correlation **1.000** clean,
  **0.9999** at sigma=0.02, **0.997** at sigma=0.1; single-frame **0.37**.
  Phase diversity is what makes the recording readable — one frame alone is
  mostly autocorrelation fog.
- **CF7 PASS:** hash-chain + HMAC seal: authorized verifies 100/100;
  tamper-one-byte, forged key, and replayed nonce each detected/refused
  100/100. K-CF3 not triggered.
- **CF8 PASS:** unauthorized flash/record write diff exactly 0.0; read-only
  observer diff exactly 0.0; leaky write-back diff >0.01. Threshold/seal is
  not authority — the key is.

## Law
A cascade is a chain of small paid switches the wave throws itself: efficient
per unit (11x sham) only when each element fires in place and in phase, and
peak amplification is bought with ledgered work. A symmetry flash is a
one-shot parity contract: it keeps exactly the even part forever (dynamics
conserve parity) and erases the odd part — help or harm depends on the truth's
symmetry class and the noise level. A holographic recording is traceable when
phase diversity makes it reconstructable and a hash chain + key seal makes
every copy checkable; tamper, forgery, and replay all break the seal.

## Next falsifiable
1. Windowed cascade (region + time gate, theta=0.6) under new preregistration:
   peak ratio vs ledger Pareto, trigger saturation control.
2. Flash harm frontier: odd-truth MSE ratio vs sigma curve, total-parity-energy
   dynamic metric.
3. Hologram under recording loss: drop 1 of 4 frames, quantized frames,
   reconstruction vs seal-verification cost.
4. External withheld-seed run (still the bottleneck).

Files: `~/workspace/energy-symmetry-gate/` — `prereg_cascade_flash.md`,
`cascade_flash.py`, `test_cascade_flash.py`, `results_cascade_flash.json`.
Run: `python3 cascade_flash.py` · `python3 -m unittest test_cascade_flash -v`
