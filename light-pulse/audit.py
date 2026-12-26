# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
"""Light-pulse toy: pulsed vs continuous reading, light-carried symmetry,
dark recalibration. Classical toy only; light/fatigue/crystallization are
mechanism labels. Equal total light energy in every comparison."""
import json
import numpy as np

SETS = {"A": range(71001, 71065), "B": range(72001, 72065)}


# ---------- L1 pulsed vs continuous ----------
def l1_run(seed, duty, period, mode="periodic"):
    rng = np.random.default_rng(seed)
    T = 600
    x = np.cumsum(rng.normal(0, 0.05, T))
    if mode == "random":
        on = rng.random(T) < duty
        # enforce exact energy: rescale intensity by realized count
        inten = duty * T / max(on.sum(), 1)
    else:
        phase = np.arange(T) % period
        on = phase < max(1, round(duty * period)) if duty < 1 else np.ones(T, bool)
        inten = 1.0 / duty if duty < 1 else 1.0
        # exact equal energy: correct rounding of on-count
        inten = T / on.sum()
    g, est, var = 1.0, 0.0, 1.0
    se, gains_before, gains_after = 0.0, [], []
    prev_on = True
    for t in range(T):
        var += 0.05 ** 2  # prediction (random walk)
        if on[t]:
            if not prev_on:
                gains_after.append(g)
            y = (g * x[t] + rng.normal(0, 0.30 / np.sqrt(inten))) / g
            r = (0.30 / np.sqrt(inten) / g) ** 2
            k = var / (var + r)
            est += k * (y - est)
            var *= (1 - k)
            g += -0.02 * inten * (g - 0.25)
        else:
            if prev_on:
                gains_before.append(g)
            if mode != "norecovery":
                g += 0.06 * (1.0 - g)
        prev_on = on[t]
        se += (est - x[t]) ** 2
    return se / T, (np.mean(gains_before) if gains_before else np.nan,
                    np.mean(gains_after) if gains_after else np.nan)


def l1(seeds):
    arms = {}
    for duty in (0.1, 0.25, 0.5, 0.75):
        for period in (2, 10, 25, 100):
            arms[f"d{duty}_p{period}"] = np.mean(
                [l1_run(s, duty, period)[0] for s in seeds])
    cont = np.mean([l1_run(s, 1.0, 1)[0] for s in seeds])
    best_key = min(arms, key=arms.get)
    best = arms[best_key]
    bduty = float(best_key.split("_")[0][1:])
    bperiod = int(best_key.split("_p")[1])
    gb = np.nanmean([l1_run(s, bduty, bperiod)[1][0] for s in seeds])
    ga = np.nanmean([l1_run(s, bduty, bperiod)[1][1] for s in seeds])
    rand = np.mean([l1_run(s, bduty, bperiod, "random")[0] for s in seeds])
    norec = np.mean([l1_run(s, bduty, bperiod, "norecovery")[0] for s in seeds])
    claims = {
        "L1.1_best_pulsed<=0.85cont": bool(best <= 0.85 * cont),
        "L1.2_interior_duty": bool(bduty not in (0.1, 1.0)),
        "L1.3_reillumination_gain+0.05": bool(ga - gb >= 0.05),
        "L1.4_toofast>=1.10best": bool(arms[f"d{bduty}_p2"] >= 1.10 * best),
        "L1.5_tooslow>=1.10best": bool(arms[f"d{bduty}_p100"] >= 1.10 * best),
        "L1.6_periodic_beats_random5%": bool(best <= 0.95 * rand),
        "L1.7_norecovery>=1.15best": bool(norec >= 1.15 * best),
    }
    return claims, {"continuous_mse": cont, "best": best_key, "best_mse": best,
                    "arms": arms, "gain_before_dark": gb, "gain_after_dark": ga,
                    "random_sham_mse": rand, "norecovery_sham_mse": norec}


# ---------- L2 light-carried symmetry ----------
def l2_run(seed, arm):
    rng = np.random.default_rng(seed)
    N, K, D, T = 64, 4, 8, 200
    anchors = rng.normal(size=(K, D))
    anchors *= 3.0 / np.linalg.norm(anchors, axis=1, keepdims=True)
    home = np.arange(N) % K
    pos = anchors[home] + rng.normal(0, 1.2, (N, D))
    mse0 = np.mean(np.sum((pos - anchors[home]) ** 2, axis=1))
    perm = np.array([1, 2, 3, 0])
    # confidence gate statistic: best-permutation cosine of pattern centres
    def gate_accept(pattern_centres):
        a = anchors / np.linalg.norm(anchors, axis=1, keepdims=True)
        p = pattern_centres / np.linalg.norm(pattern_centres, axis=1, keepdims=True)
        sim = a @ p.T
        return sim.max(axis=1).mean() >= 0.9
    accepted = 0
    for t in range(T):
        on = (t % 2 == 0)  # duty 0.5, intensity 2, equal energy
        pos = pos + rng.normal(0, 0.08, (N, D))
        if not on or arm in ("nolight", "darkpattern"):
            continue
        if arm == "correct":
            target = anchors[home]
        elif arm == "patternfree":
            target = np.tile(pos.mean(axis=0), (N, 1))
        elif arm == "wrong":
            target = anchors[perm[home]]
        elif arm == "wrong_gated":
            if gate_accept(anchors[perm]):
                accepted += 1
                target = anchors[perm[home]]
            else:
                continue
        else:
            raise ValueError(arm)
        pos = pos + 0.08 * 2.0 * (target - pos)
    mse = np.mean(np.sum((pos - anchors[home]) ** 2, axis=1))
    centres = np.array([pos[home == k].mean(axis=0) for k in range(K)])
    pd = lambda M: np.mean([np.linalg.norm(M[i] - M[j])
                            for i in range(K) for j in range(i + 1, K)])
    return {"order": 1 - mse / mse0, "diversity": pd(centres) / pd(anchors),
            "pos": pos, "accepted": accepted}


def l2(seeds):
    arms = ["correct", "patternfree", "wrong", "wrong_gated", "darkpattern", "nolight"]
    agg = {}
    exact_gated = exact_dark = True
    accepted_total = 0
    for arm in arms:
        runs = [l2_run(s, arm) for s in seeds]
        agg[arm] = {"order": float(np.mean([r["order"] for r in runs])),
                    "diversity": float(np.mean([r["diversity"] for r in runs]))}
        if arm == "wrong_gated":
            accepted_total = sum(r["accepted"] for r in runs)
            exact_gated = all(np.array_equal(r["pos"], l2_run(s, "nolight")["pos"])
                              for r, s in zip(runs, seeds))
        if arm == "darkpattern":
            exact_dark = all(np.array_equal(r["pos"], l2_run(s, "nolight")["pos"])
                             for r, s in zip(runs, seeds))
    claims = {
        "L2.1_correct>=free+0.15": bool(agg["correct"]["order"] >= agg["patternfree"]["order"] + 0.15),
        "L2.2_correct_diversity>=0.85": bool(agg["correct"]["diversity"] >= 0.85),
        "L2.3_wrong<=nolight-0.10": bool(agg["wrong"]["order"] <= agg["nolight"]["order"] - 0.10),
        "L2.4_gated_poison_zero_change": bool(accepted_total == 0 and exact_gated),
        "L2.5_dark_pattern_zero_change": bool(exact_dark),
        "L2.6_free_diversity<=correct-0.15": bool(
            agg["patternfree"]["diversity"] <= agg["correct"]["diversity"] - 0.15),
    }
    return claims, {"arms": agg, "gated_accepted_total": accepted_total}


# ---------- L3 dark recalibration ----------
def l3_run(seed, ld, mode):
    rng = np.random.default_rng(seed)
    true_gain, sd = 0.7, 0.3
    x = 0.0
    gain_est = 1.0
    if ld > 0 and mode == "dark":
        ref = 2.0
        probes = true_gain * ref + rng.normal(0, sd, ld)
        gain_est = probes.mean() / ref
        x += rng.normal(0, 0.05 * np.sqrt(ld))  # drift during dark
    elif ld > 0 and mode == "illuminated":
        # recalibrate on live signal assuming level 2.0: drift contaminates
        levels = 2.0 + np.cumsum(rng.normal(0, 0.05, ld))
        probes = true_gain * levels + rng.normal(0, sd, ld)
        gain_est = probes.mean() / 2.0
        x = levels[-1] - 2.0
    elif ld > 0 and mode == "shamwait":
        x += rng.normal(0, 0.05 * np.sqrt(ld))
    est, var, se, T = x, 1.0, 0.0, 300
    for t in range(T):
        x += rng.normal(0, 0.05)
        var += 0.05 ** 2
        y = (true_gain * x + rng.normal(0, sd)) / gain_est
        r = (sd / gain_est) ** 2
        k = var / (var + r)
        est += k * (y - est)
        var *= (1 - k)
        se += (est - x) ** 2
    return abs(gain_est - true_gain), se / T


def l3(seeds):
    lds = (0, 2, 5, 10, 20, 40, 80)
    dark = {ld: [l3_run(s, ld, "dark") for s in seeds] for ld in lds}
    illum = {ld: [l3_run(s, ld, "illuminated") for s in seeds] for ld in lds}
    gain_err = {ld: float(np.mean([r[0] for r in dark[ld]])) for ld in lds}
    gain_err_i = {ld: float(np.mean([r[0] for r in illum[ld]])) for ld in lds}
    post = {ld: float(np.mean([r[1] for r in dark[ld]])) for ld in lds}
    best_ld = min((ld for ld in lds if ld > 0), key=lambda ld: post[ld])
    sham = float(np.mean([l3_run(s, best_ld, "shamwait")[1] for s in seeds]))
    claims = {
        "L3.1_dark_gain_err<=0.5illum": bool(gain_err[best_ld] <= 0.5 * gain_err_i[best_ld]),
        "L3.2_interior_optimum": bool(best_ld in (5, 10, 20, 40)),
        "L3.3_toolong>=1.10best": bool(post[80] >= 1.10 * post[best_ld]),
        "L3.4_best<=0.85norecal": bool(post[best_ld] <= 0.85 * post[0]),
        "L3.5_shamwait>=1.10best": bool(sham >= 1.10 * post[best_ld]),
    }
    return claims, {"gain_err_dark": gain_err, "gain_err_illum": gain_err_i,
                    "post_mse_dark": post, "best_ld": best_ld, "shamwait_mse": sham}


def main():
    out = {}
    for name, seeds in SETS.items():
        seeds = list(seeds)
        c1, d1 = l1(seeds)
        c2, d2 = l2(seeds)
        c3, d3 = l3(seeds)
        claims = {**c1, **c2, **c3}
        out[name] = {"claims": claims, "score": f"{sum(claims.values())}/{len(claims)}",
                     "L1": d1, "L2": d2, "L3": d3}
        print(name, out[name]["score"],
              [k for k, v in claims.items() if not v])
    with open("results.json", "w") as f:
        json.dump(out, f, indent=1, default=float)
    return out


if __name__ == "__main__":
    main()
