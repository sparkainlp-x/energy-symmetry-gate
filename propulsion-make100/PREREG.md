# Propulsion make-100% — preregistration (frozen before code)
Classical toy only. Propulsion = momentum-flux / coherent-intensity proxy. No real propulsion claim.
Fresh disjoint seed sets A: 2026122701..0828, B: 2026123701..0828 (128/set). Old FAILs untouched.
## Family A wave-delay + mirror-follow closed loop, drifting target
N=16 linear array, spacing 0.5 lambda, target angle drifts sinusoidally +-25deg, T=200 steps.
Observer reports angle with lag + noise + occasional spikes; gated tracker accepts report only if
|report-prediction| <= gate (confidence), else holds prediction; ungated accepts all; static aims initial;
oracle aims true. Forged report (wrong identity) must change delays by exactly 0.0.
Claims per set (mean normalized intensity at true angle, 1=perfect coherent):
A1 gated > static + 0.20
A2 gated >= 0.75 * oracle
A3 gated > ungated + 0.02 (spike regime)
A4 forged diff exactly 0.0
A5 gated aim RMSE < static RMSE * 0.5
A6 oracle >= gated (sanity, no free lunch)
## Family B amplitude taper vs sidelobe, equal paid energy
N=16, sum a_i^2 equal across uniform / Hann / Blackman tapers. Pattern over angles.
Claims:
B1 Hann sidelobe max < uniform sidelobe max * 0.5
B2 Blackman sidelobe < Hann sidelobe
B3 taper costs main peak: Hann peak < uniform peak (equal energy)
B4 sidelobe/main ratio Hann < uniform * 0.6
B5 paid energy equal within 1e-9
B6 main-lobe width Hann > uniform (width tax disclosed)
## Family C hexagon emitter-count x delay-bits frontier
M emitters on ring (M=6,12,18,24), steering delays quantized to b bits (b=1..4,inf), random target angles.
Retained coherent intensity fraction.
Claims:
C1 retained increases with bits (1<2<3<4) at M=12
C2 2-bit retained >= 0.70 at M=12
C3 4-bit retained >= 0.95 at M=12
C4 more emitters at 2-bit: M=24 retained >= M=6 retained - 0.05 (quantization not count-bound)
C5 absolute intensity scales ~M^2: I(24)/I(6) at inf bits in [12,20] (ideal 16)
C6 1-bit retained < 0.55 at M=12 (coarse tax)
