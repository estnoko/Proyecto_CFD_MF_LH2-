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
export_path = '/mnt/c/Users/Felipe Huerta/OneDrive - Universidad Católica de Chile/Research/cryogenic_storage/4_self-pressurization/figures/fig10_seo_LF70_TU/'

# Define figure name
fig_name = "fig10"

# Velocities
v = np.array([[1e-4, 1e-3, 1e-2, 1e-1, 8.1]])

# Velocity labels - log scale
v_yticks = [r"$10^{-4}$", r"$10^{-3}$", r"$10^{-2}$", r"$10^{-1}$", r"%.1f"%(v[0][-1])]

# Liquid temperatures
temp = np.array([77.7, 77.8, 77.9, 78, 78.1, 78.2]) 

# Initialise figure based on 9 cm for single column figure Elsevier specification
# https://www.elsevier.com/authors/policies-and-guidelines/artwork-and-media-instructions/artwork-sizing

# Matplotlib receives the dimensions in inches, so dividing by 2.54 is required

def canvas_plot(R, tank_height, LF, time_string, fig_name, v, v_yticks, temp):

  # Dictionary for scale visualisation change
  scale = "cm"
  sc = {"m":1, "cm":0.01,"mm":0.01}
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

  plt.savefig(export_path+ fig_name +"_canvas.svg")

  ## 2.Velocity colour bar
  # Normalise colour range to a lognorm scale

  img = plt.imshow(v, cmap="viridis", norm = matplotlib.colors.LogNorm())
  # img = plt.imshow(x, cmap="viridis")
  img.set_visible(False)
  # Set ticks as extra parameter
  cbar = plt.colorbar(orientation="vertical", shrink = 0.6, ticks=v[0])
  img.figure.axes[1].tick_params(axis="y", labelsize = 7)

  # Manual colorbar Tick Labelling

  cbar.ax.set_yticklabels(v_yticks)

  # Save velocity colour bar
  plt.savefig(export_path + fig_name + '_color_bar_v.svg', bbox_inches='tight')

  # 3. Produce Temperature colour_bar
  plt.figure(figsize=[width,height])

  # Create the colour bar only by creating the image and colour bar and then removing the image.
  img = plt.imshow([temp], cmap="inferno")
  img.set_visible(False)

  # Set ticks as extra parameter
  cbar = plt.colorbar(orientation="vertical", shrink = 0.6, ticks=temp)
  img.figure.axes[1].tick_params(axis="y", labelsize = 7)

  # plt.savefig('test.png', bbox_inches='tight')
  plt.savefig(export_path + fig_name + '_color_bar_temp.svg', bbox_inches='tight')

# Global parameters

# Define path to export the figure
export_path = '/mnt/c/Users/Felipe Huerta/OneDrive - Universidad Católica de Chile/Research/cryogenic_storage/4_self-pressurization/figures/fig10_seo_LF70_TU/'

# Seo simulations
R = 0.1005 # Tank radius / m
tank_height = 0.212727 # Tank height / m

##  LF = 0.70
LF = 0.7 # Initial liquid filling / 

### fig10_a: LF = 0.70, t = 360s
fig_name = "fig10_a"
time_string = "360 s" # Simulation time as a string to deal with comma separators and different scales

# Velocities
v = np.array([[1e-4, 1e-3, 1e-2, 1e-1, 8.1]])

# Velocity labels - log scale
v_yticks = [r"$10^{-4}$", r"$10^{-3}$", r"$10^{-2}$", r"$10^{-1}$", r"%.1f"%(v[0][-1])]

# Liquid temperatures
temp = np.array([77.7, 77.8, 77.9, 78, 78.1, 78.2]) 

canvas_plot(R, tank_height, LF, time_string, fig_name, v, v_yticks, temp)

### fig10_b

### fig10_a: LF = 0.70, t = 3600s
fig_name = "fig10_b"
time_string = "3600 s" # Simulation time as a string to deal with comma separators and different scales
v = np.array([[1e-4, 1e-3, 1e-2, 1e-1, 5.6]])
v_yticks = [r"$10^{-4}$", r"$10^{-3}$", r"$10^{-2}$", r"$10^{-1}$", r"%.1f"%(v[0][-1])]
temp = np.array([78.7, 79.2, 79.7, 80.2, 80.7]) 

canvas_plot(R, tank_height, LF, time_string, fig_name, v, v_yticks, temp)

# fig 11: LF = 0.30
# Define path to export the figure
export_path = '/mnt/c/Users/Felipe Huerta/OneDrive - Universidad Católica de Chile/Research/cryogenic_storage/4_self-pressurization/figures/fig11_seo_LF30_TU/'


## fig11a: LF = 0.30
fig_name = "fig11_a"
LF = 0.3
v = np.array([[1e-4, 1e-3, 1e-2, 1e-1, 4.5]])
time_string = "360 s" # Simulation time as a string to deal with comma separators and different scales
v_yticks = [r"$10^{-4}$", r"$10^{-3}$", r"$10^{-2}$", r"$10^{-1}$", r"%.1f"%(v[0][-1])]
temp = np.array([77.7, 77.8, 77.9]) 
canvas_plot(R, tank_height, LF, time_string, fig_name, v, v_yticks, temp)

# fig11b: LF = 0.30, t = 3600 s
fig_name = "fig11_b"
LF = 0.3
v = np.array([[1e-4, 1e-3, 1e-2, 1e-1, 4.5]])
time_string = "3600 s" # Simulation time as a string to deal with comma separators and different scales
v_yticks = [r"$10^{-4}$", r"$10^{-3}$", r"$10^{-2}$", r"$10^{-1}$", r"%.1f"%(v[0][-1])]
temp = np.array([78.2, 78.4, 78.6, 78.8, 79, 79.3]) 
canvas_plot(R, tank_height, LF, time_string, fig_name, v, v_yticks, temp)