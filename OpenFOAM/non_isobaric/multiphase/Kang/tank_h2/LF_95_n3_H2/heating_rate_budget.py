#!/usr/bin/env python3
"""
Quantify how fast each reservoir (liquid, vapour, wall) heats up in the
single-phase vs multiphase LF_95 models, to attribute the liquid-heating gap
between (i) the vapour/interface path and (ii) the wall path.
"""
import numpy as np, pandas as pd

SP = "/home/fhuerta/antonia_camilo/cryo-foam/OpenFOAM/non_isobaric/singlephase/Kang/neq_new_etawall/LF_95"
MP = "/home/fhuerta/antonia_camilo/cryo-foam/OpenFOAM/non_isobaric/multiphase/Kang/tank_h2/LF_95_n3_H2"


def read_dat(path):
    t, v = [], []
    for line in open(path):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        p = line.split()
        try:
            t.append(float(p[0])); v.append(float(p[1]))
        except (ValueError, IndexError):
            pass
    return np.array(t), np.array(v)


def slope(t, v, t1):
    m = (t >= 0) & (t <= t1)
    return np.polyfit(t[m], v[m], 1)[0] if m.sum() > 2 else np.nan


# single-phase (may be the old 80 s dataset if the 600 s run hasn't caught up)
sp_tl = read_dat(f"{SP}/postProcessing/Tl_average/0/volFieldValue.dat")
sp_tv = read_dat(f"{SP}/postProcessing/Tv_average/0/volFieldValue.dat")
sp_tw = read_dat(f"{SP}/processor0/postProcessing/T_wall_average/0/volFieldValue.dat")
sp_p  = read_dat(f"{SP}/postProcessing/p_average/0/volFieldValue.dat")

mp = pd.read_csv(f"{MP}/multiphase_results.csv").sort_values("Time")
mt = mp["Time"].values

T = min(sp_tl[0].max(), mt.max())
print(f"comparison window: 0 - {T:.0f} s\n")

rows = [
    ("T_L  [mK/s]", slope(*sp_tl, T),  slope(mt, mp["Tl_average"].values, T)),
    ("T_V  [mK/s]", slope(*sp_tv, T),  slope(mt, mp["Tv_average"].values, T)),
    ("T_wall[mK/s]", slope(*sp_tw, T), slope(mt, mp["T_wall_average"].values, T)),
    ("dP/dt [Pa/s]", slope(*sp_p, T),  slope(mt, mp["P_average"].values, T)),
]
print(f"{'quantity':>13} {'single-phase':>13} {'multiphase':>12} {'MP/SP':>8}")
for name, s, m in rows:
    sc = 1e3 if name.startswith("T") else 1.0
    print(f"{name:>13} {s*sc:13.4f} {m*sc:12.4f} {m/s if s else float('nan'):8.2f}")

# --- liquid net heat rate (energy budget) ---
Cp = 15547.7 / 2.01588 * 1000  # J/kg/K ? -> use cp[J/mol/K]*1000/MW; here Cp already ~ use Cv? keep proxy
# Cp for LH2 ~ 9800 J/kg/K near 30 K; use a representative value
Cp_L = 9800.0
rho_L = 51.3417
# single-phase liquid volume (wedge) reported by the Tl_average function object
V_liq_wedge = 0.8234  # m3
mL = rho_L * V_liq_wedge
print("\nLiquid net heating rate  Q_L = m_L * Cp_L * dT_L/dt  (wedge basis):")
for name, arr in [("single-phase", sp_tl), ("multiphase", (mt, mp["Tl_average"].values))]:
    dTdt = slope(arr[0], arr[1], T)
    print(f"  {name:12s}: dT_L/dt={dTdt*1e3:.4f} mK/s  ->  Q_L ~ {mL*Cp_L*dTdt:.3f} W (wedge)")
