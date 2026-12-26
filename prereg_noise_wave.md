<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->
# Preregistration: Noise Added to the Wave — More Effective?

Frozen before code. Classical toy only (1D lattices from `wave.py` /
`sim.py`). No physics, real-energy, magnetic, brain, or consciousness
claim. Question (Jean, 2026-12-25): if we add noise to the wave,
will she be more effective?

"Effective" is defined four ways, scored separately, never merged:
(1) raw probe amplitude, (2) coherent signal-to-noise at the probe,
(3) coherent output per unit ledgered paid energy (switch work +
noise injection energy), (4) task success where a threshold exists
(domain-wall clearing / alignment in the double-well arm).

Theory prior: the wave lattice is linear, so noise cannot amplify
the coherent signal; it can only add paid incoherent energy and
detune resonant switching. The double-well arm is nonlinear with
pinned domain walls, so intermediate thermal noise may help wall
motion (activation) while large noise destroys order — an optimum
is predicted there, and only there.

## Arms
- A. Step-switch wave (wave.py W1 geometry, n=256, probe 32 sites
  from interface, RMS over t in [40,80]) + initial displacement
  noise sigma in {0, 0.003, 0.01, 0.03, 0.1}, M=64 paired
  ensembles. Linear decomposition: signal-only and noise-only runs
  paired per seed; total = signal + noise.
- B. Parametric switching (W3: kappa = 1 +/- 0.15 at 2*omega,
  T=40) with per-switch timing jitter sigma_t in {0, 0.05, 0.15,
  0.3} and separately kappa-value noise sigma_k in {0.05, 0.15},
  M=32 ensembles. Gain = E_final/E_initial, median.
- C. Observer noise: read-only observer, reading noise sigma=0.1;
  state diff and reading MSE.
- D. Double-well Langevin (sim.py params N=64, kappa=0.5,
  gamma=0.2, bias h=0.01 switched on after domain formation,
  t=200) temperature T in {0, 0.01, 0.03, 0.06, 0.1, 0.2, 0.4},
  M=256 paired initial domain states. Metrics: positive fraction,
  domain walls, order mean|phi|.

Seed sets A base 25270000, B base 25270100 (ensemble offsets).
Both sets scored; bars identical.

## Hypotheses
- NW1 Raw up, coherent SNR down: probe total RMS at sigma=0.03
  exceeds sigma=0, while SNR = RMS_signal/RMS_noise at sigma=0.03
  is < 3 (signal RMS ~0.03-0.07 scale) and SNR decreases
  monotonically across the sigma grid.
- NW2 Efficiency per paid energy down: coherent probe power /
  (switch work + noise injection energy) at sigma=0.03 is
  < 0.5x its sigma=0 value. Noise energy is ledgered, not free:
  measured noise injection energy > 0 and grows with sigma^2
  (ratio E(0.1)/E(0.01) in [50, 200]).
- NW3 Timing jitter detunes the pump: median parametric gain at
  sigma_t=0.3 is < 0.5x clean gain, and gain decreases
  monotonically across sigma_t grid (medians).
- NW4 Kappa-value noise also hurts: median gain at sigma_k=0.15
  is < clean gain.
- NW5 Observer noise touches reading only: state diff exactly 0.0,
  reading MSE within 20% of sigma^2.
- NW6 Intermediate noise helps the nonlinear task: positive
  fraction at T=0.06 exceeds T=0 by >= 0.03.
- NW7 Too much noise destroys order: mean|phi| at T=0.4 is
  < mean|phi| at T=0.06 minus 0.1.
- NW8 Intermediate noise clears walls: mean walls at T=0.06 is
  < mean walls at T=0 minus 0.5.

Kill criteria:
- K-NW1: if coherent SNR or efficiency improves with sigma in the
  linear arm, the "noise never helps a linear wave" claim dies.
- K-NW2: if no T in grid beats T=0 on positive fraction, the
  activation/optimum claim dies for this regime.
- K-NW3: observer state diff != 0.0 kills the read-only claim.

Exploratory (unscored): full T curve optimum location, SNR
crossover sigma where noise RMS = signal RMS, jitter gain curve
shape, noise added mid-flight vs initial.
