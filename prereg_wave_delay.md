# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)

# Wave Movement + Time Delays for Higher Propulsion — Preregistration (frozen before code)

Classical toy only: phased-array phasor analog. "Propulsion" = momentum-flux
proxy in a chosen direction, proportional to coherent intensity x cos(theta),
at fixed total emitted power (sum of squared amplitudes). No physics,
spacecraft, acoustic-hardware, or real-energy claim. Zero external replication.

Question (Jean, 2026-12-25): can wave movement + time delays give higher
propulsion? Answer tested: delays do not add energy; they aim the same paid
energy coherently. Gain is direction + coherence, priced in delay precision.

## Model
N emitters, spacing d = lambda/2 at centre frequency f0 (omega0 = 2pi).
Far-field phasor in direction theta: sum_n exp(i*(k d n sin(theta) - omega tau_n)),
unit amplitudes (total power proportional to N, fixed across arms).
Optimal true time delay: tau_n = n d sin(theta_target)/c.
Intensity I = |sum|^2. Thrust proxy T = I * cos(theta_target).
Seed sets A = 25270000+i, B = 25270100+i, n = 64 random draws/arm where random.

## Hypotheses (bars frozen)
- H1 Optimal delay aims: at theta=20deg, N=16, I_opt / I_zero-delay > 10.
- H2 Reversed delay anti-aims: I_reversed < I_zero at theta=20deg, N=16.
- H3 Sham random delays incoherent: mean I_sham / I_opt < 0.15 (theory ~1/N).
- H4 Delay quantization priced: 2-bit delay retains I/I_opt > 0.70;
  1-bit retains < 0.60 (theta=20deg, N=32).
- H5 Delay jitter priced: coherence I/I_opt monotonic decreasing for phase
  jitter sigma = 0.25, 0.5, 1.0 rad, and sigma=1.0 retains < 0.55.
- H6 Coherence scales thrust per paid energy: (I_opt/N) at N=32 is
  > 1.8x (I_opt/N) at N=16 (theory exactly 2x; total power grows with N,
  so per-energy gain is linear in N, not free).
- H7 True time delay beats phase shift broadband: averaged over
  f/f0 in [0.7, 1.3], I_true-delay / I_phase-shift > 1.15 at theta=30deg, N=16
  (phase shift tuned at f0 only).
- H8 Gate + observer: 100 unauthorized delay-change attempts change the
  delay vector by exactly 0.0; read-only observer measuring the field
  changes state by exactly 0.0; authorized change is ledgered (work proxy
  recorded, nonzero).

Kill criteria:
- K1: if H1 fails, delay steering claim retired for this geometry.
- K2: if sham (H3) matches optimal, coherence claim retired (gain was power).
- K3: if unauthorized change moves state, gate claim retired.

Exploratory (unscored): theta sweep of gain, optimal theta trade-off
(cos factor vs steering), delay-error tolerance curve, group-delay packet
arrival vs delay setting.
