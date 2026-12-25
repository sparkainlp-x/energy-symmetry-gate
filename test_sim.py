# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
import unittest
import numpy as np
from sim import Gate, sign, potential, total_energy, run_closed, N

class T(unittest.TestCase):
    def test_vacuum(self): self.assertAlmostEqual(potential(np.ones(N)) / N, -0.25)
    def test_gate_refuse(self):
        g = Gate(); self.assertEqual(g.request_injection(1.0, "0" * 64), "HARD_REFUSE")
        self.assertEqual(g.spent, 0.0)
    def test_gate_budget(self):
        g = Gate(budget=1.0)
        self.assertEqual(g.request_injection(0.6, sign(b"inject:0.600000000000")), "INJECT")
        self.assertEqual(g.request_injection(0.6, sign(b"inject:0.600000000000")), "QUARANTINE_BUDGET")
    def test_closed_conserves(self):
        e0, e1 = run_closed(25220000, steps=500)
        self.assertLess(abs(e1 - e0) / max(1, abs(e0)), 0.01)
    def test_excitation_cubic(self):
        d = 0.1
        cost = (potential(np.full(N, 1 + d)) - potential(np.ones(N))) / N
        self.assertAlmostEqual(cost, 0.011025, places=9)

if __name__ == "__main__":
    unittest.main()
