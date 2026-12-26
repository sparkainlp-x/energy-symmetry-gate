<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->
# Preregistration: Mirror Follow Wave — Observer Report to Calibrator

Frozen before `mirror_follow.py` is written. Classical toy only:
1D lattice wave packet, "mirror" = even/odd template pair around a
candidate centre, "calibrator" = external agent that switches on a
tapered damping (absorber) calibration region. No claim about
physics, optics, quantum mechanics, brains, or real energy.
Zero external replication is the standing limit.

Pilot disclosed: a throwaway pilot (not scored, seeds not reused)
verified the packet construction moves one way at vg=0.775, the
FFT matched-filter index convention, and that a correctly placed
absorber (width 30, gamma 0.06, offset +45) leaves energy ratio
~0.085 while a wrong-side absorber leaves ~1.000. Bars below are
set from that pilot with wide margins. An earlier spectral packet
construction split into two counter-propagating lobes and was
discarded in the pilot; the real-space construction below is used.

## Setup (fixed)
- Lattice N=512, kappa=1, m2=0.25, dt=0.02 (same as wave.py).
- Packet: x = A env cos(k0 u), u=i-c0, env=exp(-u^2/(2*12^2)),
  k0=0.8, A~U[0.45,0.55], c0=256+U[-5,5], direction d in {+1,-1}
  balanced; v = d*A*env*(vg*u/144*cos(k0 u) + omega*sin(k0 u)),
  omega=sqrt(0.25+4 sin^2(0.4)), vg=sin(0.8)/omega=0.7751.
- Observer: read-only noisy snapshots y=x+noise, sigma_obs=0.08
  (arms 0.04/0.16 for MF7), every 2.0 time units, t=0..30.
- Mirror-follow estimator: FFT correlation with even template
  env cos(k0 u) and odd (mirror) template env sin(k0 u); score
  ce^2+co^2; centre = argmax; direction = sign of linear-fit slope
  of centres vs t; confidence = peak sqrt(score).
- Report: observer sends {t, centre, direction, confidence} signed
  HMAC to calibrator at decision t=30. Calibrator acts only on a
  valid signature: switches on absorber centred at
  centre_est + direction_est*45, width 30, taper 8, gamma=0.06,
  active t=30..110. Dissipated energy ledgered exactly per step.
- Arms (paired, same packet + observer noise): mirror report,
  flipped-direction report, raw-centroid report (exploratory),
  oracle report, unauthorized (forged signature) report, no absorber.
- Seeds: A base 25270000, B base 25270100, n=32 each (16 per
  direction). Seeds vary observer noise, amplitude, centre jitter.
  Packet dynamics otherwise deterministic — disclosed.

## Hypotheses (scored on both seed sets)
- MF1 Centre accuracy: mirror RMSE < 2.0 sites AND < raw-centroid
  RMSE / 3, at sigma_obs=0.08 (all snapshots t=0..30 pooled).
- MF2 Direction: mirror-follow direction accuracy >= 0.95.
  Snapshot-only direction classifier (sign of odd correlation at
  peak, one snapshot) accuracy <= 0.65. Identity disclosed: the
  snapshot x is identical for both directions at the same centre
  by construction, so snapshot direction is unidentifiable in
  principle; following over time is what resolves it.
- MF3 Mirror pair helps: single even-template-only estimator RMSE
  > 1.2 x mirror-pair RMSE (phase invariance from the odd mirror).
- MF4 Calibrator absorption: mirror-report arm final/decision
  energy ratio <= 0.25; flipped-direction arm ratio >= 0.85.
- MF5 Authority + ledger: unauthorized report -> calibrator
  refuses, state diff vs no-absorber exactly 0.0, ledger exactly
  0.0. Authorized arm ledger closure
  |E_final + dissipated - E_decision| / E_decision < 0.01.
- MF6 Sham mirror: template with wrong wavenumber k=2.2 gives
  centre RMSE > 3 x mirror RMSE.
- MF7 Noise scaling: mirror RMSE at sigma_obs=0.16 is < 4.0 sites
  and > RMSE at sigma_obs=0.04; direction accuracy at 0.16 >= 0.90.
- MF8 Mirror calibration matters: mismatched mirror template
  k_template=1.2 gives centre RMSE > 2 x matched mirror RMSE.

## Kill criteria
- K-MF1: MF1 fails -> "mirror helps the observer" claim retired.
- K-MF2: flipped arm absorbs like mirror arm (MF4 gap < 0.3) ->
  direction-report claim retired; placement does not matter here.
- K-MF3: any unauthorized state diff != 0.0 -> gate broken, stop
  and report; no closed-loop claim stands.

Exploratory (unscored): raw-centroid absorption, oracle-vs-mirror
gap, confidence vs error, mismatched-template absorption.
