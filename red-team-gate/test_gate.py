# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
import copy, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gate import Gate, make_report

def test_legit_accepted():
    g = Gate(); ok, _ = g.submit(make_report(0, 0, 1.5)); assert ok
def test_replay_rejected():
    g = Gate(); r = make_report(0, 0, 1.5); g.submit(r)
    ok, why = g.submit(copy.deepcopy(r)); assert not ok and why == "replay-or-stale-nonce"
def test_mutated_rejected():
    g = Gate(); r = make_report(0, 0, 1.5); r["aim_deg"] = 40.0
    ok, why = g.submit(r); assert not ok and why == "sig"
def test_nan_rejected():
    g = Gate(); r = make_report(0, 0, 1.5); r["aim_deg"] = float("nan")
    ok, _ = g.submit(r); assert not ok
def test_duplicate_key_rejected():
    g = Gate(); r = make_report(0, 0, 1.5)
    raw = ('{"identity":"observer-1","nonce":0,"t":0,"aim_deg":1.5,"aim_deg":40.0,"sig":"%s"}' % r["sig"])
    ok, why = g.submit(raw); assert not ok and why == "duplicate-key"
def test_aggregates_invariant():
    g = Gate(); g.submit(make_report(0, 0, 2.0)); before = g.aggregates()
    g.submit({**make_report(1, 1, 9999.0), "sig": "0" * 64})
    assert g.aggregates() == before and len(g.rejected) == 1

if __name__ == "__main__":
    for name, fn in sorted(dict(globals()).items()):
        if name.startswith("test_"):
            fn(); print(name, "ok")
