# ATTACK_SUITE — forged diff 0.0 (SYNTHETIC vectors)
Classical toy. Gate integrity harness only; 0.82 vs 0.18 is an intensity proxy, not physical propulsion.

## Run
```bash
python3 test_gate.py   # 6 unit tests
python3 audit.py       # 10 claims x 2 fresh seed sets, writes results.json + ledger-diff.json
```

## Vectors (fixtures/attack-vectors.json, tagged SYNTHETIC)
| Vector | Fixture | Expected |
|---|---|---|
| Replay same nonce | `replay` after `legit` | rejected `replay-or-stale-nonce`, delta 0.0 |
| Stale nonce, valid sig | `stale_nonce` | rejected, delta 0.0 |
| Extra key / schema shadow | `extra_key` | rejected `schema` |
| NaN / Inf / wrong type | constructed in `audit.py:attacks_for` R3 | rejected `non-finite-or-type` |
| Duplicate key raw JSON | `duplicate_key_raw` | rejected `duplicate-key` |
| Mutated payload, sig intact | `mutated_payload` | rejected `sig` (full HMAC compare, domain-separated) |
| Truncated signature | `truncated_sig` | rejected `sig-length` |
| Wrong identity, re-signed | `wrong_identity` | rejected `identity` |
| Ledger pollution | `ledger_pollution` | aggregates invariant, attempt logged |
| Order permutation | `audit.py` R6 shuffled attacks | delta exactly 0.0 |

## Falsification
Find one input path where a spoofed packet mutates gated metric, static baseline, aggregates, or metric-section SHA-256 (`ledger-diff.json`). Submit seed + mutator + observed delta != 0 + ledger diff via the replication-challenge issue template.
Note: harness key is a published synthetic test key; this tests gate logic/invariance, not key secrecy.
