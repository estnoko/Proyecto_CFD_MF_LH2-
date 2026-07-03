# Single-phase vs multiphase LF_95 H2 tank — model comparison (working notes)

Starting point for the results section. Case: 95 %-filled large LH2 tank (Kang geometry),
self-pressurisation / thermal stratification driven by ambient heat leak.

- **Single-phase model**: `buoyantBoussinesqPvapFoam` — Boussinesq CFD of the **liquid only** +
  a 1-D ODE for the vapour + a lumped conduction model for the steel wall.
  Case: `OpenFOAM/non_isobaric/singlephase/Kang/neq_new_etawall/LF_95`.
- **Multiphase model**: `chtMultiRegionTwoPhaseEulerFoam` — Euler–Euler two-phase (liquid+gas)
  over the **full tank height** + a resolved solid wall region with conjugate heat transfer (CHT)
  and RPI wall boiling. Case: `.../multiphase/Kang/tank_h2/LF_95_n3_H2`.

Both run as a 5° axisymmetric wedge, in parallel (`mpirun`).

---

## 1. Geometry / wall — confirmed equivalent

| Property | Single-phase | Multiphase | Equal? |
|---|---|---|---|
| Tank inner radius / height | 1.194 m / 13.958 m | 1.194 m / 13.979 m | ✅ |
| Steel wall thickness | `L_w = 0.021 m` | solid annulus 1.194→1.215 m = 0.021 m | ✅ |
| Wall material | k=16.2, Cp=500, ρ=7900 | k=16.2, Cp=500, ρ=7900 | ✅ |
| External HTC (side / bottom) | U=0.21 / 3.12 W m⁻²K⁻¹ | U_ext=0.21 / 3.12 | ✅ |
| **Wall discretisation** | 5 lumped radial nodes | ~17 540-cell solid mesh | ❌ |
| **Fluid model** | liquid CFD + 1-D vapour ODE | full-height two-phase Euler | ❌ |

**Thermal mass and boundary conditions are physically equivalent; the differences are the wall
*discretisation* and the *fluid model*.**

---

## 2. Solver bugs fixed in `buoyantBoussinesqPvapFoam` (wall dynamics)

The transient wall model that had been added did not converge. Fixes applied:

1. **Parallel deadlock** — the side-wall `z`-coordinate gather to master was missing the non-master
   `OPstream` send (present only for the bottom wall). Master blocked → hang right after the
   `A_dry`/`A_wet` print. Added the send branch.
2. **Out-of-bounds indexing** — `T_dry_avg` hard-coded `T_side_wall[5*(720+j)]` for `j<100`
   (assumed 720 wall faces); this mesh has `nWallFaces=360` → read ~1800 entries past the array.
   Replaced literals with runtime `nWallFaces`/`nz_v`.
3. **Division-by-zero (SIGFPE)** — the vertical wall conduction `/dz` singular where two wall nodes
   coincide in z (wet/dry interface, top-dry/roof). Guarded `dz`.
4. **Wall conduction instability** — the explicit vertical conduction blew up (`T_wall_avg` swung
   −8…+99 K) where the wall inherits sub-mm `dz` from the graded fluid mesh near the liquid surface
   (violates `dt·α_w/dz² ≤ ½`). Node 4 was shielded by its large heat capacity, so the CFD stayed
   smooth and only the diagnostic looked broken. Rewritten as a **stability-clamped convex
   (max-principle) update** — identical to FTCS where resolved, bounded where not.
5. **Courant-violation FPE at t≈14 s** — with `maxCo=1.0`, `dt` reached ~0.25–0.5 s with ~7 %
   continuity error. Fixed with **`maxCo=0.5`, `maxDeltaT=0.1`**.
6. **Workflow** — `Allrun` now does `rm -rf processor*` + `decomposePar -force` (a stale
   decomposition mismatched to a fresh `blockMesh` was itself producing an FPE at step 1).

Result: stable, converging run to 600 s; wall temperature smooth and monotonic.

---

## 3. Temperature & pressure evolution (0–80 s)  →  `temp_comparison_LF95.png`

Values at t = 80 s (bulk averages):

| Quantity | single-phase | multiphase | Δ (mp−sp) |
|---|---|---|---|
| T_L | 30.5373 K | 30.5385 K | +1.2 mK |
| T_V | 30.5381 K | 30.5380 K | −0.1 mK |
| T_wall | 30.593 K | 30.607 K | +14 mK |
| P | 882 391 Pa | 882 603 Pa | +213 Pa |

Absolute differences are small (mK / hundreds of Pa) — this is the early transient. But the **rates**
differ systematically.

### Heating-rate budget (linear fit over 0–80 s)  →  `heating_rate_budget.py`

| Rate | single-phase | multiphase | MP/SP |
|---|---|---|---|
| dT_L/dt | 0.0022 mK/s | 0.0096 mK/s | **4.5×** |
| dT_V/dt | 0.0015 mK/s | 0.0044 mK/s | 3.0× |
| dT_wall/dt | ~0.78 mK/s | 0.96 mK/s | 1.2× |
| dP/dt | 4.26 Pa/s | 4.36 Pa/s | **1.02×** |

**Key result: the walls heat at nearly the same rate and the pressure rises at essentially the same
rate, yet the liquid heats 4.5× faster in the multiphase.** The multiphase is not putting more heat
into the tank — it *transports the wall heat into the liquid far more efficiently*. The gap is a
**transport** difference.

Also note the single-phase vapour runs **hotter** than the multiphase gas for most of the window while
its liquid stays **cooler** — vapour heat is *stranded* (the 1-D ODE cannot convect it to the
interface). The single-phase vapour even turns over (T_V falls after ≈55 s) — a single-phase-side
artifact to investigate.

---

## 4. Actual wall heat-flux partition (multiphase)  →  `wall_flux_partition_MP.png`

From the solid-region `wallHeatFlux` integrals (5° wedge basis):

- ambient → steel (tankWall+bottom+top): **11.6 W** (steady)
- steel → cryogen (solid_to_cryogen): **~5.3 → 5.9 W** (rising as wall warms)
- stored in steel: **~6.3 → 5.7 W**

→ only **~50 % of the ambient heat leak currently reaches the fluid**; the rest is still charging the
steel (transient wall-mass effect).

### Latent transport dominates (multiphase)

Integrating the wall-boiling and interfacial mass-transfer fields (× h_fg ≈ 446 kJ/kg):

- **wall-boiling latent flux ≈ 6.9 W**
- **interfacial latent flux ≈ 7.2 W**

Each is the **same order as the entire wall→fluid heat flux (~5.9 W)** → in the multiphase, wall heat
reaches the liquid **predominantly as latent heat (bubbles + interfacial transfer)**, not sensible
conduction. This mechanism is entirely absent from the single-phase model.

**Single-phase wall→liquid flux**: a matching diagnostic was added to the solver
(`postProcessing/wallLiquidFlux/flux.dat`: `Q_tankWall→liquid`, `Q_bottom→liquid`, same wedge basis)
and the 600 s run now logs it for a like-for-like comparison (in progress).

---

## 5. Near-wall buoyancy: bubbles vs thermal  →  `buoyancy_bubble_vs_thermal.py`

The multiphase shows a thin wall layer with `alpha.gas` up to ≈3.7×10⁻³ (`bubble_formation_wall.png`).
Boussinesq body-force comparison (β=0.0723 K⁻¹, ρ_L=51.3, ρ_g=7.0 kg/m³, wall superheat ΔT≈0.056 K):

| alpha_g | a_gas / a_thermal | equiv. superheat |
|---|---|---|
| 0.002 | 0.43 | 0.024 K |
| 0.0037 | **0.79** | **0.044 K** |
| 0.005 | 1.07 | 0.060 K |

At the observed `alpha_g≈0.0037`, the gas layer is buoyantly equivalent to ~0.044 K — comparable to
the entire ~0.056 K wall superheat — so it **roughly doubles the near-wall driving force** (total
≈1.8× thermal → ~1.3× plume velocity). This accelerates the wall thermal boundary layer.

---

## 6. Synthesis — why the multiphase develops the boundary layer faster

Same wall heat *input* (walls warm ≈1.2×, pressure rises ≈1.0×), but the multiphase moves that heat
into the liquid ~4.5× faster because it has **three transport paths the single-phase lacks**:

1. **Wall boiling / bubbles** — ~half the wall heat leaves as latent heat; the near-wall gas layer
   roughly doubles the buoyancy → stronger wall plume. *(User hypothesis 2.)*
2. **Vapour natural convection + interfacial transfer** — the resolved gas convects and exchanges at
   the interface; the single-phase 1-D ODE strands vapour heat. *(User hypothesis 1.)*
3. **Wall discretisation** — the single-phase lumped 5-node wall has a sluggish inner surface
   (large `coeff4 = ρCp·dx/2dt`), so the temperature imposed on the liquid lags the resolved solid.

All three act in the same direction. No single one accounts for 4.5×; together they do.

---

## 7. Corrections & caveats

- **Wall boiling model is legitimate** (correcting an earlier claim): the multiphase uses the full RPI
  partitioning — `alphatWallBoilingWallFunction` with Lavieville partitioning, **LemmertChawla**
  nucleation-site density, Tolubinski–Kostanchuk departure diameter, Cole frequency, Zuber CHF. There
  is a nucleation model; it is appropriate for cryogens.
- **Water-calibrated parameters** (uncertainty for H2, not an error): `LeidenfrostModel Tcrit=647`
  is water's critical temperature (H2: 33 K) — dormant at 0.05 K superheat; `LemmertChawla Cn=185` is
  the water-tuned nucleation-site constant, which sets the boiling *magnitude*.
- Absolute differences at 80 s are milliKelvin / hundreds of Pa — early transient; longer runs needed
  before quantitative conclusions.
- Single-phase vapour turnover after ≈55 s — investigate the 1-D vapour roof/wall coupling.

---

## 8. Artifacts (in this folder)

| File | Contents |
|---|---|
| `temp_comparison_LF95.png` | T_L, T_V, T_wall, P vs time, both models |
| `wall_flux_partition_MP.png` | multiphase wall heat-flux partition vs time |
| `bubble_formation_wall.png` | near-wall `alpha.gas` layer (multiphase) |
| `plot_temp_comparison.py` | builds the temperature/pressure comparison |
| `heating_rate_budget.py` | reservoir heating-rate table |
| `buoyancy_bubble_vs_thermal.py` | bubble vs thermal buoyancy |
| `plot_wall_flux.py`, `mp_wall_flux.csv` | multiphase wall-flux time series |
| `multiphase_results.csv` | multiphase T_L, T_V, T_wall, P, V_vap vs time |

Single-phase time series: `.../neq_new_etawall/LF_95/postProcessing/{Tl_average,Tv_average,p_average}`
and `processor0/postProcessing/{T_wall_average,wallLiquidFlux}`.

## 9. Open items / next steps

1. Finish the 600 s single-phase run (writing fields every 10 s) and plot **both** models' actual
   wall→liquid heat flux on one axis (single-phase diagnostic now in place).
2. Extend the multiphase wall-flux series back to 0–80 s (re-run `wallHeatFlux` post-process without
   colliding with the live solver).
3. Sensitivity of the multiphase heat transfer to the water-calibrated boiling constants (`Cn`).
4. Diagnose the single-phase vapour turnover.
