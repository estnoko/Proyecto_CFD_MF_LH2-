We want to adapt the mesh to make it non uniform, refined at:

- liquid boundary layer near bottom boundary: 10 cells, 0.25 mm each.
- liquid  boundary layer near wall : 10 cells, 0.25 mm each.
- Vapour-liquid interface: (the most important): 10 cells, dz = 0.1 mm.
- Control maximum aspect ratio as well to be no more than 4.

# solid subdomain
- Ensure at least 10 cells in the normal directions at the bottom, wall and roof interfaces

Take this success case for the cryogen domain (no wall, check the limits in topoSetDict), where the interface is extremely refined. +- 10 cells above, where dz = 0.1 mm.

/home/fhuerta/victor_cortes/cryo-foam/OpenFOAM/non_isobaric/multiphase/LAES/heo31_iso_vof_raoult

To perform this, you will need to modify blockMeshDict. Discuss whether you will need to modify anything else.