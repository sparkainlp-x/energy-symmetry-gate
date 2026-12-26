# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
"""Experiment E3: windowed-confidence gated moving mirror. Classical toy
only. See prereg.md (frozen+hashed before code). Block gate K=8, tau_mult
1.35 unmoved from exp-e2; confidence pooled over block. Local only."""
import json
import os

import numpy as np

N = 64
IDX = np.arange(N)
SIGMA_TRUE = 0.3  # generation + E3-11 scoring only; never inside the gate
TAU_MULT = 1.35
K_BLOCK = 8
K_SWEEP = [1, 2, 4, 16]  # exploratory only
LAGS = list(range(0, 25))
DELTAS = [-4, -2, 0, 2, 4]
M = 256
SEED_SETS = {"A": list(range(77001, 77129)), "B": list(range(78001, 78129))}
AXES = sorted({32 - lag + d for lag in LAGS for d in DELTAS})


def profile(centre, w=6.0, amp=1.0):
    return amp * np.exp(-((IDX - centre) / w) ** 2)


def odd(centre, w=6.0, amp=1.2):
    s = (IDX - centre) / w
    return amp * s * np.exp(-s ** 2 / 2)


def mirror_avg(y, axis):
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


def sigma_hat(y):
    """Per-realization noise estimate from y alone (no truth/axis/sigma)."""
    d = np.diff(y, axis=1)
    return np.sqrt(np.mean(d ** 2, axis=1)) / np.sqrt(2)


def block_ratio(s, sh, k=K_BLOCK):
    """Pooled block confidence ratio r_block for consecutive blocks of k.
    s, sh: per-realization arrays, len divisible by k."""
    s_b = np.sqrt(np.mean(s.reshape(-1, k) ** 2, axis=1))
    sh_b = np.sqrt(np.mean(sh.reshape(-1, k) ** 2, axis=1))
    return s_b / sh_b, sh_b


def block_accept(s, sh, k=K_BLOCK, tau_mult=TAU_MULT):
    """Returns (per-realization accept mask, per-block accept, r_block)."""
    r_b, _ = block_ratio(s, sh, k)
    acc_b = r_b <= tau_mult
    return np.repeat(acc_b, k), acc_b, r_b


def gated_estimate(y, axis, k=K_BLOCK, tau_mult=TAU_MULT):
    """Block-gated estimate; y rows are consecutive frames in blocks of k."""
    s = mirror_resid_score(y, axis)
    acc, acc_b, r_b = block_accept(s, sigma_hat(y), k, tau_mult)
    est = np.where(acc[:, None], mirror_avg(y, axis), y)
    return est, acc_b, r_b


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
    ks = [K_BLOCK] + K_SWEEP
    # per axis, per k: gated SSE sum; block accept count
    axis_gated = {a: {k: 0.0 for k in ks} for a in AXES}
    axis_ung = {a: 0.0 for a in AXES}
    axis_acc_b = {a: {k: 0 for k in ks} for a in AXES}
    shared_sse = np.zeros(3)  # raw, static, oracle
    asym_raw = asym_ung = 0.0
    asym_gated = {k: 0.0 for k in ks}
    asym_acc_b = {k: 0 for k in ks}
    n_real = 0
    r_good, r_bad = [], []
    sh_blocks = []
    cells_by_axis = {a: [(lag, d) for lag in LAGS for d in DELTAS
                         if 32 - lag + d == a] for a in AXES}

    for seed in seeds:
        rng = np.random.default_rng(seed)
        y = truth + rng.normal(0, SIGMA_TRUE, (M, N))
        n_real += M
        sh = sigma_hat(y)
        _, sh_b = block_ratio(np.zeros(M), sh, K_BLOCK)
        sh_blocks.append(sh_b)
        raw_sse = np.sum((y - truth) ** 2, axis=1)
        shared_sse += [raw_sse.sum(),
                       np.sum((mirror_avg(y, 24) - truth) ** 2),
                       np.sum((mirror_avg(y, 32) - truth) ** 2)]
        for axis in AXES:
            s = mirror_resid_score(y, axis)
            ung_sse = np.sum((mirror_avg(y, axis) - truth) ** 2, axis=1)
            axis_ung[axis] += ung_sse.sum()
            for k in ks:
                acc, acc_b, r_b = block_accept(s, sh, k)
                axis_gated[axis][k] += np.where(acc, ung_sse, raw_sse).sum()
                axis_acc_b[axis][k] += int(acc_b.sum())
                if k == K_BLOCK:
                    for lag, d in cells_by_axis[axis]:
                        m_mis = lag - d
                        if abs(m_mis) <= 2:
                            r_good.append(r_b)
                        elif 6 <= abs(m_mis) <= 12:
                            r_bad.append(r_b)
        y2 = truth_asym + rng.normal(0, SIGMA_TRUE, (M, N))
        raw2 = np.sum((y2 - truth_asym) ** 2, axis=1)
        ung2 = np.sum((mirror_avg(y2, 32) - truth_asym) ** 2, axis=1)
        asym_raw += raw2.sum()
        asym_ung += ung2.sum()
        s2, sh2 = mirror_resid_score(y2, 32), sigma_hat(y2)
        for k in ks:
            acc, acc_b, _ = block_accept(s2, sh2, k)
            asym_gated[k] += np.where(acc, ung2, raw2).sum()
            asym_acc_b[k] += int(acc_b.sum())

    denom = n_real * N
    raw_mse, static_mse, oracle_mse = (shared_sse / denom).tolist()

    def build_cells(k):
        n_blocks = n_real // k
        cells = {}
        for lag in LAGS:
            for d in DELTAS:
                axis = 32 - lag + d
                ung = axis_ung[axis] / denom
                gat = axis_gated[axis][k] / denom
                cells[f"L{lag}_d{d:+d}"] = {
                    "lag": lag, "delta": d, "misalign": lag - d, "axis": axis,
                    "raw": raw_mse, "static": static_mse, "ungated": ung,
                    "gated": gat, "oracle": oracle_mse,
                    "ungated_over_raw": ung / raw_mse,
                    "gated_over_raw": gat / raw_mse,
                    "accept_rate_blocks": axis_acc_b[axis][k] / n_blocks}
        return cells

    cells = build_cells(K_BLOCK)
    c0 = lambda lag: cells[f"L{lag}_d+0"]
    retention = lambda lag: float(
        (raw_mse - c0(lag)["gated"]) / (raw_mse - oracle_mse))
    max_gated = max(c["gated_over_raw"] for c in cells.values())
    worst = max(cells, key=lambda kk: cells[kk]["gated_over_raw"])
    ung_by_lag = [c0(l)["ungated"] for l in LAGS]
    peak_lag = int(np.argmax(ung_by_lag))
    accept_m0 = float(np.mean([c["accept_rate_blocks"] for c in cells.values()
                               if c["misalign"] == 0]))
    accept_bad = float(np.mean([c["accept_rate_blocks"]
                                for c in cells.values()
                                if 8 <= abs(c["misalign"]) <= 12]))
    n_blocks = n_real // K_BLOCK
    asym = {"raw": float(asym_raw / denom),
            "ungated": float(asym_ung / denom),
            "gated": float(asym_gated[K_BLOCK] / denom),
            "accept_count_blocks": int(asym_acc_b[K_BLOCK]),
            "n_blocks": int(n_blocks),
            "accept_rate_blocks": float(asym_acc_b[K_BLOCK] / n_blocks)}
    sh_b_all = np.concatenate(sh_blocks)
    sig_stats = {
        "block_median_ratio_to_true": float(np.median(sh_b_all) / SIGMA_TRUE),
        "block_iqr_over_median": float(
            (np.percentile(sh_b_all, 75) - np.percentile(sh_b_all, 25))
            / np.median(sh_b_all)),
        "block_p5_ratio": float(np.percentile(sh_b_all, 5) / SIGMA_TRUE),
        "block_p95_ratio": float(np.percentile(sh_b_all, 95) / SIGMA_TRUE)}
    danger = [6, 7, 8]
    conf_auc = auc(np.concatenate(r_bad), np.concatenate(r_good))
    checks = {
        "E3-1": all(c0(l)["ungated"] > 1.05 * raw_mse for l in danger),
        "E3-2": max_gated <= 1.05,
        "E3-3": retention(0) >= 0.80 and retention(2) >= 0.65,
        "E3-4": conf_auc >= 0.90,
        "E3-5": accept_m0 >= 0.85 and accept_bad <= 0.20,
        "E3-6": (np.mean([c0(l)["gated"] for l in danger])
                 < 0.90 * np.mean([c0(l)["ungated"] for l in danger])),
        "E3-7": static_mse > 1.10 * raw_mse,
        "E3-8": oracle_mse < 0.65 * raw_mse,
        "E3-9": (5 <= peak_lag <= 23
                 and ung_by_lag[peak_lag] >= 1.10 * ung_by_lag[24]
                 and ung_by_lag[24] <= 1.10 * raw_mse),
        "E3-10": (asym["accept_count_blocks"] == 0
                  and asym["gated"] < asym["ungated"]
                  and asym["gated"] <= 1.10 * asym["raw"]),
        "E3-11": (0.97 <= sig_stats["block_median_ratio_to_true"] <= 1.04
                  and sig_stats["block_iqr_over_median"] <= 0.20),
    }

    def k_summary(k):
        ck = build_cells(k)
        ret = lambda lag: float((raw_mse - ck[f"L{lag}_d+0"]["gated"])
                                / (raw_mse - oracle_mse))
        return {"max_gated_over_raw": float(max(
                    c["gated_over_raw"] for c in ck.values())),
                "retention_L0": ret(0), "retention_L2": ret(2),
                "accept_m0_blocks": float(np.mean(
                    [c["accept_rate_blocks"] for c in ck.values()
                     if c["misalign"] == 0])),
                "accept_8le_absm_le12_blocks": float(np.mean(
                    [c["accept_rate_blocks"] for c in ck.values()
                     if 8 <= abs(c["misalign"]) <= 12])),
                "asym_accept_count_blocks": int(asym_acc_b[k]),
                "asym_n_blocks": int(n_real // k),
                "asym_accept_rate": float(asym_acc_b[k] / (n_real // k)),
                "asym_gated_over_raw": float(
                    (asym_gated[k] / denom) / (asym_raw / denom))}

    return {
        "n_realizations": n_real, "n_blocks_K8": int(n_blocks),
        "raw_mse": raw_mse, "static_mse": static_mse,
        "oracle_mse": oracle_mse,
        "max_gated_over_raw": float(max_gated), "worst_cell": worst,
        "retention_L0": retention(0), "retention_L2": retention(2),
        "retention_L2_ungated_ceiling": float(
            (raw_mse - c0(2)["ungated"]) / (raw_mse - oracle_mse)),
        "confidence_auc_block_ratio": conf_auc,
        "accept_m0_blocks": accept_m0,
        "accept_8le_absm_le12_blocks": accept_bad,
        "danger_mean_ungated": float(np.mean([c0(l)["ungated"] for l in danger])),
        "danger_mean_gated": float(np.mean([c0(l)["gated"] for l in danger])),
        "peak_lag_delta0": peak_lag,
        "peak_ungated_over_raw": float(ung_by_lag[peak_lag] / raw_mse),
        "ungated_L24_over_raw": float(ung_by_lag[24] / raw_mse),
        "ungated_over_raw_by_lag_delta0": [float(u / raw_mse) for u in ung_by_lag],
        "gated_over_raw_by_lag_delta0": [c0(l)["gated_over_raw"] for l in LAGS],
        "accept_blocks_by_lag_delta0": [c0(l)["accept_rate_blocks"]
                                        for l in LAGS],
        "asym": asym,
        "sigma_hat_block_stats": sig_stats,
        "exploratory_K_sweep": {f"K{k}": k_summary(k) for k in K_SWEEP},
        "cells": cells,
        "checks": {kk: bool(v) for kk, v in checks.items()},
        "score": int(sum(checks.values())),
    }


if __name__ == "__main__":
    out = {name: run_set(seeds) for name, seeds in SEED_SETS.items()}
    for name, v in out.items():
        print(name, v["score"], "/11",
              [c for c, ok in v["checks"].items() if not ok],
              "raw=%.4f oracle=%.4f max_gated/raw=%.3f (%s) AUC=%.4f "
              "retL0=%.3f retL2=%.3f (ceiling %.3f) peakL=%d "
              "asym_acc_blocks=%d/%d"
              % (v["raw_mse"], v["oracle_mse"], v["max_gated_over_raw"],
                 v["worst_cell"], v["confidence_auc_block_ratio"],
                 v["retention_L0"], v["retention_L2"],
                 v["retention_L2_ungated_ceiling"], v["peak_lag_delta0"],
                 v["asym"]["accept_count_blocks"], v["asym"]["n_blocks"]))
        for kk, e in v["exploratory_K_sweep"].items():
            print("  ", kk, "max=%.3f retL2=%.3f asym_acc=%d/%d (%.4f)"
                  % (e["max_gated_over_raw"], e["retention_L2"],
                     e["asym_accept_count_blocks"], e["asym_n_blocks"],
                     e["asym_accept_rate"]))
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                        "results.json")
    with open(path, "w") as f:
        json.dump(out, f, indent=1)
    print("wrote", path)
