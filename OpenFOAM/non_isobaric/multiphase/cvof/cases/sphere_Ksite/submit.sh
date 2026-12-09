#!/bin/bash
#SBATCH -J sphere_Ksite
#SBATCH -p main
#SBATCH -n 6
#SBATCH --nodes=1
#SBATCH --ntasks-per-node=6
#SBATCH --mem-per-cpu=1024
#SBATCH -t 02:00:00
#SBATCH -o slurm-%j.out
# EDIT for your account if needed: partition, modules, solver path.
set +u
ml purge && ml gcc/14.2.0-nlhpc && ml openmpi/5.0.7-zen4-u
source /home/modules/spack/opt/spack/linux-zen4/openfoam-2506-qagbgkgglnyce42gx4hjcpwouh7q276p/etc/bashrc
SOLVER=$FOAM_USER_APPBIN/chtMultiRegionCompressibleInterFoam
cd "$SLURM_SUBMIT_DIR"
if [ ! -d processor0 ]; then
    rm -rf 0 constant/polyMesh constant/cellToRegion constant/cryogen/polyMesh constant/solid/polyMesh
    blockMesh                                  > log.blockMesh 2>&1
    splitMeshRegions -cellZonesOnly -overwrite > log.splitMeshRegions 2>&1
    rm -rf 0 && mkdir -p 0 && cp -r 0.orig/cryogen 0/cryogen && cp -r 0.orig/solid 0/solid
    setFields     -region cryogen > log.setFields             2>&1
    setExprFields -region cryogen > log.setExprFields.cryogen 2>&1
    setExprFields -region solid   > log.setExprFields.solid   2>&1
    decomposePar -allRegions -force > log.decomposePar 2>&1
fi
mpirun -np 6 $SOLVER -parallel >> log.chtMultiRegionCompressibleInterFoam 2>&1
