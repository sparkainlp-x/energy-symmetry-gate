# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
"""Experiment E2: tau=1.35 estimated-sigma confidence-gated moving mirror.
Classical toy only. See prereg.md (frozen+hashed before code).
Gate: trust mirror iff s <= 1.35 * sigma_hat(y), sigma_hat from first
differences of the judged realization alone (no truth/axis/oracle sigma).
Local only, nothing pushed."""
import json
import os

import numpy as np

N = 64
IDX = np.arange(N)
SIGMA_TRUE = 0.3  # generation + E11 scoring only; never inside the gate
TAU_MULT = 1.35
LAGS = list(range(0, 25))
DELTAS = [-4, -2, 0, 2, 4]
M = 256
N_CAL = 16  # exploratory calibration-pooled arm only
SEED_SETS = {"A": list(range(67001, 67129)), "B": list(range(68001, 68129))}
AXES = sorted({32 - lag + d for lag in LAGS for d in DELTAS})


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


def sigma_hat(y):
    """Per-realization noise estimate from y alone: RMS first
    differences / sqrt(2). No truth, centre, axis, or true sigma."""
    d = np.diff(y, axis=1)
    return np.sqrt(np.mean(d ** 2, axis=1)) / np.sqrt(2)


def gated_estimate(y, axis, tau_mult=TAU_MULT):
    """Primary gate: mirror iff s <= tau_mult * sigma_hat(y), else raw.
    Returns (estimate, accepted_mask, ratio r = s / sigma_hat)."""
    r = mirror_resid_score(y, axis) / sigma_hat(y)
    accept = r <= tau_mult
    est = np.where(accept[:, None], mirror_avg(y, axis), y)
    return est, accept, r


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
    # per-axis pooled SSE: [ungated, gated_primary, gated_oracle, gated_pooled]
    axis_sse = {a: np.zeros(4) for a in AXES}
    axis_acc = {a: np.zeros(3, dtype=int) for a in AXES}  # prim/oracle/pooled
    shared_sse = np.zeros(3)  # raw, static, oracle
    asym_sse = np.zeros(5)  # raw, ungated, gated_prim, gated_oracle, gated_pooled
    asym_acc = np.zeros(3, dtype=int)
    n_real = 0
    r_good, r_bad = [], []
    sig_hats, sig_cals = [], []
    # cells grouped by axis for AUC pooling (prereg: pooled over cells)
    cells_by_axis = {a: [(lag, d) for lag in LAGS for d in DELTAS
                         if 32 - lag + d == a] for a in AXES}

    for seed in seeds:
        rng = np.random.default_rng(seed)
        # exploratory calibration frames first (disjoint realizations,
        # estimate uses no truth); then judged, then asymmetric arm
        y_cal = truth + rng.normal(0, SIGMA_TRUE, (N_CAL, N))
        sig_cal = float(np.sqrt(np.mean(np.diff(y_cal, axis=1) ** 2)) / np.sqrt(2))
        sig_cals.append(sig_cal)
        y = truth + rng.normal(0, SIGMA_TRUE, (M, N))
        n_real += M
        sh = sigma_hat(y)
        sig_hats.append(sh)
        raw_sse = np.sum((y - truth) ** 2, axis=1)
        shared_sse += [raw_sse.sum(),
                       np.sum((mirror_avg(y, 24) - truth) ** 2),
                       np.sum((mirror_avg(y, 32) - truth) ** 2)]
        for axis in AXES:
            s = mirror_resid_score(y, axis)
            r = s / sh
            ung_sse = np.sum((mirror_avg(y, axis) - truth) ** 2, axis=1)
            acc_p = r <= TAU_MULT
            acc_o = s <= TAU_MULT * SIGMA_TRUE        # exploratory
            acc_c = s <= TAU_MULT * sig_cal           # exploratory
            axis_sse[axis] += [ung_sse.sum(),
                               np.where(acc_p, ung_sse, raw_sse).sum(),
                               np.where(acc_o, ung_sse, raw_sse).sum(),
                               np.where(acc_c, ung_sse, raw_sse).sum()]
            axis_acc[axis] += [int(acc_p.sum()), int(acc_o.sum()),
                               int(acc_c.sum())]
            for lag, d in cells_by_axis[axis]:
                m_mis = lag - d
                if abs(m_mis) <= 2:
                    r_good.append(r)
                elif 6 <= abs(m_mis) <= 12:
                    r_bad.append(r)
        y2 = truth_asym + rng.normal(0, SIGMA_TRUE, (M, N))
        raw2 = np.sum((y2 - truth_asym) ** 2, axis=1)
        ung2 = np.sum((mirror_avg(y2, 32) - truth_asym) ** 2, axis=1)
        s2 = mirror_resid_score(y2, 32)
        accs2 = [s2 / sigma_hat(y2) <= TAU_MULT,
                 s2 <= TAU_MULT * SIGMA_TRUE,
                 s2 <= TAU_MULT * sig_cal]
        asym_sse += [raw2.sum(), ung2.sum()] + [
            np.where(a, ung2, raw2).sum() for a in accs2]
        asym_acc += [int(a.sum()) for a in accs2]

    denom = n_real * N
    raw_mse, static_mse, oracle_mse = (shared_sse / denom).tolist()
    cells = {}
    for lag in LAGS:
        for d in DELTAS:
            axis = 32 - lag + d
            ung, gat, gat_o, gat_c = (axis_sse[axis] / denom).tolist()
            acc_p, acc_o, acc_c = (axis_acc[axis] / n_real).tolist()
            cells[f"L{lag}_d{d:+d}"] = {
                "lag": lag, "delta": d, "misalign": lag - d, "axis": axis,
                "raw": raw_mse, "static": static_mse, "ungated": ung,
                "gated": gat, "oracle": oracle_mse,
                "ungated_over_raw": ung / raw_mse,
                "gated_over_raw": gat / raw_mse,
                "accept_rate": acc_p,
                "exploratory_oracle_sigma": {
                    "gated_over_raw": gat_o / raw_mse, "accept_rate": acc_o},
                "exploratory_cal_pooled_sigma": {
                    "gated_over_raw": gat_c / raw_mse, "accept_rate": acc_c}}
    c0 = lambda lag: cells[f"L{lag}_d+0"]
    retention = lambda lag: float(
        (raw_mse - c0(lag)["gated"]) / (raw_mse - oracle_mse))
    max_gated = max(c["gated_over_raw"] for c in cells.values())
    worst = max(cells, key=lambda k: cells[k]["gated_over_raw"])
    ung_by_lag = [c0(l)["ungated"] for l in LAGS]
    peak_lag = int(np.argmax(ung_by_lag))
    accept_m0 = float(np.mean([c["accept_rate"] for c in cells.values()
                               if c["misalign"] == 0]))
    accept_bad = float(np.mean([c["accept_rate"] for c in cells.values()
                                if 8 <= abs(c["misalign"]) <= 12]))
    asym = {"raw": float(asym_sse[0] / denom),
            "ungated": float(asym_sse[1] / denom),
            "gated": float(asym_sse[2] / denom),
            "accept_count": int(asym_acc[0]),
            "accept_rate": float(asym_acc[0] / n_real),
            "exploratory_oracle_sigma": {
                "gated": float(asym_sse[3] / denom),
                "accept_count": int(asym_acc[1])},
            "exploratory_cal_pooled_sigma": {
                "gated": float(asym_sse[4] / denom),
                "accept_count": int(asym_acc[2])}}
    sh_all = np.concatenate(sig_hats)
    sig_stats = {
        "median_ratio_to_true": float(np.median(sh_all) / SIGMA_TRUE),
        "mean_ratio_to_true": float(np.mean(sh_all) / SIGMA_TRUE),
        "iqr_over_median": float((np.percentile(sh_all, 75)
                                  - np.percentile(sh_all, 25))
                                 / np.median(sh_all)),
        "p5_ratio": float(np.percentile(sh_all, 5) / SIGMA_TRUE),
        "p95_ratio": float(np.percentile(sh_all, 95) / SIGMA_TRUE),
        "cal_pooled_median_ratio": float(np.median(sig_cals) / SIGMA_TRUE),
        "cal_pooled_iqr_over_median": float(
            (np.percentile(sig_cals, 75) - np.percentile(sig_cals, 25))
            / np.median(sig_cals))}
    danger = [6, 7, 8]
    conf_auc = auc(np.concatenate(r_bad), np.concatenate(r_good))
    checks = {
        "E2-1": all(c0(l)["ungated"] > 1.05 * raw_mse for l in danger),
        "E2-2": max_gated <= 1.05,
        "E2-3": retention(0) >= 0.80 and retention(2) >= 0.65,
        "E2-4": conf_auc >= 0.90,
        "E2-5": accept_m0 >= 0.85 and accept_bad <= 0.20,
        "E2-6": (np.mean([c0(l)["gated"] for l in danger])
                 < 0.90 * np.mean([c0(l)["ungated"] for l in danger])),
        "E2-7": static_mse > 1.10 * raw_mse,
        "E2-8": oracle_mse < 0.65 * raw_mse,
        "E2-9": (5 <= peak_lag <= 23
                 and ung_by_lag[peak_lag] >= 1.10 * ung_by_lag[24]
                 and ung_by_lag[24] <= 1.10 * raw_mse),
        "E2-10": (asym["accept_count"] == 0
                  and asym["gated"] < asym["ungated"]
                  and asym["gated"] <= 1.10 * asym["raw"]),
        "E2-11": (0.97 <= sig_stats["median_ratio_to_true"] <= 1.04
                  and sig_stats["iqr_over_median"] <= 0.20),
    }

    def expl_summary(key):
        ratios = [c[key]["gated_over_raw"] for c in cells.values()]
        # retention from gated MSE reconstructed via ratio * raw
        ret = lambda lag: float((raw_mse - c0(lag)[key]["gated_over_raw"]
                                 * raw_mse) / (raw_mse - oracle_mse))
        return {"max_gated_over_raw": float(max(ratios)),
                "retention_L0": ret(0), "retention_L2": ret(2),
                "accept_m0": float(np.mean(
                    [c[key]["accept_rate"] for c in cells.values()
                     if c["misalign"] == 0])),
                "accept_8le_absm_le12": float(np.mean(
                    [c[key]["accept_rate"] for c in cells.values()
                     if 8 <= abs(c["misalign"]) <= 12]))}

    return {
        "n_realizations": n_real,
        "raw_mse": raw_mse, "static_mse": static_mse,
        "oracle_mse": oracle_mse,
        "max_gated_over_raw": float(max_gated), "worst_cell": worst,
        "retention_L0": retention(0), "retention_L2": retention(2),
        "retention_L2_ungated_ceiling": float(
            (raw_mse - c0(2)["ungated"]) / (raw_mse - oracle_mse)),
        "confidence_auc_ratio": conf_auc,
        "accept_m0": accept_m0, "accept_8le_absm_le12": accept_bad,
        "danger_mean_ungated": float(np.mean([c0(l)["ungated"] for l in danger])),
        "danger_mean_gated": float(np.mean([c0(l)["gated"] for l in danger])),
        "peak_lag_delta0": peak_lag,
        "peak_ungated_over_raw": float(ung_by_lag[peak_lag] / raw_mse),
        "ungated_L24_over_raw": float(ung_by_lag[24] / raw_mse),
        "ungated_over_raw_by_lag_delta0": [float(u / raw_mse) for u in ung_by_lag],
        "gated_over_raw_by_lag_delta0": [c0(l)["gated_over_raw"] for l in LAGS],
        "accept_by_lag_delta0": [c0(l)["accept_rate"] for l in LAGS],
        "asym": asym,
        "sigma_hat_stats": sig_stats,
        "exploratory_oracle_sigma": expl_summary("exploratory_oracle_sigma"),
        "exploratory_cal_pooled_sigma": expl_summary(
            "exploratory_cal_pooled_sigma"),
        "cells": cells,
        "checks": {k: bool(v) for k, v in checks.items()},
        "score": int(sum(checks.values())),
    }


if __name__ == "__main__":
    out = {name: run_set(seeds) for name, seeds in SEED_SETS.items()}
    for name, v in out.items():
        print(name, v["score"], "/11",
              [c for c, ok in v["checks"].items() if not ok],
              "raw=%.4f oracle=%.4f max_gated/raw=%.3f (%s) AUC=%.3f "
              "retL0=%.3f retL2=%.3f (ungated ceiling %.3f) peakL=%d "
              "asym_acc=%d sig_med=%.3f"
              % (v["raw_mse"], v["oracle_mse"], v["max_gated_over_raw"],
                 v["worst_cell"], v["confidence_auc_ratio"],
                 v["retention_L0"], v["retention_L2"],
                 v["retention_L2_ungated_ceiling"], v["peak_lag_delta0"],
                 v["asym"]["accept_count"],
                 v["sigma_hat_stats"]["median_ratio_to_true"]))
        for key in ("exploratory_oracle_sigma",
                    "exploratory_cal_pooled_sigma"):
            e = v[key]
            print("  ", key, "max=%.3f retL0=%.3f retL2=%.3f acc_m0=%.3f "
                  "acc_bad=%.3f" % (e["max_gated_over_raw"], e["retention_L0"],
                                    e["retention_L2"], e["accept_m0"],
                                    e["accept_8le_absm_le12"]))
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                        "results.json")
    with open(path, "w") as f:
        json.dump(out, f, indent=1)
    print("wrote", path)
