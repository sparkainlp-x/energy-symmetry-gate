# Preregistration — Energy Symmetry Gate (frozen before code, 2026-12-25)

5-year-old sentence: Sparky checks the energy door first, so nobody can pretend energy came from nowhere.

## Boundary
Classical toy only. "Higgs" / symmetry breaking / vacuum / mass are metaphors
for a double-well (Mexican-hat) potential in code. No claim about physics,
particles, the Higgs field, CERN, quantum mechanics, nature, brains,
consciousness, medicine, or real energy production. Code cannot create
physical energy; this toy only accounts for simulated energy units.
Zero external replication.

## Model (defined, not discovered)
1D lattice N=64, field phi_i, periodic.
Potential per site V(phi) = -0.5*mu2*phi^2 + 0.25*lam*phi^4, mu2=1, lam=1.
Vacua at phi = +/- v, v = sqrt(mu2/lam) = 1. V(v) = -0.25, V(0)=0.
Gradient coupling kappa=0.5: E_grad = 0.5*kappa*sum((phi_{i+1}-phi_i)^2).
Kinetic E_kin = 0.5*sum(pi_i^2). Total E = E_kin + E_pot + E_grad.
Dynamics: velocity-Verlet (symplectic), dt=0.02, damping gamma optional
(dissipation ledgered as E_out). Injection ledgered as E_in.
Ledger identity: E_final - E_initial = E_in - E_out + residual.
Authority gate: HMAC key is the ONLY hard refusal for injection.
Diagnostics (energy level, symmetry score) may quarantine, never hard-refuse
an authorized injection, and never authorize an unauthorized one.
Observer: read-only, paired same-seed trajectories.

## Hypotheses (bars frozen)
- H1 Symmetry breaking: from phi~0 + tiny noise (sigma=0.01), damped
  relaxation ends |mean phi| > 0.8 in >=90% of 64 seeds, sign split
  both signs occur (>=10% each). Symmetric control (mu2<0, single well)
  ends |mean phi| < 0.2 in >=90%.
- H2 Vacuum is cheaper: E_pot per site at uniform v is -0.25 +/- 1e-9,
  below V(0)=0 by exactly 0.25. (Identity check, unscored as discovery.)
- H3 No free energy (closed): undamped, no injection, 2000 steps:
  |E_final - E_initial| / max(1,|E_initial|) < 0.01 every seed (Verlet drift
  bounded, disclosed). Net "created" energy <= drift bound.
- H4 Ledger balances (open): with authorized injection + damping,
  |residual| < 0.02 * (1+|E_in|+|E_out|) in >=95% seeds.
- H5 Gate: unauthorized injection attempts change state exactly 0.0
  (diff vs no-attempt paired run) and E_in ledger stays 0; authorized
  injection raises E by injected amount +/-5% (before damping).
- H6 Excitation cost ("mass" metaphor): small uniform displacement
  delta=0.1 from v costs delta_E/site = 0.5*V''(v)*delta^2 + O(delta^4),
  V''(v)=2*mu2=2, measured within 5% of quadratic prediction; same delta
  from 0 (unstable top) lowers potential (negative quadratic term).
- H7 Observer: read-only observer paired diff exactly 0.0; leaky observer
  (adds 0.01 each read) diff > 0.05 detected.
- H8 Small-step accumulation: repeated tiny unauthorized attempts (100 x
  eps) still exactly 0.0; repeated tiny authorized injections accumulate
  ledger E_in = sum exactly (within 1e-9) — budget gate caps total at
  budget B=5.0, excess quarantined (not injected), honest authorized
  request under budget never hard-refused.

## Kill criteria
- K1: closed-system net creation >1% -> integrator/ledger broken, stop.
- K2: unauthorized injection changes state at all -> gate broken, stop.
- K3: ledger residual >2% systematically -> accounting claim dies.
- K4: symmetric control also "breaks" -> symmetry-breaking claim dies.

Seeds: A 25220000+i, B 25220100+i, n=64/arm. Sigma/regime as above.
FAILs kept, bars not moved.
