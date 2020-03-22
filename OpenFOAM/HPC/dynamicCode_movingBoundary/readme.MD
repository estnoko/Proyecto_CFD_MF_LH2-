## dynamicCode_movingBoundary
22-03-2020

Runtime OpenFOAM dynamic boundary condition compatible with Imperial College CX1 and CX2 architectures,
containing three customized boundary conditions for the single phase 2D

* convection_Conduction: Tempeature boundary condition to account wall heating
* descendingLiquidVelocity: Velocity of the moving mesh which is extending downwards along the evaporation
* surfaceEvaporationVelocity: Velocity boundary condition at the vapour-liquid interface

- OpenFOAM version: 1906
- Solver: overBuoyantPimpleDyMFoam
