# VoF (isoAdvector) vs Euler — LF_95 H2 tank: methods, stabilization, findings

Comparison of the 95%-filled LH2 tank (Kang geometry, self-pressurization) with two
multiphase approaches, to identify potential issues in a VoF treatment.

- **Euler**: `chtMultiRegionTwoPhaseEulerFoam` (two-fluid Euler + CHT solid wall + RPI
  wall boiling). Reference case `../LF_95_n3_H2`.
- **VoF**: `chtMultiRegionReactingInterIsoFoam` (isoAdvector sharp-interface VoF + CHT +
  kinetic/Hertz–Knudsen interface evaporation with Antoine Tsat). This case.

Both: same tank/mesh geometry, same steel wall (k=16.2, Cp=500, ρ=7900), same external
heat leak (U=0.21 side / 3.12 bottom), same H2 thermophysics, 8 procs.

## 1. Building the VoF case (v2406)
Ported the H2 tank onto the isoAdvector+CHT solver. Compiled the custom chain on
OpenFOAM-v2406 (targeted v2512; one `.constCast()` patch). H2 thermo: Boussinesq liquid +
`pseudoCompressibleGas` vapour; **derived H2 Antoine** A=19.671, B=−228.86, C=7.726
(verified: NBP 20.4 K, pSat(30.54 K)=8.83 bar). Fixed a solver bug: `TEqn.H` hard-clamped
T∈[63,150] K (liquid-air) → changed to H2 range [18,33] K (sub-critical). Inert `cO2`.

## 2. Stabilization — the key lesson
Early runs **diverged** (isoAdvector alpha → −2356/+435 → FPE) on aggressively
interface-graded meshes (0.1 mm cells next to cm cells).
- **Root cause = MESH QUALITY, not isoAdvector-vs-evaporation.** The geometric interface
  reconstruction fails when adjacent cells differ wildly in size; the phase-change volume
  source amplifies it.
- **Fix = uniform mesh** (grading 1). Runs cleanly to 60 s at the max timestep, alpha
  bounded, no crash. ~130× faster than the graded mesh.
- **Grid-converged**: 140 vs 240 axial agree to <1 mK / 0.007% in bulk metrics.
- **Gentle interface refinement is safe**: ~10 uniform 10 mm cells at the interface +
  mild per-cell grading (≤1.2) both ways runs stably and matches the bulk — only sub-mm
  cells + size jumps were the problem.

## 3. Physics comparison (0–60 s head-to-head; VoF also run to 300 s)
| @ 60 s | VoF | Euler |
|---|---|---|
| T_wall | 30.599 K | 30.593 K — **agree** (identical CHT/heat-leak) |
| T_liquid | 30.5373 K | 30.5378 K — Euler slightly warmer |
| T_vapour | 30.539 K | 30.5374 K — VoF warmer |
| Pressure | 8.823 bar | 8.823 bar — close |
| Evap (integrated) | small | ~100× larger (RPI wall boiling) |

**Structural difference (main finding):** the Euler evaporation is dominated by **RPI wall
boiling** — vapour generated at the heated wall, latent heat keeping the vapour cool and
warming the liquid. The isoAdvector VoF only evaporates at the **liquid–vapour interface**
(kinetic model), so it cannot reproduce wall boiling; a C-sweep (2e-6→1e-4) shifts the
magnitude but not the mechanism. In the VoF, more evaporation **pressurises the ullage with
warm vapour** (opposite vapour trend to Euler).

## 4. Limitations found
- **Near-critical thermo**: over a 300 s run the wall drives the near-wall H2 to 33 K = Tc =
  the clamp; there the liquid/vapour density difference vanishes, VoF evaporation stops, and
  the late pressure rise is vapour thermal expansion (partly non-physical). **Trustworthy VoF
  window ≈ first ~150 s** (max T < 32 K) with the simple thermo (Boussinesq/pseudo-gas). A
  real-fluid EOS (Peng–Robinson) or lower heat leak would be needed for longer runs.
- **Instantaneous evaporation metric** is noisy at snapshots — use pressure rise as the
  cumulative evaporation proxy.

## 5. Verdict — is isoAdvector suited for evaporation?
Yes, **with mesh discipline**. It gives a sharper interface than algebraic VoF but is far
less forgiving of mesh irregularity; the phase-change source magnifies interface-reconstruction
errors. For strong **wall boiling** it is structurally inadequate — the MULES sibling
`chtMultiRegionReactingInterFoam` (algebraic VoF, bounds α with the source) or the Euler
model are the right tools when wall boiling dominates, as it does here.


## 7. Extended head-to-head (0-160 s)
Euler run reached 160 s; extended its csv and re-ran the VoF to 160 s (`timeseries_iter9_headtohead_160s.png`).
Both agree for the first ~40-60 s, then diverge coherently: the **Euler wall temperature and
pressure PLATEAU** (wall boiling gives a heat-balance quasi-steady; liquid warms more, vapour
stays cool), while the **VoF wall temperature and pressure keep RISING** (no wall-boiling heat
sink; vapour/ullage heats more, liquid warms less). @160 s: VoF TW=30.68/TL=30.539/TV=30.562/P=8.86 bar
vs Euler TW=30.61/TL=30.542/TV=30.541/P=8.826 bar. This is the clearest evidence that the two
models differ by the evaporation mechanism, and that wall boiling matters here (it lets the Euler
tank reach a quasi-steady the VoF cannot).

## Artifacts
`STABILIZATION_LOG.md` (iteration trail); `timeseries_vof_euler.png` +
`timeseries_iter{1_140,2_240,3_C1e-5,4_C1e-4,5_C1e-5_300s,6_gentleInterface}.png`;
`plot_timeseries_comparison.py`, `compare_vof_euler.py`, `plot_interface_sharpness.py` (+ `interface_sharpness_t60.png`); MULES case `../LF_95_n3_H2_MULES`.

## 6. Cross-check: algebraic VoF (MULES) sibling
Built `chtMultiRegionReactingInterFoam` (same libs; same T-clamp fix; ddt=Euler +
MULES alpha controls). Runs stably on the same mesh (case `../LF_95_n3_H2_MULES`).
At 60 s its bulk (TW=30.5991, TL=30.5373, TV=30.5390, P=882320) is **identical to
the isoAdvector VoF** (within <0.2 mK / 5 Pa). So the two advection schemes agree on
the bulk — isoAdvector just gives a sharper interface (alpha bound ~1e-9 vs MULES
~1e-5). Confirms the VoF↔Euler difference is the evaporation mechanism (interface vs
wall boiling), not the VoF scheme. For robustness/wall-boiling tolerance prefer MULES;
for interface sharpness prefer isoAdvector.
