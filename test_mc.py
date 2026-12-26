# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
"""Tests for Monte Carlo uncertainty addendum — classical toy only."""
import unittest
import numpy as np
import mc


class TestMC(unittest.TestCase):
    def test_wilson_known(self):
        p, lo, hi = mc.wilson(14, 16)
        self.assertAlmostEqual(p, 0.875)
        self.assertLess(lo, 0.90)
        self.assertGreater(hi, 0.90)  # A2 n=16 cannot exclude 0.90

    def test_wilson_shrinks(self):
        w16 = mc.wilson(14, 16)
        w512 = mc.wilson(448, 512)
        self.assertLess(w512[2] - w512[1], w16[2] - w16[1])

    def test_boot_ci_constant(self):
        rng = np.random.default_rng(1)
        lo, hi = mc.boot_ci(np.full(50, 3.0), rng, n_boot=200)
        self.assertEqual((lo, hi), (3.0, 3.0))

    def test_estimator_ratio_rho0(self):
        est = mc.estimator_report(m=1024)
        self.assertTrue(0.44 <= est["rho0.0"]["ratio"] <= 0.56)
        self.assertGreater(est["rho2.0"]["ratio"], 1.0)

    def test_dynamics_smoke(self):
        means, wall, local = mc.run_dynamics(m=16, steps=2000)
        self.assertEqual(means.shape, (len(mc.CONDITIONS), 16))
        self.assertTrue(np.all(wall >= 0))
        self.assertTrue(np.all(wall % 2 == 0))  # ring walls come in pairs


if __name__ == "__main__":
    unittest.main()
