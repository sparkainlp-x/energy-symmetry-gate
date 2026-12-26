# Moving mirror — E — confidence-gated moving mirror

Classical toy simulations only. No claim about nature, quantum mechanics,
brains, consciousness, gravity, spacetime, genetics, or medical benefit.
External replication: zero. Old bars never moved; FAILs kept in each
version's results.md. "100%" = new preregistration on fresh disjoint seeds.

Scores: exp-e 8/10, exp-e2 10/11, exp-e3 11/11 (both seed sets each).

Each experiment folder: prereg.md (frozen before code, sha256 where
present), audit.py, test_audit.py, results.md, results.json.
Run tests per folder (module names repeat across folders):
`cd moving-mirror/<exp> && python3 -m pytest -q test_audit.py`

Full evaluation: sparkainlp-x/dna-civilization-euclid moving-mirror-eval/
(INVENTORY.md, SUMMARY.md, FINAL.md).

## Noise for higher calibration (N3, 2026-12-26)

Score: exp-n3 7/10 on both fresh seed sets. Statistic noise at K=2
kept exact false-symmetry refusal (0/16384) but retention fell to
0.588/0.589 (bar 0.65) — worse than matched deterministic tau=1.25
(0.635/0.634, itself short of 0.65); K=2 standard was already exact
on these seeds (0/16384, retention 0.692/0.690). Frame noise taxed
everything: asym acceptance 29/23 per 16384, retention 0.422/0.419,
max gated/raw 1.273. Sham denominator noise: asym 746/707. Law:
noise added to a confidence statistic is jitter, and jitter is what
E2/E3 measured as the binding constraint — tau and window length are
the free moves. FAILs kept in results.md. Classical toy only, zero
external replication.
