# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
"""Tests for Experiment N3. Classical toy only."""
import numpy as np

import audit


def test_mirror_symmetric_identity():
    y = audit.profile(32)[None, :].repeat(8, axis=0)
    assert np.allclose(audit.mirror_avg(y, 32), y)
    assert np.allclose(audit.mirror_resid_score(y, 32), 0.0)


def test_stat_noise_only_raises_ratio_sham_only_lowers():
    rng = np.random.default_rng(9)
    s = rng.uniform(0.1, 0.6, size=1000)
    sh = np.full(1000, 0.3)
    z = rng.normal(size=1000)
    s_eff, sh_eff = audit.effective_s_sh(s, sh, z, "stat", 0.5)
    assert np.all(s_eff >= s) and np.array_equal(sh_eff, sh)
    s2, sh2 = audit.effective_s_sh(s, sh, z, "sham", 0.5)
    assert np.array_equal(s2, s) and np.all(sh2 >= sh)


def test_matched_tau_derivation():
    assert abs(np.sqrt(audit.TAU ** 2 - 0.5 ** 2) - 1.254) < 0.001
    assert audit.TAU_MATCHED == 1.25


def test_block_accept_whole_block():
    s = np.array([0.1] * 2 + [1.0] * 2)
    sh = np.array([0.3] * 4)
    acc, acc_b = audit.block_accept(s, sh, k=2, tau=1.35)
    assert acc_b.tolist() == [True, False] and acc.sum() == 2


def test_seed_sets_fresh_disjoint():
    a, b = audit.SEED_SETS["primary"], audit.SEED_SETS["robustness"]
    assert len(a) == len(b) == 128 and not set(a) & set(b)
    assert a[0] == 85001 and b[0] == 86001
    for lo in (47001, 67001, 77001, 81001, 83001):
        assert not set(a + b) & set(range(lo, lo + 128))


def test_smoke_small_run():
    res = audit.run_set([990013, 990014])
    assert set(res["arms"]) == set(audit.ARM_NAMES)
    assert res["arms"]["k2_std"]["n_blocks"] == 256
