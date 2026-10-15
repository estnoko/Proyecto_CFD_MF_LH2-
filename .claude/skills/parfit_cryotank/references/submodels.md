# Submodels and case configuration

Full equations, ready for a paper: `Seo/final/paper/methodology.tex`.
This file is what you need to *build* a case. For a cryogen other than LN2 read
`cryogens.md` first.

## Interfacial phase change

    htc  = Cint * 2 * kappaEff * a_i^2          [W/m3/K]
    mDot = htc * (T - Tsat(p)) / h_fg           [kg/m3/s]
    TSource = htc*(Tsat - T)                    (implicit in T; h_fg cancels)

This is the **Modified Energy Jump** closure `mDot'' = h_i (T-Tsat)/h_fg` with
`h_i = 2*kappaEff*a_i` computed from the mesh, not prescribed. It is **not** a
Lee model (`beta*alpha*rho*(T-Tsat)/Tsat`, arbitrary `beta`).

**Leave `Cint = 1`.** It is a discretisation coefficient, not a physical one:

- `htc*V` is only ~1.5x the face conductance it competes with, so at `Cint = 1`
  the closure holds ~39 % of the local resistance and sits at **61 %** of the
  Dirichlet limit. Fraction reached: 1 -> 0.61, 3 -> 0.82, 10 -> 0.94, inf -> 1.00.
  **The whole knob is bounded by x1.65.**
- Measured effect of `Cint x10` at a bit-identical IC: evaporation +7.4 %,
  sustained `dP/dt` +3.7 %, window-1 score 93 -> 94 %, temperature field
  unchanged to <= 0.03 K. The pressure gain was a one-off 372 Pa flash of stored
  interfacial superheat, not a rate change.
- The cut cells are **not** pinned to Tsat: the evaporating ones carried
  +0.05...+0.43 K.
- On the Schrage scale `Cint = 1` is equivalent to sigma_a ~ 1.8e-4, inside the
  published insensitivity plateau. Transport to the interface is rate-controlling.

So if a case under-pressurises, `Cint` is the wrong knob. Go to
`initialisation.md`.

**Do not** compute `a_i` from `|grad alpha|` or from a dispersed-sphere
`6*alpha/d`; use a geometric iso-surface reconstruction. On a 0.15 mm interface
band the geometric value is ~6.7e3 1/m where `6*alpha/d` gives ~2e4 1/m.

**Mass sources must be redistributed** (Hardt & Wondra): the cut-cell layer holds
essentially one phase, so an unspread liquid sink asks the limiter to remove
liquid from a cell that has none, and the clipped mass is created from nothing.
Spread the **mass** sources onto each phase's own side and rescale so each
side's integral equals the original total; leave the **energy** sink on the
interface. Check `INT(mDot1) + INT(mDot2) = 0` in the log.

**Saturation:** an Antoine fit is sufficient and is what keeps the interface
cell exactly saturated at the initial pressure. Do not mix an Antoine fit with
CoolProp calls elsewhere in the same case — in the Seo setup that introduced a
0.38 K inconsistency (worth ~1 point of P_err, measured with `SA_U060n`).

`maxPhaseChangeCo 0.2` caps the fraction of a cell's donor-phase mass transferred
per step; inactive in converged operation.

## Energy equation — the form is load-bearing

Solve the mixture temperature in the **bounded non-conservative** form, i.e.
include the `-Sp(ddt(rhoCp) + div(rhoCpPhi), T)` term. Volumetric heat capacity
jumps ~320:1 across an LN2 interface (43:1 for LH2 — still far from 1); the
purely conservative form `ddt(rhoCp*T)` multiplies `T` by `rhoCp^{n-1}/rhoCp^n`
in any cell whose phase content changes, which at that ratio diverges within a
few hundred steps.

Integral energy conservation is preserved — verify it each step:
`d/dt INT(rho h) = Q_wall + INT(pressure work)`.

## Pressure equation

Retain the **liquid thermal dilatation** term unconditionally. There is no
"incompressible liquid" shortcut: an incompressible flag on the liquid is what
lost 0.16 g/min in the predecessor Euler-Euler solver.

**Solve `p_rgh` to a tight ABSOLUTE tolerance with `relTol 0` on every
corrector.** The resolved dilatation is ~2e-5 1/s, orders of magnitude below the
scale the pressure solve removes, and any residual enters the phase-fraction
source as `alpha1*r` — measured at 47 g/min of spurious liquid mass loss with a
`relTol 0.001` solve. This cannot be fixed in the source term (the alpha source
limiter discards the correction in exactly the cells that needed it).

## Before choosing a liquid model: the stratification number

A bulk or diffusive liquid model assumes the column follows the interface. Test
that against the energy the experiment actually delivers, **before** fitting
anything:

    S = m_L c_p,L [T_sat(P_end) - T_sat(P_0)] / (Q_ext t_end)

the fraction of the total heat ingress that would be consumed just heating the
whole liquid column to the final saturation temperature.

| campaign | rise | dT_sat | S | verdict |
|---|---|---|---|---|
| Seo LF70 | 1.00 -> 1.34 bar | 2.9 K | **~0.09** | a bulk liquid model is defensible |
| Kang LF50 | 1.00 -> 10.0 bar | 26.5 K | **1.64** | arithmetically impossible |

At S > 1 the experiment *cannot* have a well-mixed liquid: following saturation
would take more energy than was supplied. Only a near-interface layer tracks it
and the bulk is left subcooled. Any 1-D model without an advective
near-interface delivery term will then under-pressurise at every parameter
value, and the scans say so by **saturating**: in the Kang case four decades of
effective liquid conductivity bought 89 kPa of a 904 kPa deficit, and the last
decade bought 3 kPa.

**A scalar effective conductivity cannot substitute.** Diffusion spreads heat;
the buoyant plume up the wet wall is advective and one-directional and
concentrates it under the interface. Raising an effective conductivity makes the
column *more* uniform — the wrong direction.

Note the regime, not the tank: the SAME tank is well mixed while venting (T_sat
pinned, the plume turns the column over; the Kang CFD vented leg is flat to
0.02 K over 367 of 407 mm) and stratifies once sealed. S is a statement about
the sealed leg.

### Where a 1-D liquid model puts the wall heat

A 1-D column conducts only, so the deposition rule *is* the convection model.
Cryoevap's `Tank.wet_heat_mode`:

| mode | rule | Kang LF50 P_end at 6652 s (exp 1004 kPa) |
|---|---|---|
| `bulk` (default, published) | shell + disc heat uniform over V_L, floor zero-gradient | 338 kPa |
| `bottom` | disc face + corner heat uniform, side heat local | 407 kPa |
| `local` | shell heat at its height, disc face uniform | 428 kPa |
| `local`, before the trap-20 fix | — | 258 kPa, inverted column |

The ordering is the energy ceiling in action: the more heat reaches the bulk the
less is left for the interface, and P follows the interface. None of the three
reaches the record because none puts the heat into a thin top layer; that is
what the stratification number above says Kang needs, and it is the next term
to add (advective, derived from the CFD plume, not fitted).

## Properties — two validated families, never mixed within a comparison

| | low-pressure LN2 (Seo, 1.0-1.35 bar) | high-pressure LN2 (Kang, 1-15 bar) |
|---|---|---|
| liquid EoS / thermo | `icoPolynomial` rho = 1161.58 - 4.595 T; `hConst` c_p 2040.96 | polynomial refits vs CoolProp: rho 0.13 %, c_p 0.04 %, mu 0.06 %, kappa 0.014 % |
| vapour EoS | `perfectGas` (Z 0.957 at 1 bar) | **`PengRobinsonGas`** (Tc 126.192 K, Pc 3.3958 MPa, Vc 0.089414, omega 0.0372); perfect gas is 21 % low on rho_v at 10 bar |
| vapour thermo / transport | `hConst` 1123.12; mu, kappa from Pr 0.8509 | `hPolynomial` (ideal-gas c_p 1038.9 + PR departure); `polynomial` mu(T), kappa(T) — max 6.4 % / 14.2 %, the pressure dependence a T-only fit cannot carry |
| latent heat | `Href` offset at common `Tref`; h_fg from the two packages at the local state | same; solver-printed h_fg 199 328.76 vs CoolProp 199 319.7 J/kg at 1 bar (0.005 %) — **always check this line at step 1** |
| saturation | Antoine (Edejer & Thodos 1967) A 20.11584389, B -609.381447, C -6.788; T_sat(1 bar) 77.6223 K, 0.38 K high vs CoolProp | refit A 20.31057720, B -658.31337153, C -2.40443181; max \|dT\| 0.027 K over 1-11 bar |
| `dpdt` | liquid **no**, vapour **yes** | same |
| solid | `rhoConst` 7930, `hConst` 125, `constIso` kappa 7 (thin SUS shell, 80 K) | kappa 16.2 (thick SUS304); for 20 K fluids see `cryogens.md` |
| tooling | `build.py`, `build_sa.py`, `build_lf.py` | `fit/fit_properties.py` -> `fit/install_properties.py`, `build_kang.py` |

Keep every case of one validation set on one family: the Seo LF70 result was
established on the low-pressure family, and the refit saturation line changes its
score by <= 1 point (`SA_U060n`), so comparability wins.

The liquid must be pressure-independent but thermally expansive — that is what
supplies the dilatation. Compression work is then consistently disabled for the
liquid (`h = h(T)` at `psi = 0`) and enabled for the vapour, where it is the
`V dp/dt` of a sealed ullage.

## Wall and boundary conditions

- Solid region: enthalpy conduction, coupled to the fluid by a conservative
  mixed temperature condition with the fluid-side conductivity taken as the
  mixture `kappaEff` — the same quantity that is the coefficient of the
  Laplacian in the fluid temperature equation.
- Outer surface: Robin condition `-k_s dT/dn = U_ext (T_amb - T_s)`, implemented
  as a mixed BC with
  `valueFraction = 1/(1 + k_s/(U_ext*Delta))`, which places the half-cell
  conduction and the external film in series. `U_ext` per boundary from the
  paper's own decomposition when it gives one (Kang: side/base from FEA, roof
  adiabatic — reproduced to 98.9 % with nothing fitted), otherwise uniform and
  anchored to `Q_tot`.
- **Give the side, base and roof blocks distinct BC names.** Two coded blocks
  sharing a name compile to one library and silently share `U_ext` — this made
  the base run at the side's coefficient in an entire campaign. Assert three
  distinct names at build time.
- Vent during the isobaric leg (patch `top`): `p_rgh` **`prghPressure`** at the
  vent pressure, `U` **`pressureInletOutletVelocity`**, `T` **`zeroGradient`**.
  An `inletOutlet` T with `inletValue = Tsat` injects a cold jet on backflow (a
  5-face axis nozzle backflowed 20.7 mg/s in, 32.9 out, worth 0.162 W = 4.1 % of
  Q_tot and rendering the ullage temperatures unusable). Sealing = switching
  these three to wall conditions on the same mesh (`close_valve.py`).
- **Solid heat capacity during the vented leg** may be divided by 10 to speed the
  wall's approach to its (rho*c_p-independent) steady state; restore before
  sealing. Raise `maxDi` accordingly (implicit solid equation; the number is an
  accuracy monitor, not a stability limit).

## Mesh and turbulence

- 2-D axisymmetric wedge is adequate: 3-D LES banks the same heat as 2-D
  (91.5 vs 91.8 % at 100 s) and gives a pressure rate inside the 2-D spread.
- **Wedge factor.** The generator writes the wedge cross-section as an offset at
  the radius; scale it with the radius so every tank gets the same 4.918 deg wedge
  and factor 73.205, or recompute the factor from the actual mesh. A fixed
  offset gave 50.20 for a smaller tank — 46 % on every full-tank quantity.
- Resolve the wall layer (`y+ <~ 1`) with a low-Re two-equation model plus a
  buoyancy source in `k`. Wall functions are not an option: the required
  first-cell size would be comparable to the whole plume.
- Bulk energy converges quickly with wall refinement; **evaporation does not**
  (~10-13 % for a 7.2x refinement) because a handful of contact-line cut cells
  carry most of the gross transfer, and the `a_i^2` weighting means a cell with
  half the area density gets a quarter the conductance. Report the two
  separately. Corollary: a coarse-wall mesh is fine for the *vented* leg (bulk
  fixed point within ~2 %), not for scoring.
- `htc` is built from `kappaEff`, so the phase-change coefficient is
  turbulence-model dependent in principle; measured `Cp*alphat ~ 0` at the
  interface so far. Re-check on any case where a plume reaches the interface.

## Time-step control

`adjustTimeStep yes; maxCo 0.5; maxAlphaCo 0.5; maxDi 100; maxDeltaT 0.02`, stock
`setMultiRegionDeltaT`: reduction immediate, growth <= 1.2x/step. Measured: bulk
Co is the binding limit (interface Co 0.09-0.38, solid Di <= 14); dt 2.5 ms on the
Seo mesh when Courant-bound, but **intermittent collapses to 0.03-0.3 ms** cost
1.3-2x throughput in several cases — check the dt percentiles in the log before
assuming a case is Courant-bound (`traps.md` #16).

Throughput on 4 ranks: Seo mesh (6505 + 919 cells) 32-49 sim-s per wall-h
(0.08-0.13 core-h per simulated second); Kang mesh (~9100 + 1100) 19-46.

## Negative results: ullage penetration source and diffusive TSL (Kang, 2026-09-23)

Two closures that were tried for Kang and **do not work** (KANG_FITTING_LOG it. 6):

- **Penetration heat as a gas source at the roof cell** (`U_pen·(T_air − T_V,top)`) of a
  conduction-only 1-D ullage: the cell reaches T_air in minutes and the source collapses to
  < 1 W; the heat cannot get down. Route penetration heat through the metal, or add a
  wall-bounded convective gas term; what the 1-D ullage actually lacks is a gas → shell sink.
- **Thermal-stratification layer with one diffusive `k_L_eff_mult`** (`wet_heat_mode = tsl`,
  δ_TSL prescribed): core temperature, stratification degree β and layer thickness are each
  best at a different kmult (1e4, 1e2, 1). TSL → core exchange needs an advective (plume)
  term, not a bigger diffusivity.
