# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
"""Unit tests for experiment E3. Classical toy only."""
import inspect

import numpy as np

from audit import (K_BLOCK, SEED_SETS, auc, block_accept, block_ratio,
                   gated_estimate, mirror_avg, mirror_resid_score, profile,
                   sigma_hat)


def test_mirror_of_symmetric_truth_is_identity():
    y = profile(32)[None, :].repeat(8, axis=0)
    assert np.allclose(mirror_avg(y, 32), y)
    assert np.allclose(mirror_resid_score(y, 32), 0.0)


def test_block_ratio_k1_equals_per_realization_ratio():
    rng = np.random.default_rng(7)
    y = profile(32)[None, :] + rng.normal(0, 0.3, (64, 64))
    s, sh = mirror_resid_score(y, 28), sigma_hat(y)
    r_b, _ = block_ratio(s, sh, k=1)
    assert np.allclose(r_b, s / sh)


def test_block_pooling_shrinks_ratio_jitter():
    # same axis/truth, many blocks: r_block std falls with K
    rng = np.random.default_rng(11)
    y = profile(32)[None, :] + rng.normal(0, 0.3, (8192, 64))
    s, sh = mirror_resid_score(y, 24), sigma_hat(y)
    r1, _ = block_ratio(s, sh, k=1)
    r8, _ = block_ratio(s, sh, k=8)
    assert r8.std() < 0.6 * r1.std()
    assert abs(r8.mean() - r1.mean()) < 0.05


def test_block_decision_applies_to_whole_block():
    rng = np.random.default_rng(3)
    y = profile(32)[None, :] + rng.normal(0, 0.3, (64, 64))
    est, acc_b, _ = gated_estimate(y, 24, k=K_BLOCK, tau_mult=0.0)
    assert not acc_b.any()
    assert np.array_equal(est, y)  # all raw
    est2, acc_b2, _ = gated_estimate(y, 24, k=K_BLOCK, tau_mult=1e9)
    assert acc_b2.all()
    assert np.allclose(est2, mirror_avg(y, 24))


def test_gate_scale_invariant_and_no_oracle_sigma():
    assert list(inspect.signature(sigma_hat).parameters) == ["y"]
    rng = np.random.default_rng(5)
    y = profile(32)[None, :] + rng.normal(0, 0.3, (64, 64))
    _, acc1, r1 = gated_estimate(y, 28)
    _, acc2, r2 = gated_estimate(2.5 * y, 28)
    assert np.allclose(r1, r2)
    assert np.array_equal(acc1, acc2)


def test_block_accept_counts():
    s = np.array([0.1] * 8 + [1.0] * 8)
    sh = np.array([0.3] * 16)
    acc, acc_b, _ = block_accept(s, sh, k=8, tau_mult=1.35)
    assert acc_b.tolist() == [True, False]
    assert acc.sum() == 8


def test_auc_perfect_and_chance():
    assert auc([2.0, 3.0], [0.0, 1.0]) == 1.0
    assert auc([0.0, 1.0], [2.0, 3.0]) == 0.0


def test_seed_sets_disjoint_and_fresh():
    a, b = SEED_SETS["A"], SEED_SETS["B"]
    assert len(a) == len(b) == 128
    assert not set(a) & set(b)
    assert a[0] == 77001 and a[-1] == 77128
    assert b[0] == 78001 and b[-1] == 78128
    for lo in (47001, 48001, 67001, 68001):  # exp-e and exp-e2 ranges
        assert not set(a + b) & set(range(lo, lo + 128))
