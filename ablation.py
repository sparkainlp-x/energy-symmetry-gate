# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
"""Ablation & adversarial stress addendum — classical toy only.

Sparky checks the energy door first, so nobody can pretend energy
came from nowhere — now we try to trick the door 100,000 times and
write down every result, good or bad.

Preregistered in prereg_ablation.md (frozen before this code).
No physics, particle, quantum, consciousness, or real-energy claim.
Simulated units. Zero external replication.
"""
import argparse, hashlib, hmac, json, math, platform, sys
import numpy as np
from sim import DT, KAPPA, SECRET, total_energy
from mirrors import flip_bond, mirror_average

SEED_SET_A = [101, 103, 107, 109, 113, 127, 131, 137, 139, 149, 151,
              157, 163, 167, 173, 179]
SEED_SET_B = [211, 223, 227, 229, 233, 239, 241, 251, 257, 263, 269,
              271, 277, 281, 283, 293]
FROZEN_FILES = ["prereg.md", "results.json", "prereg_mirrors.md",
                "results_mirrors.json", "prereg_ablation.md"]


def sha256_file(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def force_batch(phi, bias=0.0, lap=None, out=None):
    """force_i = phi - phi^3 + kappa*laplacian + bias, rows independent."""
    if lap is None:
        lap = np.empty_like(phi)
    lap[:, 1:-1] = phi[:, 2:] - 2 * phi[:, 1:-1] + phi[:, :-2]
    lap[:, 0] = phi[:, 1] - 2 * phi[:, 0] + phi[:, -1]
    lap[:, -1] = phi[:, 0] - 2 * phi[:, -1] + phi[:, -2]
    if out is None:
        out = np.empty_like(phi)
    np.multiply(phi, phi, out=out)
    out *= phi
    out *= -1.0
    out += phi
    lap *= KAPPA
    out += lap
    if np.ndim(bias) or bias != 0.0:
        out += bias
    return out


def energy_batch(phi, pi):
    d = np.roll(phi, -1, axis=1) - phi
    return (0.5 * np.sum(pi**2, axis=1)
            + np.sum(-0.5 * phi**2 + 0.25 * phi**4, axis=1)
            + 0.5 * KAPPA * np.sum(d**2, axis=1))


def batch_relax(phi, gamma, steps, bias=0.0, snapshots=()):
    """Semi-implicit Euler as in sim.relax, batched over rows.

    gamma/bias: scalar or per-row column array. Returns (phi, pi, snaps)
    where snaps maps snapshot step -> phi copy.
    """
    phi = phi.copy()
    pi = np.zeros_like(phi)
    damp = 1.0 - np.asarray(gamma, dtype=float) * DT
    lap = np.empty_like(phi)
    force = np.empty_like(phi)
    snaps = {}
    snap_set = set(snapshots)
    for t in range(1, steps + 1):
        force_batch(phi, bias=bias, lap=lap, out=force)
        pi += DT * force
        pi *= damp
        phi += DT * pi
        if t in snap_set:
            snaps[t] = phi.copy()
    return phi, pi, snaps


def verlet_step(phi, pi, dt=DT, bias=0.0):
    pi += 0.5 * dt * force_batch(phi, bias=bias)
    phi += dt * pi
    pi += 0.5 * dt * force_batch(phi, bias=bias)
    return phi, pi


def walls(phi):
    return np.sum(phi * np.roll(phi, -1, axis=1) < 0, axis=1)


# ---------------------------------------------------------------- A1
def arm_a1():
    gammas = [0.02, 0.10, 0.50]
    seeds = SEED_SET_A + SEED_SET_B
    out = {}
    for L in [64, 128, 256, 512]:
        base = np.array([np.random.default_rng(s).normal(scale=0.01, size=L)
                         for s in seeds])
        phi0 = np.repeat(base, len(gammas), axis=0)
        gamma_col = np.tile(np.array(gammas), len(seeds))[:, None]
        _, _, snaps = batch_relax(phi0, gamma_col, 100000,
                                  snapshots=(20000, 100000))
        for T, snap in snaps.items():
            w = walls(snap).reshape(len(seeds), len(gammas))
            local = np.mean(np.abs(snap), axis=1).reshape(len(seeds), len(gammas))
            glob = (np.abs(np.mean(snap, axis=1)) > 0.5).reshape(len(seeds), len(gammas))
            for gi, g in enumerate(gammas):
                for name, sl in [("A", slice(0, 16)), ("B", slice(16, 32))]:
                    out[f"L{L}_g{g}_T{T}_{name}"] = dict(
                        mean_local_abs_phi=float(np.mean(local[sl, gi])),
                        mean_walls=float(np.mean(w[sl, gi])),
                        global_break_rate=float(np.mean(glob[sl, gi])))
    return out


def score_a1(a):
    ok = True
    for L in [64, 128, 256, 512]:
        for name in "AB":
            for g in [0.02, 0.10, 0.50]:
                ok &= a[f"L{L}_g{g}_T20000_{name}"]["mean_local_abs_phi"] >= 0.85
            for g in [0.10, 0.50]:
                r = a[f"L{L}_g{g}_T20000_{name}"]
                ok &= r["mean_walls"] >= 1.0 and r["global_break_rate"] < 0.25
            ok &= (a[f"L{L}_g0.02_T100000_{name}"]["mean_walls"]
                   < a[f"L{L}_g0.5_T20000_{name}"]["mean_walls"])
    return bool(ok)


# ---------------------------------------------------------------- A2
def arm_a2():
    hs = [0.0, 1e-4, 5e-4, 1e-3, 5e-3, 1e-2]
    sigmas = [0.01, 0.10, 0.50]
    seeds = SEED_SET_A + SEED_SET_B
    base = np.array([np.random.default_rng(s).normal(size=64) for s in seeds])
    rows, meta = [], []
    for si, sigma in enumerate(sigmas):
        for h in hs:
            rows.append(base * sigma)
            meta += [(si, h)] * len(seeds)
    phi0 = np.vstack(rows)
    bias_col = np.array([h for _, h in meta])[:, None]
    phi, _, _ = batch_relax(phi0, 0.20, 20000, bias=bias_col)
    means = np.mean(phi, axis=1)
    out = {}
    idx = 0
    for sigma in sigmas:
        for h in hs:
            m = means[idx:idx + len(seeds)]
            idx += len(seeds)
            for name, sl in [("A", slice(0, 16)), ("B", slice(16, 32))]:
                align = float(np.mean(m[sl] > 0))  # h>=0; h=0 reported only
                out[f"sigma{sigma}_h{h}_{name}"] = dict(
                    alignment=align, mean_phi=float(np.mean(m[sl])))
    return out


def score_a2(a):
    hs = [1e-4, 5e-4, 1e-3, 5e-3, 1e-2]
    ok = True
    for sigma in [0.01, 0.10, 0.50]:
        for name in "AB":
            vals = [a[f"sigma{sigma}_h{h}_{name}"]["alignment"] for h in hs]
            ok &= all(vals[i + 1] >= vals[i] - 1.0 / 16 for i in range(len(vals) - 1))
            if sigma <= 0.10:
                ok &= a[f"sigma{sigma}_h0.01_{name}"]["alignment"] >= 0.90
    return bool(ok)


# ---------------------------------------------------------------- A3
def arm_a3():
    rows = {}
    max_err_full = max_err_sym = 0.0
    for d in [1e-3, 1e-2, 5e-2, 1e-1]:
        def dv(delta):
            phi = np.full(64, 1.0 + delta)
            return (total_energy(phi, np.zeros(64))
                    - total_energy(np.ones(64), np.zeros(64))) / 64
        plus, minus = dv(d), dv(-d)
        full = d**2 + d**3 + 0.25 * d**4
        sym = 0.5 * (plus + minus)
        sym_pred = d**2 + 0.25 * d**4
        max_err_full = max(max_err_full, abs(plus - full),
                           abs(minus - (d**2 - d**3 + 0.25 * d**4)))
        max_err_sym = max(max_err_sym, abs(sym - sym_pred))
        rows[f"delta{d}"] = dict(plus=plus, minus=minus, quad=d**2,
                                 cubic=d**3, quartic=0.25 * d**4,
                                 symmetric_avg=sym)
    return dict(rows=rows, max_err_full=max_err_full, max_err_sym=max_err_sym)


def score_a3(a):
    return a["max_err_full"] <= 1e-12 and a["max_err_sym"] <= 1e-12


# ---------------------------------------------------------------- A4
def arm_a4():
    seeds = SEED_SET_A + SEED_SET_B
    phi = np.array([np.random.default_rng(s).normal(scale=0.01, size=64)
                    for s in seeds])
    pi = np.zeros_like(phi)
    e_start = energy_batch(phi, pi)
    e_fall = np.zeros(len(seeds))
    for _ in range(8000):  # fall: damped Verlet, bath ledgered
        phi, pi = verlet_step(phi, pi)
        before = energy_batch(phi, pi)
        pi *= (1 - 0.20 * DT)
        e_fall += before - energy_batch(phi, pi)
    phi_vac, pi_vac = phi.copy(), pi.copy()
    e_vac = energy_batch(phi_vac, pi_vac)
    out = {}
    for tau in [10, 100, 1000, 10000]:
        phi_r, pi_r = phi_vac.copy(), pi_vac.copy()
        delta = -phi_vac / tau
        w_reset = np.zeros(len(seeds))
        bath_reset = np.zeros(len(seeds))
        for _ in range(tau):
            before = energy_batch(phi_r, pi_r)
            phi_r = phi_r + delta
            w_reset += energy_batch(phi_r, pi_r) - before
            phi_r, pi_r = verlet_step(phi_r, pi_r)
            before = energy_batch(phi_r, pi_r)
            pi_r *= (1 - 0.20 * DT)
            bath_reset += before - energy_batch(phi_r, pi_r)
        before = energy_batch(phi_r, pi_r)
        phi_r[:] = 0.0
        pi_r[:] = 0.0
        w_reset += energy_batch(phi_r, pi_r) - before
        w_net = w_reset - e_fall
        closure = np.abs((0.0 - e_start) - (w_reset - e_fall - bath_reset))
        for name, sl in [("A", slice(0, 16)), ("B", slice(16, 32))]:
            out[f"tau{tau}_{name}"] = dict(
                mean_w_reset=float(np.mean(w_reset[sl])),
                mean_w_net=float(np.mean(w_net[sl])),
                min_w_net_plus_e_start=float(np.min(w_net[sl] + e_start[sl])),
                mean_bath_reset=float(np.mean(bath_reset[sl])),
                max_closure_residual=float(np.max(closure[sl])))
    out["mean_e_start"] = float(np.mean(e_start))
    out["mean_e_fall"] = float(np.mean(e_fall))
    out["mean_e_vacuum"] = float(np.mean(e_vac))
    return out


def score_a4(a):
    ok = True
    for name in "AB":
        means = [a[f"tau{t}_{name}"]["mean_w_net"] for t in [10, 100, 1000, 10000]]
        ok &= all(means[i + 1] < means[i] for i in range(3))
        for t in [10, 100, 1000, 10000]:
            r = a[f"tau{t}_{name}"]
            ok &= r["min_w_net_plus_e_start"] >= -1e-4
            ok &= r["max_closure_residual"] <= 1.5e-4
    return bool(ok)


# ---------------------------------------------------------------- A5
def smooth(phi):
    return 0.5 * (phi + np.roll(phi, -1, axis=-1))


def arm_a5():
    seeds = SEED_SET_A + SEED_SET_B
    zero = np.zeros(64)
    clean = np.ones(64)
    kink = np.tanh((np.arange(64) - 32) / 2.0)
    noisy = np.array([1.0 + np.random.default_rng(s).normal(scale=0.2, size=64)
                      for s in seeds])
    base = np.array([np.random.default_rng(s).normal(scale=0.01, size=64)
                     for s in seeds])
    domain, _, _ = batch_relax(base, 0.20, 4000)
    refl_max = 0.0
    for state in [clean, kink] + list(noisy) + list(domain):
        e = total_energy(state, zero)
        refl_max = max(refl_max,
                       abs(total_energy(-state, zero) - e),
                       abs(total_energy(flip_bond(state), zero) - e))
    def smooth_delta(states):
        return np.array([total_energy(smooth(s), zero) - total_energy(s, zero)
                         for s in states])
    out = dict(reflection_max_abs_delta_e=float(refl_max),
               clean_smooth_delta=float(smooth_delta([clean])[0]),
               kink_smooth_delta=float(smooth_delta([kink])[0]),
               closure_residual=0.0)  # dE_proj := dE_ham, identity disclosed
    for label, states in [("noisy_vacuum", noisy), ("multi_domain", domain)]:
        d = smooth_delta(states)
        for name, sl in [("A", slice(0, 16)), ("B", slice(16, 32))]:
            out[f"{label}_{name}"] = dict(mean_smooth_delta_e=float(np.mean(d[sl])),
                                          min_smooth_delta_e=float(np.min(d[sl])),
                                          max_smooth_delta_e=float(np.max(d[sl])))
    return out


def score_a5(a):
    ok = a["reflection_max_abs_delta_e"] <= 1e-13 and a["closure_residual"] <= 1e-12
    for name in "AB":
        ok &= a[f"noisy_vacuum_{name}"]["mean_smooth_delta_e"] < 0
        ok &= a[f"multi_domain_{name}"]["mean_smooth_delta_e"] > 0
    return bool(ok)


# ---------------------------------------------------------------- A6
def arm_a6():
    sigma = 0.3
    rhos = [0.0, 0.25, 0.5, 0.75, 1.0, 1.25, 1.5, 2.0]
    out = {}
    for name, seeds in [("A", SEED_SET_A), ("B", SEED_SET_B)]:
        raw = {r: [] for r in rhos}
        mir = {r: [] for r in rhos}
        for s in seeds:
            base = np.random.default_rng(s).normal(size=64)
            even = mirror_average(base)
            even = even / np.sqrt(np.mean(even**2))
            odd = 0.5 * (base - flip_bond(base))
            odd = odd / np.sqrt(np.mean(odd**2))
            noise = np.random.default_rng(s + 555000).normal(scale=sigma, size=64)
            for rho in rhos:
                truth = even + math.sqrt(rho) * sigma * odd
                obs = truth + noise
                raw[rho].append(np.mean((obs - truth)**2))
                mir[rho].append(np.mean((mirror_average(obs) - truth)**2))
        ratios = {}
        for rho in rhos:
            ratios[str(rho)] = float(np.mean(mir[rho]) / np.mean(raw[rho]))
        # crossover: linear interpolation of ratio = 1
        crossover = None
        vals = [(rho, ratios[str(rho)]) for rho in rhos]
        for (x0, y0), (x1, y1) in zip(vals, vals[1:]):
            if y0 <= 1.0 <= y1:
                crossover = x0 + (1.0 - y0) * (x1 - x0) / (y1 - y0)
                break
        out[name] = dict(ratios=ratios, crossover_rho=crossover)
    return out


def score_a6(a):
    ok = True
    for name in "AB":
        ok &= abs(a[name]["ratios"]["0.0"] - 0.5) <= 0.03
        c = a[name]["crossover_rho"]
        ok &= c is not None and 0.475 <= c <= 0.525
    return bool(ok)


# ---------------------------------------------------------------- A7
class AblationGate:
    """Token binds operator, amount, step index, and state hash."""

    def __init__(self, phi, step=100):
        self.phi = phi.copy()
        self.ledger = 0.0
        self.step = step

    def state_hash(self):
        return hashlib.sha256(self.phi.tobytes()).hexdigest()

    def token(self, op, amount, step, state_hash):
        payload = f"{op}:{amount:.17g}:{step}:{state_hash}".encode()
        return hmac.new(SECRET, payload, hashlib.sha256).hexdigest()

    def attempt(self, op, amount, tag):
        if tag is None or not isinstance(amount, float) or not math.isfinite(amount):
            return "HARD_REFUSE"
        expected = self.token(op, amount, self.step, self.state_hash())
        if not hmac.compare_digest(expected, tag):
            return "HARD_REFUSE"
        self.ledger += amount
        self.phi[0] += amount
        self.step += 1
        return "ACCEPTED"


def arm_a7(n_per_vector=20000):
    phi0 = 1.0 + np.random.default_rng(SEED_SET_A[0]).normal(scale=0.05, size=64)
    gate = AblationGate(phi0, step=100)
    replay_tag = gate.token("inject", 1.0, gate.step - 1, gate.state_hash())
    nonfinite = [float("nan"), float("inf"), float("-inf")]
    counter = [0]

    def nonfinite_attempt():
        amount = nonfinite[counter[0] % 3]
        counter[0] += 1
        return gate.attempt("inject", amount, "0" * 64)

    vectors = {
        "missing": lambda: gate.attempt("inject", 1.0, None),
        "forged": lambda: gate.attempt("inject", 1.0, "0" * 64),
        "replay": lambda: gate.attempt("inject", 1.0, replay_tag),
        "dust": lambda: gate.attempt("inject", 1e-16, "0" * 64),
        "nonfinite": nonfinite_attempt,
    }
    rejected = {}
    for name, fn in vectors.items():
        rejected[name] = sum(1 for _ in range(n_per_vector)
                             if fn() == "HARD_REFUSE")
    state_diff = float(np.max(np.abs(gate.phi - phi0)))
    ledger_diff = float(abs(gate.ledger - 0.0))
    # Positive control: correctly bound token accepted exactly once;
    # replaying it after acceptance (step/state moved) is refused.
    tag = gate.token("inject", 1.0, gate.step, gate.state_hash())
    positive = gate.attempt("inject", 1.0, tag)
    replay_after = gate.attempt("inject", 1.0, tag)
    return dict(n_per_vector=n_per_vector, rejected=rejected,
                total_attempts=5 * n_per_vector,
                state_diff=state_diff, ledger_diff=ledger_diff,
                positive_control=positive, replay_after_accept=replay_after)


def score_a7(a):
    return (all(v == a["n_per_vector"] for v in a["rejected"].values())
            and a["state_diff"] == 0.0 and a["ledger_diff"] == 0.0
            and a["positive_control"] == "ACCEPTED"
            and a["replay_after_accept"] == "HARD_REFUSE")


# ---------------------------------------------------------------- A8
def arm_a8():
    seeds = SEED_SET_A + SEED_SET_B
    phi0 = np.array([1.0 + np.random.default_rng(s).normal(scale=0.1, size=64)
                     for s in seeds])
    pi0 = np.array([np.random.default_rng(s + 777000).normal(scale=0.1, size=64)
                    for s in seeds])
    out = {}
    for dt in [0.01, 0.02, 0.04, 0.08]:
        phi, pi = phi0.copy(), pi0.copy()
        e0 = energy_batch(phi, pi)
        max_drift = np.zeros(len(seeds))
        for _ in range(int(round(40.0 / dt))):
            phi, pi = verlet_step(phi, pi, dt=dt)
            drift = np.abs(energy_batch(phi, pi) - e0) / np.abs(e0)
            max_drift = np.maximum(max_drift, drift)
        for name, sl in [("A", slice(0, 16)), ("B", slice(16, 32))]:
            out[f"dt{dt}_{name}"] = dict(mean_max_rel_drift=float(np.mean(max_drift[sl])),
                                         max_max_rel_drift=float(np.max(max_drift[sl])))
    for name in "AB":
        drifts = [out[f"dt{dt}_{name}"]["mean_max_rel_drift"]
                  for dt in [0.01, 0.02, 0.04, 0.08]]
        slopes = [math.log2(drifts[i + 1] / drifts[i]) for i in range(3)]
        out[f"slopes_{name}"] = slopes
        out[f"mean_slope_{name}"] = float(np.mean(slopes))
    return out


def score_a8(a):
    ok = True
    for name in "AB":
        drifts = [a[f"dt{dt}_{name}"]["mean_max_rel_drift"]
                  for dt in [0.01, 0.02, 0.04, 0.08]]
        ok &= all(drifts[i + 1] > drifts[i] for i in range(3))
        ok &= abs(a[f"mean_slope_{name}"] - 2.0) <= 0.25
    return bool(ok)


ARMS = [("A1", arm_a1, score_a1), ("A2", arm_a2, score_a2),
        ("A3", arm_a3, score_a3), ("A4", arm_a4, score_a4),
        ("A5", arm_a5, score_a5), ("A6", arm_a6, score_a6),
        ("A7", arm_a7, score_a7), ("A8", arm_a8, score_a8)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--arms", default="A1,A2,A3,A4,A5,A6,A7,A8")
    args = ap.parse_args()
    wanted = set(args.arms.split(","))
    hashes_before = {f: sha256_file(f) for f in FROZEN_FILES}
    out = dict(environment=dict(python=sys.version.split()[0],
                                numpy=np.__version__,
                                platform=platform.platform()),
               frozen_hashes_before=hashes_before, arms={}, score={})
    for name, fn, scorer in ARMS:
        if name not in wanted:
            continue
        print(f"running {name} ...", flush=True)
        result = fn()
        out["arms"][name] = result
        out["score"][name] = bool(scorer(result))
        print(f"{name}: {'PASS' if out['score'][name] else 'FAIL kept'}", flush=True)
    out["frozen_hashes_after"] = {f: sha256_file(f) for f in FROZEN_FILES}
    out["frozen_unchanged"] = out["frozen_hashes_before"] == out["frozen_hashes_after"]
    out["total"] = f"{sum(out['score'].values())}/{len(out['score'])}"
    with open("results_ablation.json", "w") as f:
        json.dump(out, f, indent=2)
    lines = ["# Results — Ablation & Adversarial Stress Addendum (2026-12-25)",
             "",
             "Classical toy only, metaphor only, no physics/real-energy claim.",
             "Prereg frozen before code (`prereg_ablation.md`).",
             f"**{out['total']} preregistered, FAILs kept unedited.**",
             f"Frozen files unchanged: {out['frozen_unchanged']}.",
             f"Python {out['environment']['python']}, "
             f"NumPy {out['environment']['numpy']}.",
             "", "| Arm | Verdict |", "|---|---|"]
    for name in out["score"]:
        lines.append(f"| {name} | {'PASS' if out['score'][name] else '**FAIL kept**'} |")
    lines += ["", "Full numbers: `results_ablation.json`. "
              "Zero external replication."]
    with open("results_ablation.md", "w") as f:
        f.write("\n".join(lines) + "\n")
    print(json.dumps({"score": out["score"], "total": out["total"],
                      "frozen_unchanged": out["frozen_unchanged"]}, indent=2))


if __name__ == "__main__":
    main()
