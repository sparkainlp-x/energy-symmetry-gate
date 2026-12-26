# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
import unittest

import numpy as np

from wave_delay import DelayGate, intensity, optimal_taus, quantize_taus, run


class TestWaveDelay(unittest.TestCase):
    def test_optimal_is_coherent(self):
        self.assertAlmostEqual(intensity(20, optimal_taus(16, 20)), 256.0, places=6)

    def test_zero_delay_broadside(self):
        self.assertAlmostEqual(intensity(0, np.zeros(16)), 256.0, places=6)

    def test_quantize_coarse_hurts(self):
        t = optimal_taus(32, 20)
        self.assertLess(intensity(20, quantize_taus(t, 1)),
                        intensity(20, quantize_taus(t, 2)))

    def test_gate_forged_refused(self):
        g = DelayGate(np.zeros(4))
        self.assertFalse(g.apply(np.ones(4), "forged"))
        self.assertEqual(float(np.abs(g.taus).max()), 0.0)

    def test_gate_authorized_ledgered(self):
        g = DelayGate(np.zeros(4))
        new = np.array([0.1, 0.2, 0.3, 0.4])
        self.assertTrue(g.apply(new, g.token(new)))
        self.assertGreater(g.ledger, 0)

    def test_run_scores(self):
        r = run(25270000)
        self.assertGreaterEqual(r["score"], 0)
        self.assertLessEqual(r["score"], 8)


if __name__ == "__main__":
    unittest.main()
