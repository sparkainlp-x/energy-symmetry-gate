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
