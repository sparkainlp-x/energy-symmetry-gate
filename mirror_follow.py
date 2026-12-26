# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
"""Mirror follow wave: observer report to calibrator — classical toy.

Sparky's mirror follows the wave so the observer can tell the
calibrator where it is going. 1D lattice packet; "mirror" = even/odd
template pair around a candidate centre; "calibrator" switches on a
tapered damping region only on a signed observer report. No claim
about physics, optics, quantum mechanics, or real energy.
Preregistered in prereg_mirror_follow.md (frozen + hashed before
this code; pilot disclosed there).
"""
import hashlib
import hmac
import json

import numpy as np

KAPPA, M2, DT = 1.0, 0.25, 0.02
N, K0, SIG = 512, 0.8, 12.0
OMEGA = float(np.sqrt(M2 + 4 * np.sin(K0 / 2) ** 2))
VG = float(np.sin(K0) / OMEGA)
SECRET = b"spark-mirror-follow-toy-key"
I = np.arange(N)
U = np.where(I <= N // 2, I, I - N).astype(float)


def sign(payload: bytes) -> str:
    return hmac.new(SECRET, payload, hashlib.sha256).hexdigest()


def packet(direction, amp, c0):
    u = I - c0
    env = np.exp(-0.5 * (u / SIG) ** 2)
    x = amp * env * np.cos(K0 * u)
    v = direction * amp * env * (
        VG * u / SIG**2 * np.cos(K0 * u) + OMEGA * np.sin(K0 * u))
    return x, v


def force(x):
    return KAPPA * (np.roll(x, -1) - 2 * x + np.roll(x, 1)) - M2 * x


def verlet(x, v):
    v = v + 0.5 * DT * force(x)
    x = x + DT * v
    v = v + 0.5 * DT * force(x)
    return x, v


def energy(x, v):
    d = np.roll(x, -1) - x
    return float(0.5 * np.sum(v**2) + 0.5 * KAPPA * np.sum(d**2)
                 + 0.5 * M2 * np.sum(x**2))


def templates(k_template):
    env = np.exp(-0.5 * (U / SIG) ** 2)
    te = env * np.cos(k_template * U)
    to = env * np.sin(k_template * U)
    return np.fft.fft(te), np.fft.fft(to)


TPL = {k: templates(k) for k in (K0, 2.2, 1.2)}


def estimate(y, k_template=K0, pair=True):
    """Mirror-follow centre estimate from one noisy snapshot."""
    te, to = TPL[k_template]
    yf = np.fft.fft(y)
    ce = np.real(np.fft.ifft(yf * np.conj(te)))
    if pair:
        co = np.real(np.fft.ifft(yf * np.conj(to)))
        score = ce**2 + co**2
    else:
        co = np.zeros(N)
        score = ce**2
    idx = int(np.argmax(score))
    return idx, float(np.sqrt(score[idx])), float(co[idx])


def observe(seed, direction, sigma_obs=0.08, t_dec=30.0, every=2.0):
    """Run packet to decision time; observer snapshots along the way.

    Returns dict with state at decision, true centres, and per-
    estimator centre series. Observer is read-only: it never writes
    to x/v (paired diff is exactly 0 by construction, disclosed).
    """
    rng = np.random.default_rng(seed)
    amp = float(rng.uniform(0.45, 0.55))
    c0 = 256.0 + float(rng.uniform(-5, 5))
    x, v = packet(direction, amp, c0)
    times = np.arange(0, t_dec + 1e-9, every)
    series = {k: [] for k in
              ("mirror", "even", "sham", "mismatch", "raw", "true")}
    conf, snap_dir = [], []
    step = 0
    for t in times:
        target = int(round(t / DT))
        while step < target:
            x, v = verlet(x, v)
            step += 1
        y = x + rng.normal(scale=sigma_obs, size=N)
        idx, c, co = estimate(y)
        series["mirror"].append(idx)
        conf.append(c)
        snap_dir.append(1 if co >= 0 else -1)
        series["even"].append(estimate(y, pair=False)[0])
        series["sham"].append(estimate(y, k_template=2.2)[0])
        series["mismatch"].append(estimate(y, k_template=1.2)[0])
        series["raw"].append(float(np.sum(I * y**2) / np.sum(y**2)))
        series["true"].append(c0 + direction * VG * t)
    return dict(x=x, v=v, times=times, series=series, conf=conf,
                snap_dir=snap_dir, c0=c0, amp=amp)


def direction_from(times, centres):
    slope = np.polyfit(times, centres, 1)[0]
    return (1 if slope >= 0 else -1), float(slope)


def absorber_arm(x0, v0, abs_center, gamma=0.06, width=30.0,
                 t_span=80.0):
    """Calibrator switches on tapered damping region; ledger exact."""
    x, v = x0.copy(), v0.copy()
    e_dec = energy(x, v)
    if abs_center is None:
        win = np.zeros(N)
    else:
        dist = np.abs(I - abs_center)
        win = np.clip(1 - (dist - width / 2) / 8.0, 0, 1)
        win = np.where(dist <= width / 2, 1.0, win)
    damp = np.exp(-gamma * win * DT)
    diss = 0.0
    for _ in range(int(round(t_span / DT))):
        x, v = verlet(x, v)
        diss += float(np.sum(0.5 * v**2 * (1 - damp**2)))
        v = v * damp
    e_fin = energy(x, v)
    return dict(ratio=e_fin / e_dec, dissipated=diss, e_dec=e_dec,
                e_fin=e_fin, x=x, v=v,
                closure=abs(e_fin + diss - e_dec) / e_dec)


def calibrator(report, token, x, v):
    """Act only on a valid signed report; else refuse exactly."""
    payload = json.dumps(report, sort_keys=True).encode()
    if not hmac.compare_digest(token, sign(payload)):
        out = absorber_arm(x, v, None)
        out["refused"] = True
        out["ledger"] = 0.0
        return out
    centre = report["centre"] + report["direction"] * 45.0
    out = absorber_arm(x, v, centre)
    out["refused"] = False
    out["ledger"] = out["dissipated"]
    return out


def run_set(seed_base, n=32):
    rows = []
    for j in range(n):
        direction = 1 if j % 2 == 0 else -1
        seed = seed_base + j
        obs = observe(seed, direction)
        s, times = obs["series"], obs["times"]
        est_dir, slope = direction_from(times, s["mirror"])
        raw_dir, _ = direction_from(times, s["raw"])
        centre_est = float(s["mirror"][-1])
        report = dict(t=30.0, centre=centre_est, direction=int(est_dir),
                      confidence=float(obs["conf"][-1]))
        token = sign(json.dumps(report, sort_keys=True).encode())
        arms = {}
        arms["mirror"] = calibrator(report, token, obs["x"], obs["v"])
        flipped = dict(report, direction=-report["direction"])
        arms["flipped"] = calibrator(
            flipped, sign(json.dumps(flipped, sort_keys=True).encode()),
            obs["x"], obs["v"])
        arms["unauthorized"] = calibrator(report, "forged", obs["x"],
                                          obs["v"])
        arms["none"] = absorber_arm(obs["x"], obs["v"], None)
        oracle = dict(report, centre=float(s["true"][-1]),
                      direction=int(direction))
        arms["oracle"] = calibrator(
            oracle, sign(json.dumps(oracle, sort_keys=True).encode()),
            obs["x"], obs["v"])
        raw_rep = dict(report, centre=float(s["raw"][-1]),
                       direction=int(raw_dir))
        arms["raw"] = calibrator(
            raw_rep, sign(json.dumps(raw_rep, sort_keys=True).encode()),
            obs["x"], obs["v"])
        # noise-scaling arms: same seed stream, different sigma
        noise_rmse, noise_dir = {}, {}
        for sig in (0.04, 0.16):
            o2 = observe(seed, direction, sigma_obs=sig)
            err = np.array(o2["series"]["mirror"]) - np.array(
                o2["series"]["true"])
            noise_rmse[sig] = float(np.sqrt(np.mean(err**2)))
            noise_dir[sig] = direction_from(
                o2["times"], o2["series"]["mirror"])[0] == direction
        rows.append(dict(
            direction=direction, series=s, conf=obs["conf"],
            snap_dir=obs["snap_dir"], est_dir=est_dir,
            arms={k: {kk: vv for kk, vv in a.items()
                      if kk not in ("x", "v")} for k, a in arms.items()},
            unauth_diff=float(np.max(np.abs(
                arms["unauthorized"]["x"] - arms["none"]["x"]))),
            noise_rmse=noise_rmse, noise_dir=noise_dir))
    return rows


def rmse(rows, key):
    err = np.concatenate([
        np.array(r["series"][key], dtype=float)
        - np.array(r["series"]["true"]) for r in rows])
    return float(np.sqrt(np.mean(err**2)))


def score(rows):
    m_rmse, raw_rmse = rmse(rows, "mirror"), rmse(rows, "raw")
    even_rmse, sham_rmse = rmse(rows, "even"), rmse(rows, "sham")
    mis_rmse = rmse(rows, "mismatch")
    dir_acc = float(np.mean([r["est_dir"] == r["direction"]
                             for r in rows]))
    snap_acc = float(np.mean([
        sd == r["direction"] for r in rows for sd in r["snap_dir"]]))
    ratio = {a: float(np.mean([r["arms"][a]["ratio"] for r in rows]))
             for a in ("mirror", "flipped", "oracle", "raw", "none",
                       "unauthorized")}
    unauth_diff = max(r["unauth_diff"] for r in rows)
    closure = max(r["arms"]["mirror"]["closure"] for r in rows)
    rmse04 = float(np.sqrt(np.mean([r["noise_rmse"][0.04]**2
                                    for r in rows])))
    rmse16 = float(np.sqrt(np.mean([r["noise_rmse"][0.16]**2
                                    for r in rows])))
    dir16 = float(np.mean([r["noise_dir"][0.16] for r in rows]))
    checks = {
        "MF1": m_rmse < 2.0 and m_rmse < raw_rmse / 3,
        "MF2": dir_acc >= 0.95 and snap_acc <= 0.65,
        "MF3": even_rmse > 1.2 * m_rmse,
        "MF4": ratio["mirror"] <= 0.25 and ratio["flipped"] >= 0.85,
        "MF5": unauth_diff == 0.0 and closure < 0.01,
        "MF6": sham_rmse > 3 * m_rmse,
        "MF7": rmse16 < 4.0 and rmse16 > rmse04 and dir16 >= 0.90,
        "MF8": mis_rmse > 2 * m_rmse,
    }
    return dict(checks=checks, passed=int(sum(checks.values())),
                mirror_rmse=m_rmse, raw_rmse=raw_rmse,
                even_rmse=even_rmse, sham_rmse=sham_rmse,
                mismatch_rmse=mis_rmse, dir_acc=dir_acc,
                snap_acc=snap_acc, ratios=ratio,
                unauth_diff=unauth_diff, max_closure=closure,
                rmse_sigma04=rmse04, rmse_sigma16=rmse16,
                dir_acc_sigma16=dir16,
                mean_conf=float(np.mean([c for r in rows
                                         for c in r["conf"]])))


def main():
    out = {}
    for name, base in (("A", 25270000), ("B", 25270100)):
        rows = run_set(base)
        out[name] = score(rows)
        print(name, json.dumps(out[name], indent=1))
    with open("results_mirror_follow.json", "w") as f:
        json.dump(out, f, indent=1)
    return out


if __name__ == "__main__":
    main()
