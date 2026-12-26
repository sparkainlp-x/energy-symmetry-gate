# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
"""Invariant/unit checks for A1-A8 (prereg_ablation.md). Classical toy."""
import unittest
import numpy as np
from sim import relax
from ablation import (AblationGate, arm_a3, arm_a5, arm_a6, arm_a7,
                      batch_relax, energy_batch, score_a3, score_a5,
                      score_a6, score_a7, smooth, walls)
from mirrors import flip_bond, mirror_average


class T(unittest.TestCase):
    def test_batch_relax_matches_scalar(self):
        seed = 101
        phi0 = np.random.default_rng(seed).normal(scale=0.01, size=64)
        phi, _, _ = batch_relax(phi0[None, :], 0.20, 500)
        scalar = relax(seed, steps=500, sigma=0.01, gamma=0.2)
        self.assertLess(float(np.max(np.abs(phi[0] - scalar))), 1e-12)

    def test_walls_periodic(self):
        phi = np.array([[1.0, 1.0, -1.0, -1.0], [1.0, -1.0, 1.0, -1.0]])
        self.assertEqual(list(walls(phi)), [2, 4])

    def test_a3_taylor_identity(self):
        a = arm_a3()
        self.assertTrue(score_a3(a))
        self.assertAlmostEqual(a["rows"]["delta0.1"]["plus"], 0.011025, places=12)

    def test_a5_reflections_and_smoothing_signs(self):
        a = arm_a5()
        self.assertLessEqual(a["reflection_max_abs_delta_e"], 1e-13)
        self.assertTrue(score_a5(a))

    def test_smooth_is_not_mirror_average(self):
        x = np.arange(64, dtype=float)
        self.assertFalse(np.allclose(smooth(x), mirror_average(x)))
        self.assertTrue(np.allclose(flip_bond(flip_bond(x)), x))

    def test_a6_crossover(self):
        a = arm_a6()
        self.assertTrue(score_a6(a))

    def test_a7_gate_small(self):
        a = arm_a7(n_per_vector=200)
        self.assertTrue(score_a7(a))
        self.assertEqual(a["state_diff"], 0.0)
        self.assertEqual(a["ledger_diff"], 0.0)

    def test_gate_token_binds_step_and_state(self):
        gate = AblationGate(np.ones(64), step=7)
        tag = gate.token("inject", 1.0, 7, gate.state_hash())
        self.assertEqual(gate.attempt("inject", 1.0, tag), "ACCEPTED")
        # Same token replayed: step and state both moved.
        self.assertEqual(gate.attempt("inject", 1.0, tag), "HARD_REFUSE")
        # Wrong operator / amount with otherwise valid-looking tag.
        tag2 = gate.token("inject", 1.0, gate.step, gate.state_hash())
        self.assertEqual(gate.attempt("mirror", 1.0, tag2), "HARD_REFUSE")
        self.assertEqual(gate.attempt("inject", 2.0, tag2), "HARD_REFUSE")
        self.assertEqual(gate.attempt("inject", float("nan"), tag2),
                         "HARD_REFUSE")

    def test_energy_batch_matches_scalar(self):
        from sim import total_energy
        rng = np.random.default_rng(3)
        phi = rng.normal(size=(4, 64))
        pi = rng.normal(size=(4, 64))
        batch = energy_batch(phi, pi)
        scalar = [total_energy(phi[i], pi[i]) for i in range(4)]
        self.assertLess(float(np.max(np.abs(batch - scalar))), 1e-12)


if __name__ == "__main__":
    unittest.main()
