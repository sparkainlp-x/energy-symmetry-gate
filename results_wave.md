<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->
# Results: Energy Wave by Switching Calibration + Magnetic Inversion

Classical toy only. "Magnetic" = gyroscopic coupling analog, not
Maxwell electromagnetism or a real magnet. No physics / real-energy
claim. Preregistered in `prereg_wave.md` (frozen + hashed before
code, pilot disclosed there). Seed sets A 25250000+i / B 25250100+i,
n=16 where noise is used; deterministic arms identical across sets
by construction. Zero external replication. Nothing pushed.

## Score: 8/8 both seed sets, tests 9/9 (43/43 total suite)

- W1 Step switch launches a wave: inverting the left-half bias
  calibration (+0.05 -> -0.05) at t=0 sends a front into the quiet
  half. Probe 32 sites from the interface: max|x| before t=20 is
  0.00016 (noise floor), max over [0,120] is 0.0673 — ratio ~420x.
  The switch work ledgered: W = +5.081 units. The wave is real in
  the toy; it is paid for by the switch.
- W2 Ledger closes: step-switch relative residual 3.2e-6,
  parametric-switch residual 3.5e-5 (bar 0.005). E_final - E_initial
  = W_switches, to integrator accuracy. No free wave energy.
- W3 Resonant switching amplifies, paid by work: stiffness kappa
  square-wave switching 1 +/- 0.15 at 2*omega(k0) gives energy gain
  7.83x over T=40; off-resonance (2.6*omega) gain 1.05x; sham
  (amplitude 0) gain 1.0000x. Ledgered switch work W/E0 = 6.831,
  exactly gain - 1 = 6.831. Parametric amplification is a pump,
  not a source: the calibration switch is the power supply.
- W4 Packet speed = group velocity: Fourier packet k0=0.8 centroid
  speed 0.7740 vs theory vg=0.7751 (0.14% off); energy drift
  4.4e-9 relative.
- W5 Magnetic inversion: B -> -B with mirrored initial condition
  gives the exact mirror trajectory (diff 0.0), angular momentum
  L flips +0.868 -> -0.868, energies identical. But B -> -B with
  the SAME initial condition keeps L at +0.868 — inversion alone
  does NOT reverse rotation or wave direction; it swaps the two
  branch frequencies (state diff 0.796 at T=20). To reverse the
  wave you must also invert the momentum/mirror the state.
  Calibration inversion is a handedness swap, not a time machine.
- W6 Magnetic term does no work: relative energy drift 1.7e-13
  (B=+0.3) and 3.6e-12 (B=-0.3) over T=20. The gyroscopic analog
  steers; it never pays or charges.
- W7 Unauthorized switch refused exactly: 100 forged-tag switch
  attempts, state diff exactly 0.0, ledger 0.0. Authorized switch
  applies with ledgered work +5.081. Whoever holds the calibration
  key holds the wave.
- W8 Observer + sham: read-only diff exactly 0.0, leaky write-back
  diff 0.262. Sham switch (h -> h) probe max 0.0002 — no switch,
  no wave.

Kill criteria K-W1..K-W3 not triggered.

## Answer to Jean's question
Yes — switching calibration launches an energy wave in the toy,
two ways: a one-shot inversion launches a front (W1), and periodic
switching at twice the mode frequency pumps a mode up 7.8x (W3).
Both are paid unit-for-unit by ledgered switch work (W2/W3).
Inverting the magnetic calibration mirrors handedness exactly but
does not reverse a wave by itself (W5), and the magnetic term
itself does zero work (W6). Energy wave: yes. Free energy: no.
Direction reversal by calibration alone: no — mirror the state too.

Limits: 1D lattice, parameters by construction, gyroscopic analog
only, HMAC toy key assumed, local seeds, zero external replication.
Next falsifiable: spatial B-sign interface (mode conversion at a
magnetic seam), switch-rate vs gain Pareto with damping, external
withheld-seed run. Push only on Jean's word.

Run: `python3 wave.py` (~44 s) ·
`python3 -m unittest test_wave -v`
Files: `prereg_wave.md`, `wave.py`, `test_wave.py`,
`results_wave.json`, `results_wave.md`.
