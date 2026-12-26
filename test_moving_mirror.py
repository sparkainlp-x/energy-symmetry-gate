# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
import unittest
import numpy as np
from moving_mirror import mirror_avg, profile, run_set

class T(unittest.TestCase):
    def test_mirror_symmetric_identity(self):
        y = profile(32)[None, :]
        self.assertLess(np.max(np.abs(mirror_avg(y, 32) - y)), 1e-12)
    def test_score_11_of_12_mm2_fail_kept(self):
        r = run_set(20261226)
        self.assertEqual(r["score"], 11)
        self.assertFalse(r["checks"]["MM2"])
    def test_readonly_and_forged_zero(self):
        d = run_set(20261227)["arm_d_null"]
        self.assertEqual(d["readonly_var"], 0.0)
        self.assertEqual(d["forged_diff"], 0.0)

if __name__ == "__main__":
    unittest.main()
