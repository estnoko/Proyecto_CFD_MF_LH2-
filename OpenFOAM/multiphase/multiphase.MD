## Multiphase.MD

This markdown file illustrates knowledge gained from running different simulations using `reactingTwoPhaseEulerFoam`

### LF = 0.3, 8m^3

Using the LES turbulence model, the long vapour height and buoyancy driven flow generates a vortex during 0 < t < 10s. This vortex ocassionally makes the simulation crash. Using a mesh as coarse as dr = dz = 1e-2m, the SGS modelling enables a stable dissipation of vorticity. 

Fine mesh

On a fine mesh, starting with a lower maximum courant number of MaxCo = 0.1

Supercoarse case:
Using dz=dr=1e-2m, the instructions are the following
* Use  maxDeltaT = 2.5e-3s, maxCo = 0.25 for 0 < t < 15s. At this time the vortex is completely dissipated. This helps to initialize the simulation.
* Increase maxDeltaT to 2e-2s, maxCo = 0.5 for t > 15s. In 8 processors this takes 20 seconds in real time to run 1 second of simulation. For the LF = 0.3 case, 21000s are required to be run. 
*


### Valve size
A small outlet increases the viscous dissipation of the vortex, sometimes improving the simulation. In the case `LF_30_coarse`, a very small valve was used: r_in = 0.01 R_t, r_out = 0.04 R_T. Counterintuitively, this seems to be improving the simulation.

### LF = 0.97, 8m^3
This case is running on the HPC and is providing better results owing to local mesh refinements. It seems that near wall refinement is absolutely fundamental. The outlet velocity reaches sort of a smooth value. This insight is aligned with what was observed at the test_tube scale, were mesh sizes higher than 1e-3m provided wrong results.

What worked?

r_in = 0.02, r_out = 0.04

### LF = 0.3, 8m^3
* Spurious inlet outlet flow at the outlet can kill the simulation
* It was observed that using a low MaxCo = 0.1 on the beginning of the simulation (first 540s) prevented spurious behaviour
* The simulation converged well for a uniform mesh dr = dz = 5e-3m, vr = 2.
* r_in = 0.01, r_out = 0.04m

Further tweaks

At t = 540s, MaxCo was increased from 0.1 to 0.25. We will observe how this goes, otherwise it's easy to re-start the imlation with MaxCo = 0.1 since t = 540s.

### LF = 0.97, 80m^3

When the buoyancy driven plume reaches outlet, there is a complicated pattern that can produce an unphysical current. Observing the simulation, LES provides much more complicated flow patterns at this scale compared with the case of 8m^3. In the LF = 0.3, 8m^3 case, it was observed that reducing the maximum courant number produced good results.

The unphysical oscillation appears around t = 150s.

An example of failed configuration and spurious inflow:

 * dr = dz = 4e-3
 * r_bump = z_bump = 0.5

Idea: try the same parameters that worked for LF = 0.30, 8m^3.

### Postprocessing

[Get density field compressible flow](https://www.cfd-online.com/Forums/openfoam-solving/75049-how-get-density-field-compressible-flow.html)

`reactingTwoPhaseEulerFoam -postProcess -func 'writeObjects(thermo:rho.liquid)'`

* [Function Objects Documentation](https://www.openfoam.com/documentation/guides/latest/api/classFoam_1_1functionObjects_1_1fieldValues_1_1volFieldValue.html#details)
