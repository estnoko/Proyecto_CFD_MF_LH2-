#!/usr/bin/env python3
"""
Compare the near-wall buoyancy from the thin wall gas layer (bubbles) against
the thermal (Boussinesq) buoyancy for the LF_95 H2 tank.

Boussinesq body force per unit volume (deficit vs reference):
  thermal : rho_L * g * beta * dT
  gas     : g * alpha_g * (rho_L - rho_g)      [mixture density deficit]

So an equivalent "buoyancy superheat" of the gas layer is
  dT_equiv = alpha_g * (rho_L - rho_g) / (rho_L * beta)
"""
import numpy as np

g      = 9.81
beta   = 0.072295          # 1/K  (H2 near 30.5 K, from transportProperties)
rho_L  = 51.3417           # kg/m3 (liquid)
MW     = 2.01588e-3        # kg/mol
rho_gas_molar = 3474.0     # mol/m3 (from solver log)
rho_g  = rho_gas_molar * MW  # kg/m3 (vapour)

dT_wall = 0.056            # K, bulk wall-to-liquid superheat at t=80 s

print(f"rho_L = {rho_L:.2f} kg/m3,  rho_g = {rho_g:.3f} kg/m3,  (rho_L-rho_g)/rho_L = {(rho_L-rho_g)/rho_L:.3f}")
print(f"beta  = {beta:.5f} 1/K,  wall superheat dT ~ {dT_wall:.3f} K\n")

a_thermal = g * beta * dT_wall
print(f"thermal buoyant accel a_th = g*beta*dT = {a_thermal:.4f} m/s^2\n")

print(f"{'alpha_g':>9} {'a_gas [m/s2]':>13} {'a_gas/a_th':>11} {'dT_equiv [K]':>13} {'x thermal':>10}")
for alpha in [0.001, 0.002, 0.0037, 0.005, 0.01]:
    a_gas = g * alpha * (rho_L - rho_g) / rho_L
    dT_eq = alpha * (rho_L - rho_g) / (rho_L * beta)
    print(f"{alpha:9.4f} {a_gas:13.4f} {a_gas/a_thermal:11.2f} {dT_eq:13.4f} {dT_eq/dT_wall:10.2f}")

print()
print("Interpretation:")
alpha = 0.0037
a_gas = g * alpha * (rho_L - rho_g) / rho_L
# buoyant plume velocity ~ sqrt(a*L); laminar free convection Nu ~ Ra^0.25 ~ a^0.25
u_ratio  = np.sqrt((a_thermal + a_gas) / a_thermal)
nu_ratio = ((a_thermal + a_gas) / a_thermal) ** 0.25
print(f"  With alpha_g={alpha} at the wall, total/thermal buoyancy = {(a_thermal+a_gas)/a_thermal:.2f}x")
print(f"  -> near-wall plume velocity  ~ x{u_ratio:.2f}  (scales as sqrt(a))")
print(f"  -> laminar free-conv Nu      ~ x{nu_ratio:.2f}  (scales as Ra^1/4 ~ a^1/4)")
