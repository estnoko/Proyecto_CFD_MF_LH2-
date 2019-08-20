"""To be run in a shell with OF/bashrc loaded"""
import sys
import numpy as np
import matplotlib.pyplot as plt
import copy

from solutions import *
from numerical import *

## Tank properties
from tank import Tank
from storage_tanks.small_tank import create_small
small_tank = create_small()

## Creates methane and nitrogen objects
from cryogen import Cryogen
from cryogens.cryogens_init import methane_init, nitrogen_init

methane = methane_init()
nitrogen = nitrogen_init()
small_tank.cryogen = methane

# Modify tank properties
small_tank.LF = 0.97
# Roof boundary condition
small_tank.roof_BC = "Neumann"

## OpenFOAM
import os
import shutil

# Create a base case for the cryogen
path = "foam_files/"
if small_tank.cryogen.name == 'nitrogen':
    src = 'foam_files/base_LN2'
else:
    src = 'foam_files/base_CH4'

dest = path +'small_LF_' + '%.0f' % (small_tank.LF*100) + '_' + small_tank.cryogen.name
if os.path.exists(dest):
    shutil.rmtree(dest)
shutil.copytree(src, dest)
print("Created a new case folder in \n" + dest)

# discretization options
dr = 0.005# m
dz = 0.005 # m
# Refinement
r_bump = 0.1 # Gmsh refinement near the boundary layer in the radial direction
z_bump = 0.1 # Gmsh refinement near the boundary layer in the vertical direction
valve_size = 0.1 # Percentage of the radius which is the valve of the tank

# Create the mesh
from write_mesh import write_mesh
filename = dest+"/wedge_valve.geo"
write_mesh(small_tank, filename, dr=dr, dz=dz, r_bump = 0.1, valve_r = 0.1)
# Update the mesh
import subprocess
subprocess.check_call(dest +"/update_mesh")

# Update 0/U
from write_U import write_U
write_U(small_tank, dest +"/0/U")

# Update 0/T
from write_T import write_T
write_T(small_tank, dest + "/0/T")

# Output summary of the simulation
