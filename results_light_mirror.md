# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)

# On/Off Light Through Mirror — Observer Accuracy
**8/8 preregistered on both seed sets, tests 5/5, local only, nothing pushed.
Classical toy only** (lock-in / chopped-light detection analog): no optics
hardware, physics, or real-energy claim. Zero external replication.

Sparky turns the light on and off and flips the mirror, so the background
cannot fool his measurement.

## Answer
Yes — on/off light makes the observer far more accurate **when a
background is present**, and it *hurts* when there is none. Mirror flip
is better still (no duty-cycle cost), until the stray light flips with
the mirror — then only the combination survives.

## Measured (MSE, x=0.20, n=64 readings, sigma=0.10, M=8192, A/B replicate)
- **Offset background 0.50 (H1):** always-on MSE 0.250; chop on/off
  0.00062 (~405x better); mirror flip 0.00015 (~1620x). Background bias
  cancels in the difference; only noise remains.
- **White noise only, no background (H2):** chop MSE 0.00062 vs always
  0.00016 — chopping is **4x worse** (half the readings carry no signal).
  Mirror flip 0.00015 ≈ always (every reading carries signal, sign only).
  Exploratory crossover: chop beats always only when background offset
  exceeds sqrt(3)*sigma/sqrt(n) ≈ 0.022 in this regime.
- **Drifting background (H3):** fast chop (alternate each step) 0.00074
  vs slow block chop (16 on/16 off) 0.035 — 47x. Chop faster than the
  drift or the cancellation dies. Mirror flip 0.00019, best here.
- **Sham sync (H4):** shuffled on/off labels MSE 0.041, ~67x synced chop.
  The gain is synchronous detection — knowing exactly when the light was
  on — not the light itself. Kill K2 not triggered.
- **Mirror double-pass (H5):** sensitivity x2. Quiet mirror
  (vibration sigma 0.02): MSE ratio 0.29 vs direct. Loud mirror (0.20):
  ratio 4.3, worse. Crossover at sigma_v = 0.0866 measured ratio ~1.0,
  matching theory sqrt(3)/2*sigma_det. Double sensitivity helps only
  if the mirror is quiet enough.
- **Misalignment + calibration (H6):** flip-side gain 0.8 → MSE 0.00056,
  3.6x aligned. Dividing by known mean gain 0.9 (reference calibration)
  restores 0.00019, 1.2x aligned. The calibrator's report fixes the mirror.
- **Read-only observer (H7):** state diff exactly 0.0. Write-back
  correction moves state mean |diff| 0.0998. Accurate measuring and
  acting are different authorities.
- **Mirror-flipping stray light (H8):** background 0.50 + m*0.30.
  Mirror flip MSE 0.090 — blind: it cannot cancel a background that
  flips with it. Combined 4-phase (+on,+off,-on,-off) MSE 0.00064.
  Chop with fixed mirror also fine (0.00062, stray constant there).
  Kill K3 not triggered.

## Law
**Each modulation cancels only the background that does not follow it.**
Chop cancels anything present in both on and off; mirror flip cancels
anything that does not flip with the mirror; combined cancels both and
pays the chop duty-cycle variance. Correction disclosed: prereg theory
note said combined variance 2 sigma^2/n; measured/correct is
4 sigma^2/n = 0.000625 (only half the readings are light-on) — same as
chop. The H8 bar (<0.001) was frozen and passed unedited; no bar moved.

## Ranking for the observer
1. Mirror flip alone — best MSE, if mirror aligned, quiet, and stray
   light does not flip with it.
2. Combined on/off + mirror — robust to both background kinds, 4x
   variance of mirror alone.
3. Chop on/off alone — robust, simple, same variance as combined,
   needs sync.
4. Always-on — only wins in pure white noise with no background, and
   only ties mirror flip there.

## Files / run
`~/workspace/light-mirror-observer/`: prereg.md (frozen+hashed
2cc097c9… before code, re-verified), sim.py, test_sim.py, results.json.
Run `python3 sim.py` · `python3 -m unittest test_sim -v`

## Limits
Static x, Gaussian white detector noise, perfect timing except sham arm,
no photon shot-noise scaling, parameters by construction, local seeds,
zero external replication. Next falsifiable: chop-rate vs drift-spectrum
(1/f) sweep, sync-jitter tolerance, intensity-fluctuation common mode,
external withheld-seed run. Push only on Jean's word.
