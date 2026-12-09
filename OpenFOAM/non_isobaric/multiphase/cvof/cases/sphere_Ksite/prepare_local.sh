#!/bin/bash

case_dir=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
cd "$case_dir" || exit 1

# Cargar entorno OpenFOAM v2512 solo si no esta activo en la sesion actual
if [ -z "${WM_PROJECT_DIR:-}" ]; then
    source /usr/lib/openfoam/openfoam2512/etc/bashrc
fi

set -eu

# Clean generated mesh/time/decomposition artifacts, preserving constant/cryogen and constant/solid dictionaries
rm -rf 0 [1-9]* 0.[0-9]* processor* postProcessing
rm -rf constant/polyMesh constant/cellToRegion
rm -rf constant/cryogen/polyMesh constant/solid/polyMesh
rm -f log.chtMultiRegionCompressibleInterFoam log.run log.reconstructPar

# Generar diccionario de malla 2-D completa y construir malla base con blockMesh
python3 make_sphere_full2d.py > system/blockMeshDict
blockMesh > log.blockMesh 2>&1
# Separar cellZones en dos regiones acopladas: cryogen (fluido) y solid (pared)
splitMeshRegions -cellZonesOnly -overwrite > log.splitMeshRegions 2>&1

# Copiar plantilla intacta 0.orig/ hacia 0/ antes de inicializar campos no uniformes
rm -rf 0
mkdir -p 0
cp -r 0.orig/cryogen 0/cryogen
cp -r 0.orig/solid 0/solid

# Asignar fase liquida (49%) bajo z_int e inicializar perfiles hidrostaticos y T0 = 24.4 K
setFields -region cryogen > log.setFields 2>&1
setExprFields -region cryogen > log.setExprFields.cryogen 2>&1
setExprFields -region solid > log.setExprFields.solid 2>&1

# Auditar calidad geometrica y topologica de ambas mallas
checkMesh -allRegions > log.checkMesh 2>&1
echo "Mesh and 0/ initial fields prepared successfully. Inspect log.checkMesh."
