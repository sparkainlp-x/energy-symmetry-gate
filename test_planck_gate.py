# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
"""Tests: external observer + Planck measure gate (classical toy)."""
import unittest

import numpy as np

import planck_gate as pg


class TestPlanckGate(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.a = pg.mode_arm(25280000, m=128)
        cls.b = pg.lattice_arm(25280000, m=32)

    def test_readonly_observer_diff_zero(self):
        self.assertEqual(self.b["state_diff"], 0.0)
        self.assertAlmostEqual(self.b["reading_mse"], 0.01**2,
                               delta=0.2 * 0.01**2)

    def test_ungated_observer_pumps_null(self):
        q0 = self.a["by_q"]["0.0"]["null"]
        self.assertGreater(q0["mean_x2"], 1e-4)
        self.assertGreater(q0["correction_rate"], 0.99)
        self.assertEqual(self.a["readonly_null_mean_x2"], 0.0)

    def test_deadband_cuts_corrections_and_work(self):
        q0 = self.a["by_q"]["0.0"]
        q6 = self.a["by_q"]["0.06"]
        self.assertLess(q6["null"]["correction_rate"], 0.15)
        self.assertLess(q6["signal"]["abs_work"],
                        q0["signal"]["abs_work"])

    def test_signal_caught_and_coarse_gate_misses(self):
        unc = self.a["uncontrolled_signal_mean_x2"]
        self.assertLess(self.a["by_q"]["0.06"]["signal"]["mean_x2"],
                        0.5 * unc)
        self.assertGreater(self.a["by_q"]["0.3"]["signal"]["mean_x2"],
                           0.8 * unc)

    def test_quantization_and_ledger(self):
        sig = self.a["by_q"]["0.06"]["signal"]
        self.assertLess(sig["quant_dev"], 1e-9)
        self.assertLess(sig["ledger_residual_max"], 1e-3)

    def test_threshold_is_not_authority(self):
        u = self.a["unauthorized"]
        self.assertGreater(u["attempts"], 0)
        self.assertEqual(u["state_diff"], 0.0)
        self.assertEqual(u["ledger_sum"], 0.0)

    def test_lattice_gate_detection(self):
        lat = self.b["by_q"]["0.02"]
        self.assertLess(lat["false_rate"], 0.10)
        self.assertGreater(lat["detection_rate"], 0.40)


if __name__ == "__main__":
    unittest.main()
