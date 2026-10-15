---
name: vof-seo
description: The chtMultiRegionCompressibleInterFoam VOF conjugate-heat-transfer solver for cryogenic tank self-pressurisation (Seo LF70 LN2). Use when setting up, running, diagnosing or scoring a VOF tank case - pressure coupling and fvSolution/fvSchemes choices, wall and interface mesh sizing, turbulence model selection for a stratified buoyant interface, initialising from the Cryoevap-Julia steady state, or interpreting dP/dt against Seo. Load this before changing solver settings or meshes, and before reading a dP/dt agreement as success.
user-invocable: true
---

# VOF solver for cryogenic tank self-pressurisation

Companion to the `seo` skill, which covers the wider campaign (Julia model,
Euler-Euler cases, eta_w, fitting). **This one is the VOF solver**: what it is,
the settings that are load-bearing, and what has actually been established.

Root: `OpenFOAM/non_isobaric/multiphase/Seo/final/`
Long-form detail with every measured number: **`VOF_Seo.MD`** in that directory.
Read it when you need the evidence; this file is the working summary.

---

## Purpose

Reproduce Seo & Jeong (2010) LN2 LF70 2.5 W self-pressurisation. The target is
`P(t)`; `dP/dt` is the discriminating quantity.

**Experimental data is 15 points, t = 7.47 -> 2545 s, and the second point is at
t = 193.2 s.** Nothing between 7.5 and 193 s can be validated - comparisons in
that window are solver-vs-solver or CFD-vs-Julia only.

## Solver

`chtMultiRegionCompressibleInterFoam` (custom, `src/`) - VOF + conjugate heat
transfer, two regions (`cryogen`, `solid`), Fourier interfacial phase change
with geometric interfacial area from `cutCellIso`, second order in enthalpy and
momentum. Companion: `chtMultiRegionTwoPhaseEulerCompFoam` (Euler-Euler), ~20x
more expensive per simulated second on an identical mesh and superseded.

`rhoPhi` is already the conservative phase-flux form
`alphaPhi10*(rho1f - rho2f) + phi*rho2f` at every exit path, never
`interpolate(rho)*phi`. **The naive mass/momentum flux inconsistency is not
present - do not re-diagnose it.**

## Settings that are load-bearing

```
// TOP-LEVEL system/fvSolution  -- NOT the region one
PIMPLE { nOuterCorrectors 2; }
```
```
// system/cryogen/fvSolution
PIMPLE { momentumPredictor yes; nCorrectors 4;
         nNonOrthogonalCorrectors 1; turbOnFinalIterOnly yes; }
"p_rgh.*" { solver GAMG; tolerance 1e-11; relTol 0; ... }
```

`nCorrectors 4` is the one setting that works. Measured on a quiescent column
(every driving force off, correct answer exactly zero motion), max|U| at 1 s:
`nCorr 2 / nonOrth 0` 3.82e-3 (grows x16.5) -> `nCorr 4` **2.68e-8**.
Non-orthogonal correction alone looks equally good there (2.65e-8) but **fails
under production load** (0.347 m/s vs a 0.266 m/s buoyancy ceiling). Never
select settings from the quiescent test alone. `nonOrth 1` is kept on mesh
grounds (41.9 deg max non-orthogonality), not because the quiescent test asked.

`relTol 0` with a tight absolute `p_rgh` tolerance is mandatory: a `relTol
0.001` solve lost 47 g/min.

Schemes: `Euler` ddt, `Gauss linear` grad, `limitedLinearV 1` for
`div(rhoPhi,U)`, `limitedLinear 1` for `div(rhoCpPhi,T)`, `vanLeer` for
`div(phi,alpha)`, `corrected` laplacian/snGrad. No upwind anywhere.

## Mesh sizing - both walls AND the interface

Sizing the wall alone is not enough; the interface is where the physics is.

| | requirement | how to check |
|---|---|---|
| wall | y+ < 1 | **wall-face connectivity**, never distinct radii (O-grid azimuthal scatter reads 0.018 mm where the truth is 0.90 mm) |
| interface | >= 10 cells in the liquid momentum layer | `delta ~ sqrt(nu t)`; the **earliest** time binds - at t = 30 s the liquid layer is 2.44 mm, so dz = 0.25 mm |
| contact-line ring | compare **ring integrals** (0–3, 0–20 mm), never peak face flux | a 7.2x wall refinement (`TURB_M0`→`M1`) moves the 0–3 mm ring **0.33 %** and `h_cl` **43 %** (plan 06) |
| solid shell | >= 5 cells across 1.5 mm | campaign rule |
| interface cells | zero fractional alpha after `setFields` | else the two-constant `p_rgh` init is inconsistent by ~8 Pa |

y+ is a **wall** concept and does not size the interface. The vapour-side
momentum layer is 2.5x thicker than the liquid's (nu ratio 6.3), so the same dz
over-resolves it cheaply.

Refinement is **not free**: Courant is local and the fine cells sit where the
plume is fastest. The 2-D wall refinement halved dt (5.26e-3 -> 2.58e-3 s).

**Cheap testing ground: 4655 cells, 2 cores, tracks the fine mesh to 1-2 %.**
Coarsen only the BULK - hold the wall band, interface band and transitions
fixed, and re-solve the transition expansion ratios or you introduce a 4x
cell-size jump. See `uroof/` and `turb/mkmesh.py`.

## Turbulence

Ra_H in the liquid is **2.2e9 - 1.1e10**, above transition, so the wall plume is
genuinely turbulent and a laminar 2-D run cannot give the right wall heat
transfer. But:

- **Stock kOmegaSST is refuted for this flow.** Its k production is shear-only
  (verified in source). In the stably stratified layer below the interface
  nothing opposes it: liquid `alphat` reached **471x molecular (p99 3136x)**,
  far worse than the 15-69x that already swamped the Euler-Euler runs, and
  dP/dt collapsed 4.6x.
- **The failure is at the interface, not the wall.** 88-95 % of the excess sat
  0-15 mm *below* the interface across the full radius; **0 %** in the first mm
  from the wall. The low-Re wall treatment works.
- **The fix is the built-in `buoyancyTurbSource`** (`constant/<region>/fvOptions`,
  needs `selectionMode all`). Devolder et al. (2017), compressible branch:
  `Gb/k = (nut/Prt)(grad(rho).g)/k` applied as an implicit sink. Warm-on-top
  gives destruction - the missing term is a **sink**, not a source.
  Result: `alphat` mean 471x -> **15x**, p99 3136x -> 61x.
- **The `grad(rho)` form is correct for VOF**, deliberately - at a free surface
  it damps the spurious interfacial k. Do not "fix" it to a thermal gradient.
- Seeding is not a lever: a seed 7 orders lower still grew, and with less eddy
  viscosity the flow is *more* energetic (max|U| 0.178 vs 0.076 m/s, 5.7x cost).

kOmegaSST also needs, or it aborts: `0.orig/cryogen/{k,omega,nut,alphat}` with
low-Re wall functions; `wallDist { method meshWave; }` in `fvSchemes`; and div
schemes for the new equations - `"div\(.*,(k|omega)\)"` covers every flux name.
Linear solvers must match `*Final` too: `"(k|omega).*"`.

## Initialising from the Julia steady state

`Cryoevap-Julia` (branch `wallHeat`),
`Tests/wallHeat/export_init_roof.jl U_L U_V U_bot U_roof TAG` writes ullage and
wet/dry wall polynomial fits ready for `setExprFieldsDict`.

**Anchor the ullage fit at Tsat.** A free quadratic returns 77.4945 K at the
interface against an actual 77.6266 K, and with interfacial conductance
~89000 W/m3/K that 0.13 K step drives spurious phase change from step one.
Constrain the constant; fit only the higher terms.

**Uniform T is never at saturation** when phase change is on: Tsat follows the
hydrostatic p, moving 0.096 K over the 1173 Pa head. Initialise T on the
saturation line, `T(z) = B/(ln p(z) - A) - C`.

**Changing `U_ext` does nothing on a short run.** Wall areal heat capacity is
7930*125*1.5 mm = 1487 J/m2K, so tau = C/U = 24781 s = 6.9 h. A 200 s run is
0.8 % of one time constant. To test a U change, re-run the Julia steady state
and initialise from it - do not just change the BC.

## Established findings

1. **Mesh resolution is the biggest single physics lever found** — but **not
   through the contact-line ring**, which is flat to 1 % across the same
   refinement (plan 06 F11). Refining the
   2-D wall from y+ 5-9 to 0.92 raised dP/dt **+40 %** (25-60 s window) with no
   model change, and cut the error at Seo's 193 s point from -1304 to -358 Pa.
2. **Turbulence modelling is not the missing transport.** A correct,
   well-resolved buoyancy-modified SST adds only **+6.6 %** over laminar.
3. **Where heat enters matters far more than how much.** At *fixed* total heat
   (Q_tot held to 0.1 mW), moving 0.034 W - 1.3 % of the budget - from side and
   bottom to the roof raised dP by **+22 %**. A ~17x amplification, and the
   sharpest confirmation that P is slaved to the interface temperature through
   Antoine. Unanchored roof increases amplify only ~2.3x.
4. **The startup overshoot is a missing liquid thermal boundary layer**, not
   stored wall energy. Wall heat converges correctly (2.657 W vs Julia 2.596 W)
   but delivers **29.6 W at t = 0.5 s, 11x too much**: the liquid starts uniform
   at Tsat with no boundary layer, so the first cell 0.0703 mm from a 78.18 K
   wall sees 1134 W/m2 against the developed 13.1 W/m2 - **86x**. It decays over
   `delta^2/alpha` ~ 42 s and is within 10 % of steady by **t = 65 s**, having
   delivered ~159 J of excess. **Score chords from t >= 65 s.**
5. Mass conservation: 5.15 % drift -> 0.0016 %. Interface compression (`cAlpha`)
   and surface tension are both exonerated - bit-identical and 9.3e-10
   respectively on a flat quiescent interface.

## Scoring - three rules that decide every comparison

1. **Seo's dP/dt is not constant** - it decays 38.4 -> 21.4 -> 15.7 -> 12.6 Pa/s.
   Compare on MATCHED windows or the answer is wrong by ~3x.
2. **A good P at 193 s is usually cancellation**, not success: a startup
   overshoot plus a rise ~3x too slow. Always report the overshoot and the
   sustained rate separately.
3. **A run still advancing in time is not healthy.** Judge on the last printed
   physical state (`Min/max T`, `alpha` bounds, nan/1e+300).

## Operational

- QOS cap **128 cores**. `--mem-per-cpu=512` (measured 134-250 MB/core; 2048 was
  8-15x over). CPU efficiency is 92-99 %.
- `set +u` before sourcing the OpenFOAM bashrc.
- Long jobs are sometimes killed by an administrative sweep (~5 h), but it is
  **not** a reproducible cap - a 2-D case ran 13 h untouched. Make runs
  restartable (`startFrom latestTime`); if chaining with `--dependency=afterany`,
  **cancel the remaining links once a case reaches endTime** or they fill the
  queue with identically-named jobs.
- **Never `pkill -f <solver path>`** in a harness - it killed a 64-rank
  production run sharing a node. Use `setsid` and kill by process group.
- Function objects can be added to a RUNNING case via `runTimeModifiable`.
  Validate on one case first.

## Traps that have each cost a submission

- `nOuterCorrectors` is read from the **top-level** `system/fvSolution`; the
  region value is silently ignored. Verify from the log: count
  `Solving for fluid region` per `Time =`.
- `re.S` with a trailing `.*$` eats the rest of an OpenFOAM dictionary (it
  destroyed `saturationModel` in 8 cases). Anchor per line.
- `fvOptions` entries need `selectionMode` - it is inherited and mandatory.
- **The vent is a 5-face nozzle on the axis and it BACKFLOWS** (63 % recirculation
  measured). `top`'s `inletValue` is the temperature injected on backflow, so it must
  be the roof ullage (~85 K), not Tsat. `ISO_LONG` used 77.62 K and ran a 0.162 W
  (4.1 % of Q_tot) cold jet down the axis for its whole life, inflating its boil-off
  ~7 %; its ullage temperatures are unusable. `build_sa.py` fixes it, `build.py` now
  asserts. Check the roof T at the first write of any vented case (plan 06 F29).
- **`codedMixed` `name` is a compilation key.** Side and bottom blocks in `0.orig/solid/T`
  both said `tank_Wall`, so they shared one compiled `U_ext` and **U_bot was silently
  U_side in every case** (found when `SB_bot0`'s bottom ran at 15.8 W/m² with U_ext = 0;
  10 core-h lost). Roof was `tank_Wall_roof`, so roof results stand. Three blocks,
  three distinct names; `build.py::set_U` now refuses otherwise. Verify per-patch
  flux at the first write of any redistribution case (`fit/eta_direct.patch_flux`).
- `volFieldValue` + `volIntegrate` silently ignores `weightField`.
- `fieldMinMax`: `mag(U)` contributes a parenthesis group, so `location(max)` is
  the **third** `(...)` match.
- Restart output goes to `<name>_<startTime>.dat`; glob `<name>*.dat`.
- `heatPartition` hardcodes `wedgeFrac 1/73.205` - 18.3x wrong on 3-D quarter cases,
  but **correct for every current 2-D mesh** (measured half-angle 2.4588376°).
  Do not "fix" it to 1/74.345 for 2-D.
- `method scotch` is a dummy stub in this build; use `hierarchical`.
