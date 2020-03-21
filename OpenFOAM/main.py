"""To be run in a shell with OF/bashrc loaded"""
import sys
import numpy as np
import matplotlib.pyplot as plt
import copy

from solutions import *
from numerical import *

## Tank properties
from tank import Tank
from storage_tanks.tanks import create_small, create_large

# tank = create_small()
tank_name = 'small'

if tank_name == 'large':
    tank = create_large()
else:
    tank = create_small()

## Creates methane and nitrogen objects
from cryogen import Cryogen
from cryogens.cryogens_init import methane_init, nitrogen_init

methane = methane_init()
nitrogen = nitrogen_init()

tank.cryogen = methane

# Modify tank properties
tank.LF = 0.50
# Roof boundary condition
tank.roof_BC = "Neumann"

## OpenFOAM
import os
import shutil

# Create a base case for the cryogen
path = "foam_files/"
if tank.cryogen.name == 'nitrogen':
    src = 'foam_files/base_LN2'
else:
    src = 'foam_files/base_CH4'

dest = path + tank_name +'_LF_' + '%.0f' % (tank.LF*100) + '_' + tank.cryogen.name
if os.path.exists(dest):
    shutil.rmtree(dest)
shutil.copytree(src, dest)
print("Created a new case folder in \n" + dest)

# discretization options
dr = 0.02 # m
dz = 0.02 # m
# Refinement
r_bump = 0.2 # Gmsh refinement near the boundary layer in the radial direction
z_bump = 0.4 # Gmsh refinement near the boundary layer in the vertical direction
valve_size = 0.05 # Percentage of the radius which is the valve of the tank

# Create the mesh
from write_mesh import write_mesh
filename = dest+"/wedge_valve.geo"
write_mesh(tank, filename, dr=dr, dz=dz, r_bump = r_bump, z_bump = z_bump, valve_r = valve_size)
# Update the mesh
import subprocess
subprocess.check_call(dest +"/update_mesh")

# Update 0/U
from write_U import write_U
write_U(tank, dest +"/0/U")

# Update 0/T
from write_T import write_T
write_T(tank, dest + "/0/T")

print(tank.l)
# Output summary of the simulation
