# Results — Symmetry Mirrors addendum (2026-12-25)

Classical toy only, Higgs/symmetry-breaking metaphor only, no physics
or real-energy claim. Prereg frozen before mirror code
(`prereg_mirrors.md`). Scored separately from the original 6/8
(H1/H6 FAILs kept, untouched).
**8/8 preregistered both seed sets, tests 14/14 (5 original + 9 mirror).**
n=64/arm, A 25221000+i / B 25221100+i, B replicates, sigma=0.3.

| Arm | Measured A / B | Bar | Verdict |
|---|---|---|---|
| M1 sign-mirror E invariance | max diff 1.4e-14 | <1e-12 | pass (identity) |
| M2 spatial E invariance (site+bond) | max diff 1.4e-14 | <1e-12 | pass (identity) |
| M3 dynamics equivariance 500 steps | max diff 1.8e-15 / 1.1e-15 | <1e-9 | pass |
| M4 mirror helps symmetric reading | MSE ratio 0.499 / 0.505, sham 0.523 vs mirror 0.044 | ratio in [0.35,0.65], sham worse | pass |
| M5 mirror harms odd reading | harm ratio 12.0x / 11.2x raw MSE | >5x | pass |
| M6a sign-average vacuum cost | exactly +16.0 (= N x well depth 0.25) | exact | pass |
| M6b bond-average uniform vacuum | delta_E exactly 0.0 | exact | pass |
| M6c bond-average noisy vacuum | mean delta_E -4.77 / -4.56, nonzero 100% | mean <0, >=95% nonzero | pass |
| M7 mirror gate | unauthorized x100 diff 0.0, ledger 0; authorized ledger residual 0.0 | exact | pass |
| M8 reading vs writing | read diff 0.0, write-back diff 0.126 / 0.144 | exact / >0.01 | pass |

Kills KM1-KM4 not triggered.

## Honest scope of the 8/8
M1/M2 are identities of the defined energy, M5's odd-erasure is an
identity, M6a/M6b are exact arithmetic. The scored content is that
the implementation respects them, dynamics is equivariant, the
help/harm ratios land where geometry predicts (0.5 theory), and the
gate/ledger/observer separation holds for mirror operations exactly
as for injection. This is an instrument check, not a discovery.

## Exploratory (labelled, post-prereg)
- **Mirror-averaging a domain state is expensive, opposite sign:**
  relaxed broken-symmetry states (the H1 FAIL states, 32 seeds):
  odd fraction 0.411, mirror averaging raises energy mean
  **+4.88** (min +0.34, max +10.36, always positive) and cuts
  mean|phi| 0.922 -> 0.574. Same operation that *releases* 4.77
  units on a noisy vacuum *costs* 4.88 on a domain state: erasing
  the odd part pushes domains toward the top of the well. A mirror
  "correction" applied blindly to a crystallized community state
  destroys structure and the ledger shows the bill.
- Site-axis vs bond-axis: noisy symmetric MSE ratio site 0.519
  (theory 33/64 = 0.5156, 2 fixed sites) vs bond 0.499 (theory
  0.5, 0 fixed sites). Axis placement is a real, priced choice —
  no neutral mirror (seam-audit lesson, now in energy units).

## Deep analysis / outside the box
1. Three mirrors, three jobs: sign mirror swaps the vacua (choice),
   spatial mirror checks the pattern (geometry), mirror averaging
   is a controller that moves energy (accounting). Confusing
   reading a mirror with applying it is the leaky-observer error.
2. Mirror help is conditional on symmetry class, again: ratio 0.5
   when truth is even, 12x harm when truth is odd, +4.88 energy
   cost when truth is domains. Check first, mirror second.
3. Whoever holds the mirror axis holds authority: bond vs site
   changes fixed points and MSE; sign-average destroys the vacuum
   at exactly the well depth. Mirror choice belongs in the signed
   protocol, not in a diagnostic.
4. Energy accounting survives mirrors: every applied mirror has a
   measured delta_E in the ledger; unauthorized mirror = exactly
   0.0 state change. No mirror creates energy in this toy.

## Limits
Identities by construction disclosed above; 1D lattice, one regime,
sigma=0.3; HMAC toy key assumed; zero external replication.
Next falsifiable: mirror-averaging under partial symmetry
(alpha sweep, energy-cost crossover); authorized mirror refresh
with hysteresis on drifting domain states; external withheld-seed
run of `mirrors.py`.

Run: `python3 mirrors.py` · `python3 -m unittest test_sim test_mirrors -v`
