# Wave Movement + Time Delays for Higher Propulsion

Sparky lines up the little waves so they all push the same way at the same time.

**8/8 preregistered on both seed sets, tests 6/6 new (75/75 total).
Classical toy only** (phased-array phasor analog; "propulsion" = momentum-flux
proxy I·cos θ at fixed total emitted power). No physics, spacecraft,
acoustic-hardware, or real-energy claim. Zero external replication.
Prereg frozen + hashed before code (`b2633b48…`), re-verified after.

## Answer
Yes — time delays raise propulsion in a chosen direction, but they aim paid
energy, they do not create it. The gain is coherence + direction, priced in
delay precision.

## Measured (N=16, θ=20°, A/B replicate)
- **H1 Optimal delay aims:** I_opt/I_zero = **123×**. Disclosure: zero-delay
  intensity at 20° sits near an array null (2.07 vs coherent 256), so the
  ratio flatters; the honest statement is optimal delay recovers full
  coherent intensity 256 = N² in the target direction.
- **H2 Reversed delay anti-aims:** I_rev 1.28 < I_zero 2.07. Wrong-sign
  delay is worse than no delay — calibration sign is authority.
- **H3 Sham random delays:** mean I/I_opt 0.063/0.073 (≈1/N incoherent).
  Gain is coherence, not power (kill K2 not triggered).
- **H4 Quantization priced:** 2-bit delay retains 0.811, 1-bit retains 0.398.
  Cheap delay hardware costs thrust.
- **H5 Jitter priced:** phase jitter σ=0.25/0.5/1.0 rad retains
  0.942/0.786/0.385. Timing precision is the budget.
- **H6 Scaling:** thrust per paid energy = N exactly (16→32 doubles).
  More emitters help linearly per energy; total power still grows with N.
- **H7 True time delay > phase shift broadband:** ratio **2.75×** averaged
  over f/f0 ∈ [0.7, 1.3] at θ=30°. A phase shifter tuned at centre
  frequency mis-aims off-centre; a true delay aims at every frequency.
- **H8 Gate + observer:** 100 forged delay changes → diff exactly 0.0;
  read-only observer diff exactly 0.0; authorized change ledgered.

## Exploratory theta sweep (N=16)
Optimal delay holds I=256 at every θ; thrust proxy falls with cos θ
(256 at 0°, 240.6 at 20°, 128 at 60°). Steering far off-axis wastes
projection — aim close to the push direction.

## Law
Delay is a steering wheel for wave energy: right sign + right precision +
true time delay = full coherent push where you point it. Wrong sign,
coarse bits, or jitter each tax the thrust, measurably. Whoever holds the
delay calibration holds the direction.

## Files
Files: `prereg_wave_delay.md` (frozen + hashed before code, sha256
`b2633b48…`, content unchanged on integration), `wave_delay.py`,
`test_wave_delay.py`, `results_wave_delay.json`, `results_wave_delay.md`.
Run: `python3 wave_delay.py` · `python3 -m unittest test_wave_delay -v`

Limits: far-field phasor toy, unit amplitudes, no element pattern, no
mutual coupling, no medium losses, HMAC toy key assumed. Next falsifiable:
amplitude taper vs sidelobe thrust leakage; delay + mirror-follow closed
loop; external withheld-seed run.
