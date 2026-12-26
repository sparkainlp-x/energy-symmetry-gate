# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
"""On/off light through mirror: observer accuracy. Classical toy only.

Lock-in analog: chop light on/off, flip mirror sign, or both; measure
estimator MSE under offset / drifting / mirror-flipping backgrounds.
Prereg: prereg.md (frozen+hashed before this code). No hardware claim.
"""
import json
import numpy as np

X = 0.20
N = 64
M = 8192
SIGMA = 0.10
T = np.arange(N)


def mse(est):
    return float(np.mean((est - X) ** 2))


def run_set(seed):
    rng = np.random.default_rng(seed)
    noise = rng.normal(0, SIGMA, size=(M, N))          # paired across arms
    phase = rng.uniform(0, 2 * np.pi, size=(M, 1))
    r = {}

    # modulation patterns
    g_chop = (T % 2 == 0).astype(float)                # on,off,on,off...
    g_block = ((T // 16) % 2 == 0).astype(float)       # 16 on / 16 off
    m_flip = np.where(T % 2 == 0, 1.0, -1.0)           # mirror +,-,+,-
    # combined 4-phase: +on, +off, -on, -off repeating
    cyc = T % 4
    m_comb = np.where(cyc < 2, 1.0, -1.0)
    g_comb = np.where(cyc % 2 == 0, 1.0, 0.0)

    def est_always(b):
        return np.mean(b + X + noise, axis=1)

    def est_chop(b, g):
        y = b + g * X + noise
        return y[:, g == 1].mean(1) - y[:, g == 0].mean(1)

    def est_mirror(b, gain_minus=1.0, calib=1.0):
        gain = np.where(m_flip > 0, 1.0, gain_minus)
        y = b + m_flip * gain * X + noise
        return np.mean(m_flip * y, axis=1) / calib

    def est_combined(b):
        y = b + m_comb * g_comb * X + noise
        def cell(mm, gg):
            sel = (m_comb == mm) & (g_comb == gg)
            return y[:, sel].mean(1)
        return ((cell(1, 1) - cell(1, 0)) - (cell(-1, 1) - cell(-1, 0))) / 2

    # H1 offset background
    b_off = np.full((M, N), 0.50)
    r["h1_always"] = mse(est_always(b_off))
    r["h1_chop"] = mse(est_chop(b_off, g_chop))
    r["h1_mirror"] = mse(est_mirror(b_off))
    r["h1_combined"] = mse(est_combined(b_off))

    # H2 white noise only
    b0 = np.zeros((M, N))
    r["h2_always"] = mse(est_always(b0))
    r["h2_chop"] = mse(est_chop(b0, g_chop))
    r["h2_mirror"] = mse(est_mirror(b0))
    r["h2_combined"] = mse(est_combined(b0))

    # H3 drifting background
    b_drift = 0.5 * np.sin(2 * np.pi * T / 128 + phase)
    r["h3_chop_fast"] = mse(est_chop(b_drift, g_chop))
    r["h3_chop_block"] = mse(est_chop(b_drift, g_block))
    r["h3_mirror"] = mse(est_mirror(b_drift))
    r["h3_always"] = mse(est_always(b_drift))

    # H4 sham sync: shuffle on/off labels per trial
    y = b_off + g_chop * X + noise
    sham_est = np.empty(M)
    for i in range(M):
        lab = rng.permutation(g_chop)
        sham_est[i] = y[i, lab == 1].mean() - y[i, lab == 0].mean()
    r["h4_sham"] = mse(sham_est)

    # H5 mirror double-pass vs direct
    det = rng.normal(0, SIGMA, size=(M, N))
    r["h5_direct"] = mse(np.mean(X + det, axis=1))
    for sv, key in [(0.02, "h5_mirror_quiet"), (0.20, "h5_mirror_loud"),
                    (0.0866, "h5_mirror_crossover")]:
        v = rng.normal(0, sv, size=(M, N))
        r[key] = mse(np.mean(2 * (X + v) + det, axis=1) / 2)

    # H6 misalignment + calibration
    r["h6_aligned"] = r["h1_mirror"]
    r["h6_misaligned"] = mse(est_mirror(b_off, gain_minus=0.8))
    r["h6_calibrated"] = mse(est_mirror(b_off, gain_minus=0.8, calib=0.9))

    # H7 read-only vs write-back observer
    state = np.full(M, X)
    est = est_chop(b_off, g_chop)
    r["h7_readonly_diff"] = float(np.max(np.abs(state - X)))  # untouched
    state_wb = state - 0.5 * est
    r["h7_writeback_mean_abs_diff"] = float(np.mean(np.abs(state_wb - X)))

    # H8 mirror-flipping stray light
    b_stray_mirror = 0.50 + m_flip * 0.30              # for MIRROR arm timing
    r["h8_mirror"] = mse(est_mirror(b_stray_mirror))
    b_stray_comb = 0.50 + m_comb * 0.30                # for COMBINED timing
    r["h8_combined"] = mse(est_combined(b_stray_comb))
    b_stray_chop = np.full((M, N), 0.50 + 0.30)        # mirror fixed +: stray constant
    r["h8_chop_fixed_mirror"] = mse(est_chop(b_stray_chop, g_chop))
    return r


def score(a, b):
    def both(fn):
        return bool(fn(a) and fn(b))
    h = {}
    h["H1"] = both(lambda r: r["h1_always"] > 0.20 and r["h1_chop"] < 0.001
                   and r["h1_mirror"] < 0.001
                   and r["h1_always"] / r["h1_chop"] > 100)
    h["H2"] = both(lambda r: 3 <= r["h2_chop"] / r["h2_always"] <= 5
                   and 0.8 <= r["h2_mirror"] / r["h2_always"] <= 1.25)
    h["H3"] = both(lambda r: r["h3_chop_fast"] < r["h3_chop_block"] / 5)
    h["H4"] = both(lambda r: r["h4_sham"] > 0.02
                   and r["h4_sham"] > 20 * r["h1_chop"])
    h["H5"] = both(lambda r: r["h5_mirror_quiet"] / r["h5_direct"] < 0.5
                   and r["h5_mirror_loud"] / r["h5_direct"] > 2)
    h["H6"] = both(lambda r: r["h6_misaligned"] > 2 * r["h6_aligned"]
                   and r["h6_calibrated"] < 1.5 * r["h6_aligned"])
    h["H7"] = both(lambda r: r["h7_readonly_diff"] == 0.0
                   and r["h7_writeback_mean_abs_diff"] > 0.01)
    h["H8"] = both(lambda r: r["h8_mirror"] > 0.05
                   and r["h8_combined"] < 0.001)
    return h


def main():
    a = run_set(25270000)
    b = run_set(25270100)
    h = score(a, b)
    out = {"seedA": a, "seedB": b, "hypotheses": h,
           "score": f"{sum(h.values())}/8",
           "limits": "classical toy, static x, Gaussian noise, "
                     "zero external replication, no hardware claim"}
    with open("results.json", "w") as f:
        json.dump(out, f, indent=2)
    for name, r in [("A", a), ("B", b)]:
        print(f"--- seed {name} ---")
        for k, v in r.items():
            print(f"{k:28s} {v:.6g}")
    print("hypotheses:", h, "score", out["score"])


if __name__ == "__main__":
    main()
