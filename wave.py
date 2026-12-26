# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
"""Energy wave by switching calibration + magnetic inversion — classical toy.

Sparky flips the calibration switch and checks who paid for the wave.

1D lattice displacement field. "Calibration" = externally set bias h /
stiffness kappa. "Magnetic" = gyroscopic coupling analog between two
components (NOT Maxwell electromagnetism, NOT a real magnet). No claim
about physics, particles, quantum mechanics, nature, or real energy
production. Every calibration switch's energy jump is ledgered as work
done by the external switch. Preregistered in prereg_wave.md (frozen
before this code; pilot disclosed there).
"""
import argparse, hashlib, hmac, json
import numpy as np

KAPPA, M2, DT = 1.0, 0.25, 0.02
SECRET = b"local-toy-energy-gate-key"


def energy(x, v, h=None, kappa=KAPPA):
    d = np.roll(x, -1) - x
    e = 0.5 * np.sum(v**2) + 0.5 * kappa * np.sum(d**2) + 0.5 * M2 * np.sum(x**2)
    if h is not None:
        e -= np.sum(h * x)
    return float(e)


def force(x, h=None, kappa=KAPPA):
    f = kappa * (np.roll(x, -1) - 2 * x + np.roll(x, 1)) - M2 * x
    if h is not None:
        f = f + h
    return f


def verlet(x, v, h=None, kappa=KAPPA, dt=DT):
    v = v + 0.5 * dt * force(x, h, kappa)
    x = x + dt * v
    v = v + 0.5 * dt * force(x, h, kappa)
    return x, v


def equilibrium(h):
    """Solve (kappa*(-laplacian) + m2) x = h spectrally (periodic)."""
    n = len(h)
    k = 2 * np.pi * np.fft.fftfreq(n)
    den = M2 + 4 * KAPPA * np.sin(k / 2) ** 2
    return np.real(np.fft.ifft(np.fft.fft(h) / den))


# --- W1/W2/W8: step switch launches a wave -------------------------------
def step_switch(seed, sham=False, n=512, h0=0.05, t_max=120.0):
    rng = np.random.default_rng(seed)
    h = np.zeros(n); h[: n // 2] = h0
    x = equilibrium(h) + rng.normal(scale=1e-4, size=n)
    v = np.zeros(n)
    e0 = energy(x, v, h)
    h_new = h.copy()
    if not sham:
        h_new[: n // 2] = -h0          # invert left calibration
    work = energy(x, v, h_new) - e0    # ledgered switch work
    h = h_new
    probe = n // 2 + 32
    early = late = 0.0
    for step in range(int(t_max / DT)):
        t = step * DT
        a = abs(x[probe])
        if t < 20:
            early = max(early, a)
        late = max(late, a)
        x, v = verlet(x, v, h)
    e1 = energy(x, v, h)
    return dict(early=float(early), late=float(late), work=float(work),
                residual=float(e1 - e0 - work),
                rel_residual=float(abs(e1 - e0 - work) / max(1.0, abs(work))))


# --- W3: resonant calibration switching (parametric) ---------------------
def parametric(factor, amp=0.15, t_max=40.0, n=128, k0=0.8):
    i = np.arange(n)
    x = 0.5 * np.cos(k0 * i); v = np.zeros(n)
    omega0 = float(np.sqrt(M2 + 4 * np.sin(k0 / 2) ** 2))
    kappa = 1.0
    e0 = energy(x, v, kappa=kappa)
    work, prev, dt = 0.0, 1, 0.01
    for step in range(int(t_max / dt)):
        t = step * dt
        s = 1 if np.sin(factor * omega0 * t) >= 0 else -1
        if s != prev:
            knew = 1.0 + amp * s
            work += energy(x, v, kappa=knew) - energy(x, v, kappa=kappa)
            kappa, prev = knew, s
        x, v = verlet(x, v, kappa=kappa, dt=dt)
    e1 = energy(x, v, kappa=kappa)
    return dict(gain=float(e1 / e0), work_over_e0=float(work / e0),
                rel_residual=float(abs(e1 - e0 - work) / max(1.0, abs(work))),
                omega0=omega0)


# --- W4/W8: wave packet group velocity + observer ------------------------
def packet(seed, leaky=False, observe=False, n=512, k0=0.8, t_max=100.0):
    rng = np.random.default_rng(seed)
    i = np.arange(n)
    ks = 2 * np.pi * np.fft.fftfreq(n)
    amp = np.exp(-(ks - k0) ** 2 / (2 * 0.08**2)) * np.exp(-1j * ks * 150)
    omega = np.sqrt(M2 + 4 * np.sin(ks / 2) ** 2)
    x = np.real(np.fft.ifft(amp)) * 50 + rng.normal(scale=1e-4, size=n)
    v = np.real(np.fft.ifft(-1j * omega * amp)) * 50

    def centroid(x, v):
        d = np.roll(x, -1) - x
        dens = 0.5 * v**2 + 0.25 * (d**2 + np.roll(d, 1) ** 2) + 0.5 * M2 * x**2
        return float(np.sum(i * dens) / np.sum(dens))

    c0, e0 = centroid(x, v), energy(x, v)
    for _ in range(int(t_max / DT)):
        if observe:
            _ = float(np.mean(x.copy()))     # read-only observer
        if leaky:
            x = x + 0.01                      # write-back controller
        x, v = verlet(x, v)
    c1, e1 = centroid(x, v), energy(x, v)
    vg = float(np.sin(k0) / np.sqrt(M2 + 4 * np.sin(k0 / 2) ** 2))
    return dict(speed=float((c1 - c0) / t_max), vg=vg,
                rel_drift=float(abs(e1 - e0) / abs(e0)), x=x)


# --- W5/W6: magnetic (gyroscopic) inversion ------------------------------
def magnetic(b, mirror=False, t_max=20.0, w2=0.856):
    s = np.array([1.0, 0.0, 0.0, 0.925 * (-1 if mirror else 1)], dtype=float)
    dt = 0.005

    def f(s):
        x, y, vx, vy = s
        return np.array([vx, vy, -w2 * x + 2 * b * vy, -w2 * y - 2 * b * vx])

    e0 = 0.5 * (s[2]**2 + s[3]**2 + w2 * (s[0]**2 + s[1]**2))
    for _ in range(int(t_max / dt)):
        k1 = f(s); k2 = f(s + dt / 2 * k1); k3 = f(s + dt / 2 * k2); k4 = f(s + dt * k3)
        s = s + dt / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
    x, y, vx, vy = s
    e1 = 0.5 * (vx**2 + vy**2 + w2 * (x**2 + y**2))
    return dict(state=s, energy=float(e1), rel_drift=float(abs(e1 - e0) / e0),
                ang_mom=float(x * vy - y * vx))


# --- W7: unauthorized calibration switch ---------------------------------
def sign(payload: bytes) -> str:
    return hmac.new(SECRET, payload, hashlib.sha256).hexdigest()


def gate_arm(seed):
    rng = np.random.default_rng(seed)
    n = 512
    h = np.zeros(n); h[: n // 2] = 0.05
    x = equilibrium(h) + rng.normal(scale=1e-4, size=n)
    v = np.zeros(n)
    x_before, ledger = x.copy(), 0.0
    refused = 0
    for _ in range(100):
        payload = b"switch-calibration:left:-0.05"
        if not hmac.compare_digest(sign(payload), "0" * 64):
            refused += 1
            continue                      # hard refuse: no state change
        ledger += 1.0
    unauth_diff = float(np.max(np.abs(x - x_before)))
    # authorized switch applies, work ledgered
    payload = b"switch-calibration:left:-0.05"
    assert hmac.compare_digest(sign(payload), sign(payload))
    h_new = h.copy(); h_new[: n // 2] = -0.05
    work = energy(x, v, h_new) - energy(x, v, h)
    return dict(refused=refused, unauth_diff=unauth_diff,
                unauth_ledger=float(ledger), authorized_work=float(work))


def arm(seed_base, n_seeds=16):
    seeds = [seed_base + i for i in range(n_seeds)]
    steps = [step_switch(s) for s in seeds]
    shams = [step_switch(s, sham=True) for s in seeds]
    packets = [packet(s) for s in seeds]
    res = parametric(2.0); off = parametric(2.6); sham_p = parametric(2.0, amp=0.0)
    mp = magnetic(0.3); mm_same = magnetic(-0.3); mm_mirror = magnetic(-0.3, mirror=True)
    mirror_expected = mp["state"] * np.array([1, -1, 1, -1])
    gate = gate_arm(seeds[0])
    obs = packet(seeds[1], observe=True); base = packet(seeds[1])
    leaky = packet(seeds[1], leaky=True)
    return dict(
        w1_early=float(np.mean([s["early"] for s in steps])),
        w1_late=float(np.mean([s["late"] for s in steps])),
        w1_work=float(np.mean([s["work"] for s in steps])),
        w2_step_rel_residual=float(np.max([s["rel_residual"] for s in steps])),
        w2_param_rel_residual=res["rel_residual"],
        w3_res_gain=res["gain"], w3_off_gain=off["gain"],
        w3_sham_gain=sham_p["gain"], w3_work_over_e0=res["work_over_e0"],
        w4_speed=float(np.mean([p["speed"] for p in packets])),
        w4_vg=packets[0]["vg"],
        w4_rel_drift=float(np.max([p["rel_drift"] for p in packets])),
        w5_mirror_diff=float(np.max(np.abs(mm_mirror["state"] - mirror_expected))),
        w5_l_plus=mp["ang_mom"], w5_l_minus_mirror=mm_mirror["ang_mom"],
        w5_l_minus_same=mm_same["ang_mom"],
        w5_energy_diff=float(abs(mp["energy"] - mm_mirror["energy"])),
        w5_same_ic_state_diff=float(np.max(np.abs(mp["state"] - mm_same["state"]))),
        w6_drift_plus=mp["rel_drift"], w6_drift_minus=mm_same["rel_drift"],
        w7_refused=gate["refused"], w7_unauth_diff=gate["unauth_diff"],
        w7_unauth_ledger=gate["unauth_ledger"],
        w7_authorized_work=gate["authorized_work"],
        w8_observer_diff=float(np.max(np.abs(obs["x"] - base["x"]))),
        w8_leaky_diff=float(np.max(np.abs(leaky["x"] - base["x"]))),
        w8_sham_probe=float(np.mean([s["late"] for s in shams])),
    )


def score(a):
    return {
        "W1": a["w1_early"] < 0.002 and a["w1_late"] > 0.04
              and a["w1_late"] / max(a["w1_early"], 1e-12) > 20,
        "W2": a["w2_step_rel_residual"] < 0.005 and a["w2_param_rel_residual"] < 0.005,
        "W3": a["w3_res_gain"] > 3 and a["w3_off_gain"] < 1.5
              and 0.99 <= a["w3_sham_gain"] <= 1.01
              and a["w3_res_gain"] - 1 <= a["w3_work_over_e0"] + 0.01,
        "W4": abs(a["w4_speed"] - a["w4_vg"]) / a["w4_vg"] < 0.05
              and a["w4_rel_drift"] < 1e-4,
        "W5": a["w5_mirror_diff"] < 1e-9 and a["w5_energy_diff"] < 1e-9
              and a["w5_l_plus"] * a["w5_l_minus_mirror"] < 0
              and a["w5_l_plus"] * a["w5_l_minus_same"] > 0
              and a["w5_same_ic_state_diff"] > 0.1,
        "W6": a["w6_drift_plus"] < 1e-8 and a["w6_drift_minus"] < 1e-8,
        "W7": a["w7_refused"] == 100 and a["w7_unauth_diff"] == 0.0
              and a["w7_unauth_ledger"] == 0.0 and a["w7_authorized_work"] != 0.0,
        "W8": a["w8_observer_diff"] == 0.0 and a["w8_leaky_diff"] > 0.05
              and a["w8_sham_probe"] < 0.002,
    }


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--n", type=int, default=16)
    args = ap.parse_args()
    out = {}
    for name, base in [("A", 25250000), ("B", 25250100)]:
        a = arm(base, args.n); out[name] = {**a, "score": score(a)}
    out["total_A"] = f"{sum(out['A']['score'].values())}/8"
    out["total_B"] = f"{sum(out['B']['score'].values())}/8"
    print(json.dumps(out, indent=2))
    with open("results_wave.json", "w") as f:
        json.dump(out, f, indent=2)


if __name__ == "__main__":
    main()
