<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->
# Preregistration: Ablation & Adversarial Stress Addendum

* Repository: `sparkainlp-x/energy-symmetry-gate`
* Status: FROZEN BEFORE `ablation.py` AND `test_ablation.py` (2026-12-25)
* Author: Jean-Francois Brisson (Spark AI NLP, Fredericton, NB)
* Licence: AGPL-3.0-only

5-year-old sentence: Sparky checks the energy door first, so nobody can
pretend energy came from nowhere — now we try to trick the door 100,000
times and write down every result, good or bad.

## 1. Scope and epistemic boundary

Classical toy only: a 1D double-well potential used strictly as a
symmetry-breaking and ledger-accounting metaphor. No claim about
particles, the Higgs field, CERN, quantum mechanics, cosmology, nature,
brains, consciousness, medicine, or real-world energy generation.
Zero external replication (seed sets below are local, not an outside
runner).

Immutability: `prereg.md`, `results.json`, `prereg_mirrors.md`,
`results_mirrors.json` MUST NOT be modified by this addendum. Their
SHA-256 hashes at freeze time are recorded in `results_ablation.json`
and re-verified after the run. Original 6/8 (H1/H6 FAILs kept) and
mirrors 8/8 stand untouched; A1-A8 are scored separately. Any FAIL is
committed unedited; bars are not moved after seeing results.

## 2. Corrections to the external draft (declared before code)

The pasted draft assumed V(phi) = -mu^2 phi^2 + lambda phi^4 with
mu^2=1, lambda=0.25, vacua +/-sqrt(2). The actual `sim.py` defines
V(phi) = -0.5*mu2*phi^2 + 0.25*lam*phi^4 with mu2=1, lam=1, kappa=0.5,
dt=0.02, vacua phi=+/-1, V(v)=-0.25. This prereg uses the actual code
constants throughout; all Taylor coefficients, thresholds, and the
global-break bar (|mean phi| > 0.5, i.e. > 0.5*v) follow from v=1.

Two further draft flaws are corrected here, before code:
- A4: net cycle work can be negative by at most the initial stored
  energy E_start (releasing it is not creation). The no-creation bar is
  W_net >= -E_start - 1e-4 per seed, not W_net >= -1e-5.
- A6: with rho = odd-component power per site / sigma^2, mirror
  averaging MSE = rho*sigma^2 + sigma^2/2 vs raw MSE = sigma^2, so the
  theoretical crossover is rho* = 0.5, not 1.0.

## 3. Model, seeds, dynamics

Lattice L sites, periodic, field phi, momentum pi.
E = 0.5*sum(pi^2) + sum(-0.5 phi^2 + 0.25 phi^4)
  + 0.5*kappa*sum((phi_{i+1}-phi_i)^2), kappa=0.5.
Force_i = phi_i - phi_i^3 + kappa*(phi_{i+1}-2 phi_i+phi_{i-1}) (+ bias h
where stated).

Relaxation dynamics (A1, A2, domain states): semi-implicit Euler as in
`sim.relax`: pi += dt*(force+h); pi *= (1-gamma*dt); phi += dt*pi,
dt=0.02. Closed dynamics (A8): velocity Verlet, gamma=0.
Batch vectorisation over trajectories must reproduce the scalar update
exactly in exact arithmetic; a unit test checks batch vs scalar.

Seed sets (16 each, frozen):
SEED_SET_A = [101,103,107,109,113,127,131,137,139,149,151,157,163,167,173,179]
SEED_SET_B = [211,223,227,229,233,239,241,251,257,263,269,271,277,281,283,293]
Initial draws: np.random.default_rng(seed).normal(scale=sigma0, size=L),
paired across swept parameters within an arm unless stated otherwise.
Environment (Python/NumPy versions, platform) recorded in results.

## 4. Ledger decomposition

Every scored transition logs separated terms where applicable:
dE_ham (Hamiltonian change), dE_bath (damping dissipation, >=0 out),
dE_proj (projection/smoothing energy shift), dE_gate (authorized
external work in). Closure residual
R = |dE_ham - (dE_gate - dE_bath + dE_proj)| with sign conventions
stated per arm in results. Closed arms: max relative drift
<= 2.0e-5 at baseline dt (A8 reports the dt scaling). Open arms:
cumulative closure residual <= 1.5e-4 (A4) or <= 1e-12 for single
projection steps (A5, identity by construction, disclosed).

## 5. Hypotheses A1-A8 (bars frozen)

### A1 Domain-wall pinning (H1 diagnosis)
Unbiased quench, sigma0=0.01, L in {64,128,256,512},
gamma in {0.02,0.10,0.50}, snapshots at T=20,000 and T=100,000 steps.
Walls = periodic sign changes #{i: phi_i*phi_{i+1} < 0}.
Pass (both seed sets): (i) mean local |phi| >= 0.85 for every
(L,gamma) at T=20,000; (ii) mean walls >= 1.0 and global-break rate
(|mean phi| > 0.5) < 0.25 for every L with gamma >= 0.10 at T=20,000;
(iii) for every L, mean walls(gamma=0.02, T=100,000) strictly less
than mean walls(gamma=0.50, T=20,000).

### A2 Bias selection threshold (H1 recovery)
L=64, gamma=0.20, T=20,000, h in {0,1e-4,5e-4,1e-3,5e-3,1e-2},
sigma0 in {0.01,0.10,0.50}, paired initial draws across h.
Alignment = fraction sign(mean phi) = sign(h) (for h=0, fraction
mean phi > 0, reported only).
Pass (both sets): for each sigma0, no adjacent-h alignment drop
greater than 2/32 seeds (combined sets) / 1/16 (per set) for h>0
steps, and alignment >= 0.90 at h=1e-2 for sigma0 <= 0.10.

### A3 Anharmonic remainder and parity cancellation (H6 diagnosis)
Uniform phi = 1+delta, delta in {+/-1e-3,+/-1e-2,+/-5e-2,+/-1e-1},
per-site potential change. Exact expansion:
dV = delta^2 + delta^3 + 0.25*delta^4 (quadratic delta^2, cubic
delta^3, quartic 0.25 delta^4); symmetric +/- average = delta^2 +
0.25 delta^4 (cubic cancels).
Pass: full expansion and symmetric average match simulation within
1e-12 at every delta. (Identity check, disclosed unscored as
discovery; it diagnoses H6 as an omitted-cubic-term error.)

### A4 Quasistatic cycle work and hysteresis floor
Per seed (both sets): fall from phi~N(0,0.01), pi=0, damped Verlet
gamma=0.20, 8,000 steps; E_fall = dissipated bath energy, E_start
recorded. Reset over tau in {10,100,1000,10000} steps: each step an
authorized external translation delta = -phi_vacuum/tau is applied
(gate work = measured dE_ham of the displacement), followed by one
damped Verlet step (bath loss measured); final projection phi->0,
pi->0 ledgered as gate work. W_reset = total gate work;
W_net = W_reset - E_fall.
Pass: (i) no creation: W_net >= -E_start - 1e-4 for every seed and
tau; (ii) mean W_net strictly decreases as tau increases
10 -> 100 -> 1000 -> 10000 (both sets); (iii) ledger closure
residual <= 1.5e-4 per cycle.

### A5 Isometric mirrors vs non-isometric smoothing work
States (L=64): clean vacuum phi=1; noisy vacuum phi=1+N(0,0.2) per
seed; single kink phi_i=tanh((i-32)/2); multi-domain relaxed state
per seed (gamma=0.20, 4,000 steps, sigma0=0.01). Operators: sign
mirror -phi, bond-axis spatial mirror phi_{L-1-i} (momentum mirrored
likewise, pi=0 here), neighbour smoothing P_b(phi)_i=(phi_i+phi_{i+1})/2
(note: smoothing operator, not an idempotent projection, and not the
mirror average of mirrors.py).
Pass (both sets): (i) reflections |dE_ham| <= 1e-13 on every state
(identity, disclosed); (ii) mean smoothing dE_proj < 0 on noisy
vacuum and > 0 on multi-domain states; (iii) single-step closure
residual <= 1e-12 (identity, disclosed).

### A6 Mirror-averaging estimator crossover
L=64, sigma=0.3. Truth = even signal (bond-mirror-even, RMS 1) + odd
component (bond-mirror-odd, per-site power rho*sigma^2),
rho in {0,0.25,0.5,0.75,1.0,1.25,1.5,2.0}; observation = truth +
N(0,sigma^2), paired noise/directions across rho. Estimators: raw
observation vs bond mirror average. MSE per site vs truth.
Pass (both sets): (i) MSE ratio at rho=0 within 0.50 +/- 0.03;
(ii) empirical crossover rho* (linear interpolation of ratio=1)
within +/-5% of theory 0.5, i.e. in [0.475, 0.525].

### A7 Adversarial gate, replay, and dust fuzzing
Token = HMAC-SHA256(secret, "op:amount:step:state_hash") binding
operator id, amount, step index, and SHA-256 of the current phi bytes.
Gate rejects fail-closed: missing tag, forged tag, replayed token
(valid for an earlier step/state), sub-ULP dust amount 1e-16 without
valid token, non-finite amount (NaN/+inf/-inf). 100,000 unauthorized
attempts, 20,000 per vector, against a fixed state and ledger.
Positive control (not counted): a correctly bound token is accepted
exactly once, proving the gate is not refuse-everything.
Pass: every attempt rejected, bit-exact state diff 0.0 and ledger
diff 0.0 across all 100,000 attempts; positive control accepted.

### A8 Integrator convergence order
Closed velocity Verlet, gamma=0, L=64, phi=1+N(0,0.1), pi=N(0,0.1),
dt in {0.01,0.02,0.04,0.08}, fixed horizon T=40 (steps 4000/2000/
1000/500). Metric: max_t |E(t)-E(0)|/|E(0)| per seed.
Pass (both sets): mean drift strictly increases with dt, and mean
slope mean_k log2(drift(2dt)/drift(dt)) within 2 +/- 0.25
(theoretical Verlet order p=2).

## 6. Artifacts and execution

```
python3 ablation.py                    # A1-A8 -> results_ablation.json/.md
python3 -m unittest test_ablation -v   # invariant/unit checks
python3 -m unittest test_sim test_mirrors test_ablation -v
```
Outputs write exclusively to results_ablation.json/.md. FAILs kept
verbatim in results and in the local report. No push without Jean's
explicit word.
