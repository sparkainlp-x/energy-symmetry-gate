# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
"""Wave movement + time delays for higher propulsion: phased-array toy.

Classical toy only. Propulsion = momentum-flux proxy I*cos(theta) at fixed
total emitted power. Delays aim paid energy; they do not create it.
"""
import hashlib
import hmac
import json
import math

import numpy as np

KEY = b"wave-delay-toy-key"


def intensity(theta_deg, taus, f_ratio=1.0):
    """Far-field intensity; taus in units of centre period T0.
    d = lambda0/2, so k d = pi * f_ratio."""
    n = np.arange(len(taus))
    phase = math.pi * f_ratio * n * math.sin(math.radians(theta_deg)) \
        - 2 * math.pi * f_ratio * np.asarray(taus, dtype=float)
    return float(abs(np.exp(1j * phase).sum()) ** 2)


def optimal_taus(n_emit, theta_deg):
    # tau_n = n d sin(theta)/c ; d/c = T0/2
    return np.arange(n_emit) * 0.5 * math.sin(math.radians(theta_deg))


def quantize_taus(taus, bits):
    step = 1.0 / (2 ** bits)  # delay step in periods (phase step 2pi/2^bits)
    return np.round(taus / step) * step


class DelayGate:
    """Only a valid HMAC token may change the delay vector; changes ledgered."""

    def __init__(self, taus):
        self.taus = np.array(taus, dtype=float)
        self.ledger = 0.0
        self.counter = 0

    def token(self, new_taus):
        msg = np.asarray(new_taus, dtype=float).tobytes() + str(self.counter).encode()
        return hmac.new(KEY, msg, hashlib.sha256).hexdigest()

    def apply(self, new_taus, token):
        if not hmac.compare_digest(token or "", self.token(new_taus)):
            return False
        work = float(np.abs(np.asarray(new_taus) - self.taus).sum())
        self.taus = np.array(new_taus, dtype=float)
        self.ledger += work
        self.counter += 1
        return True


def run(seed_base):
    rng = np.random.default_rng(seed_base)
    out = {}
    theta, n_emit = 20.0, 16
    taus_opt = optimal_taus(n_emit, theta)
    i_opt = intensity(theta, taus_opt)
    i_zero = intensity(theta, np.zeros(n_emit))
    i_rev = intensity(theta, -taus_opt)
    out["H1"] = {"I_opt": i_opt, "I_zero": i_zero, "ratio": i_opt / i_zero,
                 "pass": bool(i_opt / i_zero > 10)}
    out["H2"] = {"I_rev": i_rev, "I_zero": i_zero, "pass": bool(i_rev < i_zero)}
    sham = [intensity(theta, rng.uniform(0, 1, n_emit)) for _ in range(64)]
    out["H3"] = {"I_sham_mean": float(np.mean(sham)), "ratio": float(np.mean(sham)) / i_opt,
                 "pass": bool(np.mean(sham) / i_opt < 0.15)}
    taus32 = optimal_taus(32, theta)
    i32 = intensity(theta, taus32)
    r2 = intensity(theta, quantize_taus(taus32, 2)) / i32
    r1 = intensity(theta, quantize_taus(taus32, 1)) / i32
    out["H4"] = {"retain_2bit": r2, "retain_1bit": r1,
                 "pass": bool(r2 > 0.70 and r1 < 0.60)}
    jit = {}
    for sigma in (0.25, 0.5, 1.0):
        vals = []
        for _ in range(64):
            noisy = taus32 + rng.normal(0, sigma / (2 * math.pi), 32)
            vals.append(intensity(theta, noisy) / i32)
        jit[str(sigma)] = float(np.mean(vals))
    mono = jit["0.25"] > jit["0.5"] > jit["1.0"]
    out["H5"] = {"retain": jit, "pass": bool(mono and jit["1.0"] < 0.55)}
    per16 = intensity(theta, taus_opt) / 16
    per32 = i32 / 32
    out["H6"] = {"per_energy_16": per16, "per_energy_32": per32,
                 "ratio": per32 / per16, "pass": bool(per32 / per16 > 1.8)}
    # H7 broadband: true delay vs phase shift tuned at f0, theta=30, N=16
    th7 = 30.0
    taus7 = optimal_taus(16, th7)
    # phase shift: constant phase per emitter = omega0*tau, i.e. effective
    # tau_eff(f) = tau / f_ratio so phase does not scale with f
    freqs = np.linspace(0.7, 1.3, 25)
    i_td = np.mean([intensity(th7, taus7, f) for f in freqs])
    i_ps = np.mean([intensity(th7, taus7 / f, f) for f in freqs])
    out["H7"] = {"I_true_delay": float(i_td), "I_phase_shift": float(i_ps),
                 "ratio": float(i_td / i_ps), "pass": bool(i_td / i_ps > 1.15)}
    # H8 gate + observer
    gate = DelayGate(np.zeros(16))
    before = gate.taus.copy()
    for _ in range(100):
        gate.apply(rng.uniform(0, 1, 16), token="forged")
    unauth_diff = float(np.abs(gate.taus - before).max())
    state = gate.taus.copy()
    _ = intensity(theta, state + rng.normal(0, 0.01, 16))  # read-only measure
    obs_diff = float(np.abs(gate.taus - state).max())
    ok = gate.apply(taus_opt, gate.token(taus_opt))
    out["H8"] = {"unauth_diff": unauth_diff, "observer_diff": obs_diff,
                 "authorized_ok": bool(ok), "ledger": gate.ledger,
                 "pass": bool(unauth_diff == 0.0 and obs_diff == 0.0
                              and ok and gate.ledger > 0)}
    # exploratory theta sweep
    sweep = {}
    for th in (0, 10, 20, 30, 45, 60):
        t = optimal_taus(16, th)
        sweep[str(th)] = {
            "I_opt": intensity(th, t),
            "thrust_proxy": intensity(th, t) * math.cos(math.radians(th)),
            "I_zero": intensity(th, np.zeros(16)),
        }
    out["exploratory_theta_sweep"] = sweep
    out["score"] = int(sum(out[f"H{i}"]["pass"] for i in range(1, 9)))
    return out


if __name__ == "__main__":
    results = {"A": run(25270000), "B": run(25270100)}
    with open("results_wave_delay.json", "w") as fh:
        json.dump(results, fh, indent=2)
    for name, r in results.items():
        print(name, f"{r['score']}/8",
              {f"H{i}": r[f"H{i}"]["pass"] for i in range(1, 9)})
        print(" H1 ratio", round(r["H1"]["ratio"], 1),
              "H3 sham", round(r["H3"]["ratio"], 3),
              "H4 2bit/1bit", round(r["H4"]["retain_2bit"], 3),
              round(r["H4"]["retain_1bit"], 3),
              "H5 jit", {k: round(v, 3) for k, v in r["H5"]["retain"].items()},
              "H7 ratio", round(r["H7"]["ratio"], 3))
