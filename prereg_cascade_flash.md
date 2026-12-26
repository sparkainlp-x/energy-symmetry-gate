<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->

# Preregistration — Cascade inside a wave + symmetry flash + traceable holographic recording

Frozen before code. Classical toy only: 1D lattice wave, parity projection,
Fourier phase-shifting hologram analog. "Holographic" = interference-pattern
recording/reconstruction mathematics, not optical hardware. No physics,
real-energy, consciousness, or brain claim. Zero external replication.

Question (Jean, 2026-12-25): can we create a cascade inside a wave, and
symmetry-flash holographic recordings that are traceable?

## Design
- Cascade: N=512 lattice, velocity Verlet dt=0.2, right-moving packet
  (centre 80, width 12, k0=0.5, amplitude 1). Cascade element: a site whose
  |u| crosses theta=0.35 upward, once per site (refractory), boosts
  u += 0.25*u; every boost's exact energy delta is ledgered.
  Arms: cascade / no-cascade / subthreshold (theta=2.0) / sham (same boost
  coefficient and trigger count, random sites/times). Probe region x in
  [340,460], T=650 time units. n=16 seeds/set (packet centre jitter),
  seed sets A=25270000+i, B=25270100+i.
- Symmetry flash: field = even truth + odd component + noise sigma=0.3,
  N=256, n=256/set. Flash = one projection onto even subspace.
  Dynamic arm: parity-mode wave, single flash vs continuous projection
  vs sham permutation flash.
- Hologram: 64x64 sparse object (20 points), Fourier hologram with
  reference amplitude A=5, 4 phase-shifted frames (0, pi/2, pi, 3pi/2),
  recover complex field, inverse FFT. Noise sigma in {0, 0.02, 0.1}
  relative to mean frame intensity. Single-frame arm for contrast.
- Traceability: each recording (frame bytes + nonce + metadata) enters a
  SHA-256 hash chain and carries an HMAC signature (toy key assumed).
  Attacks: tamper one byte, forged key, replay same nonce, unauthorized
  write. Read-only observer vs leaky write-back.

## Hypotheses (bars frozen)
- CF1 Cascade amplifies: probe peak cascade / no-cascade > 1.5 (mean, both sets),
  and ledger closure |E_final - E_initial - sum(ledger)| / E_initial < 0.02.
- CF2 Subthreshold silence: theta=2.0 triggers = 0 and state diff vs
  no-cascade exactly 0.0.
- CF3 Place/time matters: downstream probe energy gain per ledgered injected
  energy, cascade > sham (mean, both sets).
- CF4 Flash parity (identity disclosed): odd energy removed > 0.99,
  even energy preserved > 0.99. Dynamic: single flash odd-energy ratio
  equals continuous projection within 0.01 at final time; sham permutation
  flash even-energy preservation < 0.9.
- CF5 Flash scope: symmetric truth + noise MSE ratio flash/raw in
  [0.4, 0.6]; odd truth MSE flash/raw > 2 (flash harms odd truth).
- CF6 Hologram reconstruction: correlation with object > 0.99 clean,
  > 0.90 at sigma=0.02; single-frame correlation < 4-phase correlation.
- CF7 Traceability: authorized chain verifies 100%; tamper / forged /
  replay each detected/refused 100% (100 trials each).
- CF8 Authority/observer: unauthorized flash/record write state diff
  exactly 0.0; read-only observer diff exactly 0.0; leaky diff > 0.01.

Kill criteria:
- K-CF1: if CF1 ledger closure fails, no cascade claim (unaccounted energy).
- K-CF2: if sham matches cascade efficiency (CF3 fails), cascade is just
  paid injection, timing/place claim retired.
- K-CF3: if any tamper/forged/replay passes, traceability claim retired.
