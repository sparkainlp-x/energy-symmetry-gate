# Results — Monte Carlo threshold-curve addendum (2026-12-25)

Classical toy only, metaphor only, no physics/real-energy claim.
Prereg frozen before code (`prereg_mc2.md`).
**6/6 preregistered, FAILs kept unedited.** M=2048 paired initial conditions, fresh seed base 25240000,
20000 steps, gamma=0.20. MC1 FAIL in results_mc.json stands.
Frozen files unchanged: True.
Python 3.12.3, NumPy 1.26.4.
Zero external replication.

| h (sigma0=0.10) | alignment | Wilson 95% | walls mean |
|---|---|---|---|
| 0.0 | 0.4907 | [0.4691, 0.5124] | 4.628 |
| 0.005 | 0.7075 | [0.6874, 0.7268] | 4.473 |
| 0.01 | 0.8647 | [0.8492, 0.8789] | 3.980 |
| 0.013 | 0.9312 | [0.9194, 0.9413] | 3.503 |
| 0.016 | 0.9707 | [0.9625, 0.9772] | 2.850 |
| 0.019 | 0.9902 | [0.9850, 0.9937] | 2.075 |
| 0.022 | 1.0000 | [0.9981, 1.0000] | 0.607 |
| 0.025 | 1.0000 | [0.9981, 1.0000] | 0.214 |
| 0.03 | 1.0000 | [0.9981, 1.0000] | 0.079 |

h90 = 0.01159264705882353, bootstrap 95% CI [0.011037834514842713, 0.012104007142857143], split-half {'first': 0.01183809523809524, 'second': 0.01138082191780822, 'abs_diff': 0.0004572733202870202}.

| Arm | Verdict |
|---|---|
| T1 | PASS |
| T2 | PASS |
| T3 | PASS |
| T4 | PASS |
| T5 | PASS |
| T6 | PASS |

Full numbers: `results_mc2.json`.
