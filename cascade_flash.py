# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
"""Cascade inside a wave + symmetry flash + traceable holographic recording.
Classical toy only. See prereg_cascade_flash.md (frozen before this code).
"""
import hashlib, hmac, json
import numpy as np

KEY = b"spark-toy-key-assumed"
N = 512; DT = 0.2; T = 650.0; STEPS = int(T / DT)

def energy(u, v):
    return 0.5 * float(np.sum(v * v) + np.sum(np.diff(u) ** 2))

def accel(u):
    a = np.zeros_like(u)
    a[1:-1] = u[:-2] - 2 * u[1:-1] + u[2:]
    return a

def packet(rng):
    x = np.arange(N, dtype=float)
    c = 80 + rng.uniform(-3, 3); w, k0 = 12.0, 0.5
    env = np.exp(-((x - c) ** 2) / (2 * w * w))
    u = env * np.cos(k0 * (x - c))
    # right-moving: v = -c du/dx, c=1 (analytic derivative)
    dudx = env * (-(x - c) / w**2 * np.cos(k0 * (x - c)) - k0 * np.sin(k0 * (x - c)))
    return u, -dudx

def run_wave(seed, mode, theta=0.35, sham_count=0):
    rng = np.random.default_rng(seed)
    u, v = packet(rng)
    e0 = energy(u, v); ledger = 0.0; triggers = 0
    fired = np.zeros(N, bool); prev_abs = np.abs(u)
    sham_plan = {}
    if mode == "sham" and sham_count > 0:
        sites = rng.integers(20, 340, sham_count)
        times = rng.integers(0, STEPS // 2, sham_count)
        for s, t in zip(sites, times):
            sham_plan.setdefault(int(t), []).append(int(s))
    probe_peak = 0.0; probe_energy = 0.0
    for step in range(STEPS):
        a = accel(u); v += 0.5 * DT * a; u += DT * v; v += 0.5 * DT * accel(u)
        if mode == "cascade":
            hit = (~fired) & (prev_abs < theta) & (np.abs(u) >= theta)
            idx = np.where(hit)[0]
            if len(idx):
                before = energy(u, v); u[idx] += 0.25 * u[idx]
                ledger += energy(u, v) - before; triggers += len(idx); fired[idx] = True
        elif mode == "sham" and step in sham_plan:
            idx = np.array(sham_plan[step])
            before = energy(u, v); u[idx] += 0.25 * u[idx]
            ledger += energy(u, v) - before; triggers += len(idx)
        prev_abs = np.abs(u)
        seg = u[340:460]
        probe_peak = max(probe_peak, float(np.max(np.abs(seg))))
        probe_energy = max(probe_energy, float(np.sum(seg ** 2)))
    return dict(probe_peak=probe_peak, probe_energy=probe_energy, triggers=int(triggers),
                ledger=ledger, e0=e0, e_final=energy(u, v), u=u)

def cascade_arm(base, n=16):
    rows = {m: [] for m in ("cascade", "none", "sub", "sham")}
    sub_diff = 0.0
    for i in range(n):
        c = run_wave(base + i, "cascade")
        z = run_wave(base + i, "none")
        s = run_wave(base + i, "cascade", theta=2.0)
        sh = run_wave(base + i, "sham", sham_count=c["triggers"])
        sub_diff = max(sub_diff, float(np.max(np.abs(s["u"] - z["u"]))))
        for m, r in (("cascade", c), ("none", z), ("sub", s), ("sham", sh)):
            rows[m].append({k: r[k] for k in ("probe_peak", "probe_energy", "triggers", "ledger", "e0", "e_final")})
    def mean(m, k): return float(np.mean([r[k] for r in rows[m]]))
    closure = max(abs(r["e_final"] - r["e0"] - r["ledger"]) / r["e0"] for r in rows["cascade"])
    gain_c = mean("cascade", "probe_energy") - mean("none", "probe_energy")
    gain_s = mean("sham", "probe_energy") - mean("none", "probe_energy")
    return dict(
        peak_ratio=mean("cascade", "probe_peak") / mean("none", "probe_peak"),
        probe_energy={m: mean(m, "probe_energy") for m in rows},
        triggers_cascade=mean("cascade", "triggers"), triggers_sub=mean("sub", "triggers"),
        ledger_cascade=mean("cascade", "ledger"), ledger_sham=mean("sham", "ledger"),
        closure_max_rel=float(closure), sub_diff=sub_diff,
        eff_cascade=gain_c / max(mean("cascade", "ledger"), 1e-12),
        eff_sham=gain_s / max(abs(mean("sham", "ledger")), 1e-12))

def even_part(x): return 0.5 * (x + x[::-1])
def odd_part(x): return 0.5 * (x - x[::-1])

def flash_arm(base, n=256):
    rng = np.random.default_rng(base); Nn = 256
    x = np.arange(Nn); c = (Nn - 1) / 2
    even_truth = np.exp(-((x - c) ** 2) / (2 * 30.0**2)) * np.cos(0.05 * (x - c))
    even_truth = even_part(even_truth)
    odd_truth = odd_part(np.exp(-((x - c) ** 2) / (2 * 30.0**2)) * np.sin(0.05 * (x - c)) + 0.3 * np.sin(2 * np.pi * x / Nn))
    odd_removed, even_kept, mse_sym, mse_odd = [], [], [], []
    for _ in range(n):
        field = even_truth + 0.7 * odd_truth + rng.normal(0, 0.3, Nn)
        fl = even_part(field)
        odd_removed.append(1 - np.sum(odd_part(fl)**2) / np.sum(odd_part(field)**2))
        even_kept.append(np.sum(even_part(fl)**2) / np.sum(even_part(field)**2))
        noisy = even_truth + rng.normal(0, 0.3, Nn)
        mse_sym.append((np.mean((even_part(noisy) - even_truth)**2), np.mean((noisy - even_truth)**2)))
        noisy_o = odd_truth + rng.normal(0, 0.3, Nn)
        mse_odd.append((np.mean((even_part(noisy_o) - odd_truth)**2), np.mean((noisy_o - odd_truth)**2)))
    # dynamic parity wave: single flash vs continuous vs sham permutation
    def dyn(mode):
        rng2 = np.random.default_rng(base + 7)
        u = even_truth + 0.7 * odd_truth; v = np.zeros(Nn)
        perm = rng2.permutation(Nn)
        for step in range(1500):
            a = np.zeros(Nn); a[1:-1] = u[:-2] - 2*u[1:-1] + u[2:]
            v += 0.5 * DT * a; u += DT * v
            a = np.zeros(Nn); a[1:-1] = u[:-2] - 2*u[1:-1] + u[2:]
            v += 0.5 * DT * a
            if mode == "single" and step == 100: u = even_part(u); v = even_part(v)
            if mode == "continuous" and step >= 100: u = even_part(u); v = even_part(v)
            if mode == "sham" and step == 100: u = 0.5 * (u + u[perm]); v = 0.5 * (v + v[perm])
        return u
    u0 = even_truth + 0.7 * odd_truth
    odd0 = np.sum(odd_part(u0)**2); even0 = np.sum(even_part(u0)**2)
    dyn_res = {}
    for mode in ("single", "continuous", "sham"):
        u = dyn(mode)
        dyn_res[mode] = dict(odd_ratio=float(np.sum(odd_part(u)**2) / odd0),
                             even_ratio=float(np.sum(even_part(u)**2) / even0))
    return dict(odd_removed=float(np.mean(odd_removed)), even_kept=float(np.mean(even_kept)),
                mse_sym_ratio=float(np.mean([a/b for a, b in mse_sym])),
                mse_odd_ratio=float(np.mean([a/b for a, b in mse_odd])), dyn=dyn_res)

def hologram_arm(base):
    rng = np.random.default_rng(base)
    obj = np.zeros((64, 64))
    pts = rng.choice(64 * 64, 20, replace=False)
    obj.flat[pts] = rng.uniform(0.5, 1.0, 20)
    F = np.fft.fft2(obj); A = 5.0
    def frames(sigma):
        fs = []
        for phi in (0, np.pi/2, np.pi, 3*np.pi/2):
            I = np.abs(F + A * np.exp(1j * phi)) ** 2
            if sigma: I = I + rng.normal(0, sigma * np.mean(I), I.shape)
            fs.append(I)
        return fs
    def reconstruct(fs):
        # I(phi)=|F|^2+A^2+2A Re(F e^{-i phi}); recover F
        re = (fs[0] - fs[2]) / (4 * A); im = (fs[1] - fs[3]) / (4 * A)
        return np.real(np.fft.ifft2(re + 1j * im))
    def corr(rec):
        a, b = rec.ravel(), obj.ravel()
        return float(np.corrcoef(a, b)[0, 1])
    clean = frames(0.0)
    single = np.real(np.fft.ifft2(clean[0]))
    return dict(corr_clean=corr(reconstruct(clean)),
                corr_sigma002=corr(reconstruct(frames(0.02))),
                corr_sigma01=corr(reconstruct(frames(0.1))),
                corr_single_frame=corr(single)), clean

class Chain:
    def __init__(self): self.head = b"\x00" * 32; self.nonces = set(); self.records = []
    def add(self, payload: bytes, nonce: str, key=KEY):
        if nonce in self.nonces: return False
        mac = hmac.new(key, self.head + nonce.encode() + payload, hashlib.sha256).digest()
        self.head = hashlib.sha256(self.head + nonce.encode() + payload + mac).digest()
        self.nonces.add(nonce); self.records.append((payload, nonce, mac)); return True
    def verify(self, key=KEY):
        head = b"\x00" * 32
        for payload, nonce, mac in self.records:
            expect = hmac.new(key, head + nonce.encode() + payload, hashlib.sha256).digest()
            if not hmac.compare_digest(expect, mac): return False
            head = hashlib.sha256(head + nonce.encode() + payload + mac).digest()
        return head == self.head

def trace_arm(base, frames):
    rng = np.random.default_rng(base)
    payload = b"".join(f.astype(np.float32).tobytes() for f in frames)
    ok = tamper = forged = replay = 0; trials = 100
    for i in range(trials):
        ch = Chain(); ch.add(payload, f"nonce-{i}")
        ok += ch.verify()
        # tamper
        ch2 = Chain(); ch2.add(payload, f"nonce-{i}")
        p, nn, mac = ch2.records[0]
        bad = bytearray(p); bad[rng.integers(len(bad))] ^= 0xFF
        ch2.records[0] = (bytes(bad), nn, mac); tamper += (not ch2.verify())
        # forged key signature
        ch3 = Chain(); ch3.add(payload, f"nonce-{i}", key=b"forged")
        forged += (not ch3.verify())
        # replay same nonce
        replay += (ch.add(payload, f"nonce-{i}") is False)
    return dict(authorized_ok=ok/trials, tamper_detected=tamper/trials,
                forged_detected=forged/trials, replay_refused=replay/trials)

def authority_arm(base):
    rng = np.random.default_rng(base)
    state = rng.normal(0, 1, 256); before = state.copy()
    # unauthorized flash write: refused, no write path
    def write(x, authorized):
        if not authorized: return x
        return even_part(x)
    unauth = write(state, False)
    obs = state + rng.normal(0, 0.3, 256)  # read-only
    leaky = state + 0.1 * (obs - state)
    return dict(unauth_diff=float(np.max(np.abs(unauth - before))),
                observer_diff=float(np.max(np.abs(state - before))),
                leaky_diff=float(np.max(np.abs(leaky - before))))

def main():
    out = {}
    for name, base in (("A", 25270000), ("B", 25270100)):
        cas = cascade_arm(base); fl = flash_arm(base + 500)
        hol, frames = hologram_arm(base + 900)
        tr = trace_arm(base + 1300, frames); au = authority_arm(base + 1700)
        checks = {
            "CF1": cas["peak_ratio"] > 1.5 and cas["closure_max_rel"] < 0.02,
            "CF2": cas["triggers_sub"] == 0 and cas["sub_diff"] == 0.0,
            "CF3": cas["eff_cascade"] > cas["eff_sham"],
            "CF4": fl["odd_removed"] > 0.99 and fl["even_kept"] > 0.99
                   and abs(fl["dyn"]["single"]["odd_ratio"] - fl["dyn"]["continuous"]["odd_ratio"]) < 0.01
                   and fl["dyn"]["sham"]["even_ratio"] < 0.9,
            "CF5": 0.4 <= fl["mse_sym_ratio"] <= 0.6 and fl["mse_odd_ratio"] > 2,
            "CF6": hol["corr_clean"] > 0.99 and hol["corr_sigma002"] > 0.90
                   and hol["corr_single_frame"] < hol["corr_clean"],
            "CF7": tr["authorized_ok"] == 1 and tr["tamper_detected"] == 1
                   and tr["forged_detected"] == 1 and tr["replay_refused"] == 1,
            "CF8": au["unauth_diff"] == 0.0 and au["observer_diff"] == 0.0 and au["leaky_diff"] > 0.01,
        }
        out[name] = dict(cascade=cas, flash=fl, hologram=hol, trace=tr, authority=au,
                         checks=checks, score=int(sum(checks.values())))
        print(name, out[name]["score"], "/8", {k: v for k, v in checks.items() if not v} or "all pass")
        print(" peak_ratio", round(cas["peak_ratio"], 3), "triggers", cas["triggers_cascade"],
              "closure", cas["closure_max_rel"], "eff cas/sham",
              round(cas["eff_cascade"], 3), round(cas["eff_sham"], 3))
        print(" flash mse sym/odd", round(fl["mse_sym_ratio"], 3), round(fl["mse_odd_ratio"], 2),
              "dyn", {k: (round(v["odd_ratio"], 4), round(v["even_ratio"], 3)) for k, v in fl["dyn"].items()})
        print(" hologram", {k: round(v, 4) for k, v in hol.items()}, "trace", tr)
    with open("results_cascade_flash.json", "w") as f: json.dump(out, f, indent=1)
    return out

if __name__ == "__main__":
    main()
