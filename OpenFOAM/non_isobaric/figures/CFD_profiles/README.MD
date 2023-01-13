### CFD Profiles

OpenFOAM provides powerful CFD capabilities. However, Paraview visualisations
are not publication ready and extra image edition is required.

This folder contain a series of convenience code to improve the visualisations
of temperature and velocity profiles obtained with OpenFOAM. In particular,
the grid canvas of TU profiles will be improved.

### Useful links

Colorbar Tick Labelling:

https://matplotlib.org/stable/gallery/ticks/colorbar_tick_labelling_demo.html

### Production of figures 10-13

1. Open paraview, navigate to the case directory and produce a .pvsm file for t_f/10 and t_f.
2. Visualise the temperature profile as a solid colour with inferno pallete, and the velocity profiles in glyphs.
3. Use a log-scale for velocity to clearly identify areas of high and low velocity that naturally arise owing natural convection
4. Export the figures for t_f/10 and t_f
5. Create Canvas and colour bars. Manually input minimum and maximum velocities and ticks in the canvas_generator function.

