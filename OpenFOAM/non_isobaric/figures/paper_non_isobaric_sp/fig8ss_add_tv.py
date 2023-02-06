''' This script calculates the error obtained by approximating the
vapour density by the density evaluated at the average vapour temperature. 

The case LF = 0.30 from Kang (K3) is selected. The hypothesis is
that the maximum error is obtained at the highest temperature


'''

# Data processing
import pandas as pd

# Trapezoidal rule to calculate integrals
import numpy as np

# Gas constant
R = 8.314 # J mol^-1 K^-1

# Import vapour temperature
df_mod = pd.read_csv('Kang_LF_50_vap_temp_mod.csv')

# Import pressure
p_mod = pd.read_csv('Kang_LF_50_mod.csv')

# Blatant initial p approximation
p_mod['Time / s'][0] = 0
print(p_mod)

# Extract time labels
t_labels = df_mod.columns[1:]

# Calculate average vapour temperature

# Initialise temperature and density arrays
tv_av_l = []
rho_approx_l = []
rho_exact_l = []
p_l = []

for t in t_labels:
    # Extract vapour height coordinates
    zv = df_mod['z'].values

    # Vapour temperature
    tv = df_mod[t]

    # Calculate average vapour temperature
    tv_av = 1/(zv[-1]-zv[0]) * np.trapz(tv,zv)
    
    # Find the modelled pressure
    p = p_mod[p_mod['Time / s'] == int(t)].values[0][1]

    # pressure debug
    print("p = %.3f Pa " % p)
    # rho_approx
    rho_approx_l.append(p/(R*tv_av))

    # Exact calculation of average vapour density
    rho_exact_l.append(1/(zv[-1]-zv[0]) * np.trapz(p/(R*tv), zv))

    # Append average vapour temperature and pressure
    tv_av_l.append(tv_av)
    p_l.append(p)

    
# print("rho_approx", rho_approx_l)
# print("rho_approx", rho_exact_l)
df = pd.DataFrame({'tv_av':tv_av_l, 'p':p_l, 'rho_app':rho_approx_l, 'rho_exact': rho_exact_l})

# Calculate error as (rho_app - rho_exact)/rho_exact
df['error'] = (df['rho_app'] - df['rho_exact'])/df['rho_exact']

# The maximum error was found for LF = 0.50

df.to_csv('fig8_tv_av_err.csv')