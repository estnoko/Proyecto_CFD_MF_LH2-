#!/bin/bash

case_dir=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
cd "$case_dir" || exit 1

# Cargar entorno OpenFOAM v2512 solo si no esta activo en la sesion actual
if [ -z "${WM_PROJECT_DIR:-}" ]; then
    source /usr/lib/openfoam/openfoam2512/etc/bashrc
fi

set -e

# Si el caso no ha sido descompuesto en paralelo, prepararlo y particionarlo en 6 subdominios
if [ ! -d processor0 ]; then
    if [ ! -d 0/cryogen ] || [ ! -d constant/cryogen/polyMesh ]; then
        ./prepare_local.sh
    fi
    decomposePar -allRegions -force > log.decomposePar 2>&1
fi

# Lanzar el solver CHT-VoF multirregion en paralelo sobre 6 nucleos MPI
echo "Starting chtMultiRegionCompressibleInterFoam on 6 ranks..."
exec mpirun -np 6 chtMultiRegionCompressibleInterFoam -parallel >> log.chtMultiRegionCompressibleInterFoam 2>&1
