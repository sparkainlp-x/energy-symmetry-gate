# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
"""Monte Carlo uncertainty addendum — classical toy only.

Sparky checks the door many times, so one unlucky seed cannot
pretend to be the truth.

Preregistered in prereg_mc.md (frozen before this code).
No physics, particle, quantum, or real-energy claim. Simulated
units. Zero external replication.
"""
import json, math, platform, sys
import numpy as np
from ablation import batch_relax, walls

M = 512
SEED_BASE = 25230000
HS = [0.0, 0.001, 0.003, 0.01, 0.03]
CONDITIONS = [(0.10, h) for h in HS] + [(0.50, 0.01), (0.50, 0.03)]


def wilson(k, n, z=1.959964):
    p = k / n
    den = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / den
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return p, max(0.0, centre - half), min(1.0, centre + half)


def boot_ci(values, rng, n_boot=10000):
    values = np.asarray(values, dtype=float)
    idx = rng.integers(0, len(values), size=(n_boot, len(values)))
    means = values[idx].mean(axis=1)
    return float(np.percentile(means, 2.5)), float(np.percentile(means, 97.5))


def run_dynamics(m=M, steps=20000):
    rng = np.random.default_rng(SEED_BASE)
    base = rng.normal(size=(m, 64))          # unit normals, paired
    rows, meta = [], []
    for sigma, h in CONDITIONS:
        rows.append(base * sigma)
        meta += [(sigma, h)] * m
    phi0 = np.vstack(rows)
    bias_col = np.array([h for _, h in meta])[:, None]
    phi, _, _ = batch_relax(phi0, 0.20, steps, bias=bias_col)
    means = phi.mean(axis=1).reshape(len(CONDITIONS), m)
    wall = walls(phi).reshape(len(CONDITIONS), m)
    local = np.abs(phi).mean(axis=1).reshape(len(CONDITIONS), m)
    return means, wall, local


def dynamics_report(means, wall, local):
    rng = np.random.default_rng(SEED_BASE + 999)
    out = {}
    for i, (sigma, h) in enumerate(CONDITIONS):
        k = int(np.sum(means[i] > 0))
        p, lo, hi = wilson(k, means.shape[1])
        wlo, whi = boot_ci(wall[i], rng)
        out[f"sigma{sigma}_h{h}"] = dict(
            alignment=p, wilson95=[lo, hi], wilson_width=hi - lo,
            mean_phi=float(means[i].mean()),
            mean_abs_phi_local=float(local[i].mean()),
            walls_mean=float(wall[i].mean()), walls_sd=float(wall[i].std()),
            walls_median=float(np.median(wall[i])),
            walls_q90=float(np.percentile(wall[i], 90)),
            walls_max=int(wall[i].max()),
            p_walls_ge1=float(np.mean(wall[i] >= 1)),
            walls_mean_boot95=[wlo, whi])
    # paired walls difference h=0.03 minus h=0 at sigma0=0.10
    diff = wall[4].astype(float) - wall[0].astype(float)
    dlo, dhi = boot_ci(diff, rng)
    out["paired_walls_diff_h003_minus_h0"] = dict(
        mean=float(diff.mean()), boot95=[dlo, dhi],
        frac_reduced=float(np.mean(diff < 0)),
        frac_same=float(np.mean(diff == 0)),
        frac_increased=float(np.mean(diff > 0)))
    # uncertainty scaling at observed p (h=0.01, sigma0=0.10)
    p = out["sigma0.1_h0.01"]["alignment"]
    widths = {}
    for n in (16, 64, 256, 512):
        _, lo, hi = wilson(round(p * n), n)
        widths[str(n)] = hi - lo
    out["wilson_width_by_n"] = widths
    out["wilson_width_ratio_16_over_512"] = widths["16"] / widths["512"]
    return out


def estimator_report(m=4096, sigma=0.3):
    rng = np.random.default_rng(SEED_BASE + 555000)
    rhos = [0.0, 0.25, 0.5, 0.75, 1.0, 2.0]
    # even truth + even noise + odd component, A6 design, batched
    half = rng.normal(size=(m, 32))
    even_truth = np.hstack([half, half[:, ::-1]])
    even_truth /= np.sqrt(np.mean(even_truth**2, axis=1, keepdims=True))
    noise = rng.normal(scale=sigma, size=(m, 64))  # general noise, A6 design
    half_o = rng.normal(size=(m, 32))
    odd_unit = np.hstack([half_o, -half_o[:, ::-1]])
    odd_unit /= np.sqrt(np.mean(odd_unit**2, axis=1, keepdims=True))
    out = {}
    ratios = []
    for rho in rhos:
        truth = even_truth + math.sqrt(rho) * sigma * odd_unit
        obs = truth + noise
        raw = np.mean((obs - truth) ** 2, axis=1)
        mir = np.mean((0.5 * (obs + obs[:, ::-1]) - truth) ** 2, axis=1)
        ratio = float(mir.mean() / raw.mean())
        ratios.append(ratio)
        idx = rng.integers(0, m, size=(2000, m))
        boot = mir[idx].mean(axis=1) / raw[idx].mean(axis=1)
        out[f"rho{rho}"] = dict(
            mse_raw=float(raw.mean()), mse_mirror=float(mir.mean()),
            ratio=ratio,
            ratio_boot95=[float(np.percentile(boot, 2.5)),
                          float(np.percentile(boot, 97.5))])
    # crossover by linear interpolation of ratio-1
    rho_star = None
    for a, b, ra, rb in zip(rhos, rhos[1:], ratios, ratios[1:]):
        if ra <= 1.0 <= rb:
            rho_star = a + (b - a) * (1.0 - ra) / (rb - ra)
            break
    out["rho_star"] = rho_star
    return out


def score(dyn, est):
    align = [dyn[f"sigma0.1_h{h}"]["alignment"] for h in HS[1:]]
    mono = all(b >= a - 1 / M for a, b in zip(align, align[1:]))
    h001 = dyn["sigma0.1_h0.01"]
    return {
        "MC1": bool(h001["wilson_width"] < 0.06 and mono),
        "MC2": bool(1 <= dyn["sigma0.1_h0.0"]["walls_mean"] <= 10
                    and dyn["sigma0.1_h0.0"]["p_walls_ge1"] >= 0.80),
        "MC3": bool(dyn["paired_walls_diff_h003_minus_h0"]["mean"] < 0
                    and dyn["paired_walls_diff_h003_minus_h0"]["boot95"][1] < 0),
        "MC4": bool(0.47 <= est["rho0.0"]["ratio"] <= 0.53
                    and est["rho0.0"]["ratio_boot95"][1]
                    - est["rho0.0"]["ratio_boot95"][0] < 0.05
                    and est["rho_star"] is not None
                    and 0.35 <= est["rho_star"] <= 0.65),
        "MC5": bool(3.0 <= dyn["wilson_width_ratio_16_over_512"] <= 7.0),
    }


def main():
    means, wall, local = run_dynamics()
    dyn = dynamics_report(means, wall, local)
    est = estimator_report()
    sc = score(dyn, est)
    out = dict(dynamics=dyn, estimator=est, score=sc,
               total=f"{sum(sc.values())}/5",
               python=sys.version.split()[0], numpy=np.__version__,
               platform=platform.platform())
    with open("results_mc.json", "w") as f:
        json.dump(out, f, indent=2)
    lines = ["# Results — Monte Carlo uncertainty addendum (2026-12-25)",
             "", "Classical toy only, metaphor only, no physics/real-energy claim.",
             "Prereg frozen before code (`prereg_mc.md`).",
             f"**{out['total']} preregistered.** M=512 paired initial conditions,",
             "20000 steps, gamma=0.20; estimator M=4096.",
             f"Python {out['python']}, NumPy {out['numpy']}.",
             "Zero external replication.", "",
             "| Arm | Verdict |", "|---|---|"]
    for k, v in sc.items():
        lines.append(f"| {k} | {'PASS' if v else '**FAIL kept**'} |")
    lines += ["", "Full numbers: `results_mc.json`."]
    with open("results_mc.md", "w") as f:
        f.write("\n".join(lines) + "\n")
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
