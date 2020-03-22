## dynamicCode_movingBoundary
22-03-2020

Runtime OpenFOAM dynamic boundary condition compatible with Imperial College CX1 and CX2 architectures,
containing two customized boundary conditions for the multiphase cryogen evaporation model.

* liquidMultiphaseConvectionConduction: Tempeature boundary condition to account wall heating in the liquid phase
* vapourMultiphaseConvectionConduction: Velocity of the moving mesh which is extending downwards along the evaporation

The evaporation rate is calculated through the native alphat.(gas|liquid) boundary conditions using alphatPhaseChangeWallBoiling functions, following the reactingTwoPhaseEulerFoam tutorials.

Note: these BC's have the overall heat transfer coefficient, U, "hard coded", and must be recompiled when U changes. Making the BC read U from a I/O dictionary is a must and should be corrected before publishing this code.

- OpenFOAM version: 1906
- Solver: reactingTwoPhaseEulerFoam
