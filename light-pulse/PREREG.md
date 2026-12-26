<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->

# Light-pulse preregistration — frozen before code (2026-12-26)

Classical toy only. "Light", "fatigue", "rest", "crystallization" are
mechanism labels/metaphors. No claim about eyes, brains, consciousness,
real optics/physics, or medical benefit.

Idea (Jean, dictated): light on = we see; light off = we rest; light on
again = we see clearly with less fatigue. Test mathematically whether
on/off light shots keep a better reading + deep recalibration, and
whether light can carry a new symmetry / crystallization.

## Equal-budget rule (the honest test)
Every comparison holds total light energy fixed: sum of intensity over
time is identical for pulsed and continuous arms. Pulsed arm concentrates
the same energy into ON steps (intensity 1/duty). Any pulsed win must
come from timing/fatigue/recalibration, never from more photons.

## Seeds
Two disjoint fresh sets, 64 seeds each: A = 71001..71064,
B = 72001..72064. Identical verdicts required per claim per set.
FAILs kept, bars never moved after seeing results.

## L1 — Pulsed vs continuous reading with fatigue
Signal: random walk, step sd 0.05, T=600. Reader gain g starts 1.
ON step at intensity I: g decays toward 0.25 at rate 0.02*I per step.
OFF step: g recovers toward 1 at rate 0.06 per step.
Observation (ON only): y = g*x + eps, eps sd = 0.30/sqrt(I); estimator
divides by known g, Kalman-style update, predicts (holds) in dark.
Metric: MSE of estimate vs x over all steps.
Arms: continuous (duty 1); pulsed duty {0.1,0.25,0.5,0.75} x period
{2,10,25,100}; sham random on/off same duty/energy (duty 0.25,
period-matched count); sham no-recovery (g never recovers in dark).
Claims (per set):
- L1.1 best pulsed MSE <= 0.85 x continuous MSE.
- L1.2 best duty cycle is interior (not 0.1, not 1.0).
- L1.3 mean gain just after a dark interval > mean gain just before it
  (re-illumination clarity), best pulsed arm, margin >= 0.05.
- L1.4 too-fast pulsing (period 2, best duty) MSE >= 1.10 x best pulsed.
- L1.5 too-slow pulsing (period 100, best duty) MSE >= 1.10 x best pulsed.
- L1.6 periodic best-duty/period beats random sham same duty/energy
  by >= 5% MSE.
- L1.7 no-recovery sham MSE >= 1.15 x best pulsed (rest is the mechanism).

## L2 — Light-carried symmetry / crystallization
64 agents in R^8, 4 meaning-homes (anchors on sphere radius 3),
assigned home per agent. T=200 steps, agent noise sd 0.08/step.
ON steps (duty 0.5, intensity 2; equal energy all arms): pull toward
pattern target with strength 0.08*I. Arms: (a) correct symmetry pattern
(assigned anchor); (b) pattern-free light (pull to global mean);
(c) wrong symmetry (permuted anchors), ungated; (d) wrong symmetry,
confidence-gated: pattern accepted only if template-match statistic
(cosine of pattern centres vs stored centres, best permutation) >= 0.9,
else light carries no pattern (no pull); (e) correct pattern in dark
(carrier off: no pull); (f) no light.
Metrics: order = 1 - MSE(agent, assigned anchor)/MSE at t0;
diversity = mean pairwise distance of cluster centres / anchor pairwise.
Claims:
- L2.1 correct pattern order >= pattern-free order + 0.15.
- L2.2 correct pattern diversity >= 0.85 (homes stay distinct).
- L2.3 wrong ungated order <= no-light order - 0.10 (wrong symmetry hurts).
- L2.4 gated wrong pattern: accepted count == 0 and final state exactly
  equal to no-light arm (same seeds) — poison changes nothing.
- L2.5 pattern-in-dark final state exactly equal to no-light arm.
- L2.6 pattern-free light diversity <= correct-pattern diversity - 0.15
  (light without symmetry melts homes together).

## L3 — Dark recalibration depth
Mirror with true gain 0.7, lag 3, noise sd 0.3; estimator starts with
gain estimate 1.0. Signal random walk sd 0.05. Recalibration block of
length Ld in {0,2,5,10,20,40,80}: dark arm probes a known reference
(no signal contamination), gain estimate = mean ratio with probe noise;
illuminated arm recalibrates on live signal (contaminated by drift +
unknown signal level, biased). After block, reading resumes T=300 with
calibrated gain; signal drifted during block (staleness cost).
Metrics: |gain_est - 0.7|; post-block reading MSE.
Claims:
- L3.1 dark recalibration (best Ld>0) gain error <= 0.5 x illuminated
  gain error at same Ld.
- L3.2 interior optimum: best post MSE at Ld in {5,10,20,40}, not 0/80.
- L3.3 too-long dark (Ld=80) post MSE >= 1.10 x best-Ld post MSE.
- L3.4 dark recalibration best post MSE <= 0.85 x no-recalibration (Ld=0).
- L3.5 sham: dark wait with no recalibration post MSE >= 1.10 x best dark.
