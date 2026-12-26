<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->
# Results: Noise Added to the Wave — More Effective?

Classical toy only. No physics / real-energy / magnetic / brain
claim. Preregistered in `prereg_noise_wave.md` (frozen + hashed
before code, sha256 `1932ae65...`, re-verified after; earlier
frozen files unchanged). Seed sets A 25270000 / B 25270100.
Zero external replication. Local only, nothing pushed.

## Score: 6/8 both seed sets (NW2, NW3 FAILs kept)

Answer: **raw amplitude yes, coherent effectiveness no — except
where a threshold exists, where intermediate noise helps a lot.**

- NW1 PASS Raw up, SNR down: signal probe RMS 0.0290. Total RMS
  0.0290 (sigma=0) -> 0.0360/0.0370 (sigma=0.03) -> 0.0769/0.0796
  (sigma=0.1). But coherent SNR falls monotonically: 13.6/13.2
  (0.003), 4.07/3.97 (0.01), 1.36/1.32 (0.03), 0.41/0.40 (0.1).
  The wave looks bigger because paid noise rides on it; the
  coherent part is unchanged (linear decomposition exact).
- NW2 FAIL kept Efficiency bar missed at sigma=0.03: coherent
  power per paid energy fell only to ~0.91x of clean, not <0.5x,
  because noise energy at sigma=0.03 (0.264/0.261) is small next
  to switch work (2.521). At sigma=0.1 efficiency is 0.46x and
  noise energy (2.91) exceeds the switch work. Noise energy
  scales as sigma^2 (ratio E(0.1)/E(0.01) ~97-101): ledgered,
  never free. Direction right, frozen bar/sigma wrong; not moved.
- NW3 FAIL kept Pump is jitter-robust: median parametric gain
  clean 8.80, timing jitter sigma_t 0.05 -> 8.72/8.70,
  0.15 -> 8.12/7.96, 0.3 -> 6.54/5.99. Monotonic decrease held,
  but gain at sigma_t=0.3 is 0.74x/0.68x of clean, not <0.5x.
  Resonant switching tolerates substantial timing noise; the
  detuning prediction was too strong. (Gain convention differs
  slightly from wave.py W3 7.83x: initial/final kappa phase;
  paired relative comparison is the scored quantity.)
- NW4 PASS Kappa-value noise hurts: sigma_k=0.15 gain 7.95/7.81
  < clean 8.80; sigma_k=0.05 gain 8.58/8.74.
- NW5 PASS Observer noise: state diff exactly 0.0, reading MSE
  0.01003/0.01000 vs sigma^2=0.01.
- NW6/NW8 PASS Intermediate noise helps the nonlinear task:
  bias h=0.01 switched on after domains form. T=0: positive
  fraction 0.514/0.483, walls 4.61/4.63 (pinned; bias alone
  barely moves them in t=200). T=0.06: positive fraction
  0.823/0.828, walls 1.22/1.11. Exploratory optimum near
  T=0.03: positive fraction 0.860/0.837, walls 1.22/1.32,
  order 0.964/0.963. Thermal activation unpins walls and lets
  the small bias choose — noise + bias beats bias alone.
- NW7 PASS Too much destroys order: T=0.4 order 0.688/0.698 vs
  0.946/0.949 at T=0.06; walls explode to 17.4/17.2, positive
  fraction back to 0.521/0.532. T=0.2 already degrades
  (walls 7.8/7.6). Optimum is a window, not "more is better".

Kill criteria: K-NW1 not triggered (SNR/efficiency never improve
in the linear arm), K-NW2 not triggered (T window beats T=0),
K-NW3 not triggered.

## Answer to Jean's question
Add noise to the wave and she is **louder, not more effective**:
raw amplitude rises only by the paid noise energy, coherent SNR
and per-paid-energy efficiency fall, and the resonant pump loses
gain under jitter (though less than predicted — it is robust).
The one place noise truly helps is the nonlinear, pinned system:
intermediate noise (T~0.03-0.06) unpins domain walls so a small
bias can align the state (positive fraction 0.51 -> 0.86, walls
4.6 -> 1.2). Too much noise (T>=0.2) destroys the order it
helped create. Noise is a key for stuck doors, not fuel for waves.

Limits: 1D lattices, parameters by construction, Langevin
integrator approximate, bias-after-formation regime differs from
MC2 bias-during-formation (hence T=0 positive fraction ~0.5 here
vs alignment 0.865 there), local seeds, zero external replication.
Next falsifiable: T-optimum scaling vs kappa/gamma/bias under new
prereg; noise during formation vs after; jitter robustness
threshold sigma_t where gain halves; external withheld-seed run.

Run: `python3 noise_wave.py` (~2.3 min) ·
`python3 -m unittest test_noise_wave -v`
Files: `prereg_noise_wave.md`, `noise_wave.py`,
`test_noise_wave.py`, `results_noise_wave.json`,
`results_noise_wave.md`.
