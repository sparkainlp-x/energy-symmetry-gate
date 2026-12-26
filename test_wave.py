# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
"""Tests for wave.py — switching calibration + magnetic inversion toy."""
import unittest
import numpy as np
import wave


class TestWave(unittest.TestCase):
    def test_step_switch_launches_wave(self):
        r = wave.step_switch(25250000)
        self.assertLess(r["early"], 0.002)
        self.assertGreater(r["late"], 0.04)

    def test_sham_switch_no_wave(self):
        r = wave.step_switch(25250000, sham=True)
        self.assertLess(r["late"], 0.002)
        self.assertEqual(r["work"], 0.0)

    def test_switch_work_ledger_closes(self):
        r = wave.step_switch(25250001)
        self.assertLess(r["rel_residual"], 0.005)
        self.assertNotEqual(r["work"], 0.0)

    def test_parametric_resonance_paid_by_work(self):
        res = wave.parametric(2.0)
        off = wave.parametric(2.6)
        sham = wave.parametric(2.0, amp=0.0)
        self.assertGreater(res["gain"], 3)
        self.assertLess(off["gain"], 1.5)
        self.assertTrue(0.99 <= sham["gain"] <= 1.01)
        self.assertLessEqual(res["gain"] - 1, res["work_over_e0"] + 0.01)

    def test_packet_group_velocity(self):
        p = wave.packet(25250002)
        self.assertLess(abs(p["speed"] - p["vg"]) / p["vg"], 0.05)
        self.assertLess(p["rel_drift"], 1e-4)

    def test_magnetic_inversion_mirror_exact(self):
        mp = wave.magnetic(0.3)
        mm = wave.magnetic(-0.3, mirror=True)
        expected = mp["state"] * np.array([1, -1, 1, -1])
        self.assertLess(np.max(np.abs(mm["state"] - expected)), 1e-9)
        self.assertLess(mp["ang_mom"] * mm["ang_mom"], 0)

    def test_magnetic_inversion_same_ic_no_reversal(self):
        mp = wave.magnetic(0.3)
        mm = wave.magnetic(-0.3)
        self.assertGreater(mp["ang_mom"] * mm["ang_mom"], 0)
        self.assertGreater(np.max(np.abs(mp["state"] - mm["state"])), 0.1)

    def test_magnetic_does_no_work(self):
        self.assertLess(wave.magnetic(0.3)["rel_drift"], 1e-8)
        self.assertLess(wave.magnetic(-0.3)["rel_drift"], 1e-8)

    def test_unauthorized_switch_refused_exactly(self):
        g = wave.gate_arm(25250003)
        self.assertEqual(g["refused"], 100)
        self.assertEqual(g["unauth_diff"], 0.0)
        self.assertEqual(g["unauth_ledger"], 0.0)
        self.assertNotEqual(g["authorized_work"], 0.0)


if __name__ == "__main__":
    unittest.main()
