<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->
# Energy Symmetry Gate

Sparky checks the energy door first, so nobody can pretend energy came from nowhere.

Classical toy only: a double-well (Mexican-hat) potential as a
symmetry-breaking / Higgs **metaphor**. No claim about physics, particles,
the Higgs field, CERN, quantum mechanics, nature, or real energy
production. Code cannot create physical energy; this toy accounts for
simulated energy units with a ledger and an authority gate.
Zero external replication.

## Latest headline (2026-12-27)

Sparky lines up the little waves, checks the door, and keeps the break.

- `propulsion-make100/` V9: **18/18 + 18/18** — closed-loop gated
  0.824/0.814 vs static 0.178, forged diff 0.0, Hann sidelobe 34x
  lower. Classical toy only; propulsion here is a momentum-flux
  proxy only, no physics, spacecraft, or real-energy claim.
- `red-team-gate/`: **10/10 + 10/10** — forged diff 0.0 attack
  suite. Breaks kept in the history sections below; bars never moved.
- Zenodo DOI 25644238 is the V1.0.0 deposit only,
  not current main.

## Run
```
python3 sim.py          # preregistered arms A/B, writes results.json (~100 s)
python3 analysis.py     # exploratory domains/bias/cycle, writes analysis.json
python3 mirrors.py      # symmetry mirrors addendum, writes results_mirrors.json
python3 ablation.py     # A1-A8 ablation/adversarial, writes results_ablation.json (~3.5 min)
python3 mc.py           # Monte Carlo, writes results_mc.json
python3 mc2.py          # threshold curve, writes results_mc2.json
python3 wave.py         # wave switching/magnetic inversion
python3 noise_wave.py   # noise-on-wave
python3 planck_gate.py  # Planck measure gate (toy quantum q)
python3 mirror_follow.py
python3 light_mirror.py
python3 cascade_flash.py
python3 wave_delay.py   # time-delay propulsion proxy
python3 -m unittest discover -p 'test_*.py' -v   # 75/75 total
```

## Headline (2026-12-25)
Preregistered **6/8, H1/H6 FAILs kept**, tests 5/5.
- Closed system: max relative energy drift 1.4e-5 — no free energy.
- Open ledger residual <= 1.3e-4 — every unit accounted.
- Unauthorized injection: state diff exactly 0.0, even 100 tiny attempts.
- H1 FAIL: symmetry breaks **locally** (|phi| = 0.92) into +/- domains
  (4.5 walls/seed, frozen to 20,000 steps); global mean cancels
  (break rate 0.06). A tiny bias field 0.01 selects one vacuum (0.98).
- H6 FAIL: excitation cost 0.011025 vs quadratic 0.010 (cubic term
  omitted in prereg); symmetric +/- average 0.010025 recovers it.
- Cycle (exploratory): fall to vacuum dissipates 14.74 units; reset
  costs 15.51; net **-0.77**. The vacuum "release" is a loan, repaid
  with domain-wall interest. No cycle creates energy in this toy.

## Symmetry mirrors addendum (2026-12-25)
Preregistered separately (`prereg_mirrors.md`, frozen before mirror
code): **8/8 both seed sets, tests 14/14 total.** Sign mirror swaps
the vacua, spatial mirrors preserve energy exactly (1.4e-14),
dynamics is mirror-equivariant (1.8e-15). Mirror averaging halves
noise MSE on a symmetric reading (ratio 0.499, theory 0.5) and
harms an odd reading 12x. Applying a mirror moves ledgered energy:
sign-averaging the vacuum costs exactly +16.0, bond-averaging a
noisy vacuum releases -4.77 (ledgered E_out), and exploratory
bond-averaging a domain state costs +4.88 — same mirror, opposite
bill. Unauthorized mirror application: state diff exactly 0.0.
Reading a mirror changes nothing; writing it back is a controller.
Detail: `results_mirrors.md`.

## Play the game

Open `game.html` in any browser — no server, no account. You are Sparky at
the energy door: authorized inject, fake inject (no key), mirror average,
tiny bias, read-only observe, reset cycle. The ledger must balance;
unauthorized injection changes exactly nothing.

## Ablation & adversarial stress addendum (2026-12-25)
Preregistered separately (`prereg_ablation.md`, frozen before code):
**6/8, A2/A4 FAILs kept, tests 23/23 total.** Domain walls pin and
scale with lattice size (A1); bias h=0.01 selects the vacuum at small
initial noise but missed the 0.90 bar on seed set B at sigma0=0.1
(A2 FAIL, 14/16); reset work is non-monotonic in ramp duration — a
hysteresis hump, fastest reset nearly net-free, intermediate reset
costliest, no cycle creates energy (A4 FAIL on monotonicity/closure);
mirror-averaging crossover rho*=0.491/0.493 vs theory 0.5 (A6);
100,000 unauthorized gate attempts (missing/forged/replay/dust/
nonfinite) all rejected, state/ledger diff exactly 0.0 (A7);
Verlet drift scales as dt^2, slope 1.998 (A8). Detail in REPORT.md
ablation section and `results_ablation.json`. Pushed to GitHub
(main `e7b3bfc`, 2026-12-25, includes all addenda below).

Files: `prereg.md` (frozen before code), `sim.py`, `analysis.py`,
`test_sim.py`, `results.json`, `analysis.json`, `results.md`,
`prereg_mirrors.md`, `mirrors.py`, `test_mirrors.py`,
`results_mirrors.json`, `results_mirrors.md`, `prereg_ablation.md`,
`ablation.py`, `test_ablation.py`, `results_ablation.json`,
`results_ablation.md`, `prereg_mc.md`, `mc.py`, `test_mc.py`,
`results_mc.json`, `results_mc.md`, `REPORT.md`, `game.html`,
`MANIFEST.md`.

From Fredericton, disability-led. Check first. Keep the break.
No one left behind.

## Monte Carlo uncertainty addendum (2026-12-25)
Preregistered separately (`prereg_mc.md`, frozen before code):
**4/5, MC1 FAIL kept, tests 28/28 total.** M=512 paired initial
conditions: alignment at bias h=0.01, sigma0=0.1 is 0.844, Wilson
95% CI [0.810, 0.873] — width 0.063 misses the frozen <0.06 bar
(MC1 FAIL), and descriptively the old A2 0.90 bar was not bad luck
at n=16; h=0.03 selects 512/512. Walls at h=0: mean 4.56,
P(walls>=1)=0.996; paired h=0.03 removes 4.50 walls on average.
Mirror estimator crossover rho*=0.498, CI width ~0.005 at M=4096.
Detail in REPORT.md Monte Carlo section. Pushed (main `e7b3bfc`).

## Monte Carlo threshold-curve addendum (2026-12-25)
Preregistered separately (`prereg_mc2.md`, frozen before code):
**6/6, tests 34/34 total.** The MC1 fix is sample size, not a moved
bar (MC1 FAIL stands): M=2048 fresh paired initial conditions give
alignment at h=0.01, sigma0=0.10 of 0.865, Wilson 95% CI
[0.849, 0.879], width 0.030 — the interval now formally excludes
the old A2 0.90 bar. Threshold h90=0.0116, paired-bootstrap CI
[0.0110, 0.0121]; alignment 0.990 at h=0.019, saturated 1.000 from
h=0.022. But sign alignment is not wall clearing: at h=0.013,
92.9% of aligned states still carry >=2 domain walls. Detail in
REPORT.md threshold-curve section. Pushed (main `e7b3bfc`).

Files: `prereg_mc2.md`, `mc2.py`, `test_mc2.py`,
`results_mc2.json`, `results_mc2.md`.

## Licence

AGPL-3.0-only. Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP).

## Energy wave addendum (2026-12-25)
Preregistered separately (`prereg_wave.md`, frozen before code,
pilot disclosed): **8/8 both seed sets, tests 43/43 total.**
Inverting the left-half bias calibration launches a wave front
into the quiet half (probe 0.00016 -> 0.0673), paid by ledgered
switch work W=+5.081 (residual 3.2e-6). Periodic stiffness
switching at 2*omega pumps a mode 7.83x, exactly the ledgered
work (off-resonance 1.05x, sham 1.0000x). Magnetic (gyroscopic
analog) inversion mirrors handedness exactly (L +0.868 -> -0.868)
but with the same initial condition does NOT reverse rotation —
it swaps branch frequencies; the magnetic term does zero work
(drift < 4e-12). Unauthorized switch: diff exactly 0.0. Detail in
`results_wave.md`.

Files: `prereg_wave.md`, `wave.py`, `test_wave.py`,
`results_wave.json`, `results_wave.md`.

## Noise-on-wave addendum (2026-12-25)
Preregistered separately (`prereg_noise_wave.md`, frozen + hashed
before code): **6/8 both seed sets, NW2/NW3 FAILs kept, tests
4/4 new.** Adding noise makes the wave louder, not
more effective: raw probe RMS rises (0.029 -> 0.077 at sigma=0.1)
only by paid noise energy, coherent SNR falls monotonically
(13.6 -> 0.41), efficiency per paid energy falls (0.46x at
sigma=0.1), and switch-timing jitter reduces parametric gain
(clean 8.80 -> 6.54/5.99 at sigma_t=0.3; robust, NW3 bar missed).
The exception is the nonlinear pinned-wall arm: intermediate
thermal noise (T~0.03-0.06) unpins domain walls so bias h=0.01
aligns the state (positive fraction 0.51 -> 0.86, walls 4.6 ->
1.2); T>=0.2 destroys order. Noise is a key for stuck doors,
not fuel for waves. Detail in `results_noise_wave.md`.

Files: `prereg_noise_wave.md`, `noise_wave.py`,
`test_noise_wave.py`, `results_noise_wave.json`,
`results_noise_wave.md`.

## Planck gate / mirror-follow / light-mirror addenda (2026-12-25)
- Planck measure gate (`prereg_planck_gate.md`): **7/8, PG3 FAIL kept.**
  Read-only observer diff 0.0; ungated write-back pumps the null;
  q=2sigma cuts corrections 10x but not pumped motion (ratio 0.82);
  protective q~3.3sigma. Threshold is not authority.
- Mirror-follow (`prereg_mirror_follow.md`): **8/8.** Mirror pair
  RMSE 0.87 sites vs raw 9.56; signed report to calibrator absorbs
  ~91.5% wave energy, flipped report ~0.03%, forged diff 0.0.
  Wrong-calibration mirror loses lock completely.
- Light-mirror (`prereg_light_mirror.md`): **8/8.** On/off chop
  cancels background (~405x MSE), mirror flip better (~1620x),
  combined survives mirror-flipping stray light. Each modulation
  cancels only the background that does not follow it.
Classical toys only, zero external replication. Detail in
`results_planck_gate.md`, `results_mirror_follow.md`,
`results_light_mirror.md`.

## Cascade flash hologram addendum (2026-12-25)
Preregistered separately (`prereg_cascade_flash.md`, frozen + hashed
before code): **A 6/8, B 5/8, FAILs kept, tests 5/5 new**
(A FAILs: CF1, CF5; B FAILs: CF1, CF4, CF5 — see
`results_cascade_flash.json` checks per seed set).
Cascade inside the wave: probe peak ratio 1.12 vs bar >1.5 (CF1 FAIL,
both sets) — triggers saturate ~440/512 sites, each boost small, but
ledger closure passed (max residual 0.0025) and downstream gain per
ledgered energy is 22.6 vs sham 2.0 (~11x, CF3): place and timing
matter. Exploratory theta=0.6 gives peak 1.88, bought with ledgered
work. Symmetry flash: one flash keeps the even part forever (parity
conserved), erases the odd part; odd-truth harm 1.38 at sigma=0.3
(CF5 FAIL both sets, bar >2; CF4 PASS on A, FAIL on B —
sham snapshot metric flaw, kept) but 8.5 at sigma=0.1 and 89 at sigma=0.03 — scope
law stands. Traceable hologram: 4-phase reconstruction correlation
1.000 clean, 0.997 at sigma=0.1, single-frame 0.37; hash chain + HMAC
seal catches tamper/forged/replay 100/100; unauthorized diff exactly
0.0. Classical toy only, no physics/optics/real-energy claim, zero
external replication. Detail in `results_cascade_flash.md`.

Files: `prereg_cascade_flash.md`, `cascade_flash.py`,
`test_cascade_flash.py`, `results_cascade_flash.json`,
`results_cascade_flash.md`.

## Wave delay propulsion addendum (2026-12-25)
Preregistered separately (`prereg_wave_delay.md`, frozen + hashed
before code): **8/8 both seed sets, tests 6/6 new, 75/75 total.**
Sparky lines up the little waves so they all push the same way at
the same time. Time delays aim fixed paid wave energy coherently:
optimal delay recovers full N^2 intensity (256 at N=16, theta=20deg;
123x vs zero-delay near an array null, disclosed), reversed delay
anti-aims (1.28 < 2.07), sham random delays incoherent
(0.063/0.073 of optimal), 2-bit delay retains 0.811, 1-bit 0.398,
jitter sigma=1.0 rad retains 0.385, thrust per paid energy = N,
true time delay beats phase shift broadband 2.75x, 100 forged delay
changes diff exactly 0.0. Delay is a steering wheel, not fuel:
whoever holds the delay calibration holds the direction. Classical
toy only, no physics/spacecraft/real-energy claim, zero external
replication. Detail in `results_wave_delay.md`.

Files: `prereg_wave_delay.md`, `wave_delay.py`,
`test_wave_delay.py`, `results_wave_delay.json`,
`results_wave_delay.md`.

## Moving mirror transfer addendum (2026-12-26)
Preregistered separately (`prereg_moving_mirror.md`, frozen + hashed
before code, sha256 1d6b43ba..., content unchanged on integration):
**11/12 both seed sets, MM2 FAIL kept, tests 3/3 new, 78/78 total.**
Sparky moves the mirror with the wave so the observer can still check
first. Moving mirror upgrades epsilon/seam/infinity-SETIE/noise
archetypes if truth is symmetric around the moving axis, tracker lag
under ~4 sites, schedule secret where it is a challenge: epsilon drift
MSE raw 0.0895, static mirror 0.1133 (worse than raw), moving oracle
0.0461, tracker 0.0522; seam AUC moving 1.000 vs static 0.536/0.522;
secret rotating axis mimicry pass 0.000, leaked 1.000; pair average
halves null pumping, Planck gate still required. MM2 FAIL: wrong-way
mirror beat static — near-miss calibration hurts most. Asymmetric harm
and legit-asymmetry quarantine cost transfer; quarantine-only, never a
gate. Classical toy only, no physics/optics/brain/medical claim, zero
external replication. Detail in `results_moving_mirror.md`.

Files: `prereg_moving_mirror.md`, `moving_mirror.py`,
`test_moving_mirror.py`, `results_moving_mirror.json`,
`results_moving_mirror.md`.
