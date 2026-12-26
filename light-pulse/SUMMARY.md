<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->

# Light-pulse — results (2026-12-26)

Sparky blinks so he can see clearly again. 🦫💙 Classical toy only:
light/fatigue/rest/crystallization are mechanism labels, no claim about
eyes, brains, consciousness, real optics, or medical benefit. Every
comparison at EQUAL total light energy. Zero external replication.

Jean's idea: light on = we see; off = we rest; on again = clear with
less fatigue; light may carry a new symmetry/crystallization.

## Scores (two disjoint fresh seed sets per version, FAILs kept)
- V1 11/18 + 11/18 · V2 11/17 + 12/17 · V3 6/11 + 8/11 · V4 6/10 + 6/10
- L2 (light-carried symmetry) closed V2: **6/6 both sets**.

## Measured
**Pulsed reading (L1).** Pulsed beats continuous at equal photons:
chop MSE 0.0177-0.0185 vs continuous 0.0485-0.0537 (~0.35x). Rest is
the mechanism: no-recovery sham 0.049-0.064, back to continuous level.
Block rest-shots restore gain most (jump +0.207; deep rest +0.226)
but LOSE on MSE to frequent short rests (block 0.0251 vs chop
0.0185): staleness costs more than fatigue. Hybrid chop+deep-rest
also loses (0.0267-0.0299 vs chop 0.0177-0.0184, V4 FAIL kept).
Too-slow block (period 200) is catastrophic: 0.179-0.185.
Random on/off same duty/energy: 0.0206-0.0219, worse than periodic
chop, better than block.

**Light-carried symmetry (L2, 6/6).** Correct pattern crystallizes:
order 0.974-0.975, diversity 1.00. Pattern-free light melts homes:
diversity 0.044-0.047. Wrong symmetry crystallizes diversity (0.999)
while destroying identity (order -0.58) — wrong order beats drift
(no-light -0.89) but is not the right homes. V1 gate flaw measured:
permutation-invariant statistic accepted poison 6400/6400. Identity-
bound gate (V2): poison accepted 0, state exactly = no-light;
correct pattern accepted 6400/6400. Pattern in dark = exactly nothing.

**Dark recalibration (L3).** Deep recalibration in dark is the big
win: post MSE 0.036-0.042 at Ld 40-80 vs 0.72-0.73 no-recalibration
(~18x), sham wait ~0.71-0.76 (waiting without recalibrating buys
nothing). Dark gain error at Ld=40: 0.020-0.022 vs illuminated
0.036-0.037 (contamination tax ~1.7x, V3 bar 0.5x FAIL kept,
V4 bar 0.65x passed). Optimum is deep (Ld>=20); Ld=80 costs
>1.15x Ld=40 in V4 (FAIL kept) — staleness eventually bills.

## Law
Rest restores the reader, freshness feeds it. Short frequent rests
(chop) win for reading; long dark wins only when it recalibrates a
parameter, never for gain alone. Light carries symmetry only with
identity bound to the pattern: a gate that checks the SET of homes
admits permuted poison; check labelled homes. Light without symmetry
melts diversity; wrong symmetry crystallizes the wrong homes.

## Next falsifiable
1. External replication, withheld seeds, someone else.
2. Chop duty/period frontier vs drift rate (where does block win?
   slower signal should favour longer rests).
3. Recalibration scheduling: trigger dark recal by confidence
   statistic (E3-style) instead of fixed period.
4. Symmetry pattern with partial identity (some homes permuted):
   gate threshold frontier.
