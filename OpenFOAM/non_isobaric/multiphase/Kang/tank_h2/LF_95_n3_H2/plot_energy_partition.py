import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import os

# Physical constants for the wedge geometry
U_ext_bot = 3.12
U_ext_side = 0.21
A_bot = 0.00532
A_side = 0.1226
A_top = 0.00532
T_air = 298.15

# Thermal masses (J/K)
# Solid wall: rho = 7900 kg/m3, Cp = 500 J/kgK, V = 0.002769 m3
C_solid = 7900.0 * 500.0 * 0.00276903

# Liquid hydrogen: rho = 70.85 kg/m3, Cp = 9660 J/kgK, V = 0.06814 m3 (95% of 0.071735 m3)
C_liquid = 70.85 * 9660.0 * (0.071735 * 0.95)

# Load multiphase results
df_mp = pd.read_csv('multiphase_results.csv')

# Load single-phase results
from compare_models import load_singlephase_data
df_sp = load_singlephase_data()

# Find common time range
max_t = min(df_mp['Time'].max(), df_sp['Time'].max())
times = np.arange(2.0, max_t - 2.0, 1.0)

# Interpolate onto aligned time grid
T_wall_mp = np.interp(times, df_mp['Time'], df_mp['T_wall_average'])
T_liq_mp = np.interp(times, df_mp['Time'], df_mp['Tl_average'])

T_wall_sp = np.interp(times, df_sp['Time'], df_sp['T_wall_average'])
T_liq_sp = np.interp(times, df_sp['Time'], df_sp['Tl_average'])

# Compute derivatives (central difference)
dT_wall_mp_dt = np.gradient(T_wall_mp, times)
dT_liq_mp_dt = np.gradient(T_liq_mp, times)

dT_wall_sp_dt = np.gradient(T_wall_sp, times)
dT_liq_sp_dt = np.gradient(T_liq_sp, times)

# Calculate Heat Rates (W)
# 1. External heat ingress
UA_eff = U_ext_bot * A_bot + U_ext_side * (A_side + A_top)
Q_ext_mp = UA_eff * (T_air - T_wall_mp)
Q_ext_sp = UA_eff * (T_air - T_wall_sp)

# 2. Accumulated in the solid wall
Q_accum_mp = C_solid * dT_wall_mp_dt
Q_accum_sp = C_solid * dT_wall_sp_dt

# 3. Transferred to liquid phase
Q_liq_mp = C_liquid * dT_liq_mp_dt
Q_liq_sp = C_liquid * dT_liq_sp_dt

# 4. Transferred to vapour/interface (remainder)
Q_vap_mp = Q_ext_mp - Q_accum_mp - Q_liq_mp
Q_vap_sp = Q_ext_sp - Q_accum_sp - Q_liq_sp

# Apply smoothing filter (running average) to reduce derivative noise
def smooth(y, box_pts):
    box = np.ones(box_pts)/box_pts
    y_smooth = np.convolve(y, box, mode='same')
    # Fix boundaries
    y_smooth[:box_pts] = y[:box_pts]
    y_smooth[-box_pts:] = y[-box_pts:]
    return y_smooth

Q_accum_mp = smooth(Q_accum_mp, 3)
Q_liq_mp = smooth(Q_liq_mp, 3)
Q_vap_mp = Q_ext_mp - Q_accum_mp - Q_liq_mp

Q_accum_sp = smooth(Q_accum_sp, 3)
Q_liq_sp = smooth(Q_liq_sp, 3)
Q_vap_sp = Q_ext_sp - Q_accum_sp - Q_liq_sp

# Calculate Partitioning Percentages
pct_accum_mp = 100 * Q_accum_mp / Q_ext_mp
pct_fluid_mp = 100 * (Q_ext_mp - Q_accum_mp) / Q_ext_mp

pct_accum_sp = 100 * Q_accum_sp / Q_ext_sp
pct_fluid_sp = 100 * (Q_ext_sp - Q_accum_sp) / Q_ext_sp

# Plotting
fig, axs = plt.subplots(3, 1, figsize=(8, 12), sharex=True)

# Colors
colors = {
    'ext': '#525252',
    'accum': '#d95f02', # orange
    'fluid': '#1f78b4' # blue
}

# Subplot 1: External heat ingress comparison
axs[0].plot(times, Q_ext_mp, label='Multiphase', color='#ca0020', linewidth=2.5)
axs[0].plot(times, Q_ext_sp, label='Single-phase', color='#0571b0', linewidth=2, linestyle='--')
axs[0].set_title('Total External Heat Ingress (W)')
axs[0].set_ylabel('Heat Rate (W)')
axs[0].grid(True, linestyle=':', alpha=0.6)
axs[0].legend()

# Subplot 2: Multiphase energy partition
axs[1].stackplot(times, pct_accum_mp, pct_fluid_mp, 
                 labels=['Accumulated in Wall', 'Transferred to Fluids (Liquid + Vapour)'],
                 colors=[colors['accum'], colors['fluid']], alpha=0.85)
axs[1].set_title('Multiphase Model Heat Partitioning (%)')
axs[1].set_ylabel('Percentage (%)')
axs[1].set_ylim(0, 100)
axs[1].grid(True, linestyle=':', alpha=0.6)
axs[1].legend(loc='upper left')

# Subplot 3: Single-phase energy partition
axs[2].stackplot(times, pct_accum_sp, pct_fluid_sp, 
                 labels=['Accumulated in Wall', 'Transferred to Fluids (Liquid + Vapour)'],
                 colors=[colors['accum'], colors['fluid']], alpha=0.85)
axs[2].set_title('Single-Phase Model Heat Partitioning (%)')
axs[2].set_xlabel('Time (s)')
axs[2].set_ylabel('Percentage (%)')
axs[2].set_ylim(0, 100)
axs[2].grid(True, linestyle=':', alpha=0.6)
axs[2].legend(loc='upper left')

plt.tight_layout()
plt.savefig('energy_partition.png', dpi=300)
print("Saved energy partition plot to energy_partition.png")

# Print values for markdown table
for t_val in [10.0, 20.0, 30.0]:
    if t_val < max_t - 2.0:
        idx = np.argmin(np.abs(times - t_val))
        print(f"VAL|{t_val}|{Q_ext_mp[idx]:.3f}|{pct_accum_mp[idx]:.1f}|{pct_fluid_mp[idx]:.1f}|{Q_ext_sp[idx]:.3f}|{pct_accum_sp[idx]:.1f}|{pct_fluid_sp[idx]:.1f}")
