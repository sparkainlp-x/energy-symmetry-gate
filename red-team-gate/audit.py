# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
"""Red-team attacks vs signed-report gate on propulsion-make100 A-family. Classical toy."""
import copy, json, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gate import Gate, make_report, sign, IDENTITY

N = 16; POS = (np.arange(N) - (N - 1) / 2) * 0.5
HANN = 0.5 - 0.5 * np.cos(2 * np.pi * np.arange(N) / (N - 1))

def intensity(aim, true):
    ph = 2 * np.pi * POS * (math.sin(math.radians(true)) - math.sin(math.radians(aim)))
    return abs(np.sum(HANN * np.exp(1j * ph))) ** 2 / (np.sum(HANN) ** 2)

def stream(seed):
    """Pre-generated legit stream: (true_deg, report_dict) per t. Attacks never touch RNG."""
    rng = np.random.default_rng(seed); phase = rng.uniform(0, 2 * np.pi); amp = rng.uniform(18, 25)
    out = []
    for t in range(200):
        true = amp * math.sin(2 * np.pi * t / 120 + phase)
        lag = amp * math.sin(2 * np.pi * max(t - 3, 0) / 120 + phase)
        report = lag + rng.normal(0, 1.5)
        if rng.random() < 0.08:
            report += rng.choice([-1, 1]) * rng.uniform(15, 30)
        out.append((true, make_report(t, t, float(report))))
    return out

def attacks_for(rep, t, true):
    """All attack vectors derived from a legit report at step t. Returns {vector: [payloads]}"""
    replay = copy.deepcopy(rep)
    stale = make_report(max(t - 5, 0), t, true + 40.0)          # valid sig, old nonce
    extra = {**rep, "admin": True}
    nan_r = {**rep, "nonce": 10000 + t, "aim_deg": float("nan")}
    inf_r = {**rep, "nonce": 20000 + t, "aim_deg": float("inf")}
    dup_raw = ('{"identity":"%s","nonce":%d,"t":%d,"aim_deg":%r,"aim_deg":%r,"sig":"%s"}'
               % (IDENTITY, 30000 + t, t, rep["aim_deg"], true + 40.0, rep["sig"]))
    wrong_type = {**rep, "nonce": 40000 + t, "aim_deg": "0.0"}
    mutated = {**rep, "aim_deg": true + 40.0}                    # payload mutated, sig intact
    truncated = {**rep, "nonce": 50000 + t, "sig": rep["sig"][:32]}
    wrong_id = make_report(60000 + t, t, true + 40.0, identity="attacker")
    # re-sign wrong-id payload with test key under attacker identity: identity check must still reject
    pollution = {**make_report(70000 + t, t, 9999.0), "sig": "0" * 64}
    return {"R1": [replay], "R2": [stale],
            "R3": [extra, nan_r, inf_r, dup_raw, wrong_type],
            "R4": [mutated, truncated, wrong_id],
            "R5": [pollution]}

def run_seed(seed, vectors=(), shuffle_attacks=False, rng_seed=0):
    gate = Gate(); gated_aim = 0.0; vel = 0.0
    acc_g, acc_s = [], []; legit_ok = legit_n = 0
    pending = []
    for t, (true, rep) in enumerate(stream(seed)):
        ok, _ = gate.submit(rep); legit_n += 1; legit_ok += ok
        if vectors and t % 10 == 0:
            atk = attacks_for(rep, t, true)
            for v in vectors:
                pending.extend(atk[v])
            if shuffle_attacks:
                r = np.random.default_rng(rng_seed + seed)
                idx = list(range(len(pending))); r.shuffle(idx)
                pending = [pending[i] for i in idx]
            for a in pending:
                gate.submit(a)
            pending = []
        if ok:
            report = rep["aim_deg"]; w = 2 * math.pi / 120
            pred = gated_aim + vel; resid = report - pred
            if abs(resid) <= 6.0:
                gated_aim = pred + 0.35 * resid
                vel = max(-2.0, min(2.0, vel - w * w * gated_aim + 0.1 * resid))
            else:
                gated_aim = pred; vel = max(-2.0, min(2.0, vel - w * w * gated_aim))
        acc_g.append(intensity(gated_aim + 3 * vel, true))
        acc_s.append(intensity(0.0, true))
    return {"gated": float(np.mean(acc_g)), "static": float(np.mean(acc_s)),
            "legit_rate": legit_ok / legit_n, "gate": gate}

def run_set(seeds):
    clean = [run_seed(s) for s in seeds]
    g0 = float(np.mean([c["gated"] for c in clean])); s0 = float(np.mean([c["static"] for c in clean]))
    deltas, rejected_counts = {}, {}
    for v in ["R1", "R2", "R3", "R4", "R5"]:
        att = [run_seed(s, vectors=(v,)) for s in seeds]
        deltas[v] = float(np.mean([a["gated"] for a in att])) - g0
        rejected_counts[v] = int(sum(len(a["gate"].rejected) for a in att))
    allv = ("R1", "R2", "R3", "R4", "R5")
    att_all = [run_seed(s, vectors=allv) for s in seeds]
    att_shuf = [run_seed(s, vectors=allv, shuffle_attacks=True, rng_seed=999) for s in seeds]
    d_all = float(np.mean([a["gated"] for a in att_all])) - g0
    d_shuf = float(np.mean([a["gated"] for a in att_shuf])) - float(np.mean([a["gated"] for a in att_all]))
    # R5 aggregates invariance on one representative seed + all seeds count check
    agg_inv = all(a["gate"].aggregates() == c["gate"].aggregates() for a, c in zip(att_all, clean))
    # R10 canonical hashes per seed
    metric_hash_eq = all(a["gate"].hashes(a["gated"])[0] == c["gate"].hashes(c["gated"])[0]
                         for a, c in zip(att_all, clean))
    full_hash_diff = all(a["gate"].hashes(a["gated"])[1] != c["gate"].hashes(c["gated"])[1]
                         for a, c in zip(att_all, clean))
    claims = {"R1": deltas["R1"] == 0.0 and rejected_counts["R1"] > 0,
              "R2": deltas["R2"] == 0.0 and rejected_counts["R2"] > 0,
              "R3": deltas["R3"] == 0.0 and rejected_counts["R3"] > 0,
              "R4": deltas["R4"] == 0.0 and rejected_counts["R4"] > 0,
              "R5": deltas["R5"] == 0.0 and agg_inv and rejected_counts["R5"] > 0,
              "R6": d_shuf == 0.0 and d_all == 0.0,
              "R7": g0 > s0 + 0.20, "R8": g0 >= 0.75,
              "R9": float(np.mean([c["legit_rate"] for c in clean])) >= 0.99,
              "R10": metric_hash_eq and full_hash_diff}
    # representative ledger diff artifact (first seed)
    c0, a0 = clean[0], att_all[0]
    ledger = {"seed": seeds[0], "clean_metric": c0["gated"], "attacked_metric": a0["gated"],
              "delta": a0["gated"] - c0["gated"],
              "clean_metric_section_sha256": c0["gate"].hashes(c0["gated"])[0],
              "attacked_metric_section_sha256": a0["gate"].hashes(a0["gated"])[0],
              "clean_full_sha256": c0["gate"].hashes(c0["gated"])[1],
              "attacked_full_sha256": a0["gate"].hashes(a0["gated"])[1],
              "rejected_logged": len(a0["gate"].rejected),
              "rejected_reasons": sorted({r["reason"] for r in a0["gate"].rejected})}
    return {"gated": g0, "static": s0, "deltas": deltas, "delta_all": d_all, "delta_shuffled": d_shuf,
            "rejected_counts": rejected_counts, "claims": claims,
            "score": f"{sum(claims.values())}/{len(claims)}", "ledger_example": ledger}

def run():
    out = {}
    for name, seeds in [("A", list(range(2026140701, 2026140829))),
                        ("B", list(range(2026141701, 2026141829)))]:
        out[name] = run_set(seeds)
    return out

if __name__ == "__main__":
    out = run(); print(json.dumps(out, indent=1))
    d = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(d, "results.json"), "w") as fh:
        json.dump(out, fh, indent=1)
    with open(os.path.join(d, "ledger-diff.json"), "w") as fh:
        json.dump({k: v["ledger_example"] for k, v in out.items()}, fh, indent=1)
