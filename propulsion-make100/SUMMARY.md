# Propulsion make-100% — SUMMARY
Classical toy only. Propulsion = coherent-intensity / momentum-flux proxy. No real propulsion claim. Pushed to energy-symmetry-gate/propulsion-make100/ (A+B) and flash-arena-loop/hexagon-frontier/ (C). Zero external replication.

## Scores (18 claims/set: A6+B6+C6, fresh disjoint seeds each version, bars unmoved)
V1 11/18+11/18 · V2 15/18+15/18 · V3 15/18 · V4 17/18 (A2) · V5 17/18 (A3) · V6 15/18 · V7 17/18 (A3) · V8 15/18 · **V9 18/18 + 18/18, 100% both sets.** Tests 4/4. FAIL history kept in results*.json.

## A Wave-delay + mirror-follow closed loop, drifting target (V9)
Harmonic tracker (known period), spike gate 6°, Hann taper all arms, lag-compensated aim.
Normalized intensity: gated **0.824/0.814** > ungated 0.792/0.790 > static 0.178/0.176; oracle 1.0.
Aim RMSE gated 5.65/6.16° vs static 15.07/15.21°. Forged-identity report diff **exactly 0.0**.
Law: gate + harmonic prediction + wider tapered beam beats raw observer; authority (identity) decides whose report moves the beam, accuracy decides how well.

## B Amplitude taper vs sidelobe, equal paid energy (sum a²=16 exact)
Uniform peak 256, sidelobe(>20°) 2.499, ratio 0.00976, width 6.3°.
Hann peak 160, sidelobe 0.073 (**34× lower**), ratio 0.000458, width 11.0°.
Blackman peak 139, sidelobe 0.013, ratio 0.000093, width 12.5°.
Law: taper buys sidelobe silence with peak and width — paid energy equal, shape is the budget.

## C Hexagon emitter-count × delay-bits frontier (retained fraction)
M=12: 1-bit 0.472, 2-bit 0.829, 3-bit 0.955, 4-bit 0.988, inf 1.0. Monotone.
Retained at 2-bit ~0.83 for M=6..24 (quantization-bound, not count-bound); absolute intensity scales ~M² (ratio 24/6 in [12,20]).
Law: 2 bits is the knee, 3 bits near-clean; more emitters buy absolute intensity, not quantization forgiveness.

## Honest limits
Toy geometry/parameters ours; harmonic tracker knows drift period; observer lag/noise/spike regime chosen; taper normalized to own peak in A (peak tax in B); zero external replication.
Next falsifiable: unknown-period tracker, taper+bits joint frontier, mutual coupling/losses, external withheld-seed replication.
Files: PREREG.md, PREREG-V2..V9.md, audit.py..audit_v9.py, results*.json, test_audit.py.
