# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
"""Fail-closed signed-report gate harness. Classical toy, SYNTHETIC vectors."""
import hashlib, hmac, json, math

KEY = b"synthetic-test-key-not-a-secret"
DOMAIN = b"energy-symmetry-gate/report/v1\x00"
IDENTITY = "observer-1"
FIELDS = {"identity", "nonce", "t", "aim_deg", "sig"}

def canonical(payload):
    return json.dumps(payload, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()

def sign(payload):
    return hmac.new(KEY, DOMAIN + canonical(payload), hashlib.sha256).hexdigest()

def make_report(nonce, t, aim_deg, identity=IDENTITY):
    p = {"identity": identity, "nonce": nonce, "t": t, "aim_deg": aim_deg}
    return {**p, "sig": sign(p)}

class Gate:
    def __init__(self):
        self.last_nonce = -1
        self.accepted = []   # ledger entries that may affect metric/aggregates
        self.rejected = []   # logged attempts, never affect metric/aggregates
    def _reject(self, reason, raw):
        self.rejected.append({"reason": reason, "raw_sha256": hashlib.sha256(
            raw if isinstance(raw, bytes) else canonical(raw) if _jsonable(raw) else repr(raw).encode()
        ).hexdigest()})
        return False, reason
    def submit(self, report):
        """report: dict or raw JSON str/bytes. Returns (accepted, reason)."""
        raw = report
        if isinstance(report, (str, bytes)):
            try:
                pairs = json.loads(report, object_pairs_hook=lambda p: p)
            except Exception:
                return self._reject("parse", report if isinstance(report, bytes) else report.encode())
            if not isinstance(pairs, list) or not all(isinstance(x, (list, tuple)) and len(x) == 2 for x in pairs):
                return self._reject("schema", report.encode() if isinstance(report, str) else report)
            keys = [k for k, _ in pairs]
            if len(keys) != len(set(keys)):
                return self._reject("duplicate-key", report.encode() if isinstance(report, str) else report)
            report = dict(pairs)
        if not isinstance(report, dict) or set(report) != FIELDS:
            return self._reject("schema", raw)
        if report["identity"] != IDENTITY:
            return self._reject("identity", raw)
        if not isinstance(report["nonce"], int) or isinstance(report["nonce"], bool):
            return self._reject("schema", raw)
        if not isinstance(report["t"], int) or isinstance(report["t"], bool):
            return self._reject("schema", raw)
        aim = report["aim_deg"]
        if not isinstance(aim, (int, float)) or isinstance(aim, bool) or not math.isfinite(aim):
            return self._reject("non-finite-or-type", raw)
        if not isinstance(report["sig"], str) or len(report["sig"]) != 64:
            return self._reject("sig-length", raw)
        payload = {k: report[k] for k in ("identity", "nonce", "t", "aim_deg")}
        try:
            expected = sign(payload)
        except Exception:
            return self._reject("non-finite-or-type", raw)
        if not hmac.compare_digest(expected, report["sig"]):
            return self._reject("sig", raw)
        if report["nonce"] <= self.last_nonce:
            return self._reject("replay-or-stale-nonce", raw)
        self.last_nonce = report["nonce"]
        self.accepted.append(payload)
        return True, "accepted"
    def aggregates(self):
        aims = [e["aim_deg"] for e in self.accepted]
        return {"count": len(aims), "mean_aim": sum(aims) / len(aims) if aims else 0.0}
    def metric_section(self, metric):
        return {"metric": metric, "accepted": self.accepted, "aggregates": self.aggregates()}
    def hashes(self, metric):
        ms = hashlib.sha256(canonical(self.metric_section(metric))).hexdigest()
        full = hashlib.sha256(canonical({**self.metric_section(metric), "rejected": self.rejected})).hexdigest()
        return ms, full

def _jsonable(x):
    try:
        canonical(x); return True
    except Exception:
        return False
