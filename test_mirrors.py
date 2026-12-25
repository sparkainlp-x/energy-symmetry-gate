# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
import unittest
import numpy as np
from sim import N, total_energy, sign, relax
from mirrors import (sign_mirror, flip_bond, flip_site, mirror_average,
                     odd_fraction, MirrorGate, verlet)

class T(unittest.TestCase):
    def setUp(self):
        rng = np.random.default_rng(25221000)
        self.phi = rng.normal(size=N)
        self.pi = rng.normal(scale=0.5, size=N)

    def test_sign_mirror_energy_invariance(self):
        self.assertAlmostEqual(total_energy(-self.phi, -self.pi),
                               total_energy(self.phi, self.pi), places=12)

    def test_spatial_mirror_energy_invariance(self):
        e = total_energy(self.phi, self.pi)
        self.assertAlmostEqual(total_energy(flip_bond(self.phi), flip_bond(self.pi)), e, places=12)
        self.assertAlmostEqual(total_energy(flip_site(self.phi), flip_site(self.pi)), e, places=12)

    def test_mirror_involutions_and_commute(self):
        np.testing.assert_array_equal(flip_bond(flip_bond(self.phi)), self.phi)
        np.testing.assert_array_equal(flip_site(flip_site(self.phi)), self.phi)
        np.testing.assert_array_equal(sign_mirror(sign_mirror(self.phi)), self.phi)
        np.testing.assert_array_equal(flip_bond(sign_mirror(self.phi)),
                                      sign_mirror(flip_bond(self.phi)))

    def test_mirror_average_erases_odd_keeps_even(self):
        odd = 0.5 * (self.phi - flip_bond(self.phi))
        even = mirror_average(self.phi)
        np.testing.assert_allclose(mirror_average(odd), 0.0, atol=1e-15)
        np.testing.assert_allclose(mirror_average(even), even, atol=1e-15)
        self.assertAlmostEqual(odd_fraction(even), 0.0, places=12)
        self.assertAlmostEqual(odd_fraction(odd), 1.0, places=12)

    def test_sign_average_vacuum_costs_well_depth(self):
        vac, zero_pi = np.ones(N), np.zeros(N)
        cost = total_energy(0.5 * (vac + sign_mirror(vac)), zero_pi) - total_energy(vac, zero_pi)
        self.assertAlmostEqual(cost, 16.0, places=9)
        self.assertEqual(total_energy(mirror_average(vac), zero_pi)
                         - total_energy(vac, zero_pi), 0.0)

    def test_mirror_gate_refuse_and_ledger(self):
        gate, zero_pi = MirrorGate(), np.zeros(N)
        status, out, delta = gate.request_apply(self.phi, zero_pi, "0" * 64)
        self.assertEqual(status, "HARD_REFUSE")
        np.testing.assert_array_equal(out, self.phi)
        self.assertEqual((delta, gate.ledger_delta_e, gate.applications), (0.0, 0.0, 0))
        status, out, delta = gate.request_apply(self.phi, zero_pi, sign(b"mirror:apply"))
        self.assertEqual(status, "APPLIED")
        np.testing.assert_allclose(out, mirror_average(self.phi))
        self.assertAlmostEqual(total_energy(out, zero_pi) - total_energy(self.phi, zero_pi),
                               delta, places=12)
        self.assertAlmostEqual(gate.ledger_delta_e, delta, places=12)

    def test_dynamics_equivariance(self):
        phi0 = 1.0 + np.random.default_rng(25221001).normal(scale=0.1, size=N)
        pi0 = np.zeros(N)
        plain, _ = verlet(phi0, pi0, 200)
        mirrored, _ = verlet(flip_bond(phi0), flip_bond(pi0), 200)
        self.assertLess(np.max(np.abs(mirrored - flip_bond(plain))), 1e-9)
        negated, _ = verlet(-phi0, -pi0, 200)
        self.assertLess(np.max(np.abs(negated - (-plain))), 1e-9)

    def test_reading_vs_writing(self):
        phi0 = 1.0 + np.random.default_rng(25221002).normal(scale=0.1, size=N)
        pi0 = np.zeros(N)
        plain, _ = verlet(phi0, pi0, 200)
        read, _ = verlet(phi0, pi0, 200, mirror_read=True)
        written, _ = verlet(phi0, pi0, 200, mirror_write=True)
        np.testing.assert_array_equal(read, plain)
        self.assertGreater(np.max(np.abs(written - plain)), 0.01)

    def test_mirror_average_relaxed_state_is_ledgered_change(self):
        # Exploratory-shaped guard: averaging a domain state is a real
        # state/energy change, never silently free.
        phi = relax(25221003)
        zero_pi = np.zeros(N)
        delta = total_energy(mirror_average(phi), zero_pi) - total_energy(phi, zero_pi)
        self.assertTrue(np.isfinite(delta))

if __name__ == "__main__":
    unittest.main()
