<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->
# Preregistration: Energy Wave by Switching Calibration + Magnetic Inversion

Frozen before `wave.py` / `test_wave.py` are written. Date: 2026-12-25.
Author: Jean-Francois Brisson (Spark AI NLP, Fredericton, NB).
License: AGPL-3.0-only.

## Question (Jean, 2026-12-25)
"What if we launch an energy wave by switching calibration and
magnetic by inverting calibration?"

## Scope / boundary
Classical toy only. 1D lattice displacement field, simulated units.
"Calibration" = externally set parameters (bias field h, stiffness
kappa). "Magnetic" = a gyroscopic (velocity-antisymmetric) coupling
analog between two displacement components; it is NOT Maxwell
electromagnetism, NOT a real magnet, and makes no claim about
physics, particles, quantum mechanics, nature, or real energy
production. Switching a calibration is an external work source:
every switch's energy jump is ledgered. Zero external replication.

Pilot disclosure: two exploratory pilot scripts in /tmp (not committed)
were run before this prereg to set scales/bars (step amplitude,
parametric amplitude 0.15, off-resonance factor 2.6, Fourier packet
construction). Pilot values are not scored; all scored runs use the
seed sets below. Bars are frozen here and will not be moved; FAILs
are kept unedited.

## Model
Scalar lattice, N=512, kappa=1, m2=0.25, dt=0.02, velocity Verlet,
periodic boundaries:
E = 0.5 sum v^2 + 0.5 kappa sum (x_{i+1}-x_i)^2 + 0.5 m2 sum x^2
    - sum h_i x_i
force = kappa * laplacian(x) - m2 x + h.
Dispersion omega(k) = sqrt(m2 + 4 kappa sin^2(k/2));
group velocity vg(k) = kappa sin(k)/omega(k).

Magnetic analog (two components, uniform mode, omega0^2 = 0.856):
x'' = -omega0^2 x + 2 B y' ; y'' = -omega0^2 y - 2 B x', B = +/-0.3,
RK4 dt=0.005, T=20. Gyroscopic term does zero work identically:
dE/dt contribution vx(2B vy) + vy(-2B vx) = 0.

Seed sets: A base 25250000, B base 25250100, n=16/arm where noise
is used (initial x noise sigma=1e-4). Deterministic arms are
identical across seed sets by construction and disclosed as such.

## Hypotheses W1-W8 (pass bars frozen)
- W1 Step switch launches a wave: equilibrium under h=+0.05 on the
  left half (i<256), h=0 right; at t=0 invert left calibration to
  h=-0.05. Probe i=288 (32 sites from interface): max|x| for t<20
  is < 0.002 (front has not arrived) and max|x| over t in [0,120]
  is > 0.04, ratio late/early > 20, on both seed sets (means).
- W2 Switch work ledger closes: for the W1 step and the W3
  parametric arm, |E_final - E_initial - W_switches| relative to
  max(1,|W|) is < 0.005. The wave's energy is paid by the switch.
- W3 Resonant calibration switching amplifies, paid by work:
  lattice mode k0=0.8 (N=128), kappa switches 1 +/- 0.15 as a square
  wave. At switch frequency 2*omega(k0) (parametric resonance),
  T=40: energy gain E_final/E_initial > 3. Off-resonance
  (2.6*omega) gain < 1.5. Sham (amplitude 0) gain in [0.99, 1.01].
  And gain - 1 <= W_switches/E_initial + 0.01 (no free gain).
- W4 Wave packet speed = group velocity: Fourier packet centred
  k0=0.8, sigma_k=0.08, centre 150, T=100. Energy-centroid speed
  within 5% of vg(k0)=0.7751; relative energy drift < 1e-4.
- W5 Magnetic inversion mirrors handedness, does not reverse a
  same-IC wave: (a) B -> -B with mirrored initial condition
  (y,vy) -> -(y,vy) gives the exact mirror trajectory
  (max diff < 1e-9), angular momentum L = x vy - y vx flips sign,
  energies equal (< 1e-9). (b) B -> -B with the SAME initial
  condition: L keeps its sign (inversion alone does not reverse
  rotation/wave direction) while the state differs materially
  (max state diff > 0.1 at T=20; branch frequencies split).
- W6 Magnetic term does no work: relative energy drift over T=20
  is < 1e-8 for both B=+0.3 and B=-0.3.
- W7 Unauthorized calibration switch refused exactly: 100 switch
  attempts with forged HMAC tags -> state diff exactly 0.0 and
  ledger 0.0; authorized switch applies and its work is ledgered
  (W != 0 recorded).
- W8 Observer + sham: read-only observation of the W4 packet gives
  paired state diff exactly 0.0; leaky observer (write-back 0.01
  per step) diff > 0.05. Sham switch (h -> h) launches no wave:
  probe max|x| over [0,120] < 0.002 (noise floor only).

## Kill criteria
- K-W1: resonant gain exceeds ledgered switch work by > 0.01
  relative -> ledger model broken; stop claiming accounting.
- K-W2: any unauthorized switch changes state (diff != 0.0) ->
  gate broken.
- K-W3: same-IC magnetic inversion flips L sign -> the
  "inversion does not reverse direction" reading is wrong; report
  the reversal instead.

## Artifacts
`wave.py` (run: python3 wave.py), `test_wave.py`,
`results_wave.json`, `results_wave.md`. Earlier frozen files
(prereg/results, mirrors, ablation, MC, MC2) must not be modified.
Push only on Jean's explicit word.
