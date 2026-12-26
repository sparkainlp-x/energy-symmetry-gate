# Preregistration: Monte Carlo uncertainty addendum (prereg_mc.md)

- Repository: sparkainlp-x/energy-symmetry-gate
- Status: FROZEN BEFORE mc.py AND test_mc.py
- Date: 2026-12-25
- Author: Jean-Francois Brisson (Spark AI NLP, Fredericton, NB)
- License: AGPL-3.0-only

## Scope
Classical toy only. Double-well lattice (N=64, mu2=1, lam=1, kappa=0.5,
dt=0.02) as symmetry-breaking metaphor. No physics, Higgs, quantum,
cosmology, or real-energy claim. Question: how uncertain are the bias,
domain-wall, and mirror-estimator numbers at small n (A2 failed at
14/16 = 0.875 vs a 0.90 bar), and what does a large Monte Carlo say?

Frozen files (prereg.md, results.json, prereg_mirrors.md,
results_mirrors.json, prereg_ablation.md, results_ablation.json)
must not be modified. Outputs: results_mc.json / results_mc.md only.

## Design (paired common random numbers)
- M=512 independent initial conditions, sigma0=0.10, seed base 25230000.
  Same initial condition reused across bias h in {0, 0.001, 0.003,
  0.01, 0.03} (paired), plus sigma0=0.50 at h in {0.01, 0.03}.
  gamma=0.20, 20000 steps (same regime as ablation A2).
- Alignment = fraction with mean(phi) > 0 (h>0). Wilson 95% CI.
- Walls = sign changes around the ring. Mean, sd, quantiles,
  P(walls>=1), bootstrap 95% CI of the mean (10000 resamples).
- Estimator: M=4096 signals, length 64, sigma=0.3, odd/even power
  ratio rho in {0, 0.25, 0.5, 0.75, 1.0, 2.0} (ablation A6 design).
  Mirror-averaged vs raw MSE ratio with paired bootstrap 95% CI
  (2000 resamples); crossover rho* by linear interpolation.
- Uncertainty scaling: Wilson CI width at the observed alignment for
  n in {16, 64, 256, 512} (analytic, same p-hat).

## Hypotheses (bars frozen; FAILs kept)
- MC1: alignment at h=0.01, sigma0=0.10 has Wilson 95% CI width
  < 0.06, and alignment is non-decreasing in h (paired, tolerance
  1/512). Point estimate reported whatever it is; the A2 question
  (is true p >= 0.90?) answered by whether the CI excludes 0.90,
  not scored as pass/fail on the point estimate.
- MC2: at h=0, mean walls in [1, 10] and P(walls>=1) >= 0.80.
- MC3: paired mean walls at h=0.03 strictly below h=0, paired
  bootstrap 95% CI of the difference entirely below 0.
- MC4: estimator MSE ratio at rho=0 in [0.47, 0.53] with bootstrap
  CI width < 0.05; crossover rho* in [0.35, 0.65].
- MC5: Wilson width ratio width(16)/width(512) in [3.0, 7.0]
  (approx sqrt(32)=5.66, shrunk by Wilson boundary effects).

Kill criteria: if MC1 CI width >= 0.06 the design is underpowered
and no alignment claim is made; if MC3 CI includes 0, "bias removes
walls" is retired in this regime.
