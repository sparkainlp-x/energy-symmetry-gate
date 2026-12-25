# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
"""Symmetry mirrors for the Energy Symmetry Gate — classical toy.

Sparky holds up a mirror, checks what it helps and what it erases,
and writes down the energy it moves.

Sign mirror (phi -> -phi), spatial reflections (site/bond axis),
mirror averaging help/harm, and the ledgered energy cost of applying
a mirror. Preregistered in prereg_mirrors.md (frozen before this code).
No physics, particle, quantum, or real-energy claim. Simulated units.
"""
import argparse, json
import numpy as np
from sim import N, DT, force, total_energy, sign, verify

def sign_mirror(phi, pi=None):
    if pi is None:
        return -phi
    return -phi, -pi

def flip_bond(x):
    """Bond-axis reflection i -> N-1-i. No fixed sites."""
    return x[::-1].copy()

def flip_site(x):
    """Site-axis reflection i -> (-i) mod N. Fixed sites 0 and N/2."""
    idx = (-np.arange(len(x))) % len(x)
    return x[idx].copy()

def mirror_average(phi):
    """Bond-axis mirror average: keeps even part, erases odd part."""
    return 0.5 * (phi + flip_bond(phi))

def odd_fraction(phi):
    """Diagnostic only: share of energy-norm in the odd component."""
    odd = 0.5 * (phi - flip_bond(phi))
    denom = float(np.sum(phi**2))
    return float(np.sum(odd**2) / denom) if denom > 0 else 0.0

class MirrorGate:
    """Authority key = only hard refusal for applying a mirror.

    Diagnostics (odd fraction, delta_E) never hard-refuse an
    authorized application and never authorize an unauthorized one.
    Applied delta_E is recorded in the ledger exactly.
    """
    def __init__(self):
        self.ledger_delta_e = 0.0
        self.applications = 0

    def request_apply(self, phi, pi, tag):
        if not verify(b"mirror:apply", tag):
            return "HARD_REFUSE", phi, 0.0
        before = total_energy(phi, pi)
        new_phi = mirror_average(phi)
        delta_e = total_energy(new_phi, pi) - before
        self.ledger_delta_e += delta_e
        self.applications += 1
        return "APPLIED", new_phi, delta_e

def verlet(phi, pi, steps, mirror_read=False, mirror_write=False):
    phi, pi = phi.copy(), pi.copy()
    for _ in range(steps):
        if mirror_read:
            _ = mirror_average(phi.copy())  # display copy, state untouched
        if mirror_write:
            phi = mirror_average(phi)       # controller write-back
        pi += 0.5 * DT * force(phi); phi += DT * pi
        pi += 0.5 * DT * force(phi)
    return phi, pi

def arm(seed_base, n=64, sigma=0.3):
    seeds = [seed_base + i for i in range(n)]
    # M1/M2 invariance identities
    m1 = m2_site = m2_bond = 0.0
    for s in seeds:
        rng = np.random.default_rng(s)
        phi = rng.normal(scale=1.0, size=N); pi = rng.normal(scale=0.5, size=N)
        e = total_energy(phi, pi)
        m1 = max(m1, abs(total_energy(-phi, -pi) - e))
        m2_site = max(m2_site, abs(total_energy(flip_site(phi), flip_site(pi)) - e))
        m2_bond = max(m2_bond, abs(total_energy(flip_bond(phi), flip_bond(pi)) - e))
    # M3 dynamics equivariance
    rng = np.random.default_rng(seeds[0])
    phi0 = 1.0 + rng.normal(scale=0.1, size=N); pi0 = rng.normal(scale=0.1, size=N)
    phi_t, _ = verlet(phi0, pi0, 500)
    phi_sign, _ = verlet(-phi0, -pi0, 500)
    phi_bond, _ = verlet(flip_bond(phi0), flip_bond(pi0), 500)
    m3_sign = float(np.max(np.abs(phi_sign - (-phi_t))))
    m3_bond = float(np.max(np.abs(phi_bond - flip_bond(phi_t))))
    # M4 helps symmetric / sham control; M5 harms odd
    perm = np.random.default_rng(999).permutation(N)
    raw_s, mir_s, sham_s, raw_o, mir_o = [], [], [], [], []
    for s in seeds:
        rng = np.random.default_rng(s)
        base = rng.normal(size=N)
        sym_truth = mirror_average(base) * np.sqrt(2.0)
        odd_truth = 0.5 * (base - flip_bond(base)) * np.sqrt(2.0)
        noisy_s = sym_truth + rng.normal(scale=sigma, size=N)
        noisy_o = odd_truth + rng.normal(scale=sigma, size=N)
        raw_s.append(np.mean((noisy_s - sym_truth) ** 2))
        mir_s.append(np.mean((mirror_average(noisy_s) - sym_truth) ** 2))
        sham_s.append(np.mean((0.5 * (noisy_s + noisy_s[perm]) - sym_truth) ** 2))
        raw_o.append(np.mean((noisy_o - odd_truth) ** 2))
        mir_o.append(np.mean((mirror_average(noisy_o) - odd_truth) ** 2))
    # M6 energy cost of applying mirrors
    vac = np.ones(N); zero_pi = np.zeros(N)
    m6_sign_cost = total_energy(0.5 * (vac + sign_mirror(vac)), zero_pi) - total_energy(vac, zero_pi)
    m6_bond_uniform = total_energy(mirror_average(vac), zero_pi) - total_energy(vac, zero_pi)
    deltas = []
    for s in seeds:
        rng = np.random.default_rng(s)
        phi = 1.0 + rng.normal(scale=sigma, size=N)
        deltas.append(total_energy(mirror_average(phi), zero_pi) - total_energy(phi, zero_pi))
    deltas = np.array(deltas)
    # M7 gate
    rng = np.random.default_rng(seeds[1])
    phi0 = 1.0 + rng.normal(scale=sigma, size=N)
    gate = MirrorGate(); phi_unauth = phi0.copy()
    for _ in range(100):
        status, phi_unauth, d = gate.request_apply(phi_unauth, zero_pi, "0" * 64)
        assert status == "HARD_REFUSE" and d == 0.0
    m7_unauth_diff = float(np.max(np.abs(phi_unauth - phi0)))
    m7_unauth_ledger = gate.ledger_delta_e
    status, phi_auth, delta_e = gate.request_apply(phi0, zero_pi, sign(b"mirror:apply"))
    m7_ledger_residual = abs((total_energy(phi_auth, zero_pi)
                               - total_energy(phi0, zero_pi)) - delta_e)
    # M8 reading vs writing
    rng = np.random.default_rng(seeds[2])
    phi0 = 1.0 + rng.normal(scale=0.1, size=N); pi0 = np.zeros(N)
    plain, _ = verlet(phi0, pi0, 500)
    read, _ = verlet(phi0, pi0, 500, mirror_read=True)
    written, _ = verlet(phi0, pi0, 500, mirror_write=True)
    m8_read_diff = float(np.max(np.abs(read - plain)))
    m8_write_diff = float(np.max(np.abs(written - plain)))
    return dict(
        m1_sign_invariance_max=m1, m2_site_invariance_max=m2_site,
        m2_bond_invariance_max=m2_bond,
        m3_sign_equivariance_max=m3_sign, m3_bond_equivariance_max=m3_bond,
        m4_raw_mse=float(np.mean(raw_s)), m4_mirror_mse=float(np.mean(mir_s)),
        m4_ratio=float(np.mean(mir_s) / np.mean(raw_s)),
        m4_sham_mse=float(np.mean(sham_s)),
        m5_raw_mse=float(np.mean(raw_o)), m5_mirror_mse=float(np.mean(mir_o)),
        m5_harm_ratio=float(np.mean(mir_o) / np.mean(raw_o)),
        m6_sign_average_vacuum_cost=float(m6_sign_cost),
        m6_bond_average_uniform_delta=float(m6_bond_uniform),
        m6_noisy_delta_mean=float(deltas.mean()),
        m6_noisy_delta_nonzero_rate=float(np.mean(np.abs(deltas) > 1e-12)),
        m7_unauth_diff=m7_unauth_diff, m7_unauth_ledger=m7_unauth_ledger,
        m7_authorized_status=status, m7_ledger_residual=float(m7_ledger_residual),
        m8_read_diff=m8_read_diff, m8_write_diff=m8_write_diff)

def score(a):
    return {
        "M1": a["m1_sign_invariance_max"] < 1e-12,
        "M2": a["m2_site_invariance_max"] < 1e-12 and a["m2_bond_invariance_max"] < 1e-12,
        "M3": a["m3_sign_equivariance_max"] < 1e-9 and a["m3_bond_equivariance_max"] < 1e-9,
        "M4": 0.35 <= a["m4_ratio"] <= 0.65 and a["m4_sham_mse"] > a["m4_mirror_mse"],
        "M5": a["m5_harm_ratio"] > 5.0,
        "M6": (abs(a["m6_sign_average_vacuum_cost"] - 16.0) < 1e-9
               and a["m6_bond_average_uniform_delta"] == 0.0
               and a["m6_noisy_delta_nonzero_rate"] >= 0.95
               and a["m6_noisy_delta_mean"] < 0),
        "M7": (a["m7_unauth_diff"] == 0.0 and a["m7_unauth_ledger"] == 0.0
               and a["m7_authorized_status"] == "APPLIED"
               and a["m7_ledger_residual"] < 1e-12),
        "M8": a["m8_read_diff"] == 0.0 and a["m8_write_diff"] > 0.01,
    }

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--n", type=int, default=64)
    args = ap.parse_args()
    out = {}
    for name, base in [("A", 25221000), ("B", 25221100)]:
        a = arm(base, args.n); out[name] = {**a, "score": score(a)}
    out["total"] = f"{sum(out['A']['score'].values())}/8"
    print(json.dumps(out, indent=2))
    with open("results_mirrors.json", "w") as f:
        json.dump(out, f, indent=2)

if __name__ == "__main__":
    main()
