#!/bin/bash
#SBATCH -J ayd_mesh
#SBATCH -p main
#SBATCH -n 1
#SBATCH --mem-per-cpu=2048
#SBATCH -t 00:10:00
#SBATCH -o slurm-%j.out
# mesh-only test of make_sphere_wedge.py (wall thickness 1.6 mm is a PLACEHOLDER for the test only)
set +u
ml purge && ml gcc/14.2.0-nlhpc && ml openmpi/5.0.7-zen4-u
source /home/modules/spack/opt/spack/linux-zen4/openfoam-2506-qagbgkgglnyce42gx4hjcpwouh7q276p/etc/bashrc   # cluster module openfoam/2506-mpi-zen4-q (same build as Felipe's)
cd "$SLURM_SUBMIT_DIR"
[ -d constant/polyMesh ] || blockMesh > log.blockMesh 2>&1
checkMesh -allGeometry -allTopology > log.checkMesh 2>&1
