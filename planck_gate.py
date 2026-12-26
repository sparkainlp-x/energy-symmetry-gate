# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
"""External observer + Planck measure gate on the noisy wave.

Sparky watches from outside and only acts when the reading is at
least one whole measure tall. Classical toy only: the "Planck
measure gate" is a chosen toy resolution quantum q (deadband +
quantized correction), NOT the real Planck constant. No claim about
quantum mechanics, measurement collapse, physics, or real energy.
Crossing the threshold never authorizes a write-back; the authority
key does. Every correction kick's energy change is ledgered.
Preregistered in prereg_planck_gate.md (frozen + hashed before code).
"""
import hashlib
import hmac
import json

import numpy as np

KAPPA, M2, DT = 1.0, 0.25, 0.02
SECRET = b"spark-planck-gate-toy-key"


def sign(payload: bytes) -> str:
    return hmac.new(SECRET, payload, hashlib.sha256).hexdigest()


def authorized(token: str) -> bool:
    return hmac.compare_digest(token, sign(b"observer-correction"))


# --- Arm A: wave mode + external observer + Planck gate -------------------
def mode_arm(seed_base, m=512, omega=1.0, t_max=60.0, measure_dt=0.5,
             alpha=0.7, sigma_obs=0.03, amplitude=0.2,
             qs=(0.0, 0.01, 0.03, 0.06, 0.1, 0.3)):
    steps = int(t_max / DT)
    every = int(measure_dt / DT)
    n_meas = steps // every
    rng = np.random.default_rng(seed_base)
    # common observer-noise stream across q and scenarios (paired)
    noise = rng.normal(scale=sigma_obs, size=(n_meas, m))

    def run(x0, q=None, mode="gated"):
        """mode: uncontrolled | readonly | gated | unauthorized."""
        x = np.full(m, float(x0))
        v = np.zeros(m)
        e_init = 0.5 * v**2 + 0.5 * omega**2 * x**2
        ledger = np.zeros(m)
        abs_work = np.zeros(m)
        corrections = 0
        attempts = 0
        first_detect = None
        quant_dev = 0.0
        sum_x2 = np.zeros(m)
        token = sign(b"observer-correction") if mode == "gated" else "0" * 64
        mi = 0
        for step in range(steps):
            if step % every == 0 and mi < n_meas:
                reading = x + noise[mi]
                if first_detect is None:
                    first_detect = float(np.mean(np.abs(reading) >= q)) \
                        if q else 1.0
                if mode in ("gated", "unauthorized"):
                    cross = np.abs(reading) >= q if q else np.ones(m, bool)
                    attempts += int(np.sum(cross))
                    if authorized(token):
                        if q:
                            quant = np.round(reading / q) * q
                        else:
                            quant = reading
                        dx = np.where(cross, -alpha * quant, 0.0)
                        if q:
                            ratio = np.abs(dx[cross]) / (alpha * q)
                            if ratio.size:
                                quant_dev = max(
                                    quant_dev,
                                    float(np.max(np.abs(ratio
                                                        - np.round(ratio)))))
                        e_before = 0.5 * omega**2 * x**2
                        x = x + dx
                        d_e = 0.5 * omega**2 * x**2 - e_before
                        ledger += d_e
                        abs_work += np.abs(d_e)
                        corrections += int(np.sum(cross))
                mi += 1
            # velocity Verlet, undamped mode
            v = v + 0.5 * DT * (-omega**2 * x)
            x = x + DT * v
            v = v + 0.5 * DT * (-omega**2 * x)
            sum_x2 += x**2
        e_final = 0.5 * v**2 + 0.5 * omega**2 * x**2
        return dict(
            mean_x2=float(np.mean(sum_x2 / steps)),
            correction_rate=float(corrections / (n_meas * m)),
            attempts=int(attempts),
            first_detect=float(first_detect),
            ledger_sum=float(np.mean(ledger)),
            abs_work=float(np.mean(abs_work)),
            quant_dev=float(quant_dev),
            ledger_residual_max=float(np.max(np.abs(
                e_final - e_init - ledger))),
            final_x=x,
        )

    out = {"qs": list(qs), "by_q": {}}
    for q in qs:
        null = run(0.0, q=q)
        sig = run(amplitude, q=q)
        for d in (null, sig):
            d.pop("final_x")
        out["by_q"][str(q)] = {"null": null, "signal": sig}
    unc = run(amplitude, mode="uncontrolled")
    ro_null = run(0.0, mode="readonly")
    ro_sig = run(amplitude, mode="readonly")
    unauth = run(amplitude, q=0.06, mode="unauthorized")
    out["uncontrolled_signal_mean_x2"] = unc["mean_x2"]
    out["readonly_null_mean_x2"] = ro_null["mean_x2"]
    out["unauthorized"] = dict(
        attempts=unauth["attempts"],
        state_diff=float(np.max(np.abs(unauth["final_x"]
                                       - ro_sig["final_x"]))),
        ledger_sum=unauth["ledger_sum"],
        correction_rate=unauth["correction_rate"],
    )
    # exploratory total cost J(q)
    out["J_by_q"] = {str(q): out["by_q"][str(q)]["signal"]["mean_x2"]
                     + out["by_q"][str(q)]["null"]["mean_x2"] for q in qs}
    return out


# --- Arm B: lattice wave + external observer + Planck gate ----------------
def equilibrium(h):
    n = len(h)
    k = 2 * np.pi * np.fft.fftfreq(n)
    den = M2 + 4 * KAPPA * np.sin(k / 2) ** 2
    return np.real(np.fft.ifft(np.fft.fft(h) / den))


def force_rows(x, h):
    return KAPPA * (np.roll(x, -1, axis=1) - 2 * x
                    + np.roll(x, 1, axis=1)) - M2 * x + h


def verlet_rows(x, v, h, dt=DT):
    v = v + 0.5 * dt * force_rows(x, h)
    x = x + dt * v
    v = v + 0.5 * dt * force_rows(x, h)
    return x, v


def lattice_arm(seed_base, m=128, n=256, sigma_wave=0.003,
                sigma_obs=0.01, t_max=80.0, sample_dt=0.5,
                q_lats=(0.005, 0.02, 0.03)):
    rng = np.random.default_rng(seed_base + 5)
    h = np.zeros(n)
    h[: n // 2] = 0.05
    x_eq = equilibrium(h)
    h_new = h.copy()
    h_new[: n // 2] = -0.05          # invert left calibration: launch wave
    probe = n // 2 + 32
    x = x_eq[None, :] + rng.normal(scale=sigma_wave, size=(m, n))
    v = np.zeros_like(x)
    x_ref, v_ref = x.copy(), v.copy()   # paired no-observer reference
    steps = int(t_max / DT)
    every = int(sample_dt / DT)
    n_samp = steps // every
    obs_noise = rng.normal(scale=sigma_obs, size=(n_samp, m))
    readings, truths, times = [], [], []
    si = 0
    for step in range(steps):
        if step % every == 0 and si < n_samp:
            truths.append(x[:, probe].copy())
            readings.append(x[:, probe] + obs_noise[si])
            times.append(step * DT)
            si += 1
        x, v = verlet_rows(x, v, h_new)
        x_ref, v_ref = verlet_rows(x_ref, v_ref, h_new)
    readings = np.array(readings)
    truths = np.array(truths)
    times = np.array(times)
    pre = times < 15.0
    post = (times >= 40.0) & (times < 80.0)
    out = dict(
        state_diff=float(np.max(np.abs(x - x_ref))),
        reading_mse=float(np.mean((readings - truths) ** 2)),
        sigma_obs=sigma_obs,
        probe_signal_rms_post=float(np.sqrt(np.mean(truths[post] ** 2))),
        probe_signal_rms_pre=float(np.sqrt(np.mean(truths[pre] ** 2))),
        by_q={},
    )
    for q in q_lats:
        declare = np.abs(readings) >= q
        out["by_q"][str(q)] = dict(
            q=q,
            false_rate=float(np.mean(declare[pre])),
            detection_rate=float(np.mean(declare[post])),
        )
    # exploratory: quantized reading MSE vs raw, q sweep on post window
    out["quantized_reading_mse"] = {}
    for q in (0.005, 0.01, 0.02, 0.03, 0.06):
        quant = np.round(readings[post] / q) * q
        out["quantized_reading_mse"][str(q)] = float(
            np.mean((quant - truths[post]) ** 2))
    out["raw_reading_mse_post"] = float(
        np.mean((readings[post] - truths[post]) ** 2))
    return out


def score(a, b):
    q0, q6, q30 = a["by_q"]["0.0"], a["by_q"]["0.06"], a["by_q"]["0.3"]
    unc = a["uncontrolled_signal_mean_x2"]
    lat = b["by_q"]["0.02"]
    return {
        "PG1": b["state_diff"] == 0.0
               and abs(b["reading_mse"] - b["sigma_obs"] ** 2)
               < 0.2 * b["sigma_obs"] ** 2,
        "PG2": q0["null"]["mean_x2"] > 1e-4
               and q0["null"]["correction_rate"] > 0.99,
        "PG3": q6["null"]["mean_x2"] <= 0.5 * q0["null"]["mean_x2"]
               and q6["null"]["correction_rate"] < 0.10,
        "PG4": q6["signal"]["mean_x2"] <= 0.5 * unc
               and q6["signal"]["first_detect"] >= 0.90,
        "PG5": q30["signal"]["mean_x2"] >= 0.8 * unc
               and q30["signal"]["first_detect"] < 0.10,
        "PG6": q6["signal"]["quant_dev"] < 1e-9
               and q6["signal"]["ledger_residual_max"] < 1e-3,
        "PG7": a["unauthorized"]["attempts"] > 0
               and a["unauthorized"]["state_diff"] == 0.0
               and a["unauthorized"]["ledger_sum"] == 0.0
               and q6["signal"]["abs_work"] > 0,
        "PG8": lat["false_rate"] < 0.10
               and lat["detection_rate"] > 0.40
               and lat["detection_rate"] > 5 * lat["false_rate"],
    }


def main():
    out = {}
    for name, base in [("A", 25280000), ("B", 25280100)]:
        a = mode_arm(base)
        b = lattice_arm(base)
        out[name] = {"mode": a, "lattice": b, "score": score(a, b)}
    out["total_A"] = f"{sum(out['A']['score'].values())}/8"
    out["total_B"] = f"{sum(out['B']['score'].values())}/8"
    print(json.dumps(out, indent=2))
    with open("results_planck_gate.json", "w") as f:
        json.dump(out, f, indent=2)


if __name__ == "__main__":
    main()
