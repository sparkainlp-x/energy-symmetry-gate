# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
"""Light-pulse V2: exact-duty patterns, identity-bound symmetry gate,
honest dark-recalibration staleness. Classical toy only."""
import json
import numpy as np

SETS = {"A": range(73001, 73065), "B": range(74001, 74065)}


def exact_duty_on(T, duty, period):
    # Bresenham within each period block: exactly round(duty*period) ON,
    # evenly spread; intensity rescaled so total energy == T exactly.
    on = np.zeros(T, bool)
    k = max(1, round(duty * period))
    idx = (np.arange(k) * period // k)
    for start in range(0, T, period):
        on[start + idx[idx + start < T]] = True
    return on


def l1_run(seed, duty, period, mode="periodic"):
    rng = np.random.default_rng(seed)
    T = 600
    x = np.cumsum(rng.normal(0, 0.05, T))
    if duty >= 1:
        on = np.ones(T, bool)
    elif mode == "random":
        on = rng.random(T) < duty
    else:
        on = exact_duty_on(T, duty, period)
    inten = T / on.sum()
    g, est, var = 1.0, 0.0, 1.0
    se = 0.0
    gb, ga, prev = [], [], True
    for t in range(T):
        var += 0.05 ** 2
        if on[t]:
            if not prev:
                ga.append(g)
            y = (g * x[t] + rng.normal(0, 0.30 / np.sqrt(inten))) / g
            r = (0.30 / np.sqrt(inten) / g) ** 2
            kk = var / (var + r)
            est += kk * (y - est)
            var *= (1 - kk)
            g += -0.02 * inten * (g - 0.25)
        else:
            if prev:
                gb.append(g)
            if mode != "norecovery":
                g += 0.06 * (1.0 - g)
        prev = on[t]
        se += (est - x[t]) ** 2
    return se / T, (np.mean(gb) if gb else np.nan, np.mean(ga) if ga else np.nan)


def l1(seeds):
    arms = {}
    for duty in (0.05, 0.1, 0.25, 0.5, 0.75):
        for period in (5, 20, 50):
            arms[f"d{duty}_p{period}"] = float(np.mean(
                [l1_run(s, duty, period)[0] for s in seeds]))
    cont = float(np.mean([l1_run(s, 1.0, 1)[0] for s in seeds]))
    best_key = min(arms, key=arms.get)
    best = arms[best_key]
    bd = float(best_key.split("_")[0][1:])
    bp = int(best_key.split("_p")[1])
    p200 = float(np.mean([l1_run(s, 0.25, 200)[0] for s in seeds]))
    gb = np.nanmean([l1_run(s, 0.25, 20)[1][0] for s in seeds])
    ga = np.nanmean([l1_run(s, 0.25, 20)[1][1] for s in seeds])
    rand = float(np.mean([l1_run(s, bd, bp, "random")[0] for s in seeds]))
    norec = float(np.mean([l1_run(s, bd, bp, "norecovery")[0] for s in seeds]))
    claims = {
        "L1v2.1_best<=0.50cont": bool(best <= 0.50 * cont),
        "L1v2.2_reillum_gain>=0.05": bool(ga - gb >= 0.05),
        "L1v2.3_tooslow>=1.50": bool(p200 >= 1.50 * arms["d0.25_p20"]),
        "L1v2.4_random>=1.20best": bool(rand >= 1.20 * best),
        "L1v2.5_norecovery>=1.50best": bool(norec >= 1.50 * best),
        "L1v2.6_fast_not_harmful": bool(arms["d0.25_p5"] <= 1.15 * arms["d0.25_p20"]),
    }
    return claims, {"continuous": cont, "best": best_key, "best_mse": best,
                    "arms": arms, "p200_d0.25": p200, "gain_before": float(gb),
                    "gain_after": float(ga), "random": rand, "norecovery": norec}


def l2_run(seed, arm):
    rng = np.random.default_rng(seed)
    N, K, D, T = 64, 4, 8, 200
    anchors = rng.normal(size=(K, D))
    anchors *= 3.0 / np.linalg.norm(anchors, axis=1, keepdims=True)
    home = np.arange(N) % K
    pos = anchors[home] + rng.normal(0, 1.2, (N, D))
    mse0 = np.mean(np.sum((pos - anchors[home]) ** 2, axis=1))
    perm = np.array([1, 2, 3, 0])

    def gate(pattern):  # identity-bound: labelled centres, no permutation
        a = anchors / np.linalg.norm(anchors, axis=1, keepdims=True)
        p = pattern / np.linalg.norm(pattern, axis=1, keepdims=True)
        return float(np.sum(a * p, axis=1).mean()) >= 0.9

    accepted = on_steps = 0
    for t in range(T):
        pos = pos + rng.normal(0, 0.08, (N, D))
        if t % 2 == 1 or arm == "nolight":
            continue
        on_steps += 1
        if arm == "correct":
            target = anchors[home]
        elif arm == "patternfree":
            target = np.tile(pos.mean(axis=0), (N, 1))
        elif arm == "wrong":
            target = anchors[perm[home]]
        elif arm in ("wrong_gated", "correct_gated"):
            pattern = anchors[perm] if arm == "wrong_gated" else anchors
            if gate(pattern):
                accepted += 1
                target = pattern[home]
            else:
                continue
        else:
            raise ValueError(arm)
        pos = pos + 0.16 * (target - pos)
    mse = np.mean(np.sum((pos - anchors[home]) ** 2, axis=1))
    centres = np.array([pos[home == k].mean(axis=0) for k in range(K)])
    pd = lambda M: np.mean([np.linalg.norm(M[i] - M[j])
                            for i in range(K) for j in range(i + 1, K)])
    return {"order": 1 - mse / mse0, "diversity": pd(centres) / pd(anchors),
            "pos": pos, "accepted": accepted, "on_steps": on_steps}


def l2(seeds):
    arms = ["correct", "patternfree", "wrong", "wrong_gated",
            "correct_gated", "nolight"]
    agg, exact, acc_w, acc_c, on_total = {}, True, 0, 0, 0
    for arm in arms:
        runs = [l2_run(s, arm) for s in seeds]
        agg[arm] = {"order": float(np.mean([r["order"] for r in runs])),
                    "diversity": float(np.mean([r["diversity"] for r in runs]))}
        if arm == "wrong_gated":
            acc_w = sum(r["accepted"] for r in runs)
            exact = all(np.array_equal(r["pos"], l2_run(s, "nolight")["pos"])
                        for r, s in zip(runs, seeds))
        if arm == "correct_gated":
            acc_c = sum(r["accepted"] for r in runs)
            on_total = sum(r["on_steps"] for r in runs)
    claims = {
        "L2v2.1_correct>=free+0.15": bool(agg["correct"]["order"] >= agg["patternfree"]["order"] + 0.15),
        "L2v2.2_gated_wrong_zero": bool(acc_w == 0 and exact),
        "L2v2.3_gated_correct_all": bool(acc_c == on_total and on_total > 0),
        "L2v2.4_wrong_crystallizes_identity_lost": bool(
            agg["wrong"]["diversity"] >= 0.85 and
            agg["wrong"]["order"] <= agg["correct"]["order"] - 0.50),
        "L2v2.5_wrong_beats_drift": bool(agg["wrong"]["order"] > agg["nolight"]["order"]),
        "L2v2.6_free_melts": bool(agg["patternfree"]["diversity"] <= agg["correct"]["diversity"] - 0.15),
    }
    return claims, {"arms": agg, "accepted_wrong": acc_w,
                    "accepted_correct": acc_c, "on_steps": on_total}


def l3_run(seed, ld, mode):
    rng = np.random.default_rng(seed)
    true_gain, sd = 0.7, 0.3
    gain_est = 1.0
    x = 0.0
    if ld > 0 and mode == "dark":
        probes = true_gain * 2.0 + rng.normal(0, sd, ld)
        gain_est = probes.mean() / 2.0
        x += rng.normal(0, 0.05 * np.sqrt(ld))
    elif ld > 0 and mode == "illuminated":
        levels = 2.0 + np.cumsum(rng.normal(0, 0.05, ld))
        probes = true_gain * levels + rng.normal(0, sd, ld)
        gain_est = probes.mean() / 2.0
        x = levels[-1] - 2.0
    elif ld > 0:
        x += rng.normal(0, 0.05 * np.sqrt(ld))
    est, var, se, T = 0.0, 0.01, 0.0, 60
    for t in range(T):
        x += rng.normal(0, 0.05)
        var += 0.05 ** 2
        y = (true_gain * x + rng.normal(0, sd)) / gain_est
        r = (sd / gain_est) ** 2
        kk = var / (var + r)
        est += kk * (y - est)
        var *= (1 - kk)
        se += (est - x) ** 2
    return abs(gain_est - true_gain), se / T


def l3(seeds):
    lds = (0, 2, 5, 10, 20, 40, 80)
    post = {ld: float(np.mean([l3_run(s, ld, "dark")[1] for s in seeds])) for ld in lds}
    ge_d = {ld: float(np.mean([l3_run(s, ld, "dark")[0] for s in seeds])) for ld in lds}
    ge_i = {ld: float(np.mean([l3_run(s, ld, "illuminated")[0] for s in seeds])) for ld in lds}
    best_ld = min((ld for ld in lds if ld > 0), key=lambda ld: post[ld])
    sham = float(np.mean([l3_run(s, best_ld, "shamwait")[1] for s in seeds]))
    claims = {
        "L3v2.1_dark_gain_err<=0.5illum@40": bool(ge_d[40] <= 0.5 * ge_i[40]),
        "L3v2.2_interior_optimum": bool(best_ld in (5, 10, 20, 40)),
        "L3v2.3_toolong>=1.05best": bool(post[80] >= 1.05 * post[best_ld]),
        "L3v2.4_best<=0.70norecal": bool(post[best_ld] <= 0.70 * post[0]),
        "L3v2.5_sham>=1.10best": bool(sham >= 1.10 * post[best_ld]),
    }
    return claims, {"post_mse": post, "gain_err_dark": ge_d,
                    "gain_err_illum": ge_i, "best_ld": best_ld, "sham": sham}


def main():
    out = {}
    for name, seeds in SETS.items():
        seeds = list(seeds)
        c1, d1 = l1(seeds)
        c2, d2 = l2(seeds)
        c3, d3 = l3(seeds)
        claims = {**c1, **c2, **c3}
        out[name] = {"claims": claims,
                     "score": f"{sum(claims.values())}/{len(claims)}",
                     "L1": d1, "L2": d2, "L3": d3}
        print(name, out[name]["score"], [k for k, v in claims.items() if not v])
    with open("results_v2.json", "w") as f:
        json.dump(out, f, indent=1, default=float)


if __name__ == "__main__":
    main()
