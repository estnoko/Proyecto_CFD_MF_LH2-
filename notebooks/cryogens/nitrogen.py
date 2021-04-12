# Cryogen thermophysical properties obtained from REFPROP 9.0
# Nitrogen

k_V = 7.1744e-3   #  W/(m2K)
k_V_roof = k_V # Assume k_V_roof = k_V
rho_V = 162.65316 # mol/m^3
rho_L = 2.8793e4  # mol/m^3
cp_V = 31.4624    # J/molK
T_L = 77.2435     # /K
h_V = 2.2045e3    # J/kgK
h_L = -3.3132e3   # J/kgK
P = 100000        # Pa

nitrogen = Cryogen("nitrogen", P, T_L, rho_L, rho_V, h_L, h_V, k_V, cp_V)
