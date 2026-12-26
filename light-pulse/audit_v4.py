# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
"""Light-pulse V4: hybrid chop + periodic deep-rest recalibration.
Classical toy only, equal total light energy everywhere."""
import json
import numpy as np
from audit_v2 import exact_duty_on
from audit_v3 import l3_run

SETS = {"A": range(77001, 77065), "B": range(78001, 78065)}
DEEP = [(160, 200), (360, 400), (560, 600)]


def run(seed, mode):
    rng = np.random.default_rng(seed)
    T = 600
    x = np.cumsum(rng.normal(0, 0.05, T))
    if mode == "continuous":
        on = np.ones(T, bool)
    elif mode == "random":
        on = rng.random(T) < 0.25
    else:
        on = exact_duty_on(T, 0.25, 20)
        if mode in ("hybrid", "hybrid_norecovery"):
            for a, b in DEEP:
                on[a:b] = False
    inten = T / on.sum()
    g, est, var, se = 1.0, 0.0, 1.0, 0.0
    deep_before, deep_after = [], []
    for t in range(T):
        var += 0.05 ** 2
        if t in (160, 360):
            deep_before.append(g)
        if t in (200, 400):
            deep_after.append(g)
        if on[t]:
            y = (g * x[t] + rng.normal(0, 0.30 / np.sqrt(inten))) / g
            r = (0.30 / np.sqrt(inten) / g) ** 2
            kk = var / (var + r)
            est += kk * (y - est)
            var *= (1 - kk)
            g += -0.02 * inten * (g - 0.25)
        elif mode != "hybrid_norecovery":
            g += 0.06 * (1.0 - g)
        se += (est - x[t]) ** 2
    jump = np.mean(deep_after) - np.mean(deep_before) if deep_after else np.nan
    return se / T, jump


def main():
    out = {}
    for name, seeds in SETS.items():
        seeds = list(seeds)
        arms = {m: float(np.mean([run(s, m)[0] for s in seeds]))
                for m in ("continuous", "chop", "hybrid",
                          "hybrid_norecovery", "random")}
        jump = float(np.nanmean([run(s, "hybrid")[1] for s in seeds]))
        lds = (0, 2, 5, 10, 20, 40, 80)
        post = {ld: float(np.mean([l3_run(s, ld, "dark")[1] for s in seeds]))
                for ld in lds}
        ge_d40 = float(np.mean([l3_run(s, 40, "dark")[0] for s in seeds]))
        ge_i40 = float(np.mean([l3_run(s, 40, "illuminated")[0] for s in seeds]))
        sham40 = float(np.mean([l3_run(s, 40, "shamwait")[1] for s in seeds]))
        best_ld = min((ld for ld in lds if ld > 0), key=lambda ld: post[ld])
        claims = {
            "L1v4.1_hybrid<=0.95chop": bool(arms["hybrid"] <= 0.95 * arms["chop"]),
            "L1v4.2_hybrid<=0.40cont": bool(arms["hybrid"] <= 0.40 * arms["continuous"]),
            "L1v4.3_deep_jump>=0.15": bool(jump >= 0.15),
            "L1v4.4_norecovery>=1.50hybrid": bool(arms["hybrid_norecovery"] >= 1.50 * arms["hybrid"]),
            "L1v4.5_random>=1.10hybrid": bool(arms["random"] >= 1.10 * arms["hybrid"]),
            "L3v4.1_dark_gain<=0.65illum": bool(ge_d40 <= 0.65 * ge_i40),
            "L3v4.2_best_ld>=20": bool(best_ld >= 20),
            "L3v4.3_ld80<=1.15ld40": bool(post[80] <= 1.15 * post[40]),
            "L3v4.4_best<=0.10norecal": bool(post[best_ld] <= 0.10 * post[0]),
            "L3v4.5_sham40>=5dark40": bool(sham40 >= 5 * post[40]),
        }
        out[name] = {"claims": claims,
                     "score": f"{sum(claims.values())}/{len(claims)}",
                     "arms": arms, "deep_jump": jump, "post_mse": post,
                     "best_ld": best_ld, "gain_err_dark40": ge_d40,
                     "gain_err_illum40": ge_i40, "sham40": sham40}
        print(name, out[name]["score"], [k for k, v in claims.items() if not v],
              {k: round(v, 4) for k, v in arms.items()}, "jump", round(jump, 3))
    with open("results_v4.json", "w") as f:
        json.dump(out, f, indent=1, default=float)


if __name__ == "__main__":
    main()
