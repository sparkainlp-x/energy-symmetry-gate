# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
"""Light-pulse V3: block rest-shots vs chop; dark recalibration with
signal level where gain error matters. Classical toy only."""
import json
import numpy as np
from audit_v2 import exact_duty_on

SETS = {"A": range(75001, 75065), "B": range(76001, 76065)}


def block_on(T, duty, period):
    on = np.zeros(T, bool)
    k = int(round(duty * period))
    for start in range(0, T, period):
        on[start:start + k] = True
    return on[:T]


def l1_run(seed, duty, period, mode="block"):
    rng = np.random.default_rng(seed)
    T = 600
    x = np.cumsum(rng.normal(0, 0.05, T))
    if duty >= 1:
        on = np.ones(T, bool)
    elif mode == "random":
        on = rng.random(T) < duty
    elif mode == "bresenham":
        on = exact_duty_on(T, duty, period)
    else:
        on = block_on(T, duty, period)
    inten = T / on.sum()
    g, est, var, se = 1.0, 0.0, 1.0, 0.0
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
    for duty in (0.1, 0.25, 0.5):
        for period in (20, 50):
            arms[f"d{duty}_p{period}"] = float(np.mean(
                [l1_run(s, duty, period)[0] for s in seeds]))
    cont = float(np.mean([l1_run(s, 1.0, 1)[0] for s in seeds]))
    best_key = min(arms, key=arms.get)
    best = arms[best_key]
    bd = float(best_key.split("_")[0][1:])
    bp = int(best_key.split("_p")[1])
    p200 = float(np.mean([l1_run(s, 0.25, 200)[0] for s in seeds]))
    bres = float(np.mean([l1_run(s, 0.25, 20, "bresenham")[0] for s in seeds]))
    gb = np.nanmean([l1_run(s, 0.25, 20)[1][0] for s in seeds])
    ga = np.nanmean([l1_run(s, 0.25, 20)[1][1] for s in seeds])
    rand = float(np.mean([l1_run(s, bd, bp, "random")[0] for s in seeds]))
    norec = float(np.mean([l1_run(s, bd, bp, "norecovery")[0] for s in seeds]))
    claims = {
        "L1v3.1_best<=0.50cont": bool(best <= 0.50 * cont),
        "L1v3.2_gain_jump>=0.08": bool(ga - gb >= 0.08),
        "L1v3.3_tooslow>=1.50": bool(p200 >= 1.50 * arms["d0.25_p20"]),
        "L1v3.4_block_beats_chop": bool(arms["d0.25_p20"] <= 0.90 * bres),
        "L1v3.5_random>=1.15best": bool(rand >= 1.15 * best),
        "L1v3.6_norecovery>=1.50best": bool(norec >= 1.50 * best),
    }
    return claims, {"continuous": cont, "best": best_key, "best_mse": best,
                    "arms": arms, "p200": p200, "bresenham_d0.25p20": bres,
                    "gain_before": float(gb), "gain_after": float(ga),
                    "random": rand, "norecovery": norec}


def l3_run(seed, ld, mode):
    rng = np.random.default_rng(seed)
    true_gain, sd, level = 0.7, 0.3, 3.0
    gain_est = 1.0
    x = level
    if ld > 0 and mode == "dark":
        probes = true_gain * 2.0 + rng.normal(0, sd, ld)
        gain_est = probes.mean() / 2.0
        x += rng.normal(0, 0.05 * np.sqrt(ld))
    elif ld > 0 and mode == "illuminated":
        levels = level + np.cumsum(rng.normal(0, 0.05, ld))
        probes = true_gain * levels + rng.normal(0, sd, ld)
        gain_est = probes.mean() / level
        x = levels[-1]
    elif ld > 0:
        x += rng.normal(0, 0.05 * np.sqrt(ld))
    est, var, se, T = level, 0.01, 0.0, 60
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
        "L3v3.1_dark_gain_err<=0.5illum@40": bool(ge_d[40] <= 0.5 * ge_i[40]),
        "L3v3.2_interior_optimum": bool(best_ld in (5, 10, 20, 40)),
        "L3v3.3_toolong>=1.05best": bool(post[80] >= 1.05 * post[best_ld]),
        "L3v3.4_best<=0.70norecal": bool(post[best_ld] <= 0.70 * post[0]),
        "L3v3.5_sham>=1.10best": bool(sham >= 1.10 * post[best_ld]),
    }
    return claims, {"post_mse": post, "gain_err_dark": ge_d,
                    "gain_err_illum": ge_i, "best_ld": best_ld, "sham": sham}


def main():
    out = {}
    for name, seeds in SETS.items():
        seeds = list(seeds)
        c1, d1 = l1(seeds)
        c3, d3 = l3(seeds)
        claims = {**c1, **c3}
        out[name] = {"claims": claims,
                     "score": f"{sum(claims.values())}/{len(claims)}",
                     "L1": d1, "L3": d3}
        print(name, out[name]["score"], [k for k, v in claims.items() if not v])
    with open("results_v3.json", "w") as f:
        json.dump(out, f, indent=1, default=float)


if __name__ == "__main__":
    main()
