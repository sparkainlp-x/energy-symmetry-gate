# V2 prereg (frozen before code) — V1 FAILs kept (11/18 both)
Fresh seeds A 2026124701..0828 B 2026125701..0828.
Mechanism fixes, bars same spirit:
A: alpha-beta tracker (alpha .6 beta .15) with spike gate |residual|<=6deg on prediction; forged identity diff 0.
Claims A1 gated>static+.20 A2 gated>=.75 oracle A3 gated>ungated+.02 A4 forged=0 A5 rmse gated<.5 static A6 oracle>=gated.
B: sidelobe = max beyond 20deg (outside all main lobes), equal paid energy.
B1 Hann side<.5 uniform B2 Blackman side<Hann B3 Hann peak<uniform B4 ratio Hann<.6 uniform B5 paid equal 1e-9 B6 width Hann>uniform.
C: delay quantization = phase-cycle step 1/2^b wavelength (standard phase bits).
C1 monotone bits M12 C2 2-bit>=.70 C3 4-bit>=.95 C4 M24 2bit>=M6-.05 C5 I ratio inf in [12,20] C6 1-bit<.55.
