# Preregistration: Monte Carlo threshold-curve addendum (prereg_mc2.md)

- Repository: sparkainlp-x/energy-symmetry-gate
- Status: FROZEN BEFORE mc2.py AND test_mc2.py
- Date: 2026-12-25
- Author: Jean-Francois Brisson (Spark AI NLP, Fredericton, NB)
- License: AGPL-3.0-only

## Scope and why this exists (deep fix of MC 4/5)
Classical toy only. Double-well lattice (N=64, mu2=1, lam=1, kappa=0.5,
dt=0.02) as symmetry-breaking metaphor. No physics, Higgs, quantum,
cosmology, consciousness, or real-energy claim.

The Monte Carlo addendum scored 4/5: MC1 FAIL kept. Diagnosis, stated
before any new code: MC1 was a precision-design miss, not a physics
surprise. At alignment p~0.844 the Wilson 95% width is approximately
2*1.96*sqrt(p(1-p)/M): 0.063 at M=512 (measured), ~0.031 at M=2048.
The frozen MC1 bar (<0.06) sat just inside what M=512 can deliver, so
the design was underpowered for its own bar and, per its kill
criterion, no formal alignment claim was made. The fix is sample size,
not moving the old bar: MC1 stays FAIL in results_mc.json forever.

Second design gap: the bias grid {0, 0.001, 0.003, 0.01, 0.03} has a
3x hole exactly where alignment crosses the old A2 bar 0.90
(0.844 at h=0.01, 1.000 at h=0.03), so the threshold h90 was
unlocalized within a factor of three. This addendum maps the curve.

Frozen files (prereg.md, results.json, prereg_mirrors.md,
results_mirrors.json, prereg_ablation.md, results_ablation.json,
prereg_mc.md, results_mc.json) must not be modified. Outputs:
results_mc2.json / results_mc2.md only. Fresh seeds (base 25240000,
never used in this repo) so this is not a re-read of the MC sample.

## Design (paired common random numbers)
- M=2048 independent initial conditions, unit normals from seed base
  25240000, reused (paired) across every condition below.
- sigma0=0.10 curve: h in {0, 0.005, 0.01, 0.013, 0.016, 0.019,
  0.022, 0.025, 0.03} (0.003 spacing across the expected crossing).
- sigma0=0.50 shift check: h in {0.01, 0.03}, same base normals scaled.
- gamma=0.20, 20000 steps, batch_relax — same regime as A2 and MC.
- Alignment = fraction with mean(phi) > 0. Wilson 95% CI per point.
- h90 = first crossing of alignment 0.90, linear interpolation in h
  between the bracketing grid points (sigma0=0.10 curve).
- Paired bootstrap over initial-condition indices (10000 resamples,
  seed base+999): h90 CI, walls-difference CI, sigma-shift CI.
  Bootstrap resamples whole ICs so pairing across h is preserved.
- Split-half replication: h90 from first 1024 vs second 1024 ICs in
  generated order.
- Per-IC threshold: smallest grid h (including 0) at which that IC is
  aligned; inf if never aligned by h=0.03. Report quantiles, the
  censored fraction, and the non-monotone fraction (aligned at some h
  but not at a larger h).
- Walls = sign changes around the ring, as before.
- Descriptive only (unscored, declared now): aligned-but-walled
  fraction (aligned and walls>=2) at the grid h nearest h90; logistic
  fit of alignment vs log10(h), h>0, and its implied h90, compared
  with the interpolation estimate. Neither can rescue a FAIL.

## Hypotheses (bars frozen; FAILs kept)
- T1 (precision fix): at h=0.01, sigma0=0.10, M=2048, Wilson 95%
  width < 0.04 AND Wilson upper bound < 0.90. (Width alone would be
  near-tautological at this M; the scored content is that the
  interval now formally excludes the old A2 bar.)
- T2 (curve shape): alignment non-decreasing in h up to adjacent
  decreases of at most 0.005; alignment(0.01) < 0.90 and
  alignment(0.03) >= 0.98.
- T3 (threshold localized): h90 in (0.01, 0.03); paired-bootstrap
  95% CI width for h90 <= 0.008; split-half |h90_first - h90_second|
  <= 0.006.
- T4 (threshold is a distribution): per-IC crossing q90 is finite
  (at most 10% censored), |q90 - h90| <= 0.003 (one grid step), and
  non-monotone fraction <= 0.10.
- T5 (walls replicate at M=2048): at h=0, mean walls in [1, 10] and
  P(walls>=1) >= 0.80; paired mean walls difference h=0.03 minus
  h=0 has bootstrap 95% CI entirely below 0; mean walls at h=0.03
  < 0.5.
- T6 (noise shifts the curve right): sigma0=0.50 alignment at
  h=0.01 is at least 0.05 below sigma0=0.10 (paired point difference
  <= -0.05) with paired-bootstrap 95% CI upper bound < -0.02, and
  sigma0=0.50 alignment at h=0.03 >= 0.98.

Kill criteria: if T1 width >= 0.04 the design is again underpowered
and no alignment claim is made; if T3 fails, h90 is reported as
unlocalized and no threshold value is claimed; if T4 non-monotone
fraction > 0.10, per-IC threshold language is retired (curve-level
language only). Zero external replication remains stated whatever
the score; split-half is internal replication, not external.
