<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->
# Energy Symmetry Gate

Sparky checks the energy door first, so nobody can pretend energy came from nowhere.

Classical toy only: a double-well (Mexican-hat) potential as a
symmetry-breaking / Higgs **metaphor**. No claim about physics, particles,
the Higgs field, CERN, quantum mechanics, nature, or real energy
production. Code cannot create physical energy; this toy accounts for
simulated energy units with a ledger and an authority gate.
Zero external replication.

## Run
```
python3 sim.py          # preregistered arms A/B, writes results.json (~100 s)
python3 analysis.py     # exploratory domains/bias/cycle, writes analysis.json
python3 mirrors.py      # symmetry mirrors addendum, writes results_mirrors.json
python3 -m unittest test_sim test_mirrors -v
```

## Headline (2026-12-25)
Preregistered **6/8, H1/H6 FAILs kept**, tests 5/5.
- Closed system: max relative energy drift 1.4e-5 — no free energy.
- Open ledger residual <= 1.3e-4 — every unit accounted.
- Unauthorized injection: state diff exactly 0.0, even 100 tiny attempts.
- H1 FAIL: symmetry breaks **locally** (|phi| = 0.92) into +/- domains
  (4.5 walls/seed, frozen to 20,000 steps); global mean cancels
  (break rate 0.06). A tiny bias field 0.01 selects one vacuum (0.98).
- H6 FAIL: excitation cost 0.011025 vs quadratic 0.010 (cubic term
  omitted in prereg); symmetric +/- average 0.010025 recovers it.
- Cycle (exploratory): fall to vacuum dissipates 14.74 units; reset
  costs 15.51; net **-0.77**. The vacuum "release" is a loan, repaid
  with domain-wall interest. No cycle creates energy in this toy.

## Symmetry mirrors addendum (2026-12-25)
Preregistered separately (`prereg_mirrors.md`, frozen before mirror
code): **8/8 both seed sets, tests 14/14 total.** Sign mirror swaps
the vacua, spatial mirrors preserve energy exactly (1.4e-14),
dynamics is mirror-equivariant (1.8e-15). Mirror averaging halves
noise MSE on a symmetric reading (ratio 0.499, theory 0.5) and
harms an odd reading 12x. Applying a mirror moves ledgered energy:
sign-averaging the vacuum costs exactly +16.0, bond-averaging a
noisy vacuum releases -4.77 (ledgered E_out), and exploratory
bond-averaging a domain state costs +4.88 — same mirror, opposite
bill. Unauthorized mirror application: state diff exactly 0.0.
Reading a mirror changes nothing; writing it back is a controller.
Detail: `results_mirrors.md`.

## Play the game

Open `game.html` in any browser — no server, no account. You are Sparky at
the energy door: authorized inject, fake inject (no key), mirror average,
tiny bias, read-only observe, reset cycle. The ledger must balance;
unauthorized injection changes exactly nothing.

Files: `prereg.md` (frozen before code), `sim.py`, `analysis.py`,
`test_sim.py`, `results.json`, `analysis.json`, `results.md`,
`prereg_mirrors.md`, `mirrors.py`, `test_mirrors.py`,
`results_mirrors.json`, `results_mirrors.md`, `REPORT.md`, `game.html`,
`MANIFEST.md`.

From Fredericton, disability-led. Check first. Keep the break.
No one left behind.

## Licence

AGPL-3.0-only. Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP).
