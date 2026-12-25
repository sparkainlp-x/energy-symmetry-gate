# Preregistration addendum — Symmetry Mirrors (frozen before mirror code, 2026-12-25)

5-year-old sentence: Sparky holds up a mirror, checks what it helps
and what it erases, and writes down the energy it moves.

## Boundary
Classical toy only, same boundary as `prereg.md`. Mirrors here are
exact transformations of a simulated 1D field. No claim about physics,
particles, the Higgs field, CERN, quantum mechanics, nature, brains,
consciousness, medicine, or real energy production. Zero external
replication. Original prereg/results (6/8, H1/H6 FAILs kept) untouched;
this addendum is scored separately and never merged into that count.

## Mirror definitions (defined, not discovered)
Lattice N=64 periodic, field phi, momentum pi, energy as in `sim.py`.
- Sign mirror (Z2): phi -> -phi, pi -> -pi. The two vacua swap.
- Site-axis spatial reflection: phi_i -> phi_{(-i) mod N}
  (2 fixed sites: 0 and N/2).
- Bond-axis spatial reflection: phi_i -> phi_{N-1-i} (0 fixed sites).
  Axis choice is stated, never assumed neutral (seam-audit lesson).
- Mirror averaging (bond axis): phi -> 0.5*(phi + flip(phi)).
  Keeps the even part, erases the odd part exactly.
- Sign-mirror averaging: phi -> 0.5*(phi + (-phi)) = 0 exactly.
- Reading a mirror (compute on a copy) vs applying a mirror
  (write back to state) are different operations. Applying is a
  controller action: it moves simulated energy by a measured
  delta_E that must enter the ledger; it is never free and never
  counts as created energy.
- Authority: HMAC key is the ONLY hard refusal for applying a mirror
  correction. Mirror diagnostics (even/odd fraction, delta_E) may
  quarantine, never hard-refuse an authorized application, and never
  authorize an unauthorized one.

## Hypotheses (bars frozen)
Seeds A 25221000+i, B 25221100+i, n=64/arm unless exact identity.
Sigma=0.3 for noisy-reading arms.

- M1 Sign-mirror energy invariance (identity, unscored as discovery):
  |E(-phi,-pi) - E(phi,pi)| < 1e-12 on random states, every seed.
- M2 Spatial-reflection energy invariance (identity, unscored):
  same bar < 1e-12 for site-axis and bond-axis reflection of
  (phi, pi) jointly.
- M3 Dynamics equivariance: 500 undamped Verlet steps from a mirrored
  initial state equal the mirror of the original trajectory,
  max abs diff < 1e-9, for sign mirror and bond-axis reflection.
  (Mirror of a solution is a solution; floating-point order disclosed.)
- M4 Mirror averaging helps a symmetric reading: truth symmetric
  under bond-axis flip, noisy reading sigma=0.3. Mean MSE ratio
  mirror/raw in [0.35, 0.65] (theory 0.5, no fixed sites), and sham
  mirror (fixed random permutation averaging) mean MSE > mirror MSE.
- M5 Mirror averaging harms an asymmetric reading: truth purely odd
  under bond-axis flip (scale 1), noisy reading sigma=0.3. Mirror
  average erases the signal: mean mirror MSE > 5x mean raw MSE.
  Odd-component erasure itself is an identity, unscored; the harm
  ratio is the scored prediction.
- M6 Applying a mirror moves energy, ledgered, never free:
  (a) sign-mirror averaging the uniform vacuum +v raises total
  energy by exactly N*0.25 = 16.0 (within 1e-9) — destroying the
  vacuum costs the full well depth;
  (b) bond-axis mirror averaging the uniform vacuum changes energy
  by exactly 0.0;
  (c) bond-axis mirror averaging a noisy vacuum reading
  (phi = v + noise sigma=0.3, pi=0) changes energy by a nonzero
  measured delta_E in >=95% of seeds, mean delta_E < 0 (denoising
  releases apparent energy that must be ledgered as E_out, not
  claimed as created).
- M7 Mirror gate: unauthorized mirror-application attempts (100 tiny
  repeats) change state exactly 0.0 and ledger stays 0; authorized
  application applies the average and records delta_E exactly
  (E_after - E_before - delta_E = 0 within 1e-12).
- M8 Mirror reading vs writing: read-only mirror reading (averaged
  copy for display, paired same-seed trajectory, 500 steps) leaves
  state diff exactly 0.0; writing the mirror average back each step
  (controller) changes state, diff > 0.01 vs read-only arm.

## Kill criteria
- KM1: M1/M2 invariance broken beyond 1e-12 -> energy definition or
  mirror implementation wrong, stop.
- KM2: unauthorized mirror application changes state at all ->
  gate broken, stop.
- KM3: mirror averaging helps the purely odd truth (M5 ratio <= 1)
  -> geometry implementation wrong, stop.
- KM4: sign-mirror averaging the vacuum is free or negative-cost ->
  ledger/energy accounting claim dies.

FAILs kept, bars not moved. Exploratory arms (domain-state mirror
averaging, site-vs-bond fixed-point MSE) labelled exploratory,
never scored.
