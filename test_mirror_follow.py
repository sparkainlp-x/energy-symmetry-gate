# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
import json
import unittest

import numpy as np

import mirror_follow as mf


class TestMirrorFollow(unittest.TestCase):
    def test_packet_moves_one_way(self):
        for d in (1, -1):
            x, v = mf.packet(d, 0.5, 256.0)
            for _ in range(int(10 / mf.DT)):
                x, v = mf.verlet(x, v)
            cen = float(np.sum(mf.I * x**2) / np.sum(x**2))
            self.assertAlmostEqual(cen, 256 + d * mf.VG * 10, delta=1.0)

    def test_mirror_estimate_clean(self):
        x, v = mf.packet(1, 0.5, 270.0)
        idx, conf, _ = mf.estimate(x)
        self.assertLessEqual(abs(idx - 270), 1)
        self.assertGreater(conf, 1.0)

    def test_unauthorized_refused_exactly(self):
        x, v = mf.packet(1, 0.5, 256.0)
        report = dict(t=30.0, centre=279.0, direction=1, confidence=5.0)
        out = mf.calibrator(report, "forged", x, v)
        none = mf.absorber_arm(x, v, None)
        self.assertTrue(out["refused"])
        self.assertEqual(out["ledger"], 0.0)
        self.assertEqual(float(np.max(np.abs(out["x"] - none["x"]))), 0.0)

    def test_authorized_absorbs_and_ledger_closes(self):
        x, v = mf.packet(1, 0.5, 256.0)
        for _ in range(int(30 / mf.DT)):
            x, v = mf.verlet(x, v)
        report = dict(t=30.0, centre=279.0, direction=1, confidence=5.0)
        token = mf.sign(json.dumps(report, sort_keys=True).encode())
        out = mf.calibrator(report, token, x, v)
        self.assertFalse(out["refused"])
        self.assertLess(out["ratio"], 0.25)
        self.assertLess(out["closure"], 0.01)

    def test_flipped_report_misses(self):
        x, v = mf.packet(1, 0.5, 256.0)
        for _ in range(int(30 / mf.DT)):
            x, v = mf.verlet(x, v)
        report = dict(t=30.0, centre=279.0, direction=-1, confidence=5.0)
        token = mf.sign(json.dumps(report, sort_keys=True).encode())
        out = mf.calibrator(report, token, x, v)
        self.assertGreater(out["ratio"], 0.85)


if __name__ == "__main__":
    unittest.main()
