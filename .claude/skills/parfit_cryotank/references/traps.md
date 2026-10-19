# Traps

Each of these produced plausible numbers. That is what makes them expensive.

## 1. Two coded boundary blocks sharing a name

Two `codedMixed` blocks with the same `name` compile to **one** library and share
their constants. The tank base therefore ran at the side wall's `U_ext` in every
case for the whole early campaign. **Guard:** assert three distinct names
(side/base/roof) at build time, and re-check after any branch that splits them —
the collision can persist in an already-written time directory even after the
builder is fixed.

## 2. Cold jet through the vent

An outlet `T` as `inletOutlet` with `inletValue = Tsat` injects cold gas on
backflow. Measured: 0.162 W (4.1 % of `Q_tot`), boil-off inflated ~7 %, ullage
temperatures unusable. **Guard:** `zeroGradient`, or assert
`inletValue > 80 K` (i.e. the roof ullage value, not the saturation value).

## 3. A silently-failed initial-condition step

The worst failure mode in this class of work: a perturbation utility fails, the
job script has no `set -e` and no exit-code check, the solver runs on the
unmodified field, and you get a **perfect duplicate of the parent case** with
entirely plausible output. Cost: ~74 core-h and one wrong conclusion about a
hypothesis that had never actually been tested.

**Guard, always:**

```bash
<perturb> || { echo 'FATAL: IC step failed'; exit 1; }
NEW=$(md5sum processor0/<t>/<region>/T | cut -d' ' -f1)
[ "$NEW" = "<parent md5>" ] && { echo 'FATAL: T unchanged'; exit 1; }
```

Verify distinctness from the parent *and* between sibling cases.

## 4. `setExprFields` under MPI

Two separate failure modes, and the first masks the second:

- A dict that `#include`s a file containing `#calc` entries makes every rank
  `wmake` the same `#codeStream` library concurrently → MPI_ABORT. Strip the
  include (or resolve the constants to literals) and assert no `#calc` survives.
- An expression that **reads the field it writes** (`T` on the right while
  `field T`) aborts with *"Attempted non-const reference to const object:
  tmp<GeometricField<...>>"*.

**Robust alternative:** write cell centres once
(`postProcess -func writeCellCentres`) and apply the perturbation to the
decomposed fields in Python, asserting the achieved peak matches the request. No
MPI, no compilation, verifiable before submitting.

## 5. `$internalField` in a boundary entry after a field transplant

With a `nonuniform List<scalar>` internal field, expanding `$internalField` in a
boundary value aborts the read: *"compound has already been transferred from
token"*. Replace with uniform placeholders before decomposing.

## 6. Decomposed vs undecomposed mesh md5

Comparing `processor*/constant/<region>/polyMesh/points` between two cases will
show a spurious mismatch whenever the rank counts differ. For transplant
validity, compare the **undecomposed** mesh.

## 7. Unmatched scoring windows and anchored curves

See `validation.md`. Both produced wrong published-looking numbers in this
campaign — a 2.4× rate error and a 7.2 %→12.2 % inflation respectively.

## 8. Judging an unconverged vented run

A vented run that is still charging converts less than 100 % of its heat leak to
vapour **by definition**. Reading that as a model deficiency is a category
error; it cost this campaign a whole hypothesis ("the drain"). Close the full
energy budget (`initialisation.md`) before interpreting a conversion fraction.

## 9. Job wall-clock ceilings

Vented charging legs are long. Check `endTime` against measured throughput and
the queue's wall limit *before* submitting — two runs in this campaign timed out
mid-charge, and one was assumed to have a different `endTime` than it did.
`runTimeModifiable yes` lets you lower `endTime` on a running job to end it
cleanly rather than losing it to a timeout.

## 10. The log's "latent sink" is gross, not net

The phase-change banner prints the latent power of the *evaporating* cut cells;
the condensing ones (39 of 59 in the Seo interface band) are not subtracted. It
overstates the boil-off balance by 25–40 %. Use −dm_L/dt from the liquid mass
inventory, over ≥ 300 s, and close the whole budget.

## 11. Predicting the fixed point by fitting the wrong thing

Two methods look reasonable and both fail:

- **A single exponential in dT(t).** With the wall and ullage charging on their own
  timescales the asymptote is passed and exceeded (`ISO_LF50`: fitted 0.121 K,
  measured 0.144 K and still rising).
- **Regressing dH_L/dt on dT and taking the zero crossing.** That slope is
  G − dQ_L/dΔT, contaminated by a wall whose delivery to the liquid *grows* as it
  finishes; across four Seo cases it scattered over 94–540 W/m²K against a true
  212–237, and it is worst near convergence where the signal has gone into the noise.

Use the identity instead: **ΔT_ss = ΔT/(latent/Q_ext)**, three directly measured
numbers (`initialisation.md`).

## 12. "Bracketing converged fast"

A start within 0.01 K of the fixed point looks like fast convergence; the
relaxation time is unchanged. A start 4× low (`KANG_LF50b`, +2.2 K against a
measured 8.8–9.1 K) is still charging at +8 W after 900 s. Get the fixed point from
the run itself before choosing a start — ΔT_ss = ΔT/(latent/Q_ext) — and jump. Do
**not** transplant another tank's h_int to predict it: Seo's is 212–237 W/m²K and
Kang's 174–179, a 20 % gap worth 1.6 K at Kang's heat load.

## 13. Starting a new fill level or heat load isothermal

The Seo LF30/50 and LF70-at-1.7 W legs were started at uniform T_sat although the
Seo-anchored ullage + wall export existed and every test has t = 0 vapour
thermocouples. At LF30 the wall was still absorbing 19 % of Q_ext after 2400 s.
Always start ullage and wall from the experiment.

## 14. Geometry constants hard-coded from the first tank

- The mesh generator wrote the wedge cross-section as a **fixed length** at the
  radius, not a fixed angle; every full-tank quantity for a smaller tank would
  have come out 46 % high. Scale the offset with the radius (so the wedge factor
  is invariant) or recompute the factor from the actual mesh.
- The axial `profile` sampling line kept the first tank's coordinates and
  covered only the bottom 26 % of the taller tank — all liquid — returning `nan`
  for the vapour. Retarget every diagnostic when the geometry changes.
- `tankDimensions` is `#include`d by several dicts; a fill-level builder that
  rewrites only the fill leaves radius/height/thickness at the first tank's.

## 15. Nominal Q_ext in the balance

Use the wall-flux function object, not the nominal heat load: the warming wall
lowers U·ΔT by 1–3 % (Kang 20.9 vs 21.38 W), and at 5 % gates that matters.

## 16. Time-step collapses

The stock multi-region `setDeltaT` cuts dt immediately by the full ratio of a
Courant spike but regrows it by at most 1.2×/step, so one spike costs ~13 steps to
recover a 10× cut. Measured cost: dt mean/p95 of 0.52–0.80 in three of five running cases
(1.3–2× throughput). Check `grep '^deltaT' log | sort -g` percentiles before
assuming a case is Courant-bound; see plan 09 §4 for the diagnostic and fixes.

## 17. Trusting a data file's column name over its values

`LF10_0.8W_P.csv` names its column `Pressure_Pa` and holds **kPa**. Read as
written it gives a 20 Pa rise in an hour and a window-1 rate of 0.01 Pa/s
against 12-38 for the other five tests. Check the magnitude of every digitised
column against a sibling file before using it; `seo_exp.py` prints all six tests
side by side for exactly this reason.

Same family: the `_Tz` files carry z in metres in one naming convention and
millimetres in the other, in the same directory. Detect (`max z > 1` -> mm),
never assume.

## 18. Applying the fixed-point identity to a sealed run

`dT_ss = dT/(latent/Q_ext)` is a statement about the **vented** problem: it
assumes the fixed point is the one where all of Q_ext leaves as latent heat. On
a sealed run the latent fraction is 7-17 % because the heat is going into
pressurising the ullage, and the identity returns a liquid fixed point of
**+12 K** — a number with no physical referent that will also silently rescale
any plot it is drawn on. Gate it on the vent boundary condition (`prghPressure`
vented vs `fixedFluxPressure` sealed), not on the analyst remembering.

## 19. Scanning a parameter that is not wired in

A `strat_depth` scan over 0.000–0.200 m in the Julia model returned
**bit-identical** J_P, P_end, Q_wet, eta and rms T_V at every point. The field
still exists on the tank struct, but it is inert whenever the wall model is on:
the 2-D wall already returns `q_wet(z)`, and the liquid equation deliberately
consumes that height distribution rather than re-depositing an integrated total
with an assumed shape. Read as a flat response, the scan says "stratification
does not matter" — a wrong conclusion, expensively obtained.

**Guard:** assert that the first two points of any scan differ. Bit-identical is
the signature; a real parameter with a weak effect still moves the last digits.
`fit_kang.jl::assert_live` does this and warns.

The same trap sits behind a vestigial field in any long-lived model: the struct
keeps the name after the physics has moved. Grep for the field's *uses*, not its
declaration, before you scan it.

## 20. Molar density where mass density is meant

The Julia mixture stores density in **mol/m³** and `MW` in **g/mol**. The
hydrostatic superheat reference in `liquid_1D.jl` multiplied the two and called
the result kg/m³: 808 000 instead of 807. The saturation shift at the floor of a
0.4 m column came out as 270 K instead of 0.27 K, so the non-equilibrium
relaxation `S_b` could never fire below the top node and every watt the wall put
into the column stayed where it landed. Symptom on Kang LF50: floor 97.8 K
against an 86.3 K interface, 11.5 K of "superheat" that never boiled, pressure
at 26 % of the record. Nothing crashed and every scan ran; the number was simply
a thousand times off in a term nobody printed.

**Guard:** whenever a derived physical quantity is formed from package internals,
print it once next to a textbook value (`Tests/wallHeat/units_check.jl` does
this for rho, cp, k, dT_sat/dP and the hydrostatic head). A 1000× error in a
reference temperature is invisible in J_P and obvious in one printed line.

## 21. Local deposition of wall heat in a conduction-only column

A 1-D liquid column transports heat by conduction alone (k ≈ 0.14 W/m/K). Heat
deposited at the height the wall delivers it cannot move: 13 W spread along a
0.4 m column would need a 1400 K gradient to conduct to the interface. In the
real tank the wall boundary layer carries it. With a conjugate wall the problem
is worse at the floor: at the correlation h_L = 23.86 W/m²K the bottom disc face
can pass 0.32 W/K, so to shed Kang's 8–10 W the disc runs 13–20 K hot and 60 %
of its heat conducts through the shell corner and enters the liquid through the
lowest shell cells — a local source at z ≈ 0 that the column cannot get rid of.
The audit is `Tests/wallHeat/audit_bottom.jl`; on Kang LF50 it read 21 % of the
disc heat through the face (uniform), 60 % through the corner (local).

**Guard:** before fitting a transport parameter in a 1-D column, decide where the
model puts the heat (`Tank.wet_heat_mode`: `bulk` = published, uniform over V_L;
`bottom`; `local`) and check the liquid superheat against the hydrostatic
allowance at several times. A floor more than ~0.3 K above T_sat(P) in a 0.4 m
LN2 column is not physics, it is a switched-off relaxation term (trap 20).

## 22. Profile columns whose time labels do not match the run

Kang's `LF_30_Tvz.csv` is headed `T_20 … T_87`, copied from the LF80 file, but
the LF30 run lasted 140 min. Read at face value the liquid core sits 3 K
**above** saturation at "87 min" — impossible. Kang's figures 19–21 sample LF30 at
30/60/90/120/140 min, and at those times the core is 4–5 K subcooled, as it
should be. `kang_TV` had been scoring LF30 against the wrong times.

**Guard:** for every profile time, check the liquid core against T_sat(P(t)).
A core above saturation is a mislabelled column, an offset sensor, or a wrong
pressure file — never physics. (Companion to trap 17: trust the values, then
the header.)

## 23. Boil-off calorimetry as the sealed-run heat input

Boil-off calorimetry measures `ṁ h_fg`. Heat that reaches the ullage while the
tank is vented leaves as **sensible** heat of the vent gas and is invisible to
it: Kang's ullage read 133 K at the top *before sealing*, which at the LF50 vent
rate is ≈ 6 W uncounted. Kang's FEA split (table 4) also has a roof term of
1e-14 W — no penetrations — and treats the liquid as a 77 K solid, so it is an
initial-state estimate. Integrating Kang's own T(z,t) (`fit/kang_budget.py`)
gives an implied ingress of 27 / 34 / 41 W at LF30/50/80 against 16 / 21 / 29 W
quoted: 1.4–1.7× at every fill level, and the liquid alone exceeds the quoted
total at LF50.

**Heat stored in the solid is not measured either.** The calorimetric Q counts only what
leaves as vapour. Kang's 5.1 mm SUS shell (14.9 kg, ~3.0 kJ/K, c_p rising 205 → 300 J/kg K
from 77 to 110 K), its flanges and supports keep absorbing heat as they warm through a run,
and none of that is in the boil-off. In the sealed record that stored heat is real: it must be
delivered to raise P, evaporate liquid and warm T. Kang's shell alone stores 50–67 kJ, 22–30 %
of the ingress. So **a Kang-type reported Q is always an underestimate** relative to the P
build-up, the evaporation rate and T. Read it as a lower bound, never as the model's Q.
(Seo's thin 1.5 mm shell stores ~8 %, inside the budget's uncertainty, which is why Seo's
quoted heats survive step 0 and Kang's do not.)

**Guard:** before fitting anything to a self-pressurisation record, integrate the
measured temperature field into an energy budget and compare it with the quoted
heat input. If they disagree by more than the property uncertainty, the heat
input is a fitted quantity, and a model that reproduces P on the quoted watts is
reproducing it with the wrong energy (Kang: the lumped model does, at 60 % of
the true heat).

## 24. An absolute solver tolerance just below the mesh's round-off floor

`ISO_LF10_ac` ran 30 h for 121 simulated seconds — 2.5 s per step against 0.13 on its
sisters — with a healthy time step (`dt` mean 1.0 in the daily table). Every `p_rgh` GAMG
solve hit `maxIter 200`: the residual fell eight orders to 1.8e-11 and could not reach the
absolute `tolerance 1e-11` (`relTol 0`) on that mesh, so 185 of every 200 iterations were
wasted, 16 solves per step. Nothing physical was wrong and the solution is fine; the case
was simply burning 50× the campaign's core-hours per simulated second and would never have
reached its `endTime` inside the wall-clock limit.

**Guard:** the daily triage must show wall-clock throughput (simulated s per day from the
log's `ExecutionTime`), not only `dt`. When a case is slow with a normal `dt`, grep the
iteration counts: a solver pinned at `maxIter` is the signature. Fix is a tolerance one
decade above the floor (`ISO_LF10_ac`: `tolerance 1e-10`, `relTol 0`, applied 2026-09-23);
`runTimeModifiable` applies it live. **Not `relTol 1e-3`** in this solver family: the
`fvSolution` note measures −47 g/min of liquid mass lost with `relTol 1e-3` on a sealed tank
against < 4e-5 g/min at `relTol 0, 1e-11` — the p_rgh residual feeds the alpha source.
`fit/daily.py` now has the `s/day` column (84 s/day for this case against ~1100 elsewhere).

## 25. Clipping the liquid to T_sat(P) in an energy budget

A budget written with a "liquid above T_sat → read at saturation" guard dropped
0.37 K × 3.9 kg from U(0) of every Seo test and nothing afterwards. The campaign's
Antoine T_sat (77.62 K at 100 kPa, which the per-test thermocouple offset targets)
is 0.37 K above CoolProp's (77.25 K); at t = 0 the whole column looks superheated,
once P rises it is subcooled. Result: a first 20-min interval at 2–3× the quoted
heat in all six tests — and on `SI_U060`, whose exact inventory says 2.44 W, the
same code said 7.5 W. **Guard:** evaluate liquid properties at the liquid's own T
(on the saturated-liquid line); never mix two saturation curves in one budget; and
run any T(z)-based budget on a CFD case with a known inventory before believing it
on the experiment (`fit/seo_budget.py` recovers SI_U060 to +6–9 %).

## 26. A slow run whose CPU time is not advancing

`SL_U060` on mn001 (2026-09-21) made 21 simulated seconds in its first 12 h:
`ExecutionTime` advanced ~750 s per 7200 s of `ClockTime` — the ranks had ~10 % of a
core — then ran at 97 % and 1150 s/day until an admin cancel. The job-average
(10 s/h) went into plan 11 as "sealed runs cost 0.77 core-h/s", 9× the true rate;
sealed and vented legs run at the same ~1100 s/day on the 4-rank Seo mesh.
**Guard:** quote throughput over a window, with CPU/wall beside it; `daily.py`
marks `s/day` with `*` when CPU/wall < 0.8. Starvation is the node's, not the case's:
do not change solver settings for it.

## 27. A temperature-dependent solid c_p with a Robin external BC on T

P1 gave the wall NIST c_p(T) through `hPolynomial`, keeping the codedMixed Robin BC on T
(`U_ext`, `T_air` 298 K). OpenFOAM applies a T mixed BC to a solid solved in enthalpy through
`mixedEnergy`, so the wall takes q = U [h(T_air) − h(T_w)] / c_p(T_w). That equals
U (T_air − T_w) only for constant c_p. With c_p(T) it is scaled by the mean c_p over
[T_w, 298 K] / c_p(T_w) — about 2 here, worse because the 70–140 K cubic was extrapolated to
298 K. **Measured: Q_ext 5.41 W at U 0.060, against 2.665 W with constant c_p;** the fluid
budget closed at 101 %, so the heat really entered.
**Guard:** use constant solid properties at the mean wall temperature with an external Robin
BC (P1R: 304 SS at 80 K, c_p 215.4, k 8.106), or an `externalWallHeatFluxTemperature` BC that
evaluates the flux from T. Always read Q_ext from `wallFluxes` in the first seconds after any
solid-thermo change — it showed the doubling within 8 s.

## 28. An endTime that is not a write time is never written

With `writeControl runTime`, OpenFOAM writes only on multiples of `writeInterval`. A leg
ending at 930 s or 1450 s with writeInterval 100 is never saved, and `close_valve.py` (which
acts on the latest WRITTEN time) then seals the state 30–50 s earlier. The PR smoke pair was
sealed at 900 instead of 930 this way; P1 Stage A lost its 1450 s end state.
**Guard:** put every settle end on the write interval (`to_P1.py` now rounds up), and check the
latest time directory before closing a valve.

## 29. Remapping a state onto a new mesh: three silent failures (grid study, 2026-10-01)

`mapFields -consistent` onto a new level failed three ways before the grid study ran:
(a) the interpolated U is not divergence-free on the new mesh: MULES drove alpha to −1.7…157 on
step 2 → start the mapped level from rest (U = 0, dt 1e-4) and re-settle ≥ 2 δ²/α (100 s here);
(b) with `-parallelSource` each source rank maps only the target cells it contains, so cells near
rank and shell corners keep the placeholder (2 solid cells at T = 0 → crash in the solid thermo)
→ fill them from mapped face neighbours (`iso2d/fill_unmapped.py`);
(c) mapFields maps only `value` entries, so BC *parameters* in the target files survive as written:
a placeholder step had set the vent `prghPressure p` to 0 Pa and zeroed `inletValue`s → the ullage
was pulled to vacuum on step 2. Restore every non-value parameter from the source as the mean over
ALL source ranks (a rank that owns no faces of a patch has an empty list): `iso2d/restore_bc_params.py`.
**Guard:** after any remap, check min/max of every field and diff one patch block per field against
the source before submitting. `iso2d/build_grid.py` does all three.

## 30. A re-entrant job script that decides "already done" with `ls` of several globs

`ls -d a* b* c*` returns non-zero if ANY glob matches nothing. A resubmitted grid job saw no `2000*`
directory (the last write was 1999.9996), re-ran 1900→2000 and only a second guard stopped it from
closing the valve at the wrong time. **Guard:** test the latest time numerically
(`max(float(d) for d in os.listdir("processor0") if numeric) < threshold`), never with globs, and
keep an independent check before any irreversible step (sealing).

## 31. Heat through the roof does not pressurise a sealed tank (Kang LF50, 2026-10-03)

KR_LF50_Q34 (12.6 W roof) and Q42 (20.6 W roof), same side/bottom heat: pressure within 1 % at
690 s. Roof heat stays in the ullage and the roof plate (183 K at 20.6 W): the pressure is slaved to
T_sat at the interface, and a hot ullage over a stratified gas column delivers almost nothing to it.
At 20.6 W the hot roof region also went unstable at 803 s (runaway condensation, mDot ±1.6e5
kg/m3/s, Co 13–20 at dt 6e-7 s, local p 12.8 bar outside the T_sat table) — reproducibly from the
800 s write. **Guard:** do not "fix" a pressure shortfall with roof heat; and moving it to the side
wall barely helps either (trap 32).

## 32. More wall heat raises the bulk, not the interface (Kang LF50, 2026-10-05)

Moving the full 34 W budget to side + bottom (+58 % side/bottom heat, roof 0; KRC_LF50_Q34) raised
dP by only 4–7 % over the first 800 s: the extra heat warms the bulk liquid. Kang's pressure needs
the interface 6.9 K above its start at 1184 s while its own bulk is at 80.3 K — a strong liquid
stratification the 2-D RANS model does not form. The same mechanism, weaker, gives Seo's uniform
~0.8 dP ratio at quoted heat (trap 33). Pressure elasticity to wall heat is far below 1 when the
deficit is stratification; measure it before re-scaling Q. The levers are those that concentrate
heat under the interface (liquid-side turbulent mixing in a stable layer, heat entering near the
contact line), not the amount of heat.

## 33. A uniform dP shortfall at quoted heat, with a cold upper ullage AT THE SEAL (Seo, 2026-10-04)

At the quoted heat inputs LF50/30/10 reproduce 0.78–0.86 of Seo's pressure rise, uniform in fill
level; the upper half of the ullage is already 0.6–0.8 K too cold at t = 0 (the vented state) and
1.1–1.6 K by 40–60 min. LF70 at +14 % heat (U 0.064) has the upper vapour within 0.3 K and ratio
0.92. Reading: the real tank receives more heat than the calorimetric value, concentrated in the
upper tank (neck, flange, lid) — consistent with trap 23. Seo's own field budget does not show the
excess because it, like the boil-off, misses heat in solids outside the shell and the thin warm
layer under the interface (no thermocouple within 1.5 cm of it at LF50). Test: re-run one LF at
+20 % heat (`iso2d/retune_heat.py`), not all of them.
**Guard:** compare the upper-half vapour error at t = 0 before reading a pressure shortfall as a
stratification defect; a cold vented ullage is a heat-input signal.

## 34. "Oscillatory" grid convergence is not a failure

Seo LF70 coarse/medium/fine ΔP(379 s) = 10947 / 10866 / 11000 Pa: the differences change sign, so the
Celik observed order and GCI are undefined. Report the half-range uncertainty (Celik 2008): ±0.6 %.
This is standard; do not refine further or call the study failed.

**Trap 24, recurrence (2026-10-05, Kang).** Both Kang meshes hit maxIter 200 on every p_rgh solve
(floors 1.6e-11 coarse / 8e-11 medium against tolerance 1e-11): 2.2 s of wall per step on 16 ranks
for 5244 cells, i.e. a 5–7× slowdown that looked like "Kang is just slow" for three days.
Raised to 2e-10 at run time (fvSolution is re-read); iterations fell to 29. **Guard:** on every NEW
mesh, read the iteration counts of the first steps; "No Iterations = maxIter" is never acceptable.

**Trap 24, CORRECTION (2026-10-09): raising the tolerance leaked 7.6 % of the tank mass.** The run-time
fix above (1e-11 → 2e-10 on Kang) restored speed but the residual it leaves enters the alpha source:
KRC_LF50_Q34 conserved total mass to ±1 g until the change at 865 s, then lost 18 g by 1200 s, 89 g by
2400 s and 324 g (7.6 %) by 6592 s — ~3 g/min, fifty times the Seo-scale estimate, because Kang runs at
4–10 bar with larger velocities. Every Kang number after 865 s is invalid. **Correct fix:** keep the
absolute tolerance at the conservative value and cap the work instead — maxIter ~40 (GAMG reaches the
round-off floor in ~30 iterations), i.e. stop AT the floor, not above it. **Guard:** after ANY change to
the p_rgh solver controls, track total mass (cryogen/inventory alphaRhoL + alphaRhoG) for 50 s before
trusting the run; never infer conservation from a tolerance table measured on another tank.

**Trap 24, second correction (2026-10-13): capping maxIter leaks too.** Tolerance 1e-11 with maxIter 40 (KRC_LF50_PRT3/10)
conserved mass while the round-off floor was below the tolerance (to ~900 s), then — as the pressure rose and the
floor with it — every solve stopped at the cap above the floor and the tank lost ~3 g/min, as with the raised
tolerance. Only maxIter 200 (solving to the floor) conserved mass on Kang, at 5–7× the cost. The cheap fix still to
find is a faster route to the floor (GAMG agglomeration/smoother settings, or a reference pressure that lowers the
floor), not a looser stop. **Guard unchanged:** track total mass on every run whose p_rgh controls differ from Seo's.

## 35. An odd number of interface-band cells puts a cell row ON z_int: a ragged initial interface

Scaling a mesh whose grading centres an interface band on z_int (the E-E LH₂ meshes: 20 band cells)
can leave an ODD number of band cells (×0.25 → 5). One cell row is then centred exactly on z_int, and
round-off splits it: some cells take alpha = 1 and the liquid p_rgh, their neighbours alpha = 0 and the
vapour p_rgh (5.8 kPa apart on LH₂ LF 0.95). That lateral imbalance drove **0.22 m/s parasitic
velocities in an isothermal tank**. They held dt at 0.3–3 ms by Courant (25× the cost) and would have
polluted every interfacial number (2026-10-15, cvof smoke test). **Fix (in build_cvof_from_ee.py):** set
alpha and p_rgh with the SAME threshold, offset 1 µm above z_int, so a row centred on z_int is uniformly
liquid. After the fix: max |u| 5e-7 m/s, dt at maxDeltaT. **Guard:** on every new case, read max |u|
in the first write. A quiescent isothermal start must stay below ~1e-5 m/s; anything near the interface
is an IC defect, not convection.

## 36. A dt cap that is too large lets a gravity wave grow at the interface (VoF, explicit buoyancy)

LH₂ LF 0.95 smoke test, interface cells dz = 0.4 mm, maxDeltaT 0.02 s, isothermal and quiescent tank:
at 3.8 s the Courant number rose 0.0009 → 0.08 → 3.3 in three steps. Liquid jetted up the wet wall at
0.47 m/s, a 0.8 m/s wave crossed the interface, and dt then stayed Courant-limited at ~2 ms
(~0.4 core-h per simulated second at ×0.25). Restarts from 3.0 s (2026-10-19, cvof/cases/CL*):
- dt cap 5 ms: clean to 10 s, max |u| 0.7 mm/s (the physical wall boundary layer), mass drift 5e-8,
  0.05 core-h/s;
- dt cap 1 ms: clean;
- **phase change OFF at 20 ms: the burst still happens.** It is not the phase-change source.

It is the explicit stability limit of interfacial gravity waves, dt ≲ √(Δz/g) (6.4 ms at 0.4 mm). Seo
never hit it, because there the Courant number set dt below the cap. **Fix (build_cvof_from_ee.py):**
maxDeltaT = 0.75 √(dz_min/g): 4.8 ms at ×0.25, 3.4 ms at ×0.5, 2.4 ms at ×1. **Guard:** when a run sits
at maxDeltaT with tiny Courant numbers, check the cap against √(dz/g) before trusting it. A sudden
Courant jump with no thermal forcing is this trap.
