# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
"""Noise added to the wave: more effective? Classical toy only.

Sparky adds noise to the wave and checks four kinds of "effective":
raw amplitude, coherent SNR, output per paid energy, and task
success in the nonlinear double-well arm. Linear lattice noise is
paid incoherent energy; only the pinned-wall arm can benefit.
Preregistered in prereg_noise_wave.md (frozen + hashed before code).
No physics / real-energy / magnetic / brain claim.
"""
import json
import numpy as np

KAPPA, M2, DT = 1.0, 0.25, 0.02


def equilibrium(h):
    n = len(h)
    k = 2 * np.pi * np.fft.fftfreq(n)
    den = M2 + 4 * KAPPA * np.sin(k / 2) ** 2
    return np.real(np.fft.ifft(np.fft.fft(h) / den))


def energy_rows(x, v, h=None, kappa=KAPPA):
    d = np.roll(x, -1, axis=1) - x
    e = 0.5 * np.sum(v**2, axis=1) + 0.5 * kappa * np.sum(d**2, axis=1) \
        + 0.5 * M2 * np.sum(x**2, axis=1)
    if h is not None:
        e = e - np.sum(h * x, axis=1)
    return e


def force_rows(x, h=None, kappa=KAPPA):
    f = kappa * (np.roll(x, -1, axis=1) - 2 * x + np.roll(x, 1, axis=1)) - M2 * x
    if h is not None:
        f = f + h
    return f


def verlet_rows(x, v, h=None, kappa=KAPPA, dt=DT):
    # kappa may be per-row array shape (M,1)
    v = v + 0.5 * dt * force_rows(x, h, kappa)
    x = x + dt * v
    v = v + 0.5 * dt * force_rows(x, h, kappa)
    return x, v


# --- Arm A: step-switch wave + initial noise, linear decomposition ---
def arm_a(seed_base, sigmas=(0.0, 0.003, 0.01, 0.03, 0.1), m=64, n=256):
    h = np.zeros(n); h[: n // 2] = 0.05
    x_eq = equilibrium(h)
    h_new = h.copy(); h_new[: n // 2] = -0.05
    probe = n // 2 + 32
    steps = int(80 / DT); win = int(40 / DT)
    # signal-only (shared): switch applied, no noise
    xs = np.tile(x_eq, (1, 1)); vs = np.zeros_like(xs)
    work = float(energy_rows(xs, vs, h_new)[0] - energy_rows(xs, vs, h)[0])
    sig_probe = []
    for step in range(steps):
        if step >= win:
            sig_probe.append(xs[0, probe])
        xs, vs = verlet_rows(xs, vs, h_new)
    sig_rms = float(np.sqrt(np.mean(np.array(sig_probe) ** 2)))
    out = {"switch_work": work, "signal_rms": sig_rms, "by_sigma": {}}
    for sigma in sigmas:
        rng = np.random.default_rng(seed_base)
        noise0 = rng.normal(scale=1.0, size=(m, n)) * sigma if sigma > 0 \
            else np.zeros((m, n))
        # noise injection energy: energy added by displacing eq state
        x0 = x_eq[None, :] + noise0
        e_noise = energy_rows(x0, np.zeros_like(x0), h_new) \
            - energy_rows(np.tile(x_eq, (m, 1)), np.zeros((m, n)), h_new)
        # noise-only evolution (h=0 homogeneous part; linearity)
        xn, vn = noise0.copy(), np.zeros_like(noise0)
        acc_n, acc_t = [], []
        sig_arr = np.array(sig_probe)
        for step in range(steps):
            if step >= win:
                acc_n.append(xn[:, probe].copy())
            xn, vn = verlet_rows(xn, vn, None)
        noise_probe = np.array(acc_n)              # (T, M)
        total_probe = sig_arr[:, None] + noise_probe
        noise_rms = float(np.sqrt(np.mean(noise_probe ** 2)))
        total_rms = float(np.sqrt(np.mean(total_probe ** 2)))
        paid = work + float(np.mean(e_noise))
        out["by_sigma"][str(sigma)] = dict(
            sigma=sigma, noise_rms=noise_rms, total_rms=total_rms,
            snr=float(sig_rms / noise_rms) if noise_rms > 0 else None,
            noise_energy=float(np.mean(e_noise)), paid=paid,
            efficiency=float(sig_rms ** 2 / paid))
    return out


# --- Arm B: parametric switching with jitter / kappa noise ---
def arm_b(seed_base, m=32, n=128, k0=0.8, t_max=40.0, amp=0.15):
    i = np.arange(n)
    omega0 = float(np.sqrt(M2 + 4 * np.sin(k0 / 2) ** 2))
    dt = 0.01; steps = int(t_max / dt)
    switch_dt = np.pi / (2 * omega0)               # sign flips of sin(2 w t)
    n_sw = int(t_max / switch_dt) + 2
    nominal = switch_dt * np.arange(1, n_sw + 1)

    def run(sigma_t=0.0, sigma_k=0.0):
        rng = np.random.default_rng(seed_base)
        x = np.tile(0.5 * np.cos(k0 * i), (m, 1)); v = np.zeros_like(x)
        e0 = energy_rows(x, v, kappa=1.0)
        times = np.tile(nominal, (m, 1)) + (rng.normal(scale=sigma_t, size=(m, n_sw))
                                            if sigma_t > 0 else 0.0)
        times = np.sort(np.maximum(times, 0.0), axis=1)
        kvals = np.tile(1.0 + amp * np.where(np.arange(n_sw) % 2 == 0, -1.0, 1.0),
                        (m, 1))
        # interval 0 (before first switch): sin>=0 -> kappa=1+amp in wave.py
        # prev starts at 1 with kappa=1; first step s=1 triggers switch to 1+amp.
        # Replicate: initial kappa 1+amp, then alternate 1-amp, 1+amp, ...
        if sigma_k > 0:
            kvals = kvals + rng.normal(scale=sigma_k, size=(m, n_sw))
            k_init = 1.0 + amp + rng.normal(scale=sigma_k, size=m)
        else:
            k_init = np.full(m, 1.0 + amp)
        kappa = k_init[:, None].copy()
        idx = np.zeros(m, dtype=int)
        for step in range(steps):
            t = step * dt
            due = (idx < n_sw) & (t >= times[np.arange(m), np.minimum(idx, n_sw - 1)])
            if np.any(due):
                kappa[due, 0] = kvals[due, idx[due]]
                idx[due] += 1
            x, v = verlet_rows(x, v, None, kappa=kappa, dt=dt)
        e1 = energy_rows(x, v, kappa=kappa[:, 0][:, None] * np.ones((1, 1))
                         if False else 1.0)
        # gain vs initial energy at kappa=1 (wave.py convention: e0 at kappa=1,
        # e1 at final kappa; final kappa ~1+/-amp, disclosed)
        e1_final = np.array([energy_rows(x[j:j+1], v[j:j+1],
                                         kappa=float(kappa[j, 0]))[0]
                             for j in range(m)])
        gain = e1_final / e0
        return dict(median_gain=float(np.median(gain)),
                    mean_gain=float(np.mean(gain)))
    out = {"clean": run()}
    for st in (0.05, 0.15, 0.3):
        out[f"jitter_{st}"] = run(sigma_t=st)
    for sk in (0.05, 0.15):
        out[f"kappa_noise_{sk}"] = run(sigma_k=sk)
    return out


# --- Arm C: observer noise ---
def arm_c(seed_base, sigma=0.1):
    rng = np.random.default_rng(seed_base)
    n = 256
    h = np.zeros(n); h[: n // 2] = 0.05
    x = equilibrium(h)[None, :].copy(); v = np.zeros_like(x)
    h_new = h.copy(); h_new[: n // 2] = -0.05
    x_ref, v_ref = x.copy(), v.copy()
    errs = []
    for _ in range(2000):
        reading = x + rng.normal(scale=sigma, size=x.shape)
        errs.append(np.mean((reading - x) ** 2))
        x, v = verlet_rows(x, v, h_new)
        x_ref, v_ref = verlet_rows(x_ref, v_ref, h_new)
    return dict(state_diff=float(np.max(np.abs(x - x_ref))),
                reading_mse=float(np.mean(errs)), sigma=sigma)


# --- Arm D: double-well Langevin, pinned walls + thermal noise ---
def arm_d(seed_base, temps=(0.0, 0.01, 0.03, 0.06, 0.1, 0.2, 0.4),
          m=256, n=64, kappa=0.5, gamma=0.2, bias=0.01):
    lap = np.empty((m, n)); tmp = np.empty((m, n))

    def step(phi, pi, b):
        nonlocal lap, tmp
        # in-place force: phi - phi^3 + kappa*laplacian + b (same math)
        lap[:, :-1] = phi[:, 1:]; lap[:, -1] = phi[:, 0]
        lap[:, 1:] += phi[:, :-1]; lap[:, 0] += phi[:, -1]
        lap -= 2 * phi
        np.multiply(phi, phi, out=tmp); tmp *= phi
        lap *= kappa; lap += phi; lap -= tmp; lap += b
        pi += DT * lap; pi *= (1 - gamma * DT)

    # paired domain formation at T=0, bias off
    rng = np.random.default_rng(seed_base)
    phi0 = rng.normal(scale=0.1, size=(m, n)); pi0 = np.zeros_like(phi0)
    for _ in range(20000):                          # MC regime: 20k steps
        step(phi0, pi0, 0.0); phi0 += DT * pi0
    out = {}
    for temp in temps:
        rng = np.random.default_rng(seed_base + 7)  # paired noise stream
        phi, pi = phi0.copy(), np.zeros_like(phi0)
        noise_amp = np.sqrt(2 * gamma * temp * DT) if temp > 0 else 0.0
        for _ in range(10000):                      # t=200 with bias+noise
            step(phi, pi, bias)
            if temp > 0:
                pi += noise_amp * rng.normal(size=phi.shape)
            phi += DT * pi
        walls = np.sum(np.sign(phi) != np.sign(np.roll(phi, -1, axis=1)), axis=1)
        out[str(temp)] = dict(
            temp=temp, pos_frac=float(np.mean(phi > 0)),
            mean_phi=float(np.mean(phi)), order=float(np.mean(np.abs(phi))),
            walls=float(np.mean(walls)),
            aligned_rate=float(np.mean(np.mean(phi, axis=1) > 0)))
    return out


def score(a, b, c, d):
    s = a["by_sigma"]
    snrs = [s[k]["snr"] for k in ("0.003", "0.01", "0.03", "0.1")]
    gains_j = [b["clean"]["median_gain"]] + \
        [b[f"jitter_{st}"]["median_gain"] for st in (0.05, 0.15, 0.3)]
    return {
        "NW1": s["0.03"]["total_rms"] > s["0.0"]["total_rms"]
               and s["0.03"]["snr"] < 3
               and all(snrs[i] > snrs[i + 1] for i in range(3)),
        "NW2": s["0.03"]["efficiency"] < 0.5 * s["0.0"]["efficiency"]
               and 50 <= s["0.1"]["noise_energy"] / s["0.01"]["noise_energy"] <= 200,
        "NW3": b["jitter_0.3"]["median_gain"] < 0.5 * b["clean"]["median_gain"]
               and all(gains_j[i] >= gains_j[i + 1] for i in range(3)),
        "NW4": b["kappa_noise_0.15"]["median_gain"] < b["clean"]["median_gain"],
        "NW5": c["state_diff"] == 0.0
               and abs(c["reading_mse"] - c["sigma"]**2) < 0.2 * c["sigma"]**2,
        "NW6": d["0.06"]["pos_frac"] >= d["0.0"]["pos_frac"] + 0.03,
        "NW7": d["0.4"]["order"] < d["0.06"]["order"] - 0.1,
        "NW8": d["0.06"]["walls"] < d["0.0"]["walls"] - 0.5,
    }


def main():
    results = {}
    for label, base in (("A", 25270000), ("B", 25270100)):
        a, b, c, d = arm_a(base), arm_b(base), arm_c(base), arm_d(base)
        sc = score(a, b, c, d)
        results[label] = dict(arm_a=a, arm_b=b, arm_c=c, arm_d=d,
                              score=sc, passed=int(sum(sc.values())))
        print(label, sc, f"{sum(sc.values())}/8")
    with open("results_noise_wave.json", "w") as f:
        json.dump(results, f, indent=1)
    return results


if __name__ == "__main__":
    main()
