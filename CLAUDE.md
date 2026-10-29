# CLAUDE.md: cryo-foam, branch IIQ3843 (individual CFD projects, IIQ3843 PH2SE)

Read this first in every session. Then read:
- `INSTALACION_IIQ3843.md`: installation, compilation and tutorial checks, in Spanish; common to
  every student.
- `estudiantes/<APELLIDO>_<Pxx>.md`: the student's own project, with hints for setting up and
  configuring the case.

Answer in Spanish when the student writes in Spanish.

## Who and what

- **Users:** IIQ3843 students (PUC Chile), each in **their own NLHPC account** and on their own
  branch `iiq3843/<apellido>` created from `IIQ3843`. **Instructor:** Felipe Huerta.
- **Tool:** the compressible VoF + conjugate-wall solver `chtMultiRegionCompressibleInterFoam`
  (`OpenFOAM/solvers/chtMultiRegionCompressibleInterFoam`). It was validated against Seo & Jeong
  (2010) LN₂ self-pressurisation in Felipe's research. Ready-made LH₂ tank cases come from
  Euler–Euler set-ups (`OpenFOAM/non_isobaric/multiphase/Kang/tank_h2/`) and are converted with
  `cvof/build_cvof_from_ee.py`.
- **Projects are short** (one semester). The aim is a correct, verified, small simulation that
  answers the project question, not a production campaign. Keep runs within the cost estimates in
  the student's file.

## Cluster rules (NLHPC Leftraru): never break these

1. **Never run a solver, mesher or parallel job on the login node.** Always use `sbatch`. On the
   login node, only edit, compile (`wmake`), read logs and run light Python post-processing.
   `.claude/hooks/login_node_guard.py` enforces this. If it blocks a command, write a job script
   and let the student run `sbatch`. Never try to get around it.
2. Each student works in **their own account**, never anyone else's. No script may reference
   another user's home.
3. Monitor with `squeue -u $USER` and cancel with `scancel JOBID`. Read `log.*` and `slurm-*.out`
   before resubmitting a failed job.
4. Do not start long runs unasked. Propose the job (ranks, hours, estimated core-hours) and let
   the student submit it.

## Environment

```bash
ml purge && ml gcc/14.2.0-nlhpc && ml openmpi/5.0.7-zen4-u
source /home/modules/spack/opt/spack/linux-zen4/openfoam-2506-qagbgkgglnyce42gx4hjcpwouh7q276p/etc/bashrc   # = module openfoam/2506-mpi-zen4-q
cd OpenFOAM/solvers/chtMultiRegionCompressibleInterFoam && wmake      # -> $FOAM_USER_APPBIN
git log -1 --format=%h -- OpenFOAM/solvers/chtMultiRegionCompressibleInterFoam   # record in the case README
```

## Workflow

1. **Installation and tutorial checks** (`INSTALACION_IIQ3843.md`, or the `nlhpc-onboarding`
   skill). Nothing project-specific starts before the smoke test passes.
2. **Build the case from an existing one.** Never hand-copy dictionaries:
   `python3 OpenFOAM/non_isobaric/multiphase/cvof/build_cvof_from_ee.py <EE_case> <new_case> [--mesh-scale f] [--vent R] [--end T]`.
   See `cvof/README.md`. Project-specific changes (inlets, outlets, heat inputs, geometry) go on
   top, as described in the student's file, one change at a time, each with a short test run.
3. **Verify every run:**
   - `cvof/tools/mass_check.py <case>` (< 0.1 %, closed tank; with inflow or outflow, compare
     with the integrated boundary flux);
   - no `FOAM FATAL`;
   - p_rgh iterations well below maxIter 200;
   - max |u| plausible (no parasitic currents at the interface).
4. **Results:** post-process with `cvof/paper/foamio.py` and `cvof/paper/state.py` (readers and
   diagnostics), with a script saved next to each figure.

## Load-bearing settings: do not change without a reason the student and instructor accept

| setting | value | why |
|---|---|---|
| p_rgh solver | absolute tolerance 1e-11, relTol 0, maxIter 200 | looser settings leaked mass (trap 24) |
| nCorrectors / nNonOrthogonalCorrectors | 4 / 1 | stable pressure–velocity coupling on these meshes |
| gas `dpdt` | yes (vapour only) | compression work; on the incompressible liquid it gives NaN at step 1 |
| sigma | 0 | Bond number ~1e6–1e7: surface tension only forces dt down and adds parasitic currents |
| phase change | Fourier, Cint 1 | conduction-limited, **no fitted coefficient**; not a tuning knob |
| maxDeltaT | 0.75 √(dz_min/g) (written by the converter) | a larger step lets interfacial gravity waves grow (trap 36) |
| initial interface | α and p_rgh set with one threshold, 1 µm above z_int | a ragged first row drives 0.2 m/s parasitic flow (trap 35) |

The full list of traps is in `.claude/skills/parfit_cryotank/references/traps.md` (36 entries).
Read it before changing numerics.

## Verification habits

- Explain every change to `fvSchemes`, `fvSolution` or a boundary condition **before** making it.
  The student decides and logs why.
- Never report a result without the number and the check: mass balance, energy balance, mesh
  sensitivity, comparison with data or a hand estimate.
- Figures come from code, and the script is saved next to the figure.

## Session habits

- **First session in an account:** load the `nlhpc-onboarding` skill and follow it.
- **Personal settings** live in `CLAUDE.local.md`, which is not committed (template:
  `CLAUDE.local.md.example`).
- **Project log:** at the end of every session, append a dated entry to the student's file
  `estudiantes/<APELLIDO>_<Pxx>.md`, section *Bitácora*: what was run, job id, checks and
  decisions. Commit it and push it to the student's branch.

## Where things are

| path | content |
|---|---|
| `INSTALACION_IIQ3843.md` | installation, compilation, tutorial checks (common) |
| `estudiantes/` | one file per student and project, plus `PLANTILLA.md` |
| `OpenFOAM/solvers/chtMultiRegionCompressibleInterFoam` | the VoF + conjugate-wall solver |
| `OpenFOAM/non_isobaric/multiphase/cvof/` | E-E → VoF case builder, template, tools, post-processing readers |
| `OpenFOAM/non_isobaric/multiphase/Kang/tank_h2/` | LH₂ tank cases (R = 1.194 m, H = 13.96 m, 21 mm steel wall) at LF 0.30/0.50/0.80/0.95 |
| `OpenFOAM/non_isobaric/multiphase/verification/Aydelott_1967/` | sphere-wedge mesh generator (validation example) |
| `.claude/skills/parfit_cryotank`, `.claude/skills/vof-seo` | tank-modelling and VoF-solver knowledge |
| `.claude/agents/iiq3843-mentor.md` | project mentor/TA subagent: use it for every project question once the tutorial check has passed |

## Known facts about the LH₂ tank cases (verified 2026-10-15 and 2026-10-19)

- The E-E LH₂ mesh is a **0.41° wedge**, not 5°. `cvof/paper/foamio.wedge_fraction` computes the
  wedge fraction from the mesh; never hard-code it.
- U_ext is 0.21 (side, roof) and 3.12 (bottom) W m⁻² K⁻¹, with T_air 298.15 K. That gives ≈10 kW
  into the steel: high for an LH₂ tank, so check whether it fits the project.
- Smoke test (LF 0.95, mesh ×0.25 = 24.6k cells, 8 ranks, sealed, isothermal start): clean to
  10 s, max |u| 0.7 mm/s (wall boundary layer), mass drift ~5e-8, **~0.05 core-h per simulated
  second** with dt at the 4.8 ms cap. Inflow jets or moving interfaces make the Courant number set
  dt instead: estimate it as dt ≈ 0.5 Δx/u before committing hours.
