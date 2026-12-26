<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->
# Preregistration: External Observer + Planck Measure Gate on the Noisy Wave

Frozen before code. Classical toy only. Question (Jean, 2026-12-25):
add an external observer and a "Planck measure gate" to the wave+noise
system — what does it change?

Definitions (metaphor, no quantum claim):
- "Planck measure gate" = a toy measurement quantum q: the external
  observer may only act on readings with |reading| >= q (deadband),
  and any correction is quantized to a multiple of q. q is a chosen
  toy resolution unit, NOT the real Planck constant; no claim about
  quantum mechanics, measurement collapse, or nature.
- External observer sits outside the system, reads with noise
  sigma_obs, and optionally writes back a correction. Read-only
  observer never touches state. Write-back additionally requires an
  authority key: crossing the Planck threshold never authorizes.
- Wave noise: initial displacement noise on the lattice arm, and
  observer reading noise in both arms.

Theory prior: an ungated observer chasing its own reading noise pumps
the system it meant to calm (noise observatory leak, made deliberate).
A deadband q ~ 2*sigma_obs should refuse most noise-only readings
while still catching a real deviation several sigma tall; a gate
coarser than the signal should miss the signal entirely. The gate is
a resolution/authority discipline, not free energy: every correction
kick's energy change is ledgered.

## Arms
- A. Wave-mode arm: single undamped oscillator mode (omega=1,
  dt=0.02, T=60) representing one wave mode. Observer measures every
  0.5 time units, reading = x + N(0, sigma_obs=0.03). Authorized
  correction: x -= alpha * Q(reading), alpha=0.7, Q = round to
  multiple of q (Q = identity at q=0), applied only if
  |reading| >= q. Scenarios: null (x0=0) and signal (x0=0.2).
  q in {0, 0.01, 0.03, 0.06, 0.1, 0.3}. M=512 paired ensembles
  (common observer-noise stream across q and scenarios).
  Metrics: mean x^2 over horizon, correction rate (null = false
  rate), first-measure detection rate (signal), ledgered kick
  energy sum, quantization check, energy-ledger residual.
  Controls: uncontrolled (no observer action), read-only observer,
  unauthorized observer (readings cross q, no key, no action).
- B. Lattice arm: step-switch wave (wave.py geometry, n=256, probe
  32 sites from interface, left calibration +0.05 -> -0.05) with
  initial wave noise sigma_wave=0.003, M=128 paired ensembles.
  External observer reads probe + N(0, sigma_obs=0.01) every 0.5
  time units to t=80, read-only. Planck gate declares "wave" when
  |reading| >= q_lat, q_lat in {0.005, 0.02, 0.03}. Metrics:
  per-sample false rate t in [0,15), per-sample detection rate
  t in [40,80], paired state diff vs no-observer reference,
  reading MSE vs sigma_obs^2.

Seed sets A base 25280000, B base 25280100. Both scored, bars equal.

## Hypotheses
- PG1 Read-only external observer touches nothing: lattice paired
  state diff exactly 0.0; reading MSE within 20% of sigma_obs^2.
- PG2 Ungated observer pumps the null: q=0 null mean x^2 > 1e-4
  (read-only null is 0) and null correction rate > 0.99 — the
  observer manufactures the motion it then "corrects".
- PG3 Planck deadband protects the null: q=0.06 (=2 sigma_obs) null
  mean x^2 <= 0.5x the q=0 value, and null correction rate < 0.10.
- PG4 Gate still catches real signal: q=0.06 signal mean x^2
  <= 0.5x uncontrolled, first-measure detection rate >= 0.90.
- PG5 Too-coarse gate misses the signal: q=0.3 (> signal amplitude
  0.2) signal mean x^2 >= 0.8x uncontrolled and first-measure
  detection rate < 0.10. Resolution coarser than the phenomenon
  is blindness, not safety.
- PG6 Quantization + ledger exact: every correction magnitude is an
  integer multiple of alpha*q (max deviation < 1e-9), and
  |E_final - E_initial - sum(ledgered kick dE)| < 1e-3 for every
  signal ensemble at q=0.06. The gate pays/extracts on the books.
- PG7 Threshold is not authority: unauthorized observer attempts
  (readings crossing q=0.06, no key) > 0, yet state diff vs
  read-only exactly 0.0 and ledger exactly 0.0; authorized arm
  ledgered |work| > 0.
- PG8 Gate detects the lattice wave through noise: q_lat=0.02
  false rate < 0.10, detection rate > 0.40, and detection
  > 5x false rate.

Kill criteria:
- K-PG1: read-only diff != 0.0 kills the external-observer claim.
- K-PG2: if q=0.06 fails PG3 or PG4, the "deadband q~2sigma"
  design rule dies for this regime (report the q curve instead).
- K-PG3: if unauthorized arm moves state or ledger, authority
  separation dies.

Exploratory (unscored): full q curve of mean x^2 (null/signal),
total cost J(q) = signal mean x^2 + null mean x^2 and its argmin,
absolute ledgered work vs q, quantized-reading MSE vs raw reading
MSE, lattice q_lat sweep false/detection tradeoff.
