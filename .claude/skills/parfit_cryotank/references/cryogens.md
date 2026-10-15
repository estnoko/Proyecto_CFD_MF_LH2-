# Porting to another cryogen (LH2, LOX, LCH4, …)

The method is cryogen-agnostic; the property set and three assumptions baked into
the validated LN2 configuration are not. Numbers below are CoolProp saturation values
(ParaHydrogen vs Nitrogen), computed 2026-09-20.

| | LN2, 1 bar | para-LH2, 1 bar | para-LH2, 3 bar | consequence |
|---|---|---|---|---|
| T_sat [K] | 77.24 | 20.23 | 24.57 | wall properties at 20 K are not the 80 K values |
| ρ_l / ρ_v | 177 | **54** | 18 | still needs the bounded T-equation; interface compression tuning may differ |
| h_fg [kJ/kg] | 199 | 446 | 411 | boil-off per watt halves |
| c_p,l [J/kg K] | 2041 | 9702 | 13086 | strongly T-dependent → `hPolynomial`, not `hConst` |
| ρc_p,l / ρc_p,v | 320 | **43** | 16 | the bounded non-conservative T form is still load-bearing (ratio ≫ 1) |
| Pr_l | 2.27 | 1.31 | 1.27 | plume slightly different; 2-D low-Re SST still applicable |
| β_l [1/K] | 0.0057 | **0.0167** | 0.0258 | 3× the buoyancy per K of superheat → smaller ΔT_ss for the same q'' |
| Z_v at saturation | 0.957 | **0.906** | 0.807 | `perfectGas` is 9 % wrong already at 1 bar: use Peng-Robinson from the start |
| c_p,v at T_sat / at 3 T_sat | 1123 / 1042 | 12010 / 10738 | 14976 / 11470 | rotational modes: fit c_p,v(T) over the ullage range; a constant is not acceptable |

## What to re-derive, in order

1. **Saturation line.** The Edejer–Thodos Antoine set is N2-only. Refit
   `ln p = A + B/(T + C)` to CoolProp over the run's pressure range (the Kang refit
   for N2 over 1–11 bar reached max |ΔT| 0.027 K). Never mix the Antoine fit with
   CoolProp calls elsewhere in the case; the Seo campaign carried a 0.38 K
   inconsistency that way (worth ~1 point of P_err — small, but avoidable).
2. **Vapour EoS and thermo.** `PengRobinsonGas` (Tc, Pc, Vc, ω for H2: 33.145 K,
   1.2964 MPa, 6.448e-2 m³/kmol, −0.219), `hPolynomial` with c_p,v(T) fitted over
   T_sat … T_roof, `polynomial` transport for μ(T), κ(T). Check the solver's own
   printed `h_fg min/max` against CoolProp at the first time step (the Kang set
   matched to 0.005 %; an earlier "13 % h_fg error" was a bug in the checking
   script, not the property set).
3. **Liquid.** `icoPolynomial` ρ(T) linear is adequate over a few K of superheat;
   c_p,l(T) polynomial; κ_l, μ_l constants at T_sat are acceptable for the liquid
   (sub-K excursions). Compression work stays off for the liquid.
4. **Solid.** SUS304 at 20 K: c_p ≈ 10–20 J/kg K (80 K: ~200; the LN2 cases use 125),
   κ ≈ 2–3 W/m K (80 K: 7–8). Use `hPolynomial`/`polynomial` for the solid or at least
   values at the wet-wall temperature; the dry wall spans 20 → 100+ K. Aluminium
   tanks: c_p at 20 K ≈ 9 J/kg K, κ ≈ 200–300 W/m K (grade-dependent, take the
   paper's alloy).
5. **Heat ingress anchor.** Unchanged in principle: U_ext calibrated so the model
   reproduces the reported boil-off or calorimetric heat load; only the distribution
   is free. For MLI/vacuum-jacketed LH2 tanks the paper usually gives a boil-off rate
   (%/day) — convert with h_fg and the liquid mass at the stated fill.
6. **Ortho–para.** Stored LH2 is essentially para; ignore conversion heat unless the
   paper says the hydrogen was freshly liquefied normal-H2.

## What carries over unchanged

- The IC method (`initialisation.md`): the fixed point exists, the latent-fraction
  identity holds (it is dimensionless and assumes nothing about the fluid), and the
  gate is unchanged. Expect ΔT_ss to be *smaller* for the same q'' (β 3× larger, so
  h_int higher) and τ to be *shorter* (ρc_p,l 2.4× smaller). **Do not transplant
  h_int**: it is tank-specific even within one fluid (LN2: Seo 212–237, Kang
  174–179 W/m²K). Measure it on the first LH2 vented leg as latent/ΔT and record it
  here.
- Phase-change closure and `Cint = 1`. Re-measure the cut-cell resistance ratio
  R = 2κ_cut/κ_face on the LH2 mesh (κ_l 0.101 vs κ_v 0.0166 — ratio 6, vs 20 for N2)
  and quote the ×(1 + 1/R) ceiling for the new fluid.
- The bounded T-equation, tight absolute `p_rgh` tolerance, Hardt–Wondra spreading,
  `zeroGradient` vent T, distinct BC names, wedge-factor check, md5 guards.
- Scoring rules (`validation.md`).

## First LH2 case: minimum checklist

- [ ] property tables fitted and verified against CoolProp (< 1 % on ρ, h_fg, c_p; μ, κ
      of vapour < 10 % — the pressure dependence a T-only polynomial cannot carry)
- [ ] `h_fg` printed by the solver at step 1 matches CoolProp at the initial p
- [ ] solid properties at the right temperature range
- [ ] wedge factor recomputed for the new radius (or the generator's radius-scaled
      offset used)
- [ ] ullage + wall from the experiment's t = 0 profile; liquid at a first guess for
      ΔT_ss (no transplanted h_int — see above); vented leg with solid c_p ÷ 10; then
      ΔT_ss = ΔT/(latent/Q_ext) from the run itself; gate; jump; settle; seal
- [ ] G measured and written back here
