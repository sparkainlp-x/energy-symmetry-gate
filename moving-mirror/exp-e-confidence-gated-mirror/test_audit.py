# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
"""Unit tests for experiment E. Classical toy only."""
import numpy as np

from audit import (SEED_SETS, auc, gated_estimate, mirror_avg,
                   mirror_resid_score, profile)


def test_mirror_of_symmetric_truth_is_identity():
    y = profile(32)[None, :].repeat(4, axis=0)
    assert np.allclose(mirror_avg(y, 32), y)
    assert np.allclose(mirror_resid_score(y, 32), 0.0)


def test_misaligned_axis_inflates_residual_score():
    y = profile(32)[None, :]
    assert mirror_resid_score(y, 24)[0] > mirror_resid_score(y, 30)[0] > 0


def test_gate_falls_back_to_raw_when_confidence_low():
    rng = np.random.default_rng(1)
    y = profile(32)[None, :] + rng.normal(0, 0.3, (64, 64))
    est, accept, _ = gated_estimate(y, 32, tau=0.0)  # nothing passes
    assert not accept.any()
    assert np.array_equal(est, y)
    est2, accept2, _ = gated_estimate(y, 32, tau=1e9)  # everything passes
    assert accept2.all()
    assert np.allclose(est2, mirror_avg(y, 32))


def test_auc_perfect_and_chance():
    assert auc([2.0, 3.0], [0.0, 1.0]) == 1.0
    assert auc([0.0, 1.0], [2.0, 3.0]) == 0.0


def test_seed_sets_disjoint_and_fresh():
    a, b = SEED_SETS["A"], SEED_SETS["B"]
    assert len(a) == len(b) == 128
    assert not set(a) & set(b)
    assert a[0] == 47001 and a[-1] == 47128
    assert b[0] == 48001 and b[-1] == 48128
