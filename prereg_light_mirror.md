# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)

# Preregistration — On/Off Light Through Mirror: Observer Accuracy
Frozen before code. Classical toy only (lock-in / chopped-light detection
analog). No optics-hardware, physics, or real-energy claim. Parameters by
construction. Zero external replication.

## Question (Jean, 2026-12-25)
On and off light through mirror for measure accurate to observer:
does chopping the light on/off, flipping the mirror, or both make the
observer's measurement more accurate — and when does each hurt?

## Model
Observer estimates a static displacement x = 0.20 from n = 64 readings.
Reading t:  y_t = b_t + m_t * g_t * x + noise_t,  noise ~ N(0, sigma=0.10)
- b_t: background (offset / drift / mirror-dependent stray, per arm)
- g_t: light gate, 1 = on, 0 = off (chop)
- m_t: mirror sign, +1 / -1 (mirror flip reverses displacement sign)
Estimators (all use the same n readings, paired common random numbers):
- ALWAYS: light always on, mirror fixed +, est = mean(y)
- CHOP: light alternates on/off each step, est = mean(y_on) - mean(y_off)
- CHOP-BLOCK: 16 on / 16 off blocks (slow chop), same difference estimator
- MIRROR: light always on, mirror alternates +/-, est = mean(m_t * y_t)
- COMBINED: 4-phase (+on, +off, -on, -off),
  est = [(mean(+on)-mean(+off)) - (mean(-on)-mean(-off))] / 2
- SHAM: CHOP readings, on/off labels randomly shuffled before estimating
M = 8192 trials/arm, seed sets A = 25270000, B = 25270100 (disjoint).
Metric: MSE of estimate vs x (bias^2 + variance), reported per seed set.
A hypothesis passes only if it holds on BOTH seed sets. Bars frozen here;
FAILs kept unedited, never moved.

## Hypotheses
- H1 (offset background b=0.50): ALWAYS MSE > 0.20; CHOP MSE < 0.001;
  MIRROR MSE < 0.001; ALWAYS/CHOP MSE ratio > 100.
  (Theory: always bias^2=0.25; chop var=4 sigma^2/n=6.25e-4;
   mirror var=sigma^2/n=1.56e-4.)
- H2 (white noise only, b=0 — the cost of chopping): CHOP/ALWAYS MSE
  ratio in [3, 5] (theory 4: half the readings carry no signal);
  MIRROR/ALWAYS ratio in [0.8, 1.25] (theory 1: every reading carries
  signal, sign only). Chopping hurts when there is no background to cancel.
- H3 (drifting background b_t = 0.5*sin(2*pi*t/128 + phase), phase random
  per trial): fast CHOP MSE < CHOP-BLOCK MSE / 5. Adjacent on/off pairs
  cancel drift; slow blocks do not.
- H4 (sham sync): SHAM MSE > 0.02 and > 20x synced CHOP MSE under H1
  background. The gain is synchronous detection, not the light itself.
- H5 (mirror double-pass sensitivity): direct reading y = x + det noise;
  mirror reading y = 2*(x + v) + det noise, est = mean(y)/2, v = mirror
  vibration. sigma_det = 0.10. At sigma_v = 0.02: mirror/direct MSE
  ratio < 0.5. At sigma_v = 0.20: ratio > 2. (Theory crossover
  sigma_v = sqrt(3)/2 * sigma_det = 0.0866: double sensitivity helps
  only if the mirror is quiet enough.)
- H6 (mirror misalignment + calibration): flip-side gain 0.8 instead of
  1.0, offset background b=0.50. Uncalibrated MIRROR MSE > 2x aligned
  MIRROR MSE (theory bias -0.1x). Dividing by the known mean gain 0.9
  (calibration against a reference) restores MSE to < 1.5x aligned.
- H7 (read-only observer): observer that only estimates leaves the state
  unchanged, paired state diff exactly 0.0. Write-back correction
  x <- x - 0.5*est moves the state, mean |diff| > 0.01. Measuring
  accurately and acting on the measurement are different authorities.
- H8 (mirror-dependent stray light b_t = 0.50 + m_t*0.30, i.e. background
  that flips with the mirror): MIRROR MSE > 0.05 (theory bias^2 = 0.09:
  mirror flip cannot cancel a background that flips with it);
  COMBINED MSE < 0.001 (on/off difference inside each mirror side cancels
  both offset and mirror-flipping stray). Combined pays variance
  (theory 2 sigma^2/n) to be robust to both background kinds.

## Kill criteria
- K1: if CHOP beats ALWAYS under pure white noise (H2 ratio < 1), the
  estimator accounting is wrong; stop and audit.
- K2: if SHAM matches synced CHOP, the effect is not synchronous
  detection; the headline dies.
- K3: if COMBINED fails under mirror-flipping stray, the taxonomy
  (each modulation cancels only the background that does not follow it)
  dies.

## Limits declared in advance
Static x, Gaussian white detector noise, perfect chop/flip timing except
SHAM arm, no photon shot-noise scaling with intensity, no real mirror/
light hardware. Accuracy here is estimator MSE in a toy, nothing more.
