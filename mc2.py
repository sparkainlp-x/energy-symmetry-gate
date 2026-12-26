# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
"""Monte Carlo threshold-curve addendum — classical toy only.

Sparky checks the door 2048 times and walks the bias up slowly,
so we can see exactly where the door starts saying yes.

Preregistered in prereg_mc2.md (frozen before this code).
No physics, particle, quantum, or real-energy claim. Simulated
units. Zero external replication.
"""
import hashlib, json, math, platform, sys
import numpy as np
from ablation import batch_relax, walls
from mc import wilson, boot_ci

M = 2048
SEED_BASE = 25240000
HS = [0.0, 0.005, 0.01, 0.013, 0.016, 0.019, 0.022, 0.025, 0.03]
CONDITIONS = [(0.10, h) for h in HS] + [(0.50, 0.01), (0.50, 0.03)]
FROZEN_FILES = ["prereg.md", "results.json", "prereg_mirrors.md",
                "results_mirrors.json", "prereg_ablation.md",
                "results_ablation.json", "prereg_mc.md",
                "results_mc.json", "prereg_mc2.md"]


def sha256_file(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def interp_crossing(hs, align, level=0.90):
    """First h where alignment reaches level, linear in h."""
    if align[0] >= level:
        return float(hs[0])
    for (h0, a0), (h1, a1) in zip(zip(hs, align), zip(hs[1:], align[1:])):
        if a0 < level <= a1:
            return float(h0 + (h1 - h0) * (level - a0) / (a1 - a0))
    return None


def run_dynamics(m=M, steps=20000, seed_base=SEED_BASE):
    rng = np.random.default_rng(seed_base)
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


def bootstrap_h90(aligned, rng, n_boot=10000):
    """Paired bootstrap of h90; aligned is (len(HS), m) bool."""
    m = aligned.shape[1]
    vals = []
    done = 0
    while done < n_boot:
        chunk = min(1000, n_boot - done)
        idx = rng.integers(0, m, size=(chunk, m))
        boot_align = aligned[:, idx].mean(axis=2)   # (len(HS), chunk)
        for j in range(chunk):
            v = interp_crossing(HS, boot_align[:, j])
            if v is not None:
                vals.append(v)
        done += chunk
    vals = np.array(vals)
    return dict(n_boot=n_boot, n_finite=int(len(vals)),
                ci95=[float(np.percentile(vals, 2.5)),
                      float(np.percentile(vals, 97.5))],
                median=float(np.median(vals)),
                sd=float(vals.std()))


def per_ic_threshold(aligned):
    """aligned: (len(HS), m) bool. Crossing = first aligned grid h."""
    ever = aligned.any(axis=0)
    first_idx = np.argmax(aligned, axis=0)
    crossing = np.where(ever, np.array(HS)[first_idx], np.inf)
    quantiles = {}
    for q in (0.5, 0.75, 0.9, 0.95):
        # inverse-CDF empirical quantile on the grid (inf if censored)
        hit = [h for h in HS if np.mean(crossing <= h) >= q]
        quantiles[f"q{int(q * 100)}"] = float(hit[0]) if hit else None
    seen = np.maximum.accumulate(aligned, axis=0)
    nonmono = np.any(seen & ~aligned, axis=0)
    return dict(quantiles=quantiles,
                censored_frac=float(np.mean(~ever)),
                nonmonotone_frac=float(np.mean(nonmono)),
                frac_aligned_at_h0=float(np.mean(aligned[0])))


def logistic_h90(align, m):
    """Descriptive only: WLS logit fit vs log10(h), h>0."""
    hs = np.array(HS[1:])
    p = np.clip(np.array(align[1:]), 0.5 / m, 1 - 0.5 / m)
    x = np.log10(hs)
    y = np.log(p / (1 - p))
    w = m * p * (1 - p)
    X = np.column_stack([np.ones_like(x), x])
    beta = np.linalg.solve(X.T @ (w[:, None] * X), X.T @ (w * y))
    logit90 = math.log(0.9 / 0.1)
    return dict(intercept=float(beta[0]), slope_per_decade=float(beta[1]),
                h90_logistic=float(10 ** ((logit90 - beta[0]) / beta[1])))


def report(means, wall, local):
    m = means.shape[1]
    rng = np.random.default_rng(SEED_BASE + 999)
    curve = {}
    for i, (sigma, h) in enumerate(CONDITIONS):
        k = int(np.sum(means[i] > 0))
        p, lo, hi = wilson(k, m)
        curve[f"sigma{sigma}_h{h}"] = dict(
            alignment=p, wilson95=[lo, hi], wilson_width=hi - lo,
            mean_phi=float(means[i].mean()),
            mean_abs_phi_local=float(local[i].mean()),
            walls_mean=float(wall[i].mean()),
            walls_sd=float(wall[i].std()),
            p_walls_ge1=float(np.mean(wall[i] >= 1)))
    aligned = means[:len(HS)] > 0
    align = aligned.mean(axis=1)
    h90 = interp_crossing(HS, align)
    boot = bootstrap_h90(aligned, rng)
    half = m // 2
    h90_first = interp_crossing(HS, aligned[:, :half].mean(axis=1))
    h90_second = interp_crossing(HS, aligned[:, half:].mean(axis=1))
    per_ic = per_ic_threshold(aligned)
    # walls paired difference h=0.03 (index 8) minus h=0 (index 0)
    wdiff = wall[8].astype(float) - wall[0].astype(float)
    wd_lo, wd_hi = boot_ci(wdiff, rng)
    # sigma shift at h=0.01: condition 9 (sigma0.5) minus condition 2
    sdiff = (means[9] > 0).astype(float) - (means[2] > 0).astype(float)
    sd_lo, sd_hi = boot_ci(sdiff, rng)
    # descriptive: aligned-but-walled at grid h nearest h90
    nearest = int(np.argmin([abs(h - h90) for h in HS])) if h90 else None
    abw = None
    if nearest is not None:
        sel = aligned[nearest]
        abw = dict(h=HS[nearest],
                   frac_aligned_and_walls_ge2=float(
                       np.mean(sel & (wall[nearest] >= 2))),
                   frac_of_aligned_with_walls_ge2=float(
                       np.mean(wall[nearest][sel] >= 2)) if sel.any() else None)
    return dict(
        curve=curve,
        h90=h90, h90_bootstrap=boot,
        h90_split_half=dict(first=h90_first, second=h90_second,
                            abs_diff=(abs(h90_first - h90_second)
                                      if None not in (h90_first, h90_second)
                                      else None)),
        per_ic=per_ic,
        paired_walls_diff_h003_minus_h0=dict(
            mean=float(wdiff.mean()), boot95=[wd_lo, wd_hi],
            frac_reduced=float(np.mean(wdiff < 0)),
            frac_increased=float(np.mean(wdiff > 0))),
        sigma_shift_h001=dict(
            paired_diff=float(sdiff.mean()), boot95=[sd_lo, sd_hi]),
        aligned_but_walled_near_h90=abw,
        logistic_descriptive=logistic_h90(align, m))


def score(rep):
    c = rep["curve"]
    align = [c[f"sigma0.1_h{h}"]["alignment"] for h in HS]
    mono = all(b >= a - 0.005 for a, b in zip(align, align[1:]))
    h001 = c["sigma0.1_h0.01"]
    boot = rep["h90_bootstrap"]
    q90 = rep["per_ic"]["quantiles"]["q90"]
    return {
        "T1": bool(h001["wilson_width"] < 0.04
                   and h001["wilson95"][1] < 0.90),
        "T2": bool(mono and align[2] < 0.90 and align[-1] >= 0.98),
        "T3": bool(rep["h90"] is not None and 0.01 < rep["h90"] < 0.03
                   and boot["ci95"][1] - boot["ci95"][0] <= 0.008
                   and rep["h90_split_half"]["abs_diff"] is not None
                   and rep["h90_split_half"]["abs_diff"] <= 0.006),
        "T4": bool(q90 is not None and rep["h90"] is not None
                   and abs(q90 - rep["h90"]) <= 0.003
                   and rep["per_ic"]["nonmonotone_frac"] <= 0.10),
        "T5": bool(1 <= c["sigma0.1_h0.0"]["walls_mean"] <= 10
                   and c["sigma0.1_h0.0"]["p_walls_ge1"] >= 0.80
                   and rep["paired_walls_diff_h003_minus_h0"]["boot95"][1] < 0
                   and c["sigma0.1_h0.03"]["walls_mean"] < 0.5),
        "T6": bool(rep["sigma_shift_h001"]["paired_diff"] <= -0.05
                   and rep["sigma_shift_h001"]["boot95"][1] < -0.02
                   and c["sigma0.5_h0.03"]["alignment"] >= 0.98),
    }


def main():
    hashes_before = {f: sha256_file(f) for f in FROZEN_FILES}
    means, wall, local = run_dynamics()
    rep = report(means, wall, local)
    sc = score(rep)
    hashes_after = {f: sha256_file(f) for f in FROZEN_FILES}
    out = dict(report=rep, score=sc,
               total=f"{sum(sc.values())}/6",
               frozen_unchanged=hashes_before == hashes_after,
               frozen_hashes=hashes_before,
               python=sys.version.split()[0], numpy=np.__version__,
               platform=platform.platform())
    with open("results_mc2.json", "w") as f:
        json.dump(out, f, indent=2)
    lines = ["# Results — Monte Carlo threshold-curve addendum (2026-12-25)",
             "", "Classical toy only, metaphor only, no physics/real-energy claim.",
             "Prereg frozen before code (`prereg_mc2.md`).",
             f"**{out['total']} preregistered, FAILs kept unedited.** "
             "M=2048 paired initial conditions, fresh seed base 25240000,",
             "20000 steps, gamma=0.20. MC1 FAIL in results_mc.json stands.",
             f"Frozen files unchanged: {out['frozen_unchanged']}.",
             f"Python {out['python']}, NumPy {out['numpy']}.",
             "Zero external replication.", "",
             "| h (sigma0=0.10) | alignment | Wilson 95% | walls mean |",
             "|---|---|---|---|"]
    for h in HS:
        r = rep["curve"][f"sigma0.1_h{h}"]
        lines.append(f"| {h} | {r['alignment']:.4f} | "
                     f"[{r['wilson95'][0]:.4f}, {r['wilson95'][1]:.4f}] | "
                     f"{r['walls_mean']:.3f} |")
    lines += ["", f"h90 = {rep['h90']}, bootstrap 95% CI "
              f"{rep['h90_bootstrap']['ci95']}, split-half "
              f"{rep['h90_split_half']}.",
              "", "| Arm | Verdict |", "|---|---|"]
    for k, v in sc.items():
        lines.append(f"| {k} | {'PASS' if v else '**FAIL kept**'} |")
    lines += ["", "Full numbers: `results_mc2.json`."]
    with open("results_mc2.md", "w") as f:
        f.write("\n".join(lines) + "\n")
    print(json.dumps({"score": sc, "total": out["total"],
                      "h90": rep["h90"],
                      "h90_ci95": rep["h90_bootstrap"]["ci95"],
                      "frozen_unchanged": out["frozen_unchanged"]}, indent=2))


if __name__ == "__main__":
    main()
