<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->

# Light-pulse V2 preregistration — frozen before V2 code (2026-12-26)

Classical toy only, same metaphors/limits as V1. V1 scored 11/18 both
sets, FAILs kept. V2 fixes measured mechanism flaws, fresh seeds
A=73001..73064, B=74001..74064, bars frozen below.

V1 lessons driving V2:
- Duty grid rounding artifact: period 2 made duty 0.1/0.25/0.5 identical
  arms. V2 uses exact-duty Bresenham on/off patterns (energy exact).
- Gate statistic was permutation-invariant (best-permutation cosine of
  centre SET): permuted-anchor poison accepted 6400/6400. V2 gate is
  identity-bound: per-labelled-centre cosine, no permutation allowed.
- Wrong symmetry crystallized diversity (1.00) while destroying
  identity (order -0.58 vs correct 0.974, no-light -0.91). V2 claims
  that shape directly instead of V1's wrong bar.
- L3 staleness was cheated (estimator initialized at drifted truth).
  V2 estimator holds pre-block estimate; post window T=60.

## L1v2 claims
Arms: continuous; exact-duty {0.05,0.1,0.25,0.5,0.75} x period
{5,20,50}; plus duty 0.25 period 200; random sham at best duty;
no-recovery sham at best arm. Same fatigue/signal as V1.
- L1v2.1 best pulsed MSE <= 0.50 x continuous.
- L1v2.2 duty 0.25 period 20: gain after dark - gain before dark >= 0.05.
- L1v2.3 duty 0.25 period 200 MSE >= 1.50 x duty 0.25 period 20 MSE
  (too-slow = stale).
- L1v2.4 random sham MSE >= 1.20 x best pulsed.
- L1v2.5 no-recovery sham MSE >= 1.50 x best pulsed.
- L1v2.6 fast pulsing not harmful at exact duty: duty 0.25 period 5
  MSE <= 1.15 x duty 0.25 period 20 MSE (retires V1 too-fast claim).

## L2v2 claims
Same world as V1 L2. Identity-bound gate threshold 0.9.
- L2v2.1 correct order >= pattern-free order + 0.15.
- L2v2.2 gated wrong: accepted == 0 and state exactly = no-light.
- L2v2.3 gated correct: accepted == all ON steps (gate admits truth).
- L2v2.4 wrong ungated diversity >= 0.85 (crystallizes) AND
  wrong order <= correct order - 0.50 (identity destroyed).
- L2v2.5 wrong ungated order > no-light order (wrong order beats drift).
- L2v2.6 pattern-free diversity <= correct diversity - 0.15.

## L3v2 claims
Same as V1 L3 but estimator holds 0 with var 0.01 pre-block, drift
accumulates during block, post T=60.
- L3v2.1 dark gain error at Ld=40 <= 0.5 x illuminated at Ld=40.
- L3v2.2 interior optimum Ld in {5,10,20,40}.
- L3v2.3 Ld=80 post MSE >= 1.05 x best-Ld post MSE.
- L3v2.4 best dark post MSE <= 0.70 x no-recalibration.
- L3v2.5 sham wait (no recal) at best Ld >= 1.10 x best dark.
