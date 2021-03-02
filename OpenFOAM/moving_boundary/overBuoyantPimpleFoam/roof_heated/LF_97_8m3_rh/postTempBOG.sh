# Calculate the temporal evolution of the 
# average temperature at a patch in an OpenFOAM
# simulation

# This gist must be executed from a shell with
# OpenFOAM sourced. Here, the scalarField is
# the temperature (T), and the patch name is
# outlet. 
postProcess -func 'patchAverage(name=outlet,T)'
