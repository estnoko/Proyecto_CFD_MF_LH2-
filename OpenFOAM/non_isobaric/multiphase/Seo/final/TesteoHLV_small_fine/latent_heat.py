# Calculates the latent heat of vaporisation
# from mesh parameters and outlet velocities

# Import modules
import pandas as pd
import matplotlib.pyplot as plt

pp_prefix = "postProcessing/cryogen/topFlow/"
pp_fname = "0/surfaceFieldValue_0.dat"
pp_path = pp_prefix + pp_fname
pd.read_csv(pp_path)

import pandas as pd

# Read the raw data (adjust the separator and column names if needed)
df = pd.read_csv(pp_path, 
                 sep='\t', 
                 header=None, 
                 names=['time', 'velocity'], skiprows=5)

# Remove parentheses and split the velocity into components
df[['v_x', 'v_y', 'v_z']] = df['velocity'].str.strip('()').str.split(expand=True).astype(float)

# Drop the original velocity column if you no longer need it
df.drop(columns='velocity', inplace=True)

# Preview the result
print(df.tail())

# Plotting
import matplotlib.pyplot as plt
plt.plot(df['time'], df['v_z'])
plt.xlabel('Time / s')
plt.ylabel(r'$v_z$, m/s')
plt.grid()
plt.savefig("v_z.png", bbox_inches='tight')
#plt.show()


# Outlet gas velocity at the last timestep
v_z =  df['v_z'].iloc[-1]
U = 0.09023 # Wall heat transfer coefficient - insulation and external air

T_wa = 77.622
T_air = 573.15 # K, established in 0/solid/T.bottom

# Ratio of bottom to top diameters
r_d = 2

# Ideal gas density, needs to be improved
rhom = (101325/(8.314 * 77.622))
MW_N2 = 28.0135/1000 # in kg/mol
rho = rhom * (MW_N2) # convert from mol/m^3 to kg/m^3

dH_LV = U * (T_air - T_wa)/(rho * v_z) *r_d**2
print("dH_LV = %.3f J/kg" % dH_LV)