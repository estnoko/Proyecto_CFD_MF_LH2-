# Generate several canvases objects to aid paraview postprocessing
# of OpenFOAM simulations

import matplotlib.pyplot as plt
import matplotlib
import numpy as np

# Set radius and liquid height
# Example: Seo and Jeong. 

# Insert model inputs in SI units (/m)

R = 0.1005 # Tank radius / m
tank_height = 0.212727 # Tank height / m
LF = 0.7 # Initial liquid filling / 

time_string = "360 s" # Simulation time as a string to deal with comma separators and different scales

# Define path to export the figure
export_path = '/mnt/h/My Drive/Research/cryogenic_storage/4_self-pressurization/figures/fig10'

# Dictionary for scale visualisation change
scale = "cm"
sc = {"m":1, "cm":0.01,"mm":0.01}

# Initialise figure based on 9 cm for single column figure Elsevier specification
# https://www.elsevier.com/authors/policies-and-guidelines/artwork-and-media-instructions/artwork-sizing

# Matplotlib receives the dimensions in inches, so dividing by 2.54 
# is required

width = 9 / 2.54 #
height = 9 / 2.54 #

plt.figure(figsize=[width,height])

# Set x-label limits and name
plt.xlim(0, R/sc[scale])
plt.xlabel('Radius / ' + scale, size = 8)

# Set y-label limits and name
plt.ylim(0, tank_height/sc[scale] * LF)
plt.ylabel('Liquid height / '+ scale, size = 8)

# Increase size of tick parameters
plt.tick_params(labelsize = 8, size = 5)

plt.annotate("Time: " + time_string,
xy=[0, 1.01*tank_height/sc[scale]*LF], annotation_clip=False,
size = 9)

# Export
plt.subplots_adjust(left = 0.15, right = 0.85, top = 0.94, bottom = 0.12)
#plt.savefig('test.png', bbox_inches='tight')
plt.savefig('test.png')
# Export figure as svg for Inkscape edition
plt.savefig(export_path+'/fig10_canvas.svg')

## 2.Velocity colour bar

v = np.array([[1e-4, 3e-3, 3e-2, 3e-1, 3.3]])

# Normalise colour range to a lognorm scale

img = plt.imshow(v, cmap="viridis", norm = matplotlib.colors.LogNorm())
# img = plt.imshow(x, cmap="viridis")
img.set_visible(False)
# Set ticks as extra parameter
cbar = plt.colorbar(orientation="vertical", shrink = 0.6, ticks=v[0])
img.figure.axes[1].tick_params(axis="y", labelsize = 7)

# Manual colorbar Tick Labelling
cbar.ax.set_yticklabels([r"$10^{-4}$", r"$10^{-3}$",
 r"$10^{-2}$", r"$10^{-1}$", r"3.3"])

# plt.savefig('test.png', bbox_inches='tight')
plt.savefig(export_path+'/fig10_color_bar_v.svg', bbox_inches='tight')

## 3. Temperature colour_bar
plt.figure(figsize=[width,height])

# temp = np.linspace(77.6, 78.3, 8)
temp = np.array([77.6, 77.7, 77.9, 78.1, 78.3])

img = plt.imshow([temp], cmap="inferno")
img.set_visible(False)

# Set ticks as extra parameter
cbar = plt.colorbar(orientation="vertical", shrink = 0.6, ticks=temp)
img.figure.axes[1].tick_params(axis="y", labelsize = 7)

# Manual colorbar Tick Labelling
#cbar.ax.set_yticklabels([r"$10^{-4}$", r"$10^{-3}$",
# r"$10^{-2}$", r"$10^{-1}$", r"3.3"])

# plt.savefig('test.png', bbox_inches='tight')
plt.savefig(export_path+'/fig10_color_bar_temp.svg', bbox_inches='tight')