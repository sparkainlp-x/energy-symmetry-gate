# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
"""Moving symmetry mirror + observer + noise: transfer to other repos.
Classical toy only. See prereg_moving_mirror.md (frozen before code)."""
import hashlib, hmac, json
import numpy as np

N = 64
IDX = np.arange(N)

def profile(centre, w=6.0, amp=1.0):
    return amp * np.exp(-((IDX - centre) / w) ** 2)

def odd(centre, w=6.0, amp=1.2):
    s = (IDX - centre) / w
    return amp * s * np.exp(-s ** 2 / 2)

def mirror_avg(y, axis):
    """y: (M,N); axis: int or (M,) int. Average each site with its mirror."""
    y = np.atleast_2d(y)
    axes = np.broadcast_to(np.asarray(axis), (y.shape[0],))
    out = y.copy()
    for a in np.unique(axes):
        rows = axes == a
        m = 2 * int(a) - IDX
        valid = (m >= 0) & (m < N)
        sub = y[rows]
        avg = sub.copy()
        avg[:, valid] = 0.5 * (sub[:, valid] + sub[:, m[valid]])
        out[rows] = avg
    return out

def mirror_resid_score(y, axis):
    y = np.atleast_2d(y)
    axes = np.broadcast_to(np.asarray(axis), (y.shape[0],))
    scores = np.empty(y.shape[0])
    for a in np.unique(axes):
        rows = np.where(axes == a)[0]
        m = 2 * int(a) - IDX
        valid = (m >= 0) & (m < N)
        diff = y[rows][:, valid] - y[rows][:, m[valid]]
        scores[rows] = np.sqrt(np.mean(diff ** 2, axis=1)) / np.sqrt(2)
    return scores

def auc(pos, neg):
    order = np.argsort(np.concatenate([neg, pos]))
    ranks = np.empty(len(order)); ranks[order] = np.arange(1, len(order) + 1)
    # average ranks for ties (rare with continuous scores; simple handling)
    return float((ranks[len(neg):].sum() - len(pos) * (len(pos) + 1) / 2)
                 / (len(pos) * len(neg)))

def arm_a(rng):
    M, sigma = 4000, 0.3
    truth = profile(32)
    y = truth + rng.normal(0, sigma, (M, N))
    mse = lambda est, tr: float(np.mean((est - tr) ** 2))
    sham_axes = rng.integers(8, 57, M)
    wgt = np.maximum(y - 0.2, 0) ** 2
    est_axis = np.round((wgt @ IDX) / np.maximum(wgt.sum(1), 1e-12)).astype(int)
    est_axis = np.clip(est_axis, 0, N - 1)
    res = {
        "raw": mse(y, truth),
        "static": mse(mirror_avg(y, 24), truth),
        "moving_oracle": mse(mirror_avg(y, 32), truth),
        "wrong_way": mse(mirror_avg(y, 16), truth),
        "sham": mse(mirror_avg(y, sham_axes), truth),
        "moving_estimated": mse(mirror_avg(y, est_axis), truth),
        "est_axis_err_mean_abs": float(np.mean(np.abs(est_axis - 32))),
    }
    truth_asym = truth + odd(32)
    y2 = truth_asym + rng.normal(0, sigma, (M, N))
    res["asym_raw"] = mse(y2, truth_asym)
    res["asym_moving"] = mse(mirror_avg(y2, 32), truth_asym)
    # noise sweep (MM12 + exploratory)
    sweep = {}
    for s in (0.1, 0.6, 1.0):
        ys = truth + rng.normal(0, s, (M, N))
        sweep[str(s)] = {"raw": mse(ys, truth),
                         "moving": mse(mirror_avg(ys, 32), truth),
                         "static": mse(mirror_avg(ys, 24), truth)}
    res["sigma_sweep"] = sweep
    # exploratory lag sweep: axis = 32 - lag
    res["lag_sweep_mse"] = {str(lag): mse(mirror_avg(y, 32 - lag), truth)
                            for lag in range(0, 9)}
    return res

def arm_b(rng):
    M, sigma = 2000, 0.1
    def gen(trojan=False, legit_asym=False):
        c = rng.uniform(24, 40, M)
        base = np.exp(-((IDX[None, :] - c[:, None]) / 8) ** 2)
        if trojan:
            base = base + 0.7 * np.exp(-((IDX[None, :] - (c[:, None] + 12)) / 3) ** 2)
        if legit_asym:
            s = (IDX[None, :] - c[:, None]) / 8
            base = base + 1.2 * s * np.exp(-s ** 2 / 2)
        return base + rng.normal(0, sigma, (M, N)), np.round(c).astype(int)
    yh, ch = gen(); yt, ct = gen(trojan=True); yl, cl = gen(legit_asym=True)
    sh_mov, st_mov = mirror_resid_score(yh, ch), mirror_resid_score(yt, ct)
    sh_sta, st_sta = mirror_resid_score(yh, 32), mirror_resid_score(yt, 32)
    thr = float(np.percentile(sh_mov, 95))
    sl_mov = mirror_resid_score(yl, cl)
    return {"auc_moving": auc(st_mov, sh_mov), "auc_static": auc(st_sta, sh_sta),
            "thr95_moving": thr,
            "legit_asym_fpr": float(np.mean(sl_mov > thr)),
            "honest_score_moving_mean": float(sh_mov.mean()),
            "trojan_score_moving_mean": float(st_mov.mean())}

def arm_c(rng):
    M, sigma = 2000, 0.05
    centres = 12 + 4 * np.arange(8)
    templates = np.stack([profile(c) for c in centres])
    def pass_rate(challenged, responded):
        resp = templates[responded] + rng.normal(0, sigma, (M, N))
        resid = np.sqrt(np.mean((resp - templates[challenged]) ** 2, axis=1))
        return float(np.mean(resid < 0.10))
    a = rng.integers(0, 8, M)
    return {"static_mimicry": pass_rate(np.full(M, 3), np.full(M, 3)),
            "rotating_secret_mimicry": pass_rate(a, (a - 1) % 8),
            "leaked_schedule_mimicry": pass_rate(a, a)}

def arm_d(rng):
    M, T, alpha, sigma = 512, 2000, 0.7, 0.03
    def run(mode, q=0.0):
        x = np.zeros(M)
        for _ in range(T):
            if mode == "readonly":
                _ = x + rng.normal(0, sigma, M); continue
            s = sigma if mode == "single" else sigma / np.sqrt(2)
            reading = x + rng.normal(0, s, M)
            fire = np.abs(reading) >= q
            x = np.where(fire, x - alpha * reading, x)
        return float(np.var(x))
    # forged report gate (by construction, disclosed): HMAC key check
    key = b"toy-key"
    def apply_report(state, payload, tag):
        good = hmac.new(key, payload, hashlib.sha256).digest()
        return state + 1.0 if hmac.compare_digest(good, tag) else state
    forged_diff = abs(apply_report(0.0, b"mirror-report", b"forged") - 0.0)
    return {"readonly_var": run("readonly"), "single_var": run("single"),
            "pair_var": run("pair"), "pair_gated_var": run("pair", q=0.10),
            "forged_diff": float(forged_diff)}

def run_set(seed):
    rng = np.random.default_rng(seed)
    a, b, c, d = arm_a(rng), arm_b(rng), arm_c(rng), arm_d(rng)
    checks = {
        "MM1": a["moving_oracle"] < 0.75 * a["static"] and a["moving_oracle"] < 0.65 * a["raw"],
        "MM2": a["wrong_way"] > a["static"] and a["sham"] > 1.3 * a["moving_oracle"],
        "MM3": a["asym_moving"] > 1.3 * a["asym_raw"],
        "MM4": a["moving_estimated"] < a["static"] and a["moving_estimated"] > a["moving_oracle"],
        "MM5": b["auc_moving"] > 0.90 and b["auc_moving"] > b["auc_static"] + 0.15,
        "MM6": b["legit_asym_fpr"] > 0.40,
        "MM7": c["static_mimicry"] > 0.90 and c["rotating_secret_mimicry"] < 0.20,
        "MM8": c["leaked_schedule_mimicry"] > 0.90,
        "MM9": d["readonly_var"] == 0.0 and d["pair_var"] > 0
               and 0.3 <= d["pair_var"] / d["single_var"] <= 0.7,
        "MM10": d["pair_gated_var"] < 0.3 * d["pair_var"],
        "MM11": d["forged_diff"] == 0.0,
        "MM12": all(v["moving"] < v["raw"] for v in a["sigma_sweep"].values()),
    }
    return {"arm_a_epsilon": a, "arm_b_seam": b, "arm_c_mimicry": c,
            "arm_d_null": d, "checks": checks,
            "score": int(sum(checks.values()))}

if __name__ == "__main__":
    out = {"A": run_set(20261226), "B": run_set(20261227)}
    for k, v in out.items():
        print(k, v["score"], "/12", [c for c, ok in v["checks"].items() if not ok])
    with open("results_moving_mirror.json", "w") as f:
        json.dump(out, f, indent=1)
