<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->

# Results — Energy Symmetry Gate (2026-12-25)

Classical toy, Higgs/symmetry-breaking metaphor only, no physics or
real-energy claim. Prereg frozen before code (`prereg.md`).
**6/8 preregistered both seed sets, H1/H6 FAILs kept, tests 5/5.**
n=64/arm, A 25220000+i / B 25220100+i, B replicates.

| Arm | Measured | Bar | Verdict |
|---|---|---|---|
| H1 global break | rate 0.0625 A / 0.0156 B, mean\|mean phi\| 0.27; control 1.0 | >=0.9 | **FAIL kept** |
| H2 vacuum/site | -0.25 exact | identity | pass (unscored) |
| H3 closed drift | max rel 1.36e-5 A / 1.57e-5 B | <0.01 | pass |
| H4 ledger | ok rate 1.0, max residual 1.3e-4 | >=0.95 | pass |
| H5 unauthorized | diff exactly 0.0, ledger 0 | exact | pass |
| H6 excitation | 0.011025 vs quad 0.010, rel err 10.25% | <5% | **FAIL kept** |
| H7 observer | diff 0.0, leaky 0.44/0.47 | exact/>0.05 | pass |
| H8 accumulation | authorized 4.0 exact, over-budget quarantined | exact | pass |

Kills K1-K4 not triggered (K4: symmetric control did not break, 1.0).

## Exploratory (labelled, post-prereg)
- Local breaking: mean |phi| = 0.923, positive-domain fraction 0.503,
  4.5 domain walls/seed, unchanged at 20,000 steps (walls pinned).
- Tiny bias 0.01: global break rate 0.984, walls 0.06. Bias 0.05: 1.0.
  Whoever holds the bias holds the vacuum choice — governance parallel:
  a small constant pressure, not a big force, decides which "normal"
  a system crystallizes into.
- Excitation symmetric +/- average cost 0.010025 (cubic cancels);
  one-sided cost carries cubic term delta^3 = 0.001. Direction matters:
  pushing away from vacuum costs more than pushing back — asymmetry
  is information, same lesson as mirror/odd-mode arms.
- Energy cycle: E_start 0.0004, E_vacuum -14.74, dissipated 14.74,
  reset potential cost 15.51, net -0.77. Falling into the vacuum
  releases stored potential difference; resetting repays it plus
  domain-wall gradient cost. No perpetual cycle in this toy.

## Deep analysis / outside the box
1. "Create energy with codes" — honest answer: code creates
   *accounting*, not energy. What our gate stack adds is a ledger
   that makes fake creation detectable: closed drift 1e-5, open
   residual 1e-4, unauthorized injection exactly 0. Any real device
   claiming net creation must pass the same three arms with meters.
2. Symmetry breaking without a selector gives domains, not unity —
   Rome crystallisation lesson again: convergence needs a bias/
   consent field, else frozen walls. Diversity floor = domain walls
   that refuse to annihilate; erasing them costs energy (reset term).
3. "Mass" metaphor = curvature cost of excitation; cubic asymmetry
   means the door swings differently in/out — hysteresis pricing.
4. Budget gate: authorized small steps accumulate exactly and cap
   by quarantine, unauthorized small steps accumulate exactly zero.
   Accumulation is an authority property, not a size property
   (epsilon v0.7/v0.8 lesson, now in energy units).
5. Decoration to refuse: Higgs/quantum/vacuum-energy language for
   real claims, frequency healing, net-positive cycles. The toy's
   value is the audit pattern, transferable to FEA/quantum-device
   calibration budgets (Nord/Siemens arms): meter in, meter out,
   residual published, FAILs kept.

## Limits
Potential/parameters by construction; Verlet drift bounded not zero;
HMAC toy key assumed; 1D lattice, one regime; domain pinning may be
lattice artifact; zero external replication. Next falsifiable:
2D lattice wall annihilation rate vs kappa; bias-threshold sweep
with hysteresis; external withheld-seed run of sim.py.

---

# Results — Symmetry Mirrors addendum (2026-12-25)

Classical toy only, Higgs/symmetry-breaking metaphor only, no physics
or real-energy claim. Prereg frozen before mirror code
(`prereg_mirrors.md`). Scored separately from the original 6/8
(H1/H6 FAILs kept, untouched).
**8/8 preregistered both seed sets, tests 14/14 (5 original + 9 mirror).**
n=64/arm, A 25221000+i / B 25221100+i, B replicates, sigma=0.3.

| Arm | Measured A / B | Bar | Verdict |
|---|---|---|---|
| M1 sign-mirror E invariance | max diff 1.4e-14 | <1e-12 | pass (identity) |
| M2 spatial E invariance (site+bond) | max diff 1.4e-14 | <1e-12 | pass (identity) |
| M3 dynamics equivariance 500 steps | max diff 1.8e-15 / 1.1e-15 | <1e-9 | pass |
| M4 mirror helps symmetric reading | MSE ratio 0.499 / 0.505, sham 0.523 vs mirror 0.044 | ratio in [0.35,0.65], sham worse | pass |
| M5 mirror harms odd reading | harm ratio 12.0x / 11.2x raw MSE | >5x | pass |
| M6a sign-average vacuum cost | exactly +16.0 (= N x well depth 0.25) | exact | pass |
| M6b bond-average uniform vacuum | delta_E exactly 0.0 | exact | pass |
| M6c bond-average noisy vacuum | mean delta_E -4.77 / -4.56, nonzero 100% | mean <0, >=95% nonzero | pass |
| M7 mirror gate | unauthorized x100 diff 0.0, ledger 0; authorized ledger residual 0.0 | exact | pass |
| M8 reading vs writing | read diff 0.0, write-back diff 0.126 / 0.144 | exact / >0.01 | pass |

Kills KM1-KM4 not triggered.

## Honest scope of the 8/8
M1/M2 are identities of the defined energy, M5's odd-erasure is an
identity, M6a/M6b are exact arithmetic. The scored content is that
the implementation respects them, dynamics is equivariant, the
help/harm ratios land where geometry predicts (0.5 theory), and the
gate/ledger/observer separation holds for mirror operations exactly
as for injection. This is an instrument check, not a discovery.

## Exploratory (labelled, post-prereg)
- **Mirror-averaging a domain state is expensive, opposite sign:**
  relaxed broken-symmetry states (the H1 FAIL states, 32 seeds):
  odd fraction 0.411, mirror averaging raises energy mean
  **+4.88** (min +0.34, max +10.36, always positive) and cuts
  mean|phi| 0.922 -> 0.574. Same operation that *releases* 4.77
  units on a noisy vacuum *costs* 4.88 on a domain state: erasing
  the odd part pushes domains toward the top of the well. A mirror
  "correction" applied blindly to a crystallized community state
  destroys structure and the ledger shows the bill.
- Site-axis vs bond-axis: noisy symmetric MSE ratio site 0.519
  (theory 33/64 = 0.5156, 2 fixed sites) vs bond 0.499 (theory
  0.5, 0 fixed sites). Axis placement is a real, priced choice —
  no neutral mirror (seam-audit lesson, now in energy units).

## Deep analysis / outside the box
1. Three mirrors, three jobs: sign mirror swaps the vacua (choice),
   spatial mirror checks the pattern (geometry), mirror averaging
   is a controller that moves energy (accounting). Confusing
   reading a mirror with applying it is the leaky-observer error.
2. Mirror help is conditional on symmetry class, again: ratio 0.5
   when truth is even, 12x harm when truth is odd, +4.88 energy
   cost when truth is domains. Check first, mirror second.
3. Whoever holds the mirror axis holds authority: bond vs site
   changes fixed points and MSE; sign-average destroys the vacuum
   at exactly the well depth. Mirror choice belongs in the signed
   protocol, not in a diagnostic.
4. Energy accounting survives mirrors: every applied mirror has a
   measured delta_E in the ledger; unauthorized mirror = exactly
   0.0 state change. No mirror creates energy in this toy.

## Limits
Identities by construction disclosed above; 1D lattice, one regime,
sigma=0.3; HMAC toy key assumed; zero external replication.
Next falsifiable: mirror-averaging under partial symmetry
(alpha sweep, energy-cost crossover); authorized mirror refresh
with hysteresis on drifting domain states; external withheld-seed
run of `mirrors.py`.

Run: `python3 mirrors.py` · `python3 -m unittest test_sim test_mirrors -v`
<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->
# Energy Symmetry Gate — Ablation & Adversarial Stress (2026-12-25)

Sparky checks the energy door first, so nobody can pretend energy came
from nowhere — then we tried to trick the door 100,000 times.

Classical toy only. Double-well / symmetry-breaking / Higgs language is
metaphor. No physics, particle, quantum, consciousness, medical, or
real-energy claim. Zero external replication; seed sets are local.

**Result: 6/8 preregistered (A1-A8), A2/A4 FAILs kept unedited,
tests 23/23 total (5 original + 9 mirrors + 9 ablation).**
Prereg frozen before ablation code (`prereg_ablation.md`,
sha256 e74be146a586777ae37f37d90020dc3f775c25e944c14823cedd1f11db1dc45d).
Frozen original/mirror files verified unchanged before and after.
Python 3.12.3, NumPy 1.26.4. Pushed to GitHub (main `e7b3bfc`,
2026-12-25, includes all addenda in this report).

Corrections to the external draft, declared in the prereg before code:
actual `sim.py` constants are mu2=1, lam=1, vacua +/-1 (not lam=0.25,
vacua +/-sqrt(2)); A4 no-creation bar allows releasing initial stored
energy; A6 theoretical crossover is rho*=0.5 under the stated rho
definition (not 1.0).

| Arm | Measured (A / B seed sets) | Bar | Verdict |
|---|---|---|---|
| A1 wall pinning | local \|phi\| 0.914-0.931 at 20k; walls L64 4.25/3.75 (gamma0.1) rising to L512 31.5/30.4; global break <=0.125; walls gamma0.02@100k below gamma0.5@20k at every L (L512 18.75/17.38 vs 37.5/38.12) | local>=0.85, walls>=1, global<0.25, reduction | PASS |
| A2 bias threshold | h=0.01 alignment sigma0.01: 1.0/1.0; sigma0.1: 0.9375/**0.875**; sigma0.5: 0.75/0.75 | >=0.90 at sigma<=0.1, near-monotonic | **FAIL kept** (B sigma0.1 misses by one seed, 14/16) |
| A3 Taylor/parity | max full-expansion err 9.5e-17, symmetric-avg err 5.4e-17; delta0.1: +0.011025 / -0.009025, sym avg 0.010025 | <=1e-12 | PASS (identity, disclosed) |
| A4 cycle work | mean W_net tau10 +0.004/+0.004, tau100 +1.949/+2.024, tau1000 +0.619/+0.632, tau10000 +0.058/+0.059; no-creation min W_net+E_start +0.003; max closure residual 0.0021 | strictly decreasing, closure<=1.5e-4, no creation | **FAIL kept** (non-monotonic + closure; no-creation held) |
| A5 mirror vs smoothing | reflection max \|dE\| 3.6e-15; smoothing noisy vacuum -2.07/-2.21, multi-domain +0.124/+0.108 (always positive), kink -0.224, clean 0.0 | reflections<=1e-13, sign split | PASS (reflection/closure identities disclosed) |
| A6 estimator crossover | ratio rho0 0.513/0.508; crossover rho* 0.491/0.493 | ratio 0.5+/-0.03, rho* in [0.475,0.525] | PASS |
| A7 adversarial gate | 100,000/100,000 unauthorized rejected (missing/forged/replay/dust/nonfinite, 20k each); state diff exactly 0.0, ledger diff 0.0; positive control accepted once, its replay refused | exact zero | PASS |
| A8 integrator order | mean max rel drift dt0.01 3.3e-6/3.5e-6 -> dt0.08 2.12e-4/2.25e-4; mean slope 1.998/1.999 | monotonic, slope 2+/-0.25 | PASS |

## What the FAILs teach

**A2:** a tiny bias (h=0.01) selects the vacuum reliably only when the
initial noise is small. At sigma0=0.1 it aligned 15/16 (A) and 14/16
(B) — the prereg bar was 0.90 on both sets, so B fails by one seed.
At sigma0=0.5 alignment is only 0.75: large initial domains resist a
small constant pressure. Whoever holds the bias holds the vacuum
choice only if the system has not already crystallized loudly.
Monotonicity itself held within the allowed one-seed inversion.

**A4:** quasistatic intuition was wrong in an instructive direction.
The fastest reset (tau=10) is nearly free of net work (+0.004) because
the dynamics has no time to dissipate or relax back; an intermediate
reset (tau=100) costs the most (+1.95/+2.02) because the field relaxes
toward the vacuum during the ramp and the gate must pay again; the
slowest reset (tau=10000, +0.058) approaches the fast limit from
above. Net work is non-monotonic in ramp duration — a hysteresis
*hump*, not a floor that decreases monotonically. No cycle created
energy: minimum W_net + E_start = +0.003 over all seeds/taus.
Separately, ledger closure residual reached 0.0021, above the frozen
1.5e-4 bar: damped-Verlet splitting drift over 8,000-18,000 steps is
larger than the open-ledger residual measured over 2,000 steps in the
original arm. The accounting terms are separated and published; the
bar was too tight for the horizon. Both reasons stay in the FAIL.

## Honest scope

A3 and the reflection/closure parts of A5 are identities of the
defined model — they diagnose H6 (omitted cubic term) and verify the
implementation, they are not discoveries. A6's crossover is geometry
arithmetic confirmed by simulation. The scored empirical content is
A1 (wall pinning scales with L, coarsening is slow), A2 (bias
selection threshold depends on initial noise), A4 (non-monotonic
reset work, no creation), A7 (token binding survives 100k attacks
including replay and dust), and A8 (Verlet drift scales as dt^2,
slope 1.998; note max drift at baseline dt=0.02 was 1.95e-5 A /
2.15e-5 B, the B max slightly above the 2.0e-5 closed-arm bound
stated in prereg section 4, while A8's own pass bar was
monotonicity + slope — disclosed, score unchanged).

Three layers stay separated: numerical (A1/A4/A8 drift, pinning,
hysteresis), estimator (A5/A6 smoothing and mirror averaging help or
harm by symmetry class), control (A7 authority gate; diagnostics
never hard-refuse, unauthorized writes change exactly nothing).

## Limits and next falsifiable

1D lattice, parameters by construction, HMAC toy key assumed, local
seed sets only, zero external replication — the bottleneck remains
one outside withheld-seed run. Next: A4 reset-work hump location vs
gamma/kappa sweep under a new prereg; A2 bias threshold vs sigma0
finer grid with more seeds; closure-residual scaling vs horizon/dt
to price the ledger honestly; external runner bundle.

Run: `python3 ablation.py` (~3.5 min) ·
`python3 -m unittest test_sim test_mirrors test_ablation -v`
Files: `prereg_ablation.md`, `ablation.py`, `test_ablation.py`,
`results_ablation.json`, `results_ablation.md` in
`~/workspace/energy-symmetry-gate/`. Pushed (main `e7b3bfc`).

## Monte Carlo uncertainty addendum (2026-12-25)

Preregistered separately (`prereg_mc.md`, frozen before code,
sha256 c325bc35...): **4/5, MC1 FAIL kept, tests 28/28 total.**
M=512 paired initial conditions (common random numbers across bias),
sigma0=0.10, gamma=0.20, 20000 steps; estimator M=4096.

- Alignment vs bias h: 0.475 (h=0), 0.545 (0.001), 0.645 (0.003),
  0.844 (0.01), 1.000 (0.03). At sigma0=0.50: 0.703 (h=0.01),
  1.000 (h=0.03). Monotonic in h.
- MC1 FAIL kept: Wilson 95% CI at h=0.01 is [0.810, 0.873],
  width 0.063, missing the frozen width bar < 0.06 by 0.003, so
  per the frozen kill criterion no formal alignment claim is made.
  Descriptively the interval sits entirely below the old A2 bar
  0.90: the A2 miss (14/16 B, 15/16 A) was not bad luck at n=16 —
  at M=512 the point estimate is 0.844, and n=16 Wilson width
  (0.325) was far too wide to see it. Bias h=0.03, not 0.01, is
  the reliable selector in this regime (512/512 both sigma0).
- Walls at h=0: mean 4.56, sd 1.61, median 4, q90 6, max 10,
  P(walls>=1)=0.996, bootstrap mean CI [4.42, 4.70]. Local
  |phi| 0.923: symmetry breaks locally, walls pin globally.
- Paired walls h=0.03 minus h=0: mean -4.50, bootstrap CI
  [-4.65, -4.36], reduced in 99.4% of pairs, increased in 0%.
- Estimator: mirror/raw MSE ratio 0.502 at rho=0 (bootstrap CI
  [0.499, 0.504]), 1.002 at rho=0.5, 2.505 at rho=2; crossover
  rho*=0.498 vs theory 0.5. Uncertainty at M=4096 is ~0.005 wide:
  the A6 crossover was already precise; the bias number was not.
- Wilson width scaling: n=16: 0.325, 64: 0.177, 256: 0.089,
  512: 0.063; ratio 16/512 = 5.17 (sqrt(32)=5.66 ideal).

Run: `python3 mc.py` (~2.2 min) ·
`python3 -m unittest test_sim test_mirrors test_ablation test_mc -v`
Files: `prereg_mc.md`, `mc.py`, `test_mc.py`, `results_mc.json`,
`results_mc.md`. Pushed (main `e7b3bfc`).

## Monte Carlo threshold-curve addendum (2026-12-25)

Preregistered separately (`prereg_mc2.md`, frozen before code,
sha256 3b440d0a...): **6/6, tests 34/34 total.** M=2048 paired
initial conditions, fresh seed base 25240000 (never used before in
this repo), sigma0=0.10 curve h in {0, 0.005, 0.01, 0.013, 0.016,
0.019, 0.022, 0.025, 0.03}, sigma0=0.50 at h in {0.01, 0.03},
gamma=0.20, 20000 steps. Classical toy only, no physics claim.
The MC 4/5 result and MC1 FAIL are unchanged; this addendum fixes
the design (sample size + grid density), it does not move old bars.

- Why MC1 failed: Wilson width at p~0.844 is ~2*1.96*sqrt(p(1-p)/M)
  = 0.063 at M=512 vs the frozen <0.06 bar — underpowered by design.
  At M=2048 the width halves as predicted: alignment at h=0.01 is
  0.865, Wilson 95% CI [0.849, 0.879], width 0.030, upper bound
  below 0.90 (T1 PASS). The old A2 0.90 bar at h=0.01 is now
  formally excluded on fresh seeds, consistent with MC's 0.844
  (intervals overlap; no pooling was preregistered, none done).
- Threshold curve (T2/T3 PASS): alignment 0.491 (h=0), 0.708
  (0.005), 0.865 (0.01), 0.931 (0.013), 0.971 (0.016), 0.990
  (0.019), 1.000 (0.022, 0.025, 0.03). Monotonic. h90 = 0.0116 by
  linear interpolation, paired-bootstrap 95% CI [0.0110, 0.0121]
  (width 0.0011, bar 0.008), split-half 0.0118 vs 0.0114 (diff
  0.0005, bar 0.006). The reliable selector is h~0.019-0.022, not
  0.03: the earlier grid's 3x hole hid how close h90 sits to 0.01.
- Threshold is a distribution (T4 PASS): per-IC first-crossing
  q50=0.005, q75=0.01, q90=0.013, q95=0.016, none censored by
  h=0.03; non-monotone fraction 0.031 (about 1 in 32 ICs aligns
  then flips back at larger h), so per-IC threshold language
  survives with that caveat.
- Sign alignment is not wall clearing (descriptive, declared in
  prereg): at h=0.013 (nearest grid point to h90) 92.9% of aligned
  states still carry >=2 domain walls, mean walls 3.50. Walls clear
  much later than the mean sign aligns: mean walls 2.08 at h=0.019,
  0.61 at 0.022, 0.079 at 0.03 (exploratory interpolation puts
  mean-walls=0.5 near h~0.023, roughly twice h90). Two thresholds,
  not one: choosing a vacuum sign is cheap; removing the walls
  costs about double the bias. Any "selector" claim must say which.
- Walls replicate (T5 PASS): h=0 mean 4.63, P(walls>=1)=0.996;
  paired h=0.03 minus h=0 mean -4.55, bootstrap CI [-4.62, -4.48],
  reduced in 99.2% of pairs, increased in 0.05%.
- Noise shifts the curve right (T6 PASS): sigma0=0.50 alignment at
  h=0.01 is 0.722 vs 0.865, paired diff -0.143, CI [-0.161, -0.126];
  at h=0.03 both sigma0 saturate at 1.000.
- Descriptive logistic fit vs log10(h) implies h90=0.0101 vs the
  preregistered interpolation 0.0116: the curve is steeper than
  logistic-in-log-h near saturation, so model-based thresholds
  would understate h90 by ~13% here. Interpolation stays primary.

Limits: 1D lattice, parameters by construction, alignment defined
by mean sign (a state can align with walls intact, as measured),
local fresh seeds only, split-half is internal replication, zero
external replication — still the bottleneck. Next falsifiable:
wall-clearing threshold curve (P(walls=0) vs h) under its own
prereg; h90 vs gamma/kappa/L scaling; external withheld-seed run
of mc2.py.

Run: `python3 mc2.py` (~6.2 min) ·
`python3 -m unittest test_sim test_mirrors test_ablation test_mc test_mc2 -v`
Files: `prereg_mc2.md`, `mc2.py`, `test_mc2.py`,
`results_mc2.json`, `results_mc2.md`. Pushed (main `e7b3bfc`).

## Energy wave addendum (2026-12-25)
Question (Jean): launch an energy wave by switching calibration,
magnetic by inverting calibration? Preregistered `prereg_wave.md`
(frozen + hashed before code, pilot disclosed), classical toy,
gyroscopic magnetic analog only, no physics/real-energy claim.
**8/8 both seed sets, tests 9/9 new (43/43 total).** Step inversion
of left-half bias launches a front (probe early 0.00016, late
0.0673), switch work +5.081 ledgered, residual 3.2e-6. Resonant
kappa switching at 2*omega gains 7.83x = 1 + ledgered work/E0
(6.831); off-resonance 1.05x, sham 1.0000x — the switch is the
power supply. Magnetic inversion mirrors handedness exactly
(diff 0.0, L flips) but same-IC inversion keeps L sign: direction
reversal needs state mirroring too, calibration alone swaps branch
frequencies. Magnetic term does zero work (drift < 4e-12).
Unauthorized switch diff exactly 0.0; observer diff 0.0, leaky
0.262; sham switch no wave. Kills K-W1..K-W3 not triggered.
Limits: 1D, by construction, analog only, zero external
replication. Next: B-sign interface mode conversion, damped
switch-rate Pareto, external withheld-seed run.

## Noise-on-wave addendum (2026-12-25)
Question (Jean): add noise to the wave, more effective?
Preregistered `prereg_noise_wave.md` (frozen + hashed before
code), classical toy, no physics/real-energy claim. **6/8 both
seed sets, NW2/NW3 FAILs kept, tests 4/4 new.**
Linear arm: raw probe RMS 0.029 -> 0.036/0.037 (sigma=0.03) ->
0.077/0.080 (sigma=0.1), but coherent SNR falls 13.6 -> 1.36 ->
0.41; noise energy ledgered, scales sigma^2, exceeds switch work
at sigma=0.1 (2.91 vs 2.52); efficiency 0.91x at sigma=0.03
(NW2 bar <0.5x missed, kept), 0.46x at sigma=0.1. Parametric
pump jitter-robust: gain clean 8.80 -> 6.54/5.99 at sigma_t=0.3
(NW3 bar <0.5x missed, kept; monotonic held); kappa noise hurts
(7.95/7.81). Observer noise diff exactly 0.0, MSE = sigma^2.
Nonlinear arm: intermediate Langevin noise unpins walls —
T=0 positive fraction 0.51/0.48, walls 4.6; T=0.03 optimum
0.86/0.84, walls 1.2/1.3; T=0.4 order collapses, walls 17.
Noise helps stuck nonlinear doors, never fuels a linear wave.
Limits: 1D, by construction, zero external replication. Next:
T-optimum scaling prereg, jitter half-gain threshold, external
withheld-seed run.

## Deep synthesis: noise + Planck + mirror + light (2026-12-25)
Scores: noise-wave 6/8 (NW2/NW3 FAILs), Planck gate 7/8 (PG3 FAIL),
mirror-follow 8/8, light-mirror 8/8. One law across all four:
**modulation is a contract about what follows it.** Noise added to a
linear wave is paid amplitude, not effectiveness (SNR 13.6->0.41);
the same noise unpins nonlinear walls (0.51->0.86 aligned) inside a
window. A deadband gate buys abstention, never accuracy, and 2sigma
is not protective (3.3sigma is, here). A calibrated mirror follows
and reports at oracle level; a wrong mirror is worse than none, and
a flipped report absorbs nothing. Chop/mirror/combined each cancel
only backgrounds that do not follow the modulation. Authority stays
outside geometry in every arm: forged/unauthorized diff exactly 0.0.
Next falsifiable: confidence-gated mirror report, q/sigma scaling vs
cadence, chop-rate vs 1/f drift, T-optimum scaling, external
withheld-seed replication (still the bottleneck).

## Cascade flash hologram addendum (2026-12-25)
Question (Jean): cascade inside the wave, symmetry flash, traceable
holographic recordings? Preregistered `prereg_cascade_flash.md`
(frozen + hashed before code), classical toy only (1D lattice wave,
parity projection, Fourier phase-shifting hologram analog), no
physics/optics/real-energy claim. **A 6/8 (FAILs CF1, CF5),
B 5/8 (FAILs CF1, CF4, CF5), FAILs kept, tests 5/5 new.** Cascade: CF1 FAIL both sets, peak ratio 1.12 vs bar >1.5,
~440/512 sites fired, ledger closure max residual 0.0025; CF3 gain
per ledgered energy 22.6 vs sham 2.0 (~11x); exploratory theta=0.6
peak 1.88, theta=0.8 peak 2.99 — amplification bought with ledgered
work, triggers saturate. Flash: CF4 PASS A / FAIL B (sham snapshot
metric flaw, kept); CF5 FAIL both, symmetric MSE ratio 0.497/0.501
but odd harm 1.38 at sigma=0.3 vs bar >2, exploratory 8.5 at
sigma=0.1, 89 at sigma=0.03. Hologram: CF6 reconstruction 1.000
clean / 0.997 at sigma=0.1 / single-frame 0.37; CF7 seal catches
tamper/forged/replay 100/100; CF8 unauthorized and read-only diff
exactly 0.0. Law: a cascade is small paid switches the wave throws
itself, efficient only in place/in phase; a flash is a one-shot
parity contract; a recording is traceable when phase diversity makes
it reconstructable and a seal makes every copy checkable. Limits:
1D, by construction, zero external replication. Next: windowed
cascade Pareto prereg, flash harm-vs-sigma frontier, hologram
frame-loss, external withheld-seed run.

## Wave delay propulsion addendum (2026-12-25)
Question (Jean): wave movement + time delays for higher propulsion?
Preregistered `prereg_wave_delay.md` (frozen + hashed before code,
sha256 b2633b48..., content unchanged on integration), classical toy
only (phased-array phasor analog, propulsion = momentum-flux proxy
I*cos(theta) at fixed total emitted power), no physics/spacecraft/
real-energy claim. **8/8 both seed sets, tests 6/6 new, 75/75 total.**
Optimal delay recovers coherent 256=N^2 at N=16 theta=20deg (123x vs
zero-delay 2.07 near array null, disclosed); reversed 1.28 < zero;
sham 0.063/0.073 of optimal; quantization 2-bit 0.811 / 1-bit 0.398;
jitter sigma 0.25/0.5/1.0 retains 0.942/0.786/0.385; thrust per paid
energy = N; true delay vs phase shift broadband 2.75x; 100 forged
delay changes and read-only observer diff exactly 0.0. Law: delay
aims paid energy, never creates it; precision is the price, sign is
authority. Limits: far-field phasor toy, unit amplitudes, no coupling/
losses, zero external replication. Next: amplitude taper vs sidelobe
leakage, delay + mirror-follow closed loop, external withheld-seed run.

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
