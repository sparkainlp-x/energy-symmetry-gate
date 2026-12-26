# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
"""Unit tests for experiment E2. Classical toy only."""
import inspect

import numpy as np

from audit import (SEED_SETS, auc, gated_estimate, mirror_avg,
                   mirror_resid_score, profile, sigma_hat)


def test_mirror_of_symmetric_truth_is_identity():
    y = profile(32)[None, :].repeat(4, axis=0)
    assert np.allclose(mirror_avg(y, 32), y)
    assert np.allclose(mirror_resid_score(y, 32), 0.0)


def test_sigma_hat_recovers_noise_scale_from_y_alone():
    rng = np.random.default_rng(7)
    y = rng.normal(0, 0.3, (4000, 64))  # pure noise, no profile
    assert abs(np.median(sigma_hat(y)) / 0.3 - 1) < 0.03
    # scale equivariance: doubling y doubles sigma_hat exactly
    assert np.allclose(sigma_hat(2 * y), 2 * sigma_hat(y))


def test_sigma_hat_signature_takes_only_y():
    # no truth / axis / oracle-sigma parameter can leak into the gate
    assert list(inspect.signature(sigma_hat).parameters) == ["y"]
    assert list(inspect.signature(gated_estimate).parameters) == [
        "y", "axis", "tau_mult"]


def test_gate_is_scale_invariant():
    # r = s/sigma_hat is unchanged if the whole realization scales:
    # the gate cannot be using an absolute oracle sigma
    rng = np.random.default_rng(3)
    y = profile(32)[None, :] + rng.normal(0, 0.3, (128, 64))
    _, acc1, r1 = gated_estimate(y, 28)
    _, acc2, r2 = gated_estimate(2.5 * y, 28)
    assert np.allclose(r1, r2)
    assert np.array_equal(acc1, acc2)


def test_gate_falls_back_to_raw_when_confidence_low():
    rng = np.random.default_rng(1)
    y = profile(32)[None, :] + rng.normal(0, 0.3, (64, 64))
    est, accept, _ = gated_estimate(y, 32, tau_mult=0.0)
    assert not accept.any()
    assert np.array_equal(est, y)
    est2, accept2, _ = gated_estimate(y, 32, tau_mult=1e9)
    assert accept2.all()
    assert np.allclose(est2, mirror_avg(y, 32))


def test_misaligned_axis_inflates_ratio():
    rng = np.random.default_rng(5)
    y = profile(32)[None, :] + rng.normal(0, 0.3, (512, 64))
    _, _, r_good = gated_estimate(y, 32)
    _, _, r_bad = gated_estimate(y, 24)
    assert np.median(r_bad) > np.median(r_good)


def test_auc_perfect_and_chance():
    assert auc([2.0, 3.0], [0.0, 1.0]) == 1.0
    assert auc([0.0, 1.0], [2.0, 3.0]) == 0.0


def test_seed_sets_disjoint_and_fresh():
    a, b = SEED_SETS["A"], SEED_SETS["B"]
    assert len(a) == len(b) == 128
    assert not set(a) & set(b)
    assert a[0] == 67001 and a[-1] == 67128
    assert b[0] == 68001 and b[-1] == 68128
    # disjoint from exp-e seed ranges
    assert not set(a + b) & set(range(47001, 47129))
    assert not set(a + b) & set(range(48001, 48129))
