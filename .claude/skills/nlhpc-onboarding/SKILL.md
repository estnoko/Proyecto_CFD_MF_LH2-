---
name: nlhpc-onboarding
description: First-session set-up and verification for a new user of this repository on NLHPC Leftraru (Antonia's thesis branch Kang_multiphase). Use when the user says it is her first session, asks to "set up", "configurar", "empezar", "verify my environment", or when CLAUDE.local.md does not exist yet. Walks through the account set-up, solver build, a 10 s smoke test via sbatch, and the checks that make the set-up trustworthy.
---

# NLHPC onboarding (first session)

Goal: the user ends the session with her own `CLAUDE.local.md`, the solver built in HER account
(commit hash recorded), and a 10 s smoke test that passed its checks.  Explain each step in
Spanish if the user writes in Spanish.  Never run simulations on the login node (the project hook
blocks it anyway): prepare job scripts and let her run `sbatch`.

## Steps (stop at the first failure, diagnose it, then continue)

1. **Who and where.** `whoami; hostname; pwd; git -C . branch --show-current; git log -1 --oneline`.
   It must be her account (never `fnhuerta`) and branch `antonia/rerun-vof` (or `Kang_multiphase`).
   Create `CLAUDE.local.md` from `CLAUDE.local.md.example` with her answers.
2. **Environment.** `ml purge && ml gcc/14.2.0-nlhpc && ml openmpi/5.0.7-zen4-u` then
   `source /home/modules/spack/opt/spack/linux-zen4/openfoam-2506-qagbgkgglnyce42gx4hjcpwouh7q276p/etc/bashrc`
   (the cluster build = module openfoam/2506-mpi-zen4-q).  Check `echo $WM_PROJECT_VERSION` -> v2506
   and `echo $FOAM_USER_APPBIN` is under her home.
3. **Build the solver** (compiling is allowed on the login node):
   `cd OpenFOAM/solvers/chtMultiRegionCompressibleInterFoam && wmake 2>&1 | tail -5`;
   `which chtMultiRegionCompressibleInterFoam` must point to her `$FOAM_USER_APPBIN`.
   Record the hash: `git log -1 --format=%h -- OpenFOAM/solvers/chtMultiRegionCompressibleInterFoam`
   -> write it in `BITACORA.md`.
4. **Smoke test** (about 1 core-h):
   `cd OpenFOAM/non_isobaric/multiphase/cvof && python3 build_cvof_from_ee.py ../Kang/tank_h2/LF_95_n3_H2 cases/smoke_LF95 --mesh-scale 0.25 --end 10 --write 1 --hours 2 --np 8`
   Check `cases/smoke_LF95/submit.sh` (partition, the source line), then she runs
   `cd cases/smoke_LF95 && sbatch submit.sh`.
5. **Checks when it finishes** (each one is a habit for every future run):
   - `grep -c "FOAM FATAL" log.*` = 0; `tail slurm-*.out` clean;
   - `python3 ../../tools/mass_check.py .` -> PASS (drift ~1e-8);
   - p_rgh iterations below maxIter 200 (`grep "Solving for p_rgh" log.cht* | awk '{print $NF}' | sort -n | tail -1`);
   - max |u| at the 1 s write < 1e-5 m/s (isothermal start; larger = an initial-condition defect,
     trap 35): use `cvof/paper/state.py` (`st.load(case,'vof',1.0,'H2')`, `np.linalg.norm(S['U'],axis=1).max()`).
6. **Close the session** with a dated entry in `BITACORA.md`: solver hash, smoke-test job id,
   the four checks, anything that failed and how it was fixed.  Commit and push to her branch.

## Known differences with Felipe's account
- Her home is not readable by Felipe's sessions and vice versa: never reference `/home/fnhuerta/...`
  in her scripts (the OpenFOAM build path above is the shared cluster one).
- Skills cite paths like `Seo/final/...`: they live on branch `Seo_VOF` of the same repository
  (`git worktree add ../cryo-foam-seo origin/Seo_VOF` to browse them read-only).
