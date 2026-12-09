# K-site spherical LH2 tank (`sphere_Ksite`)

2-D full circular cross-section (`x in [-R, +R]`, `z in [-R, +R]`, `front`/`back` `empty`) compressible-VoF + conjugate-wall simulation (`chtMultiRegionCompressibleInterFoam`) of self-pressurisation in the K-site spherical LH2 tank (`estudiantes/LOPEZ_SPHERE.md`).

## Case parameters

- **Geometry**: sphere of inner diameter `2.2 m` (`R = 1.1 m`, 3-D sphere volume `V = 5.57528 m³`), centered at `(x, z) = (0, 0)` (`x in [-1.1, +1.1] m`, `z in [-1.1, +1.1] m`, slab thickness `dy = 0.05 m`).
- **Wall (`solid` region)**: `2.08 mm` (`t = 0.00208 m`, `R_o = 1.10208 m`) stainless steel with `rho = 7930 kg/m³`, `Cp = 500 J/(kg·K)`, `kappa = 15 W/(m·K)`.
- **Mesh (`system/blockMeshDict`)**: generated via `./make_sphere_full2d.py` (`--R 1.1 --t 0.00208 --z-int -0.0146677 --nx 36 --nz-lo 24 --nz-up 24 --nr 20 --nw 6 --core 0.5 --split 45.0 --grade-r 0.2 --grade-i 0.25`), producing 14 O-grid blocks (`8` fluid blocks with `5088` hexahedral cells in `cryogen`, `6` wall blocks with `1008` hexahedral cells in `solid`) with a strictly horizontal block boundary across the entire sphere at `z = z_int = -0.0146677 m` and bidirectional vertical grading (`grade-i = 0.25`) towards the liquid-vapour interface (following Fernandes et al., 2026 *IJHMT* 256, 128067).
- **Thermophysical properties (~1 bar LH₂, Korsukova et al., 2025 / Fernandes et al., 2026 / NIST)**:
  - **Liquid (`thermophysicalProperties.liquid`)**: Boussinesq polynomial density `rho(T) = 92.378 - 1.0547*T` (`rho(24.4 K) = 66.64332 kg/m³`, Korsukova Eq. 16), `Cp = 9702.0 J/(kg·K)`, `mu = 1.32e-5 Pa·s`, `kappa = 0.101 W/(m·K)`.
  - **Vapour (`thermophysicalProperties.gas`)**: `heRhoThermo` compressible ideal gas (`M = 2.01588 g/mol`, `rho(24.4 K, 103.7 kPa) = 1.03043 kg/m³`), `Cp = 12010.0 J/(kg·K)`, `Cv = 7885.517 J/(kg·K)`, `Href = 445600.0 J/kg` (latent heat `h_fg` at ~1 bar), `mu = 1.408e-6 Pa·s`, `Pr = 0.7909` (`kappa_v = 0.02138 W/(m·K)`).
- **Initial state**:
  - Fill level: `49 %` of sphere volume (`z_int = -0.0146677 m`, threshold set at `-0.0146667 m`, selecting `2544/5088` liquid cells below the horizontal block interface).
  - Pressure: `p0 = 103.7 kPa` (`103700 Pa`), with hydrostatic `p` and piecewise-constant `p_rgh` (`103690.41068 Pa` in liquid, `103699.85173 Pa` in gas).
  - Temperature: `T0 = 24.4 K` uniform across liquid, vapour and wall, in thermal equilibrium with the Antoine saturation curve (`A = 18.6732445, B = -228.86545, C = 7.726` -> `T_sat(103.7 kPa) = 24.4 K`).
- **External boundary condition (`0/solid/T`)**: Robin condition (`codedMixed`) on `wallNorth`, `wallEquator`, `wallSouth` with distinct library names (`sphere_wallNorth`, `sphere_wallEquator`, `sphere_wallSouth`), `T_air = 298.15 K`, and `U_ext = 0.012785 W/(m²·K)` so `q = U_ext * (T_air - T0) = 3.5 W/m²`.

## Directory structure

- `0/` and `0.orig/`: initial and boundary conditions for `cryogen` (`T`, `p`, `p_rgh`, `U`, `alpha.liquid`, `k`, `omega`, `nut`, `alphat`) and `solid` (`T`, `p`).
- `constant/`: `g`, `regionProperties`, `cryogen/` (`thermophysicalProperties`, `thermophysicalProperties.liquid`, `thermophysicalProperties.gas`, `phaseChangeProperties`, `turbulenceProperties`, `fvOptions`, `polyMesh/`), and `solid/` (`thermophysicalProperties`, `radiationProperties`, `polyMesh/`).
- `system/`: `controlDict`, `blockMeshDict`, `fvSchemes`, `fvSolution`, `decomposeParDict`, plus per-region dictionaries in `system/cryogen/` and `system/solid/`.

## Preparation & execution

To rebuild the mesh, `0/` folder, and clean old runs locally:
```bash
./prepare_local.sh
decomposePar -allRegions -force > log.decomposePar 2>&1
```

To run locally on 6 MPI ranks in background:
```bash
nohup ./run_local.sh > log.run 2>&1 &
```

To run on the cluster via SLURM:
```bash
sbatch submit.sh
```
