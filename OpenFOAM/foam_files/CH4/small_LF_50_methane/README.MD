## small_base

CFD simulation of the vapour in the storage of
liquid nitrogen at P = 1bar in a small sized
tank.

Turbulence model: LES WALE

Note that using k-omega-SST can led to a overdissipative
simulation where the BOG temperature can be underpredicted

Hypothesis: the mesh has to be very fine in order to prevent
the accumulation of numerical diffusive errors with time

Hypothesis 2: The mesh doesn't has to be that fine, but the time-step
has to be lower than 4e-3.

Known issues: If a radial travelling vortices appear, they are not physical
but rather numerical artifacts
