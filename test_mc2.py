# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
"""Tests for Monte Carlo threshold-curve addendum — classical toy only."""
import unittest
import numpy as np
import mc2
from mc import wilson


class TestMC2(unittest.TestCase):
    def test_interp_crossing(self):
        hs = [0.0, 0.01, 0.02]
        self.assertAlmostEqual(
            mc2.interp_crossing(hs, [0.5, 0.8, 1.0]), 0.015)
        self.assertIsNone(mc2.interp_crossing(hs, [0.5, 0.6, 0.7]))
        self.assertEqual(mc2.interp_crossing(hs, [0.95, 0.96, 0.97]), 0.0)

    def test_wilson_width_at_m2048(self):
        # the MC1 fix arithmetic: same p, 4x M, width roughly halves
        _, lo512, hi512 = wilson(round(0.844 * 512), 512)
        _, lo2048, hi2048 = wilson(round(0.844 * 2048), 2048)
        self.assertGreater(hi512 - lo512, 0.06)
        self.assertLess(hi2048 - lo2048, 0.04)
        self.assertLess(hi2048, 0.90)

    def test_per_ic_threshold_synthetic(self):
        aligned = np.zeros((len(mc2.HS), 100), dtype=bool)
        aligned[2:, :80] = True    # 80% cross at h=0.01
        aligned[4:, 80:95] = True  # 15% cross at h=0.016, 5% censored
        out = mc2.per_ic_threshold(aligned)
        self.assertEqual(out["quantiles"]["q50"], 0.01)
        self.assertEqual(out["quantiles"]["q90"], 0.016)
        self.assertAlmostEqual(out["censored_frac"], 0.05)
        self.assertEqual(out["nonmonotone_frac"], 0.0)

    def test_nonmonotone_detected(self):
        aligned = np.zeros((len(mc2.HS), 10), dtype=bool)
        aligned[2, 0] = True       # aligned at 0.01, not above: inversion
        out = mc2.per_ic_threshold(aligned)
        self.assertAlmostEqual(out["nonmonotone_frac"], 0.1)

    def test_bootstrap_h90_synthetic(self):
        rng = np.random.default_rng(7)
        aligned = np.zeros((len(mc2.HS), 500), dtype=bool)
        aligned[2:, :400] = True
        aligned[5:, 400:] = True
        out = mc2.bootstrap_h90(aligned, rng, n_boot=200)
        self.assertEqual(out["n_finite"], 200)
        self.assertLessEqual(out["ci95"][0], out["ci95"][1])

    def test_dynamics_smoke(self):
        means, wall, local = mc2.run_dynamics(m=16, steps=2000)
        self.assertEqual(means.shape, (len(mc2.CONDITIONS), 16))
        self.assertTrue(np.all(wall >= 0))
        self.assertTrue(np.all(wall % 2 == 0))  # ring walls come in pairs


if __name__ == "__main__":
    unittest.main()
