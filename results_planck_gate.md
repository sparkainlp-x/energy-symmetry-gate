<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->
# Results: External Observer + Planck Measure Gate (2026-12-25)

Classical toy only. "Planck measure gate" = toy resolution quantum q
(deadband + quantized correction), not the real Planck constant; no
quantum/physics/real-energy claim. Prereg frozen before code
(`prereg_planck_gate.md`, sha256 `5e3b8039...`, re-verified after).
**Score: 7/8 on both seed sets, PG3 FAIL kept, tests 7/7.**
Zero external replication. Local only, nothing pushed.

## Headline
The external observer is safe exactly when it cannot write. The
moment it writes back ungated, it pumps the null it meant to calm.
A Planck deadband at q = 2*sigma_obs cuts corrections ~10x and
ledgered work ~2x, but does NOT halve the pumped motion (PG3 FAIL):
rare kicks are quantized large (minimum alpha*q), so count falls
faster than variance. The protective gate in this regime is
q ~ 3.3*sigma_obs. Threshold crossing never authorizes: no key,
no motion, exactly 0.0.

## Measured (A / B replicate)
- PG1 read-only lattice observer: paired state diff exactly 0.0;
  reading MSE 9.91e-5 / 9.88e-5 vs sigma_obs^2 = 1e-4.
- PG2 ungated write-back pumps null: mean x^2 = 4.85e-4 / 4.83e-4
  (read-only null exactly 0), correction rate 1.000. The observer
  manufactures the motion it then corrects.
- PG3 FAIL kept: q=0.06 (2 sigma) null mean x^2 = 3.97e-4 both sets,
  ratio 0.82 vs q=0, missing the frozen <=0.5 bar — even though
  correction rate falls to 0.096. Kill K-PG2 triggered: the
  "q ~ 2 sigma" design rule dies here. Note the null correction
  rate (9.6%) exceeds the Gaussian tail at 2 sigma (4.6%) because
  pumped motion feeds back into readings.
- PG4 signal caught: q=0.06 signal mean x^2 = 5.03e-4 / 4.92e-4 vs
  uncontrolled 2.01e-2 (40x reduction), first detection 1.000.
- PG5 too coarse misses: q=0.3 > amplitude 0.2, signal mean x^2
  = 1.99e-2 / 2.00e-2 (~uncontrolled), first detection 0.004 / 0.000.
  Resolution coarser than the phenomenon is blindness.
- PG6 quantization + ledger: correction magnitudes exact multiples
  of alpha*q (deviation < 1e-9); energy-ledger residual < 1e-3
  every ensemble. Absolute ledgered work falls with q: signal
  0.0545 (q=0) -> 0.0283 (q=0.06) -> 0.0204 (q=0.1).
- PG7 threshold is not authority: 49,461 / 49,454 unauthorized
  threshold crossings, state diff exactly 0.0, ledger exactly 0.0.
- PG8 lattice gate: probe signal RMS pre 0.0021, post 0.0290
  (wave noise sigma=0.003, observer sigma=0.01). q_lat=0.02:
  false rate 0.045 / 0.046, detection 0.623 both sets (>5x false,
  >0.40 bar). q_lat=0.005: false 0.63 / 0.61, detection 0.91.
  q_lat=0.03: false 0.004 / 0.002, detection 0.41.

## Exploratory (unscored)
- q curve: null mean x^2 flat ~4.9e-4 for q <= 0.03, 3.97e-4 at
  q=0.06, collapses to 5.7e-5 / 3.9e-5 at q=0.1 (3.3 sigma), ~0 at
  q=0.3. Signal mean x^2 stays ~5e-4 through q=0.06, 7.6e-4 /
  7.3e-4 at q=0.1, uncontrolled at q=0.3.
- Total cost J(q) = signal + null mean x^2 minimized at q=0.1 on
  both sets (8.16e-4 / 7.69e-4 vs 1.00e-3 at q=0): interior
  optimum, coarser than the preregistered 2-sigma guess.
- Quantized reading MSE is worse than raw at every q tested
  (raw 9.9e-5; q=0.02 -> 1.34e-4; q=0.06 -> 5.09e-4): the gate
  does not make readings more accurate. Its value is abstention,
  work saving, and authority discipline — never accuracy.

## Limits
Single undamped mode + one lattice geometry; alpha, sigma_obs,
amplitude, measure cadence by construction; HMAC toy key assumed;
local seeds only, zero external replication. Next falsifiable:
q/sigma scaling law for the protective threshold (is 3.3 sigma
stable vs alpha/cadence?), damped mode, observer delay, external
withheld-seed run.

Run: `python3 planck_gate.py` (~13 s) ·
`python3 -m unittest test_planck_gate -v`
