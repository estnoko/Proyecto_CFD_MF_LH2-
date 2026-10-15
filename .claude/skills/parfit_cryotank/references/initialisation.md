# Initialisation — the dominant term, and how to reach it cheaply

## Why this file exists

In the Seo LF70 campaign, ranked by effect on the window-1 pressure rate
(experiment = 100 %):

| configuration | w1 |
|---|---|
| converged-vented IC | **93–94 %** |
| 600 s vent + base heat off | 74 % |
| warm near-interface layer, hand-imposed | 74 % |
| base heat off | 72 % |
| longer vent (600 s vs 100 s) | 69 % |
| baseline (short vent, uniform wall) | 61 % |
| roof heat ×2 at fixed Q_tot | 59 % |

The IC is worth +32 points. Everything else combined is worth +13. The
sensitivity is **~1 point of w1 and ~0.5 % of P_err per 0.01 K of liquid charge**,
so the charge must be right to **±0.02 K** for the IC to contribute < 1 % of
P_err. That is far below what any published thermocouple record can resolve.

## What the experiment's t = 0 actually is

Most self-pressurisation papers state, in one line, that the tank was allowed to
vent until the boil-off rate was constant and the temperature profiles developed,
and *then* the valve was closed. That sentence is the initial condition: the tank
was at the **isobaric fixed point** of the vented problem at its own heat load.

At that fixed point all of Q_ext leaves as latent heat. The liquid bulk sits at a
superheat ΔT_ss = Q_L / G above T_sat, where G is the conductance of the
near-interface region.

**Measure G directly — it does not require a converged run.** The interfacial
transfer is by definition `latent = G·ΔT`, so

    G = latent / ΔT      [W/K],   latent = -dm_L/dt · h_fg

and the specific conductance **h_int = G/A_int is constant within a tank**, across
fill level and heat load, but is **not transferable between tanks**:

| tank | cases | h_int [W/m²K] |
|---|---|---|
| Seo (1.5 mm wall, κ 7) | 4, fill 0.30–0.72, Q 1.0–2.67 W | **212–237** (mean 222, ±6 %) |
| Kang (5.1 mm wall, κ 16.2) | 2 independent starts | **174–179** |

**The identity that makes this cheap.** At the fixed point every other term
vanishes and latent → Q_ext, so

    ΔT_ss = Q_ext / G = ΔT / (latent/Q_ext)

— **the latent fraction is the charge fraction.** Three directly measured numbers,
no regression, no assumption about the shape of the approach.

**It is a statement about the VENTED problem only.** It assumes the fixed point is
the one where all of Q_ext leaves as latent heat. On a sealed run the latent
fraction is 7-17 % — the heat is pressurising the ullage — and the same arithmetic
returns a liquid fixed point of +12 K, which means nothing. Gate it on the vent
boundary condition, not on remembering (`traps.md` #18). Confirmed on the one
case at its fixed point: 94.5 % latent at 0.368 K predicts 0.389 K, and that run is
indeed still creeping up.

**Do not regress dH_L/dt on ΔT and take the zero crossing.** That slope is
G − dQ_L/dΔT, contaminated by a wall whose delivery to the liquid *grows* as it
finishes charging. On the same four Seo cases it scatters over 94–540 W/m²K against
the direct ratio's 212–237, and it is worst near convergence, where the signal it
depends on has vanished into the noise.

Worked: Seo LF70 at 2.668 W gives ΔT_ss = 0.389 K. Kang LF50 at 21 W gives
**ΔT_ss = 8.8–9.1 K** from two independent starts — the campaign's bracketed
guesses (+1.5 / +2.2 / +2.7 K) were all **~4× low**, which is why they were still
charging hard after 900 s.

**Caveat:** G itself develops as the near-interface layer forms, which is why the
observed time constant runs 1.5–1.8× the lumped m_L c_p/G. ΔT_ss from a run early in
its approach is an estimate, not a measurement; `fit/fixed_point.py` prints G's own
trend so you can see whether it has settled.

## Where the IC pieces come from

| piece | source | why |
|---|---|---|
| **ullage profile** | the experiment's own t = 0 vapour thermocouples, fitted anchored at T_sat over the *measured* range and held (not extrapolated) above the last sensor | several K of signal, well above digitisation; a free fit that misses T_sat at the interface drives spurious phase change from step one |
| **wall** | 2-D steady conduction against that ullage and T_sat below the interface (`export_init_seo.jl`; for a thin high-κ wall, the local fluid temperature is the leading-order answer) | the wall must neither dump nor soak at t = 0; a cold wall absorbs 25 % of Q_ext for the whole run, a wall in equilibrium with the *model's* ullage dumped 227 J in 60 s |
| **liquid charge** | the model's own fixed point, predicted from Q_ext / G and **verified on the energy budget** | thermocouples cannot resolve it (Seo: 0.36 K quantum; Kang: ±0.6 K) and the pressure is sensitive to 0.01 K |
| **liquid structure** | develops in the vented leg | the near-interface layer and plume are what the sealed transient feeds on; never hand-impose them |

The Seo fill-level cases `ISO_LF30/50/70_17` were started **isothermal**, against
this table, and paid for it: at LF30 the wall was still absorbing 19 % of Q_ext
after 2400 s.

## Convergence: judge the full budget, not a temperature and not one number

Compute, over the last 300 s, full tank (multiply wedge integrals by the wedge
factor):

- `Q_ext` from the outer-wall heat-flux function object (never the nominal value —
  the warming wall lowers it by 1–3 %);
- `dH_L/dt`, `dH_V/dt` from the fluid inventory (`volIntegrate(alphaRhoH*)`);
- `dE_wall/dt` = ρ_s c_p,s · d/dt `volIntegrate(T)` of the solid;
- `latent(net)` = −dm_L/dt · h_fg from the liquid mass inventory.

**Gate** (all four):

| quantity | criterion | reason |
|---|---|---|
| \|dH_L/dt\| | < 5 % of Q_ext | = G·δ, so it pins the charge to ±5 % of ΔT_ss (±0.02 K for Seo) |
| dE_wall/dt | < 3 % of Q_ext | the wall is the slow element at low LF and in thick-walled tanks |
| dH_V/dt | < 2 % of Q_ext | ullage equilibrated |
| latent(net)/Q_ext | 0.93–1.05 | the mass measurement; the remainder is vent sensible enthalpy and noise |

The budget should close to ≥ 90 %. Two traps:

- The solver log's "latent sink" is **gross** evaporation (condensing cells are
  excluded) and overstates the balance by 25–40 %. Use −dm_L/dt.
- −dm_L/dt over a short window is noisy (±5 points); use ≥ 300 s and quote the
  budget, not the single ratio.

## Reaching the fixed point cheaply

### 1. What does *not* accelerate it

- **A better starting guess helps only logarithmically.** Relaxation is exponential
  with τ_obs ≈ 1.5–1.8 × m_L c_p / G (Seo LF70: 1096 s lumped, 1942 s fitted), and
  a start a fraction *f* off needs τ·ln(f/0.02) to reach 2 %: cold 3.9 τ, 30 % off
  2.7 τ, 5 % off 0.9 τ. "Bracketing converged in 150 s" in the Seo record was a
  start within 0.01 K of the answer; the relaxation time was unchanged (~1900 s).
  `KANG_LF50b`, started 4× low, was still charging at +8 W after 900 s.
- **A single-exponential fit to the charge curve is not a predictor.** With the wall
  and ullage charging on their own timescales the fit's asymptote is passed and
  exceeded (`ISO_LF50`: fitted 0.121 K, measured 0.144 K and rising).
- **Regressing dH_L/dt on ΔT is not a predictor either** — see above; the slope is
  contaminated by the charging wall and scatters 6-fold.
- **Scaling the liquid c_p** shortens τ but moves the fixed point (through Ra and
  Pr; h ∝ Ra^1/3), and relaxing that error back costs the same 3–4 τ. Excluded.

### 2. What does

1. **Compute the remaining charge, do not wait for it.** ΔT_ss = ΔT/(latent/Q_ext),
   the identity above, from three directly measured numbers. Then
   **jump**: add (ΔT_ss − ΔT_now) *uniformly* to the liquid — uniform, because the
   developed near-interface structure is what must survive (distribution matters
   ~4× more than magnitude); md5-guard the perturbed field against its parent.
   Settle 200–300 s vented, re-check the gate, seal. One jump from ~1 τ replaces
   ~3 τ of waiting.
2. **Make the wall converge for free.** Its steady state is pure conduction and does
   not depend on ρc_p. Divide the solid `Cp` by 10 during the vented leg; the wall
   stops competing for the ingress; restore it before sealing (the *state* is
   unchanged). The solid diffusion number rises 10×; it is an implicit equation, so
   just raise `maxDi`. For LH2 with T-dependent solid properties, scale the table.
3. **Run the vented leg on a coarse wall mesh and map.** Bulk energy is
   mesh-insensitive to 1 % across a 7.2× wall refinement, so the fixed-point charge
   on the coarse mesh is within ~2 % (inside the gate). dt doubles and the cell
   count halves, ~4× cheaper per simulated second. `mapFields -consistent` onto the
   scoring mesh, settle 200 s (the interface band re-sharpens, the wall layer
   redevelops in ~40 s), gate, seal. Validate the mapping once per mesh pair.
4. **Start where the experiment tells you to** — ullage and wall from the t = 0
   thermocouples (table above), liquid uniform at the predicted ΔT_ss.

Cost per IC with 1–4, Seo geometry: ~55 core-h (vs ~500 cold on the scoring mesh).
Kang LF50: ~340 core-h (vs > 2000 by brute force, which never finishes inside a
sensible allocation because τ ≈ 3000–4500 s).

### 3. Validate the recipe on a known answer before trusting it

The Seo LF70 U = 0.060 fixed point is 0.36–0.37 K and its sealed score 5.0 %
(`ISO_U060` / `SI_U060`). Any change to the recipe must reproduce both: charge
within 0.02 K, gate passed, P_err within 1 point on the same Seo points. ~125 core-h.

## Mechanics of the transplant / settle / seal

1. Run the vented case to the gate at the target `U_ext`.
2. `reconstructPar -region <fluid> -latestTime`.
3. Copy **all** internal fields (T, U, alpha, p, p_rgh, k, omega, nut, alphat)
   cell-for-cell onto the target case's `0/`, or `mapFields -consistent` if the
   meshes differ. For identical meshes check the *undecomposed* `polyMesh/points`
   and `faces` md5 (decomposed ones differ whenever the rank count differs).
4. Dereference any `$internalField` macros in boundary entries first. With a
   `nonuniform List<scalar>` internal field, OpenFOAM aborts with
   *"compound has already been transferred from token"*. Replace with uniform
   placeholders — every such value is recomputed by the solver or set by a wall
   function on the first step.
5. Vent a short settling leg (100–300 s) so the transplanted state and the target
   wall become mutually consistent, then close the valve (`close_valve.py`: the vent
   patch stays in the mesh, only its BCs change, so isobaric and sealed phases share
   a bit-identical mesh).
6. Keep the settling-leg length fixed across all cases: it sets the offset between
   CFD and experiment clocks (`CFD t = exp t + vent length`).

## The fixed point depends on the wall

Converged vented liquid charge, Seo geometry: U = 0.090 gives +0.572 K;
U = 0.060 gives +0.368 K. **So a parameter sweep over U_ext must regenerate its own
IC per point.** The cross-U transplant (`SL_U060`, IC charged at 0.090, run at
0.060) scored within 0.1 point of the self-consistent one (`SI_U060`) — an
inconsistency that turned out immaterial, but only because both were at the fixed
point of *some* U close to the target; do not rely on it.

## Things that look like IC fixes but are not

- **Prescribing a warm near-interface layer by hand.** A real lever (13 points vs 3
  for the same energy spread uniformly) but a fitted structure that reached 74 %
  against the vented state's 93 %. Sensitivity test only.
- **Charging the bulk liquid past the fixed point.** Moves away from experiment;
  the thermocouples cannot resolve it either way.
- **Using a 1-D model's converged profile.** It cannot produce the plume-built
  near-interface structure, and if it lacks the plume-return drain it appears to
  fit for the wrong reason.
- **Reading an unconverged vented run as a model deficit.** A charging run converts
  less than 100 % of its leak to vapour *by definition*; the Seo campaign lost a
  whole hypothesis ("the drain") to this before the budget was closed.
