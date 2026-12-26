# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
"""Experiment N3: noise-assisted confidence for the E-family gate at
K=2 vs matched deterministic tau. Implements prereg.md exactly (frozen
before this code; sha256 in prereg.sha256). Classical toy simulation
ONLY; no nature/quantum/brain/optics/consciousness claim. Zero
external replication."""
import hashlib
import json
import os

import numpy as np

N = 64
IDX = np.arange(N)
SIGMA_TRUE = 0.3          # generation + scoring only; never in gate
TAU = 1.35
TAU_MATCHED = 1.25        # sqrt(1.35^2 - 0.5^2) = 1.254, frozen 1.25
FRAME_ETA = 0.15          # 0.5 * sigma
LAGS = list(range(0, 25))
DELTAS = [-4, -2, 0, 2, 4]
M = 256
SEED_SETS = {"primary": list(range(85001, 85129)),
             "robustness": list(range(86001, 86129))}
AXES = sorted({32 - lag + d for lag in LAGS for d in DELTAS})

# arm -> dict(k, tau, mode, c)  mode: std|stat|sham|frame
ARMS = {
    "k8_std": {"k": 8, "tau": TAU, "mode": "std", "c": 0.0},
    "k4_std": {"k": 4, "tau": TAU, "mode": "std", "c": 0.0},
    "k2_std": {"k": 2, "tau": TAU, "mode": "std", "c": 0.0},
    "k2_stat025": {"k": 2, "tau": TAU, "mode": "stat", "c": 0.25},
    "k2_stat05": {"k": 2, "tau": TAU, "mode": "stat", "c": 0.50},
    "k2_stat10": {"k": 2, "tau": TAU, "mode": "stat", "c": 1.00},
    "k2_matched": {"k": 2, "tau": TAU_MATCHED, "mode": "std", "c": 0.0},
    "k2_sham": {"k": 2, "tau": TAU, "mode": "sham", "c": 0.50},
    "k2_frame05": {"k": 2, "tau": TAU, "mode": "frame", "c": 0.0},
}
ARM_NAMES = list(ARMS)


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
    d = np.diff(y, axis=1)
    return np.sqrt(np.mean(d ** 2, axis=1)) / np.sqrt(2)


def effective_s_sh(s, sh, z, mode, c):
    """Statistic-noise (numerator) / sham (denominator) transforms."""
    if mode == "stat":
        return np.sqrt(s ** 2 + (c * sh * z) ** 2), sh
    if mode == "sham":
        return s, np.sqrt(sh ** 2 + (c * sh * z) ** 2)
    return s, sh


def block_accept(s, sh, k, tau):
    s_b = np.sqrt(np.mean(s.reshape(-1, k) ** 2, axis=1))
    sh_b = np.sqrt(np.mean(sh.reshape(-1, k) ** 2, axis=1))
    acc_b = (s_b / sh_b) <= tau
    return np.repeat(acc_b, k), acc_b


def arm_accept(s, sh, z, cfg):
    s_eff, sh_eff = effective_s_sh(s, sh, z, cfg["mode"], cfg["c"])
    return block_accept(s_eff, sh_eff, cfg["k"], cfg["tau"])


def run_set(seeds):
    truth = profile(32)
    truth_asym = truth + odd(32)
    gated_sse = {a: {ax: 0.0 for ax in AXES} for a in ARM_NAMES}
    acc_blocks = {a: {ax: 0 for ax in AXES} for a in ARM_NAMES}
    asym_gated = {a: 0.0 for a in ARM_NAMES}
    asym_acc = {a: 0 for a in ARM_NAMES}
    shared = np.zeros(3)              # clean raw, static, oracle SSE
    asym_raw = asym_ung = 0.0
    n_real = 0

    for seed in seeds:
        rng = np.random.default_rng(seed)
        y = truth + rng.normal(0, SIGMA_TRUE, (M, N))
        z = rng.normal(size=M)
        y_f = y + FRAME_ETA * rng.normal(size=(M, N))
        n_real += M
        sh, sh_f = sigma_hat(y), sigma_hat(y_f)
        raw_sse = np.sum((y - truth) ** 2, axis=1)
        raw_f_sse = np.sum((y_f - truth) ** 2, axis=1)
        shared += [raw_sse.sum(),
                   np.sum((mirror_avg(y, 24) - truth) ** 2),
                   np.sum((mirror_avg(y, 32) - truth) ** 2)]
        for axis in AXES:
            s = mirror_resid_score(y, axis)
            ung_sse = np.sum((mirror_avg(y, axis) - truth) ** 2, axis=1)
            s_f = mirror_resid_score(y_f, axis)
            ung_f_sse = np.sum((mirror_avg(y_f, axis) - truth) ** 2,
                               axis=1)
            for name in ARM_NAMES:
                cfg = ARMS[name]
                if cfg["mode"] == "frame":
                    acc, acc_b = block_accept(s_f, sh_f, cfg["k"],
                                              cfg["tau"])
                    gated_sse[name][axis] += np.where(
                        acc, ung_f_sse, raw_f_sse).sum()
                else:
                    acc, acc_b = arm_accept(s, sh, z, cfg)
                    gated_sse[name][axis] += np.where(
                        acc, ung_sse, raw_sse).sum()
                acc_blocks[name][axis] += int(acc_b.sum())
        # asymmetric-truth arm
        y2 = truth_asym + rng.normal(0, SIGMA_TRUE, (M, N))
        z2 = rng.normal(size=M)
        y2_f = y2 + FRAME_ETA * rng.normal(size=(M, N))
        sh2, sh2_f = sigma_hat(y2), sigma_hat(y2_f)
        raw2 = np.sum((y2 - truth_asym) ** 2, axis=1)
        raw2_f = np.sum((y2_f - truth_asym) ** 2, axis=1)
        ung2 = np.sum((mirror_avg(y2, 32) - truth_asym) ** 2, axis=1)
        ung2_f = np.sum((mirror_avg(y2_f, 32) - truth_asym) ** 2, axis=1)
        asym_raw += raw2.sum()
        asym_ung += ung2.sum()
        s2 = mirror_resid_score(y2, 32)
        s2_f = mirror_resid_score(y2_f, 32)
        for name in ARM_NAMES:
            cfg = ARMS[name]
            if cfg["mode"] == "frame":
                acc, acc_b = block_accept(s2_f, sh2_f, cfg["k"],
                                          cfg["tau"])
                asym_gated[name] += np.where(acc, ung2_f, raw2_f).sum()
            else:
                acc, acc_b = arm_accept(s2, sh2, z2, cfg)
                asym_gated[name] += np.where(acc, ung2, raw2).sum()
            asym_acc[name] += int(acc_b.sum())

    denom = n_real * N
    raw_mse, static_mse, oracle_mse = (shared / denom).tolist()
    arms = {}
    for name in ARM_NAMES:
        cfg = ARMS[name]
        n_blocks = n_real // cfg["k"]
        cells = {}
        for lag in LAGS:
            for d in DELTAS:
                axis = 32 - lag + d
                gat = gated_sse[name][axis] / denom
                cells[f"L{lag}_d{d:+d}"] = {
                    "misalign": lag - d, "gated": gat,
                    "gated_over_raw": gat / raw_mse,
                    "accept_rate_blocks":
                        acc_blocks[name][axis] / n_blocks}
        ret = lambda lag: float(
            (raw_mse - cells[f"L{lag}_d+0"]["gated"])
            / (raw_mse - oracle_mse))
        arms[name] = {
            "k": cfg["k"], "tau": cfg["tau"], "mode": cfg["mode"],
            "c": cfg["c"], "n_blocks": int(n_blocks),
            "max_gated_over_raw": float(max(
                c["gated_over_raw"] for c in cells.values())),
            "worst_cell": max(cells,
                              key=lambda kk: cells[kk]["gated_over_raw"]),
            "retention_L0": ret(0), "retention_L2": ret(2),
            "accept_m0_blocks": float(np.mean(
                [c["accept_rate_blocks"] for c in cells.values()
                 if c["misalign"] == 0])),
            "accept_8le_absm_le12_blocks": float(np.mean(
                [c["accept_rate_blocks"] for c in cells.values()
                 if 8 <= abs(c["misalign"]) <= 12])),
            "asym_accept_count_blocks": int(asym_acc[name]),
            "asym_accept_rate": float(asym_acc[name] / n_blocks),
            "asym_gated_over_raw": float(
                (asym_gated[name] / denom) / (asym_raw / denom)),
            "cells": cells,
        }
    return {"n_realizations": n_real, "raw_mse": raw_mse,
            "static_mse": static_mse, "oracle_mse": oracle_mse,
            "asym_raw_mse": float(asym_raw / denom),
            "asym_ungated_mse": float(asym_ung / denom),
            "arms": arms}


def evaluate_claims(res):
    a = res["arms"]
    def c(value, bar, ok):
        return {"value": float(value), "bar": bar, "pass": bool(ok)}
    st, mt, std = a["k2_stat05"], a["k2_matched"], a["k2_std"]
    return {
        "N3-1_k2std_sanity": c(std["retention_L2"],
                               "retL2>=0.60 and max<=1.05",
                               std["retention_L2"] >= 0.60
                               and std["max_gated_over_raw"] <= 1.05),
        "N3-2_stat_exact_refusal": c(st["asym_accept_count_blocks"],
                                     "== 0",
                                     st["asym_accept_count_blocks"] == 0),
        "N3-3_stat_retention": c(st["retention_L2"], ">= 0.65",
                                 st["retention_L2"] >= 0.65),
        "N3-4_stat_no_harm": c(st["max_gated_over_raw"], "<= 1.05",
                               st["max_gated_over_raw"] <= 1.05),
        "N3-5_stat_dominates_matched": c(
            st["retention_L2"] - mt["retention_L2"],
            "ret>=matched, asym<=matched, max<=matched",
            st["retention_L2"] >= mt["retention_L2"]
            and st["asym_accept_count_blocks"]
            <= mt["asym_accept_count_blocks"]
            and st["max_gated_over_raw"] <= mt["max_gated_over_raw"]),
        "N3-6_matched_free_move": c(mt["retention_L2"],
                                    "asym==0 and retL2>=0.65",
                                    mt["asym_accept_count_blocks"] == 0
                                    and mt["retention_L2"] >= 0.65),
        "N3-7_frame_dilutes_refusal": c(
            a["k2_frame05"]["asym_accept_count_blocks"], "> 0",
            a["k2_frame05"]["asym_accept_count_blocks"] > 0),
        "N3-8_frame_retention_tax": c(a["k2_frame05"]["retention_L2"],
                                      "<= 0.60",
                                      a["k2_frame05"]["retention_L2"]
                                      <= 0.60),
        "N3-9_sham_wrong_channel": c(a["k2_sham"]["asym_accept_count_blocks"],
                                     "> asym_k2std",
                                     a["k2_sham"]["asym_accept_count_blocks"]
                                     > std["asym_accept_count_blocks"]),
        "N3-10_dose_trade": c(a["k2_stat10"]["retention_L2"],
                              "asym10<=asym05<=asym025 and ret10<=ret05",
                              a["k2_stat10"]["asym_accept_count_blocks"]
                              <= st["asym_accept_count_blocks"]
                              <= a["k2_stat025"]["asym_accept_count_blocks"]
                              and a["k2_stat10"]["retention_L2"]
                              <= st["retention_L2"]),
    }


def run_all():
    out = {"experiment": "exp-n3-noise-assisted-confidence",
           "limits": ("classical toy simulation only; no nature/quantum/"
                      "brain/optics/consciousness claim; zero external "
                      "replication"),
           "params": {"N": N, "sigma": SIGMA_TRUE, "tau": TAU,
                      "tau_matched": TAU_MATCHED, "frame_eta": FRAME_ETA,
                      "M_per_seed": M},
           "sets": {}}
    for label, seeds in SEED_SETS.items():
        res = run_set(seeds)
        claims = evaluate_claims(res)
        res.update({"seeds": [seeds[0], seeds[-1]],
                    "n_seeds": len(seeds), "claims": claims,
                    "score": int(sum(v["pass"] for v in claims.values())),
                    "n_claims": len(claims)})
        out["sets"][label] = res
    return out


def write_results_md(out, path):
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "prereg.md"), "rb") as f:
        prereg_hash = hashlib.sha256(f.read()).hexdigest()
    L = ["<!-- SPDX-License-Identifier: AGPL-3.0-only -->",
         "<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->",
         "# Results — Experiment N3: noise-assisted confidence at K=2 "
         "vs matched tau",
         "",
         "Classical toy simulation ONLY; no nature/quantum/brain/optics/"
         "consciousness claim. Zero external replication.",
         f"Preregistration frozen before code: `prereg.md` sha256 "
         f"`{prereg_hash}`. Bars never moved; FAILs kept. Retention and "
         "max gated/raw use clean raw/oracle denominators for all arms.",
         ""]
    for label in ("primary", "robustness"):
        s = out["sets"][label]
        L += [f"## {label.capitalize()} set — seeds {s['seeds'][0]}.."
              f"{s['seeds'][1]} ({s['n_seeds']} seeds, M=256): "
              f"score {s['score']}/{s['n_claims']}", "",
              f"Clean raw MSE {s['raw_mse']:.4f}, oracle "
              f"{s['oracle_mse']:.4f}, static {s['static_mse']:.4f}; "
              f"asym raw {s['asym_raw_mse']:.4f}, asym ungated "
              f"{s['asym_ungated_mse']:.4f}.", "",
              "| arm | max gated/raw | ret L0 | ret L2 | asym accept | "
              "asym gated/raw |",
              "|---|---|---|---|---|---|"]
        for name in ARM_NAMES:
            r = s["arms"][name]
            L.append(f"| {name} | {r['max_gated_over_raw']:.4f} | "
                     f"{r['retention_L0']:.4f} | {r['retention_L2']:.4f} | "
                     f"{r['asym_accept_count_blocks']}/{r['n_blocks']} | "
                     f"{r['asym_gated_over_raw']:.4f} |")
        L += ["", "| claim | value | bar | verdict |",
              "|---|---|---|---|"]
        for name, cl in s["claims"].items():
            L.append(f"| {name} | {cl['value']:.4f} | {cl['bar']} | "
                     f"{'PASS' if cl['pass'] else 'FAIL'} |")
        fails = [n for n, cl in s["claims"].items() if not cl["pass"]]
        L += ["", "FAILs kept: " + (", ".join(fails) if fails else "none"),
              ""]
    L += ["## Exploratory (no claims, no bars)", ""]
    for label in ("primary", "robustness"):
        a = out["sets"][label]["arms"]
        L.append(
            f"- {label}: k8_std retL2 {a['k8_std']['retention_L2']:.4f} "
            f"asym {a['k8_std']['asym_accept_count_blocks']}/"
            f"{a['k8_std']['n_blocks']} max "
            f"{a['k8_std']['max_gated_over_raw']:.4f}; k4_std retL2 "
            f"{a['k4_std']['retention_L2']:.4f} asym "
            f"{a['k4_std']['asym_accept_count_blocks']}/"
            f"{a['k4_std']['n_blocks']}; accept m=0 stat05 "
            f"{a['k2_stat05']['accept_m0_blocks']:.4f} vs matched "
            f"{a['k2_matched']['accept_m0_blocks']:.4f}; accept "
            f"8<=|m|<=12 stat05 "
            f"{a['k2_stat05']['accept_8le_absm_le12_blocks']:.4f}.")
    L += ["", "Anything noticed in the exploratory lines is a hypothesis "
          "for a future preregistration, not a result of this one. "
          "No post-hoc claim upgrades.", ""]
    with open(path, "w") as f:
        f.write("\n".join(L))


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    results = run_all()
    with open(os.path.join(here, "results.json"), "w") as f:
        json.dump(results, f, indent=2)
    write_results_md(results, os.path.join(here, "results.md"))
    for label in ("primary", "robustness"):
        s = results["sets"][label]
        print(f"{label}: score {s['score']}/{s['n_claims']} "
              f"raw={s['raw_mse']:.4f} oracle={s['oracle_mse']:.4f}")
        for name in ARM_NAMES:
            r = s["arms"][name]
            print(f"  {name:12s} max={r['max_gated_over_raw']:.4f} "
                  f"retL2={r['retention_L2']:.4f} "
                  f"asym={r['asym_accept_count_blocks']}/{r['n_blocks']}")
        for name, cl in s["claims"].items():
            print(f"  {name}: {cl['value']:.4f} bar {cl['bar']} "
                  f"{'PASS' if cl['pass'] else 'FAIL'}")
