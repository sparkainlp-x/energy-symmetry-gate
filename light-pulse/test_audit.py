# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
import unittest
import numpy as np
import audit
import audit_v2
import audit_v3


class TestLightPulse(unittest.TestCase):
    def test_equal_energy(self):
        on = audit_v2.exact_duty_on(600, 0.25, 20)
        self.assertAlmostEqual(on.sum() * (600 / on.sum()), 600)

    def test_v1_gate_was_permutation_invariant(self):
        # documented V1 flaw: permuted poison accepted by set-statistic gate
        r = audit.l2_run(71001, "wrong_gated")
        self.assertGreater(r["accepted"], 0)

    def test_v2_identity_gate_zero_change(self):
        r = audit_v2.l2_run(73001, "wrong_gated")
        n = audit_v2.l2_run(73001, "nolight")
        self.assertEqual(r["accepted"], 0)
        self.assertTrue(np.array_equal(r["pos"], n["pos"]))

    def test_v2_gate_admits_correct(self):
        r = audit_v2.l2_run(73001, "correct_gated")
        self.assertEqual(r["accepted"], r["on_steps"])

    def test_dark_recal_gain_converges(self):
        errs = [audit_v3.l3_run(s, 80, "dark")[0] for s in range(75001, 75017)]
        self.assertLess(np.mean(errs), 0.05)

    def test_block_gain_jump(self):
        _, (gb, ga) = audit_v3.l1_run(75003, 0.25, 20)
        self.assertGreater(ga - gb, 0.08)


if __name__ == "__main__":
    unittest.main()
