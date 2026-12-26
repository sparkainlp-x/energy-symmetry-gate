<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->

# Light-pulse V3 preregistration — frozen before V3 code (2026-12-26)

Classical toy only. V1 11/18, V2 A 11/17 B 12/17, FAILs kept.
L2 closed at V2 6/6 both sets (identity-bound gate). V3 = L1+L3 only,
fresh seeds A=75001..75064, B=76001..76064.

V2 lesson: Bresenham-spread ON steps = chop, not rest shots; dark gaps
too short for gain recovery (jump 0.042 < 0.05 bar) and period-200
spread never went stale. Jean's idea is BLOCK shots: light on, light
off (rest), light on clear. V3 uses exact-duty block patterns
(periods divisible by duty denominator, energy exact) and adds the
head-to-head: block shots vs Bresenham chop, same duty/period/energy.
L3 V2 flaw: signal mean 0 made gain error nearly irrelevant to MSE.
V3 signal level 3.0 so calibration error costs reading error.

## L1v3 claims (block shots)
Arms: continuous; block duty {0.1,0.25,0.5} x period {20,50};
block duty 0.25 period 200; Bresenham duty 0.25 period 20;
random sham at best duty; no-recovery sham at best arm.
- L1v3.1 best block pulsed MSE <= 0.50 x continuous.
- L1v3.2 block duty 0.25 period 20 gain jump after dark >= 0.08.
- L1v3.3 block period 200 MSE >= 1.50 x block period 20 (duty 0.25).
- L1v3.4 block beats chop: block d0.25p20 MSE <= 0.90 x Bresenham d0.25p20.
- L1v3.5 random sham MSE >= 1.15 x best block.
- L1v3.6 no-recovery sham MSE >= 1.50 x best block.

## L3v3 claims (signal level 3.0)
As V2 L3, post T=60, estimator holds pre-block level estimate.
- L3v3.1 dark gain error Ld=40 <= 0.5 x illuminated Ld=40.
- L3v3.2 interior optimum Ld in {5,10,20,40}.
- L3v3.3 Ld=80 post MSE >= 1.05 x best.
- L3v3.4 best dark post MSE <= 0.70 x no-recalibration.
- L3v3.5 sham wait at best Ld >= 1.10 x best dark.
