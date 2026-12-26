<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->

# Light-pulse V4 preregistration — frozen before V4 code (2026-12-26)

Classical toy only. V1 11/18, V2 11-12/17, V3 A 6/11 B 8/11, FAILs kept.
Fresh seeds A=77001..77064, B=78001..78064.

Measured shape: chop (Bresenham d0.25p20, MSE 0.0185) beats block
shots (0.0251) despite block gain jump +0.207 — staleness costs more
than fatigue. Dark recalibration is deep and cheap: post MSE falls
monotonically to Ld 40-80, sham wait ~20x worse. Hybrid hypothesis:
chop for reading + periodic deep-rest recalibration beats either alone
at equal total energy.

Hybrid arm: duty 0.25 Bresenham period 20, but steps [160,200),
[360,400), [560,600) forced dark (deep rest); intensity rescaled so
total energy = T exactly (same photons, redistributed).

## L1v4 claims
- L1v4.1 hybrid MSE <= 0.95 x pure chop d0.25p20 MSE.
- L1v4.2 hybrid MSE <= 0.40 x continuous MSE.
- L1v4.3 gain jump after deep rest >= 0.15 (re-illumination clarity).
- L1v4.4 hybrid no-recovery sham MSE >= 1.50 x hybrid.
- L1v4.5 random sham (duty 0.25) MSE >= 1.10 x hybrid.

## L3v4 claims (signal level 3.0, as V3)
- L3v4.1 dark gain error Ld=40 <= 0.65 x illuminated Ld=40.
- L3v4.2 best Ld >= 20 (deep recalibration wins; staleness cheap).
- L3v4.3 Ld=80 post MSE <= 1.15 x Ld=40 post MSE (long dark not costly).
- L3v4.4 best dark post MSE <= 0.10 x no-recalibration.
- L3v4.5 sham wait at Ld=40 >= 5 x dark Ld=40 post MSE.
