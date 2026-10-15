# cvof: compressible VoF + conjugate wall cases built from the Euler–Euler cases

Solver: `OpenFOAM/solvers/chtMultiRegionCompressibleInterFoam` (OpenFOAM v2506). Two regions:
- `cryogen`: compressible two-phase VoF with interfacial phase change;
- `solid`: the steel wall, coupled by conjugate heat transfer.

The same solver and numerics were validated against Seo & Jeong (2010) LN₂, in Felipe's
Applied Energy paper.

## Contents

| path | what |
|---|---|
| `build_cvof_from_ee.py` | E-E case → VoF case. It takes the geometry, mesh (scalable), fluid and wall properties, Antoine curve, U_ext per patch, T_air, initial p, T and z_int from E-E, and the numerics from `template/` |
| `template/` | validated VoF dictionaries (Seo production model P1R, numerics only; the case numbers are overwritten by the converter) |
| `tools/gate.py` | pseudo-steady criterion on the vented leg (energy budget + < 1 % in 60 s) |
| `tools/close_valve.py` | vented → sealed at the latest time, without touching the mesh |
| `tools/wall_cp_scale.py` | initialisation strategy 4.3: wall c_p × f, then restore |
| `tools/mass_check.py` | total-mass drift (VoF: inventory; E-E: fields), pass < 0.1 % |
| `paper/` | figures, numbers and tables of the interface-H2 paper (`make_paper_assets.py`) |
| `cases/` | runs. Only the dictionaries are committed; results are ignored by `.gitignore` |

## Building a case

```bash
python3 build_cvof_from_ee.py ../Kang/tank_h2/LF_95_n3_H2 cases/H2_LF95_vent --mesh-scale 0.5 --vent 0.1 --end 600
python3 build_cvof_from_ee.py ../Kang/tank_h2/LF_95_n3_H2 cases/H2_LF95_sealed --mesh-scale 0.5
cd cases/H2_LF95_vent && sbatch submit.sh          # edit the account-specific lines of submit.sh first
```

`--vent R` opens a vent of radius R in the roof, by moving the start of `topwallCellSet` to r = R.
The `top` patch of the fluid then becomes an outlet at p₀ (`prghPressure`). The case is isobaric,
and `close_valve.py` turns it into a sealed case later on the same mesh. `--vent 0` (the default)
is sealed from t = 0, exactly like the E-E case.

## What the converter keeps from E-E, and what it changes on purpose

| item | E-E | VoF | why |
|---|---|---|---|
| mesh | blockMesh multi-grading | same file, counts × scale | grading segments stay on the wall and interface lines |
| liquid thermo | icoPolynomial ρ(T), constant c_p, μ, k | **same file** | like-for-like |
| vapour thermo | perfectGas, hConst | **same file**, `dpdt yes` | compression work belongs to the compressible phase |
| saturation | Antoine A, B, C | **same coefficients** | like-for-like |
| wall, U_ext, T_air | codedMixed per patch | template's codedMixed with the E-E U_ext | same external resistance |
| interfacial transfer | calibrated dispersed-phase closures | Fourier conduction limit, no fitted coefficient | the comparison the thesis is about |
| surface tension | (model-dependent) | σ = 0 | Bo ~ 1e6–1e7 |
| p_rgh solver | E-E settings | tolerance 1e-11, maxIter 200, 4 correctors, 1 non-orthogonal corrector | mass conservation (Kang trap 24) |

## Cost (measured, 2026-10-15)

Smoke test: LH₂ LF 0.95, mesh × 0.25 (24.6k cells), 8 ranks, sealed, starting isothermal.
- Mass drift 4e-9.
- With the trap-35 fix in place, dt sits at maxDeltaT (0.02 s), about 0.03 core-h per simulated
  second, until a contact-line transient at ~3.8 s.
- After that, dt is Courant-limited at ~2 ms by near-wall velocities of ~5 cm/s: **about 0.4 core-h
  per simulated second.**

The physical velocities (mm/s) would allow ~10× larger steps. The first open numerical item is
therefore the contact-line behaviour (see CLAUDE.md).

Cell count scales with f², and dt roughly with f (Courant), so cost per simulated second scales
roughly with f³:

| scale | cells | estimated core-h per simulated s (current) | 600 s |
|---|---|---|---|
| 0.25 | 25k | 0.4 | ~250 |
| 0.5 | 98k | ~3 | ~2,000 |
| 1.0 (E-E mesh) | 393k | ~25 | ~15,000 (not affordable) |

These are estimates from one short run. Re-measure them on the first production run before you
plan the campaign.
