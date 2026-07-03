# VoF isoAdvector H2 case — 12h iterative stabilization log

Goal: run chtMultiRegionReactingInterIsoFoam (VoF+CHT, kinetic evaporation) for the
LF_95 H2 tank far enough to compare Tw/TL/Tv/P/evap vs the Euler model.

Failure mode history:
- Fine mesh (393k) + C=1e-3: dt collapse at t~0.5s.
- Coarse mesh (18k, 0.4mm BL) + C=2e-6: ran to t~3.3s, then isoAdvector alpha
  diverged (min alpha=-2356, max=+435) -> FPE. Strong evaporation volume source
  overwhelms the interface advection bounding.

## Iterations

### Iter 1 (uniform mesh) — SUCCESS
- Root cause of the alpha divergence: aggressive non-uniform interface grading
  (0.1-0.4mm cells adjacent to ~cm cells) degraded the isoAdvector interface
  reconstruction; the evaporation volume source amplified it -> alpha=-2356.
- Fix (per user guidance): UNIFORM mesh, grading=1 everywhere. 2100 fluid + 492
  solid cells (~80mm radial x ~100mm axial). Two radial zones (fluid|solid),
  three axial (bottom solid|uniform fluid|top solid); faces kept at r=1.194,
  z=0.021/13.979 for the geometric topoSet split.
- Result: ran to t=60s in ~50s wall, deltaT pinned at maxDeltaT=0.01, alpha
  bounded (min ~ -1e-9), T sane (30.56-31.57 K). CONVERGED.
- Lesson: the failure was a MESH-quality problem, not isoAdvector-vs-evaporation.

### Iter 2 (uniform, axial refined 140->240) — grid-convergence check
- 3600 fluid cells (15 radial x 240 axial, ~58mm), still uniform (grading 1).
- Stable at maxDeltaT=0.01, no crash, running to 60s. Confirms the uniform
  approach is grid-robust. (iter-1 60s plot saved as timeseries_iter1_uniform140.png)

## Plan (12h iterative, ~30min cadence)
1. [done] uniform coarse -> 60s converged
2. [running] uniform refined (240 axial) -> grid-convergence
3. next: gentle interface refinement (~10 uniform cells at z~13.3 + mild grading
   both ways, ratio<=1.2) per user prescription; verify still stable
4. next: calibrate evaporation C upward (2e-6 -> 1e-5...) to close the ~100x
   evap gap vs Euler, watching stability
5. compare final VoF vs Euler (Tw/TL/Tv/P/evap) and document

### Iter 2 result — GRID CONVERGED
- iter1(140-axial) vs iter2(240-axial) @60s: dT_wall<0.3mK, dT_liq<0.1mK,
  dT_vap<0.7mK, dP<0.01%. Uniform coarse mesh is grid-independent for bulk
  metrics. Saved timeseries_iter2_uniform240.png. Interface refinement deferred
  (won't move bulk); prioritise closing the evaporation gap.

### Iter 3 — evaporation calibration C: 2e-6 -> 1e-5 (on grid-converged 240 mesh)

### Iter 3 (C=1e-5) — stable; evap gap is STRUCTURAL, not just coefficient
- Stable to 60s, alpha bounded. @60s: TV=30.5416 (up), P=882551 (up),
  evap=1.5e-8 (was 5.9e-9 at C=2e-6). 5x C -> only 2.5x evap.
- Still ~20x below Euler (~3e-7). KEY: Euler evap is dominated by RPI WALL
  BOILING (vapour at the heated wall); VoF kineticGasEvaporationAntoine only
  evaporates at the liquid-vapour interface. Different mechanism -> tuning C
  cannot fully close the gap.
### Iter 4 — characterise C ceiling: C=1e-4

### Iter 4 (C=1e-4) — stable; C-sweep documents structural difference
- Stable 60s, alpha bounded. @60s: P=883291 (vs 882551@1e-5, 882357@2e-6),
  TV=30.5474 (warmer with more evap), TL=30.5379.
- C-sweep (2e-6->1e-5->1e-4): higher C -> higher P + WARMER vapour. Opposite to
  Euler (evap cools vapour, warms liquid). VoF pressurises ullage with warm
  evaporated vapour; Euler wall-boiling keeps vapour cool via latent heat.
- CONCLUSION: chtMultiRegionReactingInterIsoFoam (interface kinetic evaporation)
  cannot reproduce the Euler RPI wall boiling -> the two are structurally
  different models; C tuning shifts magnitude but not the mechanism. Saved
  timeseries_iter{3_C1e-5,4_C1e-4}.png. Instantaneous 'evap' metric unreliable
  at snapshots; use P rise as cumulative evaporation proxy.
### Next: (a) run a chosen C to longer time (120-600s) to grow the divergence;
###       (b) demo gentle interface refinement (~10 cells + grading<=1.2) for
###           robustness; (c) note MULES sibling (chtMultiRegionReactingInterFoam)
###           as the alternative if wall boiling is needed.

### Iter 5 (C=1e-5, endTime=300) — longer run to grow divergence
- Ran to 300s, stable, alpha bounded (min -7.8e-7). BUT max T reached 33.01 K =
  the T-clamp = H2 critical (Tc=33.15K). Over 300s the wall heat drives the
  NEAR-WALL fluid to critical, where the simple thermo (Boussinesq liquid +
  pseudoCompressibleGas) is invalid and the [18,33] clamp holds it. => LIMITATION:
  this simple-thermo VoF is only trustworthy while max T stays below ~32K
  (roughly the first ~150-200s here); beyond that the near-wall solution is
  clamped/non-physical. For long runs a real-fluid EOS (e.g. Peng-Robinson) or a
  lower wall heat leak would be needed. Saved timeseries_iter5_C1e-5_300s.png.

### Iter 5 findings (0-300s plot, timeseries_iter5_C1e-5_300s.png)
- VoF pressurises to 9.27 bar (+5%) and vapour to 30.85K by 300s. But: VoF evap
  occurs in a BUMP (~100-170s, ~1.5e-7) then DROPS TO ~0 after ~180s — coincides
  with near-wall hitting critical (33K clamp): near Tc the liquid/vapour density
  difference vanishes so the interface/phase-change becomes ill-defined and
  stops. => the late (>180s) pressure rise is VAPOUR THERMAL expansion, not evap;
  partly non-physical (near-critical clamp).
- Euler (data only to 80s): evap bump is EARLIER & bigger (10-60s, ~3e-7),
  keeping vapour cool. Head-to-head is valid only over the 0-80s overlap.
- Net: trustworthy VoF window ~ first 150s (max T < 32K). Consistent story:
  Euler = wall-boiling/evaporation-dominated; VoF = ullage-heating-dominated.

### Iter 6 (gentle interface refinement) — DEMO SUCCESS
- ~10 uniform 10mm cells centred at z~13.3 + mild per-cell grading (r<=1.2) to
  the uniform bulk both sides (blockMeshDict axial: 7 zones, 287 cells, 5166
  total). Ran to 60s STABLE, alpha bounded (min -1.6e-8), no crash.
- Bulk matches the uniform mesh: TW=30.5991 (uniform 30.5989/30.5991),
  TL=30.5373, TV=30.5392, P=882324 -> within grid-convergence noise. Interface
  now resolved at 10mm (vs 58mm uniform) WITHOUT instability.
- CONFIRMS: the earlier alpha blow-up was TINY-CELL (0.1mm) + size-jump grading,
  NOT interface refinement per se. Gentle refinement (>=~5-10mm cells, per-cell
  grading <=1.2) is safe for isoAdvector+evaporation. Saved
  timeseries_iter6_gentleInterface.png. max aspect ratio ~9 (OK).

### Iter 7 (MULES sibling chtMultiRegionReactingInterFoam) — cross-check
- Built the algebraic-VoF sibling on v2406 (same libs; fixed same [63,150]->[18,33]
  T-clamp; needs ddt=Euler and MULES alpha keys: MULESCorr yes, nAlphaSubCycles 2,
  smoothSolver). New case ../LF_95_n3_H2_MULES.
- Ran STABLE to 60s (alpha bounded, looser than isoAdvector: min -1.6e-5,
  max 1.00013 -> more diffuse interface, as expected).
- @60s bulk IDENTICAL to isoAdvector iter6: TW=30.5991, TL=30.5373, TV=30.5390
  (iso 30.5392), P=882320 (iso 882324). => the VoF-vs-Euler structural difference
  is PHYSICAL (interface-evap vs wall-boiling), NOT an isoAdvector artifact; the
  two VoF advection schemes agree on the bulk. MULES = more robust/diffuse,
  isoAdvector = sharper. Neither adds wall boiling.

### Iter 8 (interface sharpness @60s) — isoAdvector vs MULES vs Euler
- interface_sharpness_t60.png: alpha.liquid vs z near z~13.3.
- BOTH VoF (isoAdvector, MULES) are SUB-CELL SHARP: alpha jumps 0<->1 within ~1
  cell; 0 cells with 0.05<alpha<0.95. They overlay exactly (interface position
  identical).
- Euler is DIFFUSE: a smeared band at z~13.30 with cells at all intermediate
  alpha (~10k cells) — the two-fluid model does not sharpen the free surface.
- All agree on interface POSITION (z~13.30 = 95% fill). Nice visual of the
  representation difference (sharp free surface vs smeared interface).
- CAMPAIGN ESSENTIALLY COMPLETE: uniform-mesh fix, grid convergence, C-sweep,
  300s near-critical limit, structural VoF-vs-Euler difference, gentle-refine
  demo, MULES cross-check, interface sharpness. No regressions.

### Iter 9 (extended head-to-head to 160s) — CAPSTONE
- Euler run advanced to 160s; reconstructed + re-ran extract_multiphase.py to
  extend multiphase_results.csv to 160s. Re-ran VoF (gentle mesh, C=1e-5) to 160s
  (stable, max T 31.8K < 32K window). timeseries_iter9_headtohead_160s.png.
- @160s: VoF TW=30.681 TL=30.539 TV=30.562 P=8.86bar; Euler TW=30.611 TL=30.542
  TV=30.541 P=8.826bar.
- Both AGREE for first ~40-60s, then DIVERGE systematically:
  * Euler: wall & pressure PLATEAU (wall boiling -> heat-balance quasi-steady),
    liquid warms MORE, vapour stays COOL. Wall-boiling-driven.
  * VoF: wall & pressure keep RISING (no wall-boiling heat sink), liquid warms
    LESS, vapour heats MORE. Ullage-heating-driven.
  * Evap: Euler bumps early (wall boiling ignites), VoF later (interface builds);
    similar peak ~5e-7, different timing.
- Definitive illustration of the interface-evaporation (VoF) vs wall-boiling
  (Euler) structural difference over a meaningful window.
22:52 iter10 (light): no regressions — VoF+MULES finished (End), 0.orig safe in all 3 cases, Euler still ~160s (head-to-head already at VoF trustworthy limit ~160s). Nothing new to add; campaign complete, monitoring only.
23:23 iter11 (monitor): no regressions; VoF+MULES End, 0.orig safe x3; Euler still ~160s (not advancing). Nothing new. Campaign complete.
23:54 iter12 (monitor): no regressions (0.orig safe x3, VoF+MULES End); Euler stuck at 160s ~1h (not advancing). Nothing new.
00:25 03-jul iter13 (monitor): no regressions; Euler crawled 160->170s (negligible); nothing new.
00:56 03-jul iter14 (monitor): no regressions; Euler unchanged ~170s; nothing new.
01:27 03-jul iter15 (monitor): no regressions; Euler stalled ~170s; nothing new.
01:58 03-jul iter16 (monitor): no regressions; Euler stalled ~170s; nothing new.
02:29 03-jul iter17 (monitor): no regressions; Euler stalled ~170s; nothing new.
03:00 03-jul iter18 (monitor): no regressions; Euler stalled ~170s; nothing new.
03:31 03-jul iter19 (monitor): no regressions; Euler stalled ~170s; nothing new.
04:02 03-jul iter20 (monitor): no regressions; Euler stalled ~170s; nothing new.
04:33 03-jul iter21 (monitor): no regressions; Euler stalled ~170s; nothing new.
05:04 03-jul iter22 (monitor): no regressions; Euler stalled ~170s; nothing new.
05:35 03-jul iter23 (monitor): no regressions; Euler stalled ~170s; nothing new.
06:06 03-jul iter24 (FINAL): ~12h window reached; no regressions; campaign closed. See VoF_vs_Euler_summary.md.
