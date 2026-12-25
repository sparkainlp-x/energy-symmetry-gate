# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
"""Exploratory (post-prereg, labelled): domains, bias, energy cycle."""
import json
import numpy as np
from sim import N, DT, force, total_energy, potential

def relax_batch(seeds, steps=4000, sigma=0.01, gamma=0.2, bias=0.0):
    phis = np.array([np.random.default_rng(s).normal(scale=sigma, size=N) for s in seeds])
    pis = np.zeros_like(phis)
    for _ in range(steps):
        lap = np.roll(phis, -1, 1) - 2 * phis + np.roll(phis, 1, 1)
        pis += DT * (phis - phis**3 + 0.5 * lap + bias)
        pis *= (1 - gamma * DT)
        phis += DT * pis
    return phis

seeds = [25220000 + i for i in range(64)]
out = {}
for label, kw in [("no_bias", {}), ("bias_0.01", {"bias": 0.01}),
                  ("bias_0.05", {"bias": 0.05}), ("long_20000", {"steps": 20000})]:
    phis = relax_batch(seeds, **kw)
    out[label] = dict(
        mean_abs_phi_local=float(np.mean(np.abs(phis))),
        mean_abs_mean=float(np.mean(np.abs(phis.mean(1)))),
        global_break_rate=float(np.mean(np.abs(phis.mean(1)) > 0.8)),
        pos_domain_frac=float(np.mean(phis > 0)),
        domain_walls_per_seed=float(np.mean(np.sum(np.diff(np.sign(phis), axis=1) != 0, axis=1))),
    )

# Energy cycle: fall 0 -> vacuum (dissipated), then reset vacuum -> 0 (paid)
phi = np.random.default_rng(seeds[0]).normal(scale=0.01, size=N); pi = np.zeros(N)
e_start = total_energy(phi, pi); dissipated = 0.0
for _ in range(8000):
    pi += 0.5 * DT * force(phi); phi += DT * pi; pi += 0.5 * DT * force(phi)
    before = total_energy(phi, pi); pi *= (1 - 0.2 * DT)
    dissipated += before - total_energy(phi, pi)
e_vacuum = total_energy(phi, pi)
reset_cost = potential(np.zeros(N)) - potential(phi)  # uniform reset, gradient removed too
out["cycle"] = dict(e_start=e_start, e_vacuum=e_vacuum, dissipated=dissipated,
                    reset_cost_potential=float(reset_cost),
                    net_cycle=float(dissipated - reset_cost),
                    note="fall releases <= reset repays; net <= 0 up to gradient/initial-noise terms")
# Symmetric excitation: +/- delta average cancels cubic term
d = 0.1
sym_cost = 0.5 * ((potential(np.full(N, 1 + d)) - potential(np.ones(N))) +
                  (potential(np.full(N, 1 - d)) - potential(np.ones(N)))) / N
out["excitation"] = dict(one_sided=0.011025, symmetric_avg=float(sym_cost),
                         quad_pred=0.01, cubic_term=float(d**3))
print(json.dumps(out, indent=2))
with open("analysis.json", "w") as f: json.dump(out, f, indent=2)
