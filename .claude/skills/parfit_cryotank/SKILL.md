---
name: parfit_cryotank
description: Configure and validate a compressible-VOF conjugate CFD model of self-pressurisation or boil-off for ANY cryogenic tank from the literature (Seo, Kang, MHTB, K-Site, Hasan, LH2 tanks ...). Use when setting up a new tank case from a paper, choosing or defending the interfacial phase-change closure, deciding how to initialise the liquid, ullage and wall and how to reach that state cheaply, fitting the external heat-transfer coefficient and its distribution, porting the property set to another cryogen, or scoring predicted pressure against experimental data. Load this BEFORE building a new tank case, before reading any dP/dt or temperature agreement as success, before adding a tuning coefficient to the phase-change model, and before committing compute to a long vented (isobaric) leg.
user-invocable: true
allowed-tools:
  - Read
  - Write
  - Edit
  - Bash
  - Grep
  - Glob
---

# parfit_cryotank — configuring a cryogenic tank from the literature

Tank-agnostic distillation of the Seo & Jeong LN2 LF70 campaign, which reached
**5.0 % max / 3.5 % RMS of the pressure range over 9 of Seo's 14 points (1675 s),
and 7.3 / 4.8 % over the first 570 s, with no fitted phase-change parameter and a
parameter-free initial condition** — and of the Kang (2018) geometric transfer, which
reproduced the calorimetric heat ingress to 98.9 % with nothing fitted.

| | |
|---|---|
| Solver | `chtMultiRegionCompressibleInterFoam`, `Seo/final/src/` |
| Worked example | `Seo/final/reports/FINAL_REPORT_2026-09-17.md`, `reports/2026-09-18_campaign_status.md` |
| Latest audit and plan | `Seo/final/plans/09_ic_acceleration_2026-09-20.md` |
| Equations for a paper | `Seo/final/paper/methodology.tex` |
| Seo-specific record | skills `seo` and `vof-seo` |

Arguments: `$ARGUMENTS`

---

## The one thing that matters most

**Almost every failure to match a self-pressurisation experiment is an initial
condition error, not a submodel error.** In the Seo campaign the IC moved the
window-1 pressure rate from 61 % to 93 % of experiment. Every wall-heat
distribution lever combined reached 74 %. The interfacial phase-change
coefficient, swept over an order of magnitude, moved it by 1 point.

The IC is the tank's **isobaric fixed point**: all of Q_ext leaving as latent heat,
the liquid bulk at dT_ss = Q_ext/G above T_sat, the ullage and wall at the
experiment's own t = 0 profile. G is measured from the run itself as latent/dT and
needs no converged state to obtain.
The pressure is sensitive to **0.01 K** of that charge, which no published
thermocouple record resolves — so the charge is *predicted and verified on the
energy budget*, never read from the data. Reaching it is the dominant compute cost
and is where the shortcuts are (`references/initialisation.md`).

So: **do not start by tuning the phase-change model, and do not start a vented leg
isothermal.** Read `references/initialisation.md` before building anything.

---

## Procedure

1. **Extract the experiment's heat budget and geometry.** Fill level, inner radius
   and height, wall thickness and material, ambient temperature, the reported heat
   ingress Q_tot (or boil-off), the pressure record with its time origin, and the
   t = 0 temperature profile. Q_tot is a *constraint*, not a free parameter — fix
   U_ext so the model reproduces it (per boundary if the paper decomposes it), then
   only its **distribution** is free. **Exception: a reported Q that is a lower bound.**
   Boil-off calorimetry (Kang et al.) never sees the heat the solid stores — wall,
   flanges, supports — nor the vent gas's sensible heat, so its Q is always below what
   the P build-up, the evaporation and the T rise require. Check it with the step-0
   energy budget; if it is low, Q is fitted (trap 23).
2. **Audit the experimental data before you fit to it.** Digitisation test and
   pressurisation-efficiency check in `references/validation.md`. Figure-digitized
   temperature data routinely carries 0.2-0.5 K of quantisation.
3. **Build the case.** Mesh, wall, properties, BCs — `references/submodels.md`;
   another cryogen — `references/cryogens.md`. Leave `Cint = 1`. Scale the wedge
   offset with the radius. Give the three wall blocks distinct names.
4. **Generate the initial condition**: ullage and wall from the experiment's t = 0
   thermocouples; liquid uniform at the predicted dT_ss; vented leg with the solid
   heat capacity /10 (and a coarse wall mesh if the recipe is validated for the
   mesh pair); extrapolate the fixed point from the late-phase slope and jump;
   settle; pass the **four-line energy-budget gate**; seal —
   `references/initialisation.md`.
5. **Seal and score** on the experiment's own time windows, raw (un-anchored)
   curves, span stated — `references/validation.md`. **Score the temperature
   field too**: T against height at the experiment's own profile times, plus the
   mean liquid and vapour temperatures against time. A passing pressure score
   does not buy the temperature field — in this campaign the ranking on
   temperature is close to the reverse of the ranking on pressure
   (`validation.md` step 3b).
6. **Look at every case, every day.** Scoring answers whether one case is right;
   a campaign also needs the weaker question asked continuously — does this run
   still look like physics? One figure per case and one triage table, read-only
   and off the cluster — `references/validation.md` step 4.

## Non-negotiables

- **Q_tot is measured; only its distribution is free.**
- **Never start a vented leg isothermal when t = 0 thermocouples exist.** The Seo
  fill-level sweep did and paid ~20 % of Q_ext into a cold wall for 2400 s.
- **Judge vented convergence on the full energy budget** (|dH_L/dt| < 5 % Q_ext,
  dE_wall/dt < 3 %, dH_V/dt < 2 %, net latent 93-105 % of Q_ext from -dm_L/dt, budget
  closing >= 90 %) — not on temperature, not on one ratio, and never on the log's
  gross "latent sink".
- **Each candidate U_ext and each test has its own fixed point.** Regenerate the IC
  per point.
- **Never score a rate chord over a window the experiment does not span.**
- **Never anchor the model and experiment curves at a common point.** State the
  span with every percentage.
- **Any case that perturbs an initial condition must md5 the perturbed field
  against its parent before the solver starts.**
- **Report bulk-energy and evaporation mesh convergence separately.**
- **Check the time-step percentiles** before treating a case as Courant-bound.

## What is settled, and what is not

**Settled — do not re-derive:**

- Phase change: **MeJ form with a mesh-derived coefficient**,
  mDot''' = Cint * 2 kappa_eff a_i^2 (T - T_sat)/h_fg, a_i from a geometric
  iso-surface. Not Lee. Equivalent to Schrage at sigma_a ~ 2e-4.
- **Cint is inert as a lever** (ceiling x1.65; x10 gave +3.7 % on sustained dP/dt).
  Transport to the interface is rate-controlling, not the closure.
- **The specific interfacial conductance h_int = G/A_int is constant within a
  tank** (Seo 212-237 W/m2K over fill 0.30-0.72 and Q 1.0-2.67 W) but is **not
  transferable between tanks** (Kang 174-179, some 20 % lower). Measure it from the
  run itself as latent/dT; it sets dT_ss and tau_obs ~ 1.5-1.8 m_L c_p/G.
- **The latent fraction is the charge fraction**: dT_ss = dT/(latent/Q_ext).
  Three measured numbers, no fit. Do not regress dH_L/dt on dT for this.
- A better starting guess only helps logarithmically; the wall's fixed point is
  independent of its rho*c_p; the bulk fixed point is mesh-insensitive to ~2 %.
- 2-D axisymmetric k-omega SST low-Re is adequate; 3-D LES banks the same heat.
- Bulk energy is mesh-insensitive; **evaporation is not**.
- Roof-weighted heat at fixed Q_tot makes agreement **worse**. Base-off helps
  (+11 points) but is sub-additive with a longer vent.
- The saturation-model (Antoine) bias of the low-pressure LN2 set is worth <= 1 point.
- The steady-state "conversion deficit" does not exist; it was an unconverged run.

**Open / tank-dependent:**

- The late negative drift of the validated case (-0.8 kPa per 1000 s; ~6 % on the
  full record) — a real structural residual, below tolerance, unexplained.
- The near-interface structure: CFD vented states have a *cold* evaporative skin;
  the CFD ullage is better mixed just above the interface than experiment (+2 K at
  the first vapour sensor).
- What h_int is for LH2 (beta 3x larger -> expect higher). Measure it; do not
  transplant the LN2 value, which is not even the same between the two LN2 tanks.
- Surface tension is zero in the validated configuration; no meniscus, no Marangoni.
- The cause of the intermittent time-step collapses (plan 09 section 4).

## Reference files

| File | Read it when |
|---|---|
| `references/initialisation.md` | **Always, first.** The fixed point, the gate, the accelerated recipe |
| `references/submodels.md` | Building a case: equations, the two property families, BCs, mesh, dt |
| `references/cryogens.md` | Any fluid other than LN2 (LH2 numbers and what to re-derive) |
| `references/validation.md` | Auditing the data, matched windows, scoring, multi-experiment sets |
| `references/traps.md` | Something works but the numbers look plausible-but-wrong (35 entries) |

## Cost model

4 ranks, Seo mesh (6505 + 919 cells): 32-49 simulated s per wall-hour
(0.08-0.13 core-h per simulated second); Kang mesh (~9100 + 1100): 19-46.
Cold vented leg to the fixed point: 3.9 tau ~ 7000 s for Seo LF70, > 10 000 s for
Kang — **~500 and > 2000 core-h**. With the accelerated recipe (experiment-derived
ullage/wall, predicted liquid charge, solid c_p /10, coarse vented mesh, late-phase
jump, 250 s settle): **~55 core-h (Seo) and ~340 (Kang)**, validated by
reproducing the known Seo fixed point (0.368 K, 5.0 %) before use. Sealed legs are
what they are: a 3600 s record is ~113 wall-hours, three chained 48 h jobs.
