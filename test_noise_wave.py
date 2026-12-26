# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
import unittest
import noise_wave as nw


class TestNoiseWave(unittest.TestCase):
    def test_observer_noise_state_untouched(self):
        c = nw.arm_c(25270000)
        self.assertEqual(c["state_diff"], 0.0)
        self.assertAlmostEqual(c["reading_mse"], 0.01, delta=0.002)

    def test_linear_snr_falls(self):
        a = nw.arm_a(25270000, m=16)
        s = a["by_sigma"]
        self.assertGreater(s["0.01"]["snr"], s["0.1"]["snr"])
        self.assertGreater(s["0.1"]["total_rms"], s["0.0"]["total_rms"])
        self.assertGreater(s["0.1"]["noise_energy"], s["0.01"]["noise_energy"])

    def test_jitter_reduces_gain(self):
        b = nw.arm_b(25270000, m=8)
        self.assertLess(b["jitter_0.3"]["median_gain"],
                        b["clean"]["median_gain"])

    def test_intermediate_noise_clears_walls(self):
        d = nw.arm_d(25270000, temps=(0.0, 0.06), m=64)
        self.assertLess(d["0.06"]["walls"], d["0.0"]["walls"])
        self.assertGreater(d["0.06"]["pos_frac"], d["0.0"]["pos_frac"])


if __name__ == "__main__":
    unittest.main()
