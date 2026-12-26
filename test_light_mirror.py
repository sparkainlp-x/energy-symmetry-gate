# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
import unittest
from light_mirror import run_set, score


class TestLightMirror(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.a = run_set(25270000)
        cls.b = run_set(25270100)
        cls.h = score(cls.a, cls.b)

    def test_all_hypotheses(self):
        self.assertEqual(sum(self.h.values()), 8, self.h)

    def test_chop_costs_in_white_noise(self):
        for r in (self.a, self.b):
            self.assertGreater(r["h2_chop"], 3 * r["h2_always"])

    def test_mirror_blind_to_flipping_stray_combined_not(self):
        for r in (self.a, self.b):
            self.assertGreater(r["h8_mirror"], 0.05)
            self.assertLess(r["h8_combined"], 0.001)

    def test_readonly_exact_zero(self):
        self.assertEqual(self.a["h7_readonly_diff"], 0.0)
        self.assertEqual(self.b["h7_readonly_diff"], 0.0)

    def test_sham_collapses(self):
        for r in (self.a, self.b):
            self.assertGreater(r["h4_sham"], 20 * r["h1_chop"])


if __name__ == "__main__":
    unittest.main()
