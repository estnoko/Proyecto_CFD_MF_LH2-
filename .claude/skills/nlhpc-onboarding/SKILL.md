---
name: nlhpc-onboarding
description: First-session set-up and verification for a new user of this repository on NLHPC Leftraru (IIQ3843 course branch and its student branches iiq3843/<apellido>). Use when the user says it is their first session, asks to "set up", "configurar", "empezar", "verify my environment", or when CLAUDE.local.md does not exist yet. Walks through the account set-up, solver build, the 10 s tutorial run via sbatch, and tools/tutorial_check.py.
---

# NLHPC onboarding (first session)

Goal: the student ends the session with their own `CLAUDE.local.md`, the solver built in THEIR account
(commit hash recorded), and a 10 s smoke test that passed its checks.  Explain each step in
Spanish if the student writes in Spanish.  Never run simulations on the login node (the project hook
blocks it anyway): prepare job scripts and let the student run `sbatch`.
The human version of these steps is `INSTALACION_IIQ3843.md`; keep both consistent.

## Steps (stop at the first failure, diagnose it, then continue)

1. **Who and where.** `whoami; hostname; pwd; git -C . branch --show-current; git log -1 --oneline`.
   It must be the student's own account and branch `iiq3843/<apellido>` (created from `IIQ3843`).
   Create `CLAUDE.local.md` from `CLAUDE.local.md.example` with their answers.
2. **Environment.** `ml purge && ml gcc/14.2.0-nlhpc && ml openmpi/5.0.7-zen4-u` then
   `source /home/modules/spack/opt/spack/linux-zen4/openfoam-2506-qagbgkgglnyce42gx4hjcpwouh7q276p/etc/bashrc`
   (the cluster build = module openfoam/2506-mpi-zen4-q).  Check `echo $WM_PROJECT_VERSION` -> v2506
   and `echo $FOAM_USER_APPBIN` is under the student's home.
3. **Build the solver** (compiling is allowed on the login node):
   `cd OpenFOAM/solvers/chtMultiRegionCompressibleInterFoam && wmake 2>&1 | tail -5`;
   `which chtMultiRegionCompressibleInterFoam` must point to their `$FOAM_USER_APPBIN`.
   Record the hash: `git log -1 --format=%h -- OpenFOAM/solvers/chtMultiRegionCompressibleInterFoam`
   -> write it in the Bitácora of `estudiantes/<APELLIDO>_<Pxx>.md`.
4. **Smoke test** (about 1 core-h):
   `cd OpenFOAM/non_isobaric/multiphase/cvof && python3 build_cvof_from_ee.py ../Kang/tank_h2/LF_95_n3_H2 cases/tutorial --mesh-scale 0.25 --end 10 --write 1 --hours 1 --np 8`
   Check `cases/tutorial/submit.sh` (partition, the source line), then the student runs
   `cd cases/tutorial && sbatch submit.sh`.
5. **Checks when it finishes:** run `python3 ../../tools/tutorial_check.py .` from the case
   directory. It runs the six checks (endTime with no FATAL or nan, p_rgh < 200 iterations, mass
   drift, quiescent start, final max |u|, dt at maxDeltaT) and prints the cost. Every check must
   PASS. On a FAIL, use the table "Problemas frecuentes" in `INSTALACION_IIQ3843.md`.
6. **Close the session** with a dated entry in the Bitácora of the student's project file: solver hash, tutorial job id,
   the tutorial_check result, anything that failed and how it was fixed.  Commit and push to the student's branch.

## Accounts and references
- Accounts cannot read each other's homes: never reference another user's `/home/...` in scripts
  (the OpenFOAM build path above is the shared cluster one).
- Skills cite paths like `Seo/final/...`: they live on branch `Seo_VOF` of the same repository
  (`git worktree add ../cryo-foam-seo origin/Seo_VOF` to browse them read-only).
