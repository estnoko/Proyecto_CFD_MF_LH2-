# T.gas new boundary condition

By default, OpenFOAM does not include a convection-conduction
boundary condition in multiphase simulations. This condition has
been implemented through C++ coded dynamicBoundaryCondition for
T.gas and T.liquid. The case presented in this folder forces the
vapour temperature to be equal to the liquid temperature at the
tank wall for `reactingTwoPhaseEulerfoam` simulations. This forcing
is consistent with the RPI or wall heat flux partitioning model.
