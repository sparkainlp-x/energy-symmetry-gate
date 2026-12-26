# Preregistration — Moving symmetry mirror for the observer (+ noise), transfer to other repos
# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
Frozen before code. Classical toy only. No physics/optics/brain/medical/quantum claim.
Question (Jean, 2026-12-26): if we add a symmetry mirror that MOVES to help the
observer, plus noise, does it upgrade other repos (epsilon-membrane-frame,
microtubule-seam-door-audit, infinity/SETIE mimicry, noise-observatory/Planck gate)?
Prior laws carried in: mirror helps symmetric truth (~0.5 MSE), harms asymmetric
truth; wrong-calibration mirror loses lock; threshold is not authority;
ungated observer write-back pumps the null; gate q~3.3 sigma protects.

Arms (all paired, two seed sets A/B, bars must hold on both):
A EPSILON DRIFT: n=64, symmetric Gaussian amp1 w=6 centre drifts 24->32,
  observer noise sigma=0.3, M=4000. Mirror-average around static 24 / moving 32
  (oracle tracker) / wrong-way 16 / sham random axis / estimated axis (centroid
  of max(y-0.2,0)^2, rounded). Asymmetric truth adds odd component
  1.2*s*exp(-s^2/2), s=(i-32)/6.
B SEAM MOVING TROJAN: honest symmetric Gaussian amp1 w=8 centre c~U[24,40],
  sigma=0.1, M=2000/class; trojan adds bump amp0.7 w=3 at c+12. Score =
  RMS(y-mirror(y))/sqrt(2) around static axis 32 vs moving axis round(c).
  Legit-asymmetric honest adds odd 1.2*s*exp(-s^2/2), s=(i-c)/8.
C ROTATING AXIS MIMICRY (infinity/SETIE): 8 axes centres 12+4a, template
  Gaussian w=6, response noise sigma=0.05, pass if residual RMS vs template
  for the challenged axis < 0.10, M=2000. Static axis / secret rotating axis
  (mimicry replays previous) / leaked schedule.
D NULL PUMPING (noise observatory): scalar null, alpha=0.7, sigma=0.03,
  T=2000, M=512. Read-only / single-reading write-back / mirror-pair-average
  write-back (noise/sqrt2) / pair gated q=0.10. Forged mirror report: no key,
  state diff must be exactly 0.0 (gate by construction, disclosed).

Hypotheses (both seed sets):
MM1  A symmetric: moving MSE < 0.75*static AND < 0.65*raw.
MM2  A symmetric: wrong-way MSE > static AND sham MSE > 1.3*moving.
MM3  A asymmetric truth: moving MSE > 1.3*raw (mirror erases odd truth).
MM4  A sigma=0.3: estimated-axis moving MSE < static AND > oracle moving.
MM5  B: moving AUC > 0.90 AND > static AUC + 0.15.
MM6  B: legit-asymmetric honest FPR > 0.40 at symmetric-honest 95th pct
     threshold (governance cost predicted, not a win).
MM7  C: mimicry pass static > 0.90 AND secret-rotating < 0.20.
MM8  C: leaked-schedule mimicry pass > 0.90 (secrecy, not geometry, protects).
MM9  D: read-only var exactly 0; ungated pair var > 0 and ratio pair/single
     in [0.3, 0.7].
MM10 D: gated pair var < 0.3*ungated pair var.
MM11 D: forged report state diff exactly 0.0.
MM12 A noise sweep sigma in {0.1,0.6,1.0}: oracle moving MSE < raw at every
     sigma (benefit survives noise for symmetric truth).

Kill criteria:
K1 MM3 fails -> asymmetric-harm law does not transfer to moving mirror; scope redraw.
K2 MM5 fails -> moving mirror does not upgrade seam detection; do not add to seam repo.
K3 MM4 fails -> tracker cost eats the gain; moving mirror needs oracle, not deployable as-is.
Exploratory (labelled, no bars): axis-lag sweep 0..8, sigma sweep ratios,
estimated-axis error vs sigma, seam AUC vs sigma.
Limits: 1D Gaussian profiles, oracle tracker in A/B except MM4, HMAC toy key
assumed, zero external replication.
