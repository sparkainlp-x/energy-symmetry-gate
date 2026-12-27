# Red-team gate — SUMMARY
Classical toy. Signed-report gate integrity harness for propulsion-make100 A-family. Intensity proxy only, no physical propulsion claim. Zero external replication.
Honest scope: V9 forged check was identity-branch only; this suite implements a real fail-closed harness (HMAC domain-separated, monotonic nonce, strict schema) and attacks it. Key is published SYNTHETIC test key — tests gate logic/invariance, not key secrecy.

## Score: 10/10 + 10/10, fresh disjoint seeds 128/set, prereg frozen (PREREG.sha256)
Gated 0.821/0.822 vs static 0.176/0.176 (fresh-seed parity with V9 0.824/0.178; baseline not suppressed).
All attack deltas exactly 0.0: R1 replay, R2 stale nonce, R3 schema/NaN/Inf/duplicate/type, R4 mutation/truncation/wrong-identity, R5 ledger pollution (aggregates invariant), R6 shuffled order.
Rejected per set: R1 2560, R2 2560, R3 12800, R4 7680, R5 2560. Legit acceptance >=99% (R9).
Canonical ledger: metric-section SHA-256 identical clean vs attacked every seed; full hash differs only by rejected entries (ledger-diff.json, 220 rejected logged/example seed, 7 reason classes).
Tests 6/6 (test_gate.py).

## Files
PREREG.md/.sha256, gate.py, audit.py, test_gate.py, results.json, ledger-diff.json, ATTACK_SUITE.md, fixtures/attack-vectors.json (SYNTHETIC), .github/ISSUE_TEMPLATE/replication-challenge.yml (YAML validated).
Pushability: issue templates are not workflow files; GitHub App snapshot block proven only for .github/workflows/*, so template should push normally — untested, nothing pushed per instructions. Awaiting Jean push word; suggested home energy-symmetry-gate/red-team-gate/ + template at repo root .github/ISSUE_TEMPLATE/.
Next falsifiable: external replicator mutator delta != 0; unknown-period tracker baseline; key-rotation/revocation vectors.
