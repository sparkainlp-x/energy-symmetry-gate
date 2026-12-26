<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->
# Results — Experiment N3: noise-assisted confidence at K=2 vs matched tau

Classical toy simulation ONLY; no nature/quantum/brain/optics/consciousness claim. Zero external replication.
Preregistration frozen before code: `prereg.md` sha256 `4f717328b9b1d1f0cf6baa4cff9051bb33210f4336df6109e23641cd1b31e7f5`. Bars never moved; FAILs kept. Retention and max gated/raw use clean raw/oracle denominators for all arms.

## Primary set — seeds 85001..85128 (128 seeds, M=256): score 7/10

Clean raw MSE 0.0901, oracle 0.0465, static 0.1134; asym raw 0.0900, asym ungated 0.1661.

| arm | max gated/raw | ret L0 | ret L2 | asym accept | asym gated/raw |
|---|---|---|---|---|---|
| k8_std | 1.0049 | 1.0000 | 0.7004 | 0/4096 | 1.0000 |
| k4_std | 1.0117 | 1.0000 | 0.6997 | 0/8192 | 1.0000 |
| k2_std | 1.0182 | 1.0000 | 0.6917 | 0/16384 | 1.0000 |
| k2_stat025 | 1.0146 | 0.9999 | 0.6840 | 0/16384 | 1.0000 |
| k2_stat05 | 1.0085 | 0.9547 | 0.5881 | 0/16384 | 1.0000 |
| k2_stat10 | 1.0030 | 0.5647 | 0.2916 | 0/16384 | 1.0000 |
| k2_matched | 1.0058 | 0.9990 | 0.6352 | 0/16384 | 1.0000 |
| k2_sham | 1.0725 | 1.0000 | 0.6986 | 746/16384 | 1.0375 |
| k2_frame05 | 1.2733 | 0.7325 | 0.4217 | 29/16384 | 1.2506 |

| claim | value | bar | verdict |
|---|---|---|---|
| N3-1_k2std_sanity | 0.6917 | retL2>=0.60 and max<=1.05 | PASS |
| N3-2_stat_exact_refusal | 0.0000 | == 0 | PASS |
| N3-3_stat_retention | 0.5881 | >= 0.65 | FAIL |
| N3-4_stat_no_harm | 1.0085 | <= 1.05 | PASS |
| N3-5_stat_dominates_matched | -0.0471 | ret>=matched, asym<=matched, max<=matched | FAIL |
| N3-6_matched_free_move | 0.6352 | asym==0 and retL2>=0.65 | FAIL |
| N3-7_frame_dilutes_refusal | 29.0000 | > 0 | PASS |
| N3-8_frame_retention_tax | 0.4217 | <= 0.60 | PASS |
| N3-9_sham_wrong_channel | 746.0000 | > asym_k2std | PASS |
| N3-10_dose_trade | 0.2916 | asym10<=asym05<=asym025 and ret10<=ret05 | PASS |

FAILs kept: N3-3_stat_retention, N3-5_stat_dominates_matched, N3-6_matched_free_move

## Robustness set — seeds 86001..86128 (128 seeds, M=256): score 7/10

Clean raw MSE 0.0902, oracle 0.0465, static 0.1135; asym raw 0.0900, asym ungated 0.1660.

| arm | max gated/raw | ret L0 | ret L2 | asym accept | asym gated/raw |
|---|---|---|---|---|---|
| k8_std | 1.0053 | 1.0000 | 0.6982 | 0/4096 | 1.0000 |
| k4_std | 1.0111 | 1.0000 | 0.6979 | 0/8192 | 1.0000 |
| k2_std | 1.0185 | 1.0000 | 0.6904 | 0/16384 | 1.0000 |
| k2_stat025 | 1.0146 | 0.9999 | 0.6818 | 0/16384 | 1.0000 |
| k2_stat05 | 1.0088 | 0.9558 | 0.5886 | 0/16384 | 1.0000 |
| k2_stat10 | 1.0031 | 0.5671 | 0.2952 | 0/16384 | 1.0000 |
| k2_matched | 1.0057 | 0.9992 | 0.6342 | 0/16384 | 1.0000 |
| k2_sham | 1.0728 | 1.0000 | 0.6974 | 707/16384 | 1.0355 |
| k2_frame05 | 1.2730 | 0.7353 | 0.4185 | 23/16384 | 1.2531 |

| claim | value | bar | verdict |
|---|---|---|---|
| N3-1_k2std_sanity | 0.6904 | retL2>=0.60 and max<=1.05 | PASS |
| N3-2_stat_exact_refusal | 0.0000 | == 0 | PASS |
| N3-3_stat_retention | 0.5886 | >= 0.65 | FAIL |
| N3-4_stat_no_harm | 1.0088 | <= 1.05 | PASS |
| N3-5_stat_dominates_matched | -0.0456 | ret>=matched, asym<=matched, max<=matched | FAIL |
| N3-6_matched_free_move | 0.6342 | asym==0 and retL2>=0.65 | FAIL |
| N3-7_frame_dilutes_refusal | 23.0000 | > 0 | PASS |
| N3-8_frame_retention_tax | 0.4185 | <= 0.60 | PASS |
| N3-9_sham_wrong_channel | 707.0000 | > asym_k2std | PASS |
| N3-10_dose_trade | 0.2952 | asym10<=asym05<=asym025 and ret10<=ret05 | PASS |

FAILs kept: N3-3_stat_retention, N3-5_stat_dominates_matched, N3-6_matched_free_move

## Exploratory (no claims, no bars)

- primary: k8_std retL2 0.7004 asym 0/4096 max 1.0049; k4_std retL2 0.6997 asym 0/8192; accept m=0 stat05 0.9574 vs matched 0.9992; accept 8<=|m|<=12 stat05 0.0058.
- robustness: k8_std retL2 0.6982 asym 0/4096 max 1.0053; k4_std retL2 0.6979 asym 0/8192; accept m=0 stat05 0.9587 vs matched 0.9993; accept 8<=|m|<=12 stat05 0.0073.

Anything noticed in the exploratory lines is a hypothesis for a future preregistration, not a result of this one. No post-hoc claim upgrades.
