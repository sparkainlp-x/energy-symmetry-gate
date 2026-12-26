# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
import unittest
import numpy as np
import cascade_flash as cf

class TestCascadeFlash(unittest.TestCase):
    def test_subthreshold_exact(self):
        a = cf.run_wave(25270000, "cascade", theta=2.0)
        b = cf.run_wave(25270000, "none")
        self.assertEqual(a["triggers"], 0)
        self.assertEqual(float(np.max(np.abs(a["u"] - b["u"]))), 0.0)
    def test_flash_parity(self):
        rng = np.random.default_rng(0); x = rng.normal(0, 1, 256)
        self.assertLess(np.sum(cf.odd_part(cf.even_part(x))**2), 1e-24)
    def test_hologram_clean(self):
        hol, _ = cf.hologram_arm(25270900)
        self.assertGreater(hol["corr_clean"], 0.99)
    def test_chain_tamper(self):
        ch = cf.Chain(); ch.add(b"payload", "n1")
        self.assertTrue(ch.verify()); self.assertFalse(ch.add(b"payload", "n1"))
        p, nn, mac = ch.records[0]; ch.records[0] = (b"payloae", nn, mac)
        self.assertFalse(ch.verify())
    def test_authority(self):
        au = cf.authority_arm(25271700)
        self.assertEqual(au["unauth_diff"], 0.0); self.assertGreater(au["leaky_diff"], 0.01)

if __name__ == "__main__":
    unittest.main()
