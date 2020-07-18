# Compares latent heat calculation
# Define heat of formation
h_f = -1.3435e7
# Define specific heat capacity
c_p = 1857.8
# Define reference temperature
temp_ref = 273.15 + 25
# Define T_gas
temp_gas = 350
# Calculate gas enthalpy
h_gas = h_f + c_p * (temp_gas - temp_ref)
# Print enthalphy
print("H = %.3f J/kg " % h_gas)
