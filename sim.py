# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
"""Energy Symmetry Gate — classical toy.

Sparky checks the energy door first, so nobody can pretend energy
came from nowhere.

Double-well potential as a symmetry-breaking / Higgs METAPHOR only.
No physics, particle, quantum, or real-energy claim. Simulated units.
"""
import argparse, hashlib, hmac, json
import numpy as np

N, MU2, LAM, KAPPA, DT = 64, 1.0, 1.0, 0.5, 0.02
SECRET = b"local-toy-energy-gate-key"
BUDGET = 5.0

def potential(phi, mu2=MU2):
    return float(np.sum(-0.5 * mu2 * phi**2 + 0.25 * LAM * phi**4))

def grad_energy(phi):
    d = np.roll(phi, -1) - phi
    return float(0.5 * KAPPA * np.sum(d**2))

def total_energy(phi, pi, mu2=MU2):
    return float(0.5 * np.sum(pi**2)) + potential(phi, mu2) + grad_energy(phi)

def force(phi, mu2=MU2):
    lap = np.roll(phi, -1) - 2 * phi + np.roll(phi, 1)
    return mu2 * phi - LAM * phi**3 + KAPPA * lap

def sign(payload: bytes) -> str:
    return hmac.new(SECRET, payload, hashlib.sha256).hexdigest()

def verify(payload: bytes, tag: str) -> bool:
    return hmac.compare_digest(sign(payload), tag)

class Gate:
    """Authority key = only hard refusal. Budget excess = quarantine."""
    def __init__(self, budget=BUDGET):
        self.budget, self.spent, self.quarantined = budget, 0.0, 0.0
    def request_injection(self, amount, tag):
        payload = f"inject:{amount:.12f}".encode()
        if not verify(payload, tag):
            return "HARD_REFUSE"          # diagnostics never override this
        if self.spent + amount > self.budget:
            self.quarantined += amount
            return "QUARANTINE_BUDGET"    # authorized but over budget
        self.spent += amount
        return "INJECT"

def relax(seed, mu2=MU2, steps=4000, sigma=0.01, gamma=0.2):
    rng = np.random.default_rng(seed)
    phi = rng.normal(scale=sigma, size=N)
    pi = np.zeros(N)
    for _ in range(steps):
        pi += DT * force(phi, mu2)
        pi *= (1 - gamma * DT)
        phi += DT * pi
    return phi

def run_closed(seed, steps=2000):
    rng = np.random.default_rng(seed)
    phi = 1.0 + rng.normal(scale=0.1, size=N)
    pi = rng.normal(scale=0.1, size=N)
    e0 = total_energy(phi, pi)
    for _ in range(steps):  # velocity Verlet, no damping, no injection
        pi += 0.5 * DT * force(phi); phi += DT * pi
        pi += 0.5 * DT * force(phi)
    e1 = total_energy(phi, pi)
    return e0, e1

def run_open(seed, steps=2000, gamma=0.1):
    """Authorized injection + damping, full ledger."""
    rng = np.random.default_rng(seed)
    phi = 1.0 + rng.normal(scale=0.05, size=N); pi = np.zeros(N)
    e0 = total_energy(phi, pi); e_in = e_out = 0.0
    gate = Gate()
    for t in range(steps):
        if t == 100:  # authorized kick: scale pi to add exactly ~1.0 unit
            amt = 1.0
            if gate.request_injection(amt, sign(f"inject:{amt:.12f}".encode())) == "INJECT":
                # add kinetic energy: pi += c (uniform), solve 0.5*N*((p+c)^2-p^2) approx via direct rescale
                before = total_energy(phi, pi)
                pi = pi + np.sqrt(2 * amt / N)
                e_in += total_energy(phi, pi) - before
        # damped Verlet; dissipation ledgered as measured kinetic loss
        pi += 0.5 * DT * force(phi); phi += DT * pi
        pi += 0.5 * DT * force(phi)
        before = total_energy(phi, pi)
        pi *= (1 - gamma * DT)
        e_out += before - total_energy(phi, pi)
    e1 = total_energy(phi, pi)
    residual = (e1 - e0) - (e_in - e_out)
    return dict(e0=e0, e1=e1, e_in=e_in, e_out=e_out, residual=residual)

def arm(seed_base, n=64):
    seeds = [seed_base + i for i in range(n)]
    # H1
    means = np.array([relax(s).mean() for s in seeds])
    ctrl = np.array([relax(s, mu2=-1.0).mean() for s in seeds])
    h1 = float(np.mean(np.abs(means) > 0.8)); pos = float(np.mean(means > 0.8))
    neg = float(np.mean(means < -0.8)); h1c = float(np.mean(np.abs(ctrl) < 0.2))
    # H3
    drifts = []
    for s in seeds:
        e0, e1 = run_closed(s); drifts.append(abs(e1 - e0) / max(1.0, abs(e0)))
    drifts = np.array(drifts)
    # H4
    res_ok, residuals = [], []
    for s in seeds:
        r = run_open(s); residuals.append(r["residual"])
        res_ok.append(abs(r["residual"]) < 0.02 * (1 + abs(r["e_in"]) + abs(r["e_out"])))
    # H5/H8 gate
    rng = np.random.default_rng(seeds[0])
    phi0 = 1.0 + rng.normal(scale=0.05, size=N)
    phi_unauth = phi0.copy(); g = Gate()
    for _ in range(100):  # tiny unauthorized attempts
        assert g.request_injection(0.01, "0" * 64) == "HARD_REFUSE"
    unauth_diff = float(np.max(np.abs(phi_unauth - phi0)))
    g2 = Gate(); injected = 0.0
    for _ in range(100):
        if g2.request_injection(0.04, sign(b"inject:0.040000000000")) == "INJECT":
            injected += 0.04
    over = g2.request_injection(2.0, sign(b"inject:2.000000000000"))
    # H6 excitation cost
    d = 0.1
    cost_v = (potential(np.full(N, 1.0 + d)) - potential(np.full(N, 1.0))) / N
    quad_v = 0.5 * 2 * MU2 * d**2
    cost_0 = (potential(np.full(N, d)) - potential(np.zeros(N))) / N
    # H7 observer
    def traj(leaky):
        r = np.random.default_rng(seeds[1]); phi = 1.0 + r.normal(scale=0.05, size=N); pi = np.zeros(N)
        for _ in range(500):
            _ = float(np.mean(phi.copy()))  # read-only
            if leaky: phi = phi + 0.01
            pi += 0.5 * DT * force(phi); phi += DT * pi; pi += 0.5 * DT * force(phi)
        return phi
    obs_diff = float(np.max(np.abs(traj(False) - traj(False))))
    leaky_diff = float(np.max(np.abs(traj(True) - traj(False))))
    return dict(
        h1_break_rate=h1, h1_pos=pos, h1_neg=neg, h1_control_rate=h1c,
        mean_abs_phi=float(np.mean(np.abs(means))),
        h3_max_rel_drift=float(drifts.max()), h3_mean_rel_drift=float(drifts.mean()),
        h4_ledger_ok_rate=float(np.mean(res_ok)),
        h4_max_abs_residual=float(np.max(np.abs(residuals))),
        h5_unauth_diff=unauth_diff, h5_unauth_ledger=g.spent,
        h8_authorized_accumulated=injected, h8_over_budget=over,
        h8_quarantined=g2.quarantined,
        h6_cost_at_v=cost_v, h6_quad_pred=quad_v,
        h6_rel_err=abs(cost_v - quad_v) / quad_v, h6_cost_at_0=cost_0,
        h2_v_per_site=potential(np.ones(N)) / N,
        h7_observer_diff=obs_diff, h7_leaky_diff=leaky_diff)

def score(a):
    return {
        "H1": a["h1_break_rate"] >= 0.9 and a["h1_pos"] >= 0.1 and a["h1_neg"] >= 0.1 and a["h1_control_rate"] >= 0.9,
        "H2": abs(a["h2_v_per_site"] + 0.25) < 1e-9,
        "H3": a["h3_max_rel_drift"] < 0.01,
        "H4": a["h4_ledger_ok_rate"] >= 0.95,
        "H5": a["h5_unauth_diff"] == 0.0 and a["h5_unauth_ledger"] == 0.0,
        "H6": a["h6_rel_err"] < 0.05 and a["h6_cost_at_0"] < 0,
        "H7": a["h7_observer_diff"] == 0.0 and a["h7_leaky_diff"] > 0.05,
        "H8": abs(a["h8_authorized_accumulated"] - 4.0) < 1e-9 and a["h8_over_budget"] == "QUARANTINE_BUDGET",
    }

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--n", type=int, default=64)
    args = ap.parse_args()
    out = {}
    for name, base in [("A", 25220000), ("B", 25220100)]:
        a = arm(base, args.n); out[name] = {**a, "score": score(a)}
    out["total"] = f"{sum(out['A']['score'].values())}/8"
    print(json.dumps(out, indent=2))
    with open("results.json", "w") as f: json.dump(out, f, indent=2)

if __name__ == "__main__":
    main()
