# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
"""Experiment E: confidence-gated moving mirror. Classical toy only.
See prereg.md (frozen before code). Mechanism reused from
energy-symmetry-gate/moving_mirror.py: N=64, Gaussian w=6 centre 32,
sigma=0.3, mirror-average estimator, residual score RMS(y-mirror(y))/sqrt2.
Local only, nothing pushed."""
import json
import os

import numpy as np

N = 64
IDX = np.arange(N)
SIGMA = 0.3
TAU = 1.20 * SIGMA
LAGS = list(range(0, 13))
DELTAS = [-4, -2, 0, 2, 4]
M = 256
SEED_SETS = {"A": list(range(47001, 47129)), "B": list(range(48001, 48129))}
TAU_SWEEP = [1.05, 1.10, 1.20, 1.35, 1.50]  # exploratory, x sigma


def profile(centre, w=6.0, amp=1.0):
    return amp * np.exp(-((IDX - centre) / w) ** 2)


def odd(centre, w=6.0, amp=1.2):
    s = (IDX - centre) / w
    return amp * s * np.exp(-s ** 2 / 2)


def mirror_avg(y, axis):
    """y: (M,N); axis: int. Average each site with its mirror partner;
    sites whose mirror is out of range are left unchanged."""
    m = 2 * int(axis) - IDX
    valid = (m >= 0) & (m < N)
    out = y.copy()
    out[:, valid] = 0.5 * (y[:, valid] + y[:, m[valid]])
    return out


def mirror_resid_score(y, axis):
    m = 2 * int(axis) - IDX
    valid = (m >= 0) & (m < N)
    diff = y[:, valid] - y[:, m[valid]]
    return np.sqrt(np.mean(diff ** 2, axis=1)) / np.sqrt(2)


def gated_estimate(y, axis, tau=TAU):
    """Mirror if residual-score confidence passes, else fall back to raw.
    Returns (estimate, accepted_mask, scores)."""
    s = mirror_resid_score(y, axis)
    accept = s <= tau
    est = np.where(accept[:, None], mirror_avg(y, axis), y)
    return est, accept, s


def auc(pos, neg):
    pos, neg = np.asarray(pos), np.asarray(neg)
    order = np.argsort(np.concatenate([neg, pos]), kind="mergesort")
    ranks = np.empty(len(order))
    ranks[order] = np.arange(1, len(order) + 1)
    return float((ranks[len(neg):].sum() - len(pos) * (len(pos) + 1) / 2)
                 / (len(pos) * len(neg)))


def run_set(seeds):
    truth = profile(32)
    truth_asym = truth + odd(32)
    # pooled SSE accumulators per cell: [raw, static, ungated, gated, oracle]
    cells = {(lag, d): np.zeros(5) for lag in LAGS for d in DELTAS}
    accept = {(lag, d): 0 for lag in LAGS for d in DELTAS}
    n_real = 0
    s_good, s_bad = [], []
    asym_sse = np.zeros(3)  # raw, ungated(axis32), gated(axis32)
    asym_accept = 0
    # exploratory tau sweep at delta=0: per-realization SSEs kept per lag
    expl = {lag: {"s": [], "raw_sse": [], "mir_sse": []} for lag in LAGS}

    for seed in seeds:
        rng = np.random.default_rng(seed)
        y = truth + rng.normal(0, SIGMA, (M, N))
        n_real += M
        raw_sse = np.sum((y - truth) ** 2, axis=1)
        static_sse = np.sum((mirror_avg(y, 24) - truth) ** 2, axis=1)
        oracle_sse = np.sum((mirror_avg(y, 32) - truth) ** 2, axis=1)
        for lag in LAGS:
            for d in DELTAS:
                axis = 32 - lag + d
                est_g, acc, s = gated_estimate(y, axis)
                ung_sse = np.sum((mirror_avg(y, axis) - truth) ** 2, axis=1)
                gat_sse = np.where(acc, ung_sse, raw_sse)
                cells[(lag, d)] += [raw_sse.sum(), static_sse.sum(),
                                     ung_sse.sum(), gat_sse.sum(),
                                     oracle_sse.sum()]
                accept[(lag, d)] += int(acc.sum())
                m_mis = lag - d
                if abs(m_mis) <= 2:
                    s_good.append(s)
                elif abs(m_mis) >= 6:
                    s_bad.append(s)
                if d == 0:
                    expl[lag]["s"].append(s)
                    expl[lag]["raw_sse"].append(raw_sse)
                    expl[lag]["mir_sse"].append(ung_sse)
        y2 = truth_asym + rng.normal(0, SIGMA, (M, N))
        est_g2, acc2, _ = gated_estimate(y2, 32)
        asym_sse += [np.sum((y2 - truth_asym) ** 2),
                     np.sum((mirror_avg(y2, 32) - truth_asym) ** 2),
                     np.sum((est_g2 - truth_asym) ** 2)]
        asym_accept += int(acc2.sum())

    denom = n_real * N
    cell_mse = {}
    for (lag, d), sse in cells.items():
        raw, static, ung, gat, ora = (sse / denom).tolist()
        cell_mse[f"L{lag}_d{d:+d}"] = {
            "lag": lag, "delta": d, "misalign": lag - d, "axis": 32 - lag + d,
            "raw": raw, "static": static, "ungated": ung, "gated": gat,
            "oracle": ora, "ungated_over_raw": ung / raw,
            "gated_over_raw": gat / raw,
            "accept_rate": accept[(lag, d)] / n_real}
    c0 = lambda lag: cell_mse[f"L{lag}_d+0"]
    raw0 = c0(0)["raw"]
    max_gated_ratio = max(c["gated_over_raw"] for c in cell_mse.values())
    worst_cell = max(cell_mse, key=lambda k: cell_mse[k]["gated_over_raw"])
    danger = [6, 7, 8]
    asym = {"raw": float(asym_sse[0] / denom),
            "ungated": float(asym_sse[1] / denom),
            "gated": float(asym_sse[2] / denom),
            "accept_rate": asym_accept / n_real}
    checks = {
        "E1": all(c0(l)["ungated"] > 1.05 * c0(l)["raw"] for l in danger),
        "E2": max_gated_ratio <= 1.05,
        "E3": ((raw0 - c0(0)["gated"]) / (raw0 - c0(0)["oracle"]) >= 0.80
               and (raw0 - c0(2)["gated"]) / (raw0 - c0(2)["oracle"]) >= 0.65),
        "E4": auc(np.concatenate(s_bad), np.concatenate(s_good)) >= 0.90,
        "E5": (np.mean([c["accept_rate"] for c in cell_mse.values()
                        if c["misalign"] == 0]) >= 0.85
               and np.mean([c["accept_rate"] for c in cell_mse.values()
                            if abs(c["misalign"]) >= 8]) <= 0.20),
        "E6": (np.mean([c0(l)["gated"] for l in danger])
               < 0.90 * np.mean([c0(l)["ungated"] for l in danger])),
        "E7": c0(0)["static"] > 1.10 * raw0,
        "E8": c0(0)["oracle"] < 0.65 * raw0,
        "E9": c0(8)["ungated"] > c0(12)["ungated"],
        "E10": asym["gated"] < asym["ungated"] and asym["gated"] <= 1.10 * asym["raw"],
    }
    tau_sweep = {}
    for lag in LAGS:
        s = np.concatenate(expl[lag]["s"])
        raw_sse = np.concatenate(expl[lag]["raw_sse"])
        mir_sse = np.concatenate(expl[lag]["mir_sse"])
        tau_sweep[f"L{lag}"] = {
            f"tau{mult}": {
                "gated_mse": float(np.where(s <= mult * SIGMA, mir_sse,
                                            raw_sse).sum() / denom),
                "accept_rate": float(np.mean(s <= mult * SIGMA))}
            for mult in TAU_SWEEP}
    return {
        "n_realizations": n_real,
        "raw_mse": raw0, "static_mse": c0(0)["static"],
        "oracle_mse": c0(0)["oracle"],
        "max_gated_over_raw": float(max_gated_ratio),
        "worst_cell": worst_cell,
        "retention_L0": float((raw0 - c0(0)["gated"]) / (raw0 - c0(0)["oracle"])),
        "retention_L2": float((raw0 - c0(2)["gated"]) / (raw0 - c0(2)["oracle"])),
        "confidence_auc": auc(np.concatenate(s_bad), np.concatenate(s_good)),
        "accept_m0": float(np.mean([c["accept_rate"] for c in cell_mse.values()
                                    if c["misalign"] == 0])),
        "accept_absm_ge8": float(np.mean(
            [c["accept_rate"] for c in cell_mse.values()
             if abs(c["misalign"]) >= 8])),
        "danger_mean_ungated": float(np.mean([c0(l)["ungated"] for l in danger])),
        "danger_mean_gated": float(np.mean([c0(l)["gated"] for l in danger])),
        "asym": asym,
        "cells": cell_mse,
        "exploratory_tau_sweep_delta0": tau_sweep,
        "checks": {k: bool(v) for k, v in checks.items()},
        "score": int(sum(checks.values())),
    }


if __name__ == "__main__":
    out = {name: run_set(seeds) for name, seeds in SEED_SETS.items()}
    for name, v in out.items():
        print(name, v["score"], "/10",
              [c for c, ok in v["checks"].items() if not ok],
              "raw=%.4f oracle=%.4f max_gated/raw=%.3f (%s) AUC=%.3f"
              % (v["raw_mse"], v["oracle_mse"], v["max_gated_over_raw"],
                 v["worst_cell"], v["confidence_auc"]))
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                        "results.json")
    with open(path, "w") as f:
        json.dump(out, f, indent=1)
    print("wrote", path)
