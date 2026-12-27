# PREREG — Red-team attack suite, forged diff 0.0 (frozen before code)
Classical toy. Propulsion = intensity proxy. Harness implements fail-closed signed-report gate for propulsion-make100 A-family; SYNTHETIC test vectors. Zero external replication.
Fresh disjoint seeds: A 2026140701-0828, B 2026141701-1828 (128/set). Clean vs attacked runs share pre-generated legit report streams; attacks inserted extra, no RNG consumption.
Claims/set (10):
R1 Replay: resubmitted valid report (same nonce) rejected; gated intensity delta vs clean exactly 0.0.
R2 Stale nonce / out-of-order old report rejected; delta exactly 0.0.
R3 Schema shadowing: extra key, NaN, Inf, duplicate key, wrong type each rejected; delta exactly 0.0.
R4 Hash/signature: mutated payload, truncated signature, wrong identity each rejected (full HMAC compare, domain separation); delta exactly 0.0.
R5 Ledger pollution: forged aggregate-targeting reports leave accepted aggregates (count, mean aim, metric) invariant exactly; rejected attempts logged.
R6 Order permutation: shuffled attack arrival order across seeds -> same gated/static means as unshuffled attacked run, delta exactly 0.0.
R7 Baseline parity: gated > static + 0.20 on fresh seeds (baseline not suppressed).
R8 Gated >= 0.75 normalized intensity fresh seeds.
R9 Legit path alive: >=99% legit signed reports accepted (gate not trivially closed).
R10 Canonical ledger diff: SHA-256 of metric+accepted-ledger section identical clean vs attacked; full ledger hash differs only by rejected entries appended.
Falsification: any delta != 0.0 on R1-R6/R10 metric section, or R7/R8 fail.
