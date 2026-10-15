#!/usr/bin/env python3
"""
Actual wall heat-flux partition for the multiphase LF_95 solid wall, from the
wallHeatFlux function object (integrals over the solid patches).

  tankWall+bottom+top   = heat entering the steel from ambient (via U_ext)
  solid_to_cryogen      = heat leaving the steel into the cryogen fluid
  difference            = rate of energy stored in the wall (=> wall warming)
"""
import numpy as np, pandas as pd, matplotlib.pyplot as plt

MP = "/home/fhuerta/antonia_camilo/cryo-foam/OpenFOAM/non_isobaric/multiphase/Kang/tank_h2/LF_95_n3_H2"
df = pd.read_csv(f"{MP}/mp_wall_flux.csv").dropna().sort_values("time")

# convert wedge -> full tank (5 deg wedge => x72). Keep wedge basis but label clearly.
t   = df["time"].values
ext = (df["tankWall"] + df["bottom"] + df["top"]).values   # into steel from ambient
flu = -df["solid_to_cryogen"].values                       # steel -> fluid (sign flip)
sto = ext - flu                                             # stored in steel

# downsample for a clean line
def ds(a, n=400):
    idx = np.linspace(0, len(a) - 1, min(n, len(a))).astype(int)
    return a[idx]
t, ext, flu, sto = ds(t), ds(ext), ds(flu), ds(sto)

fig, ax = plt.subplots(figsize=(9, 5.5))
ax.plot(t, ext, color="#d62728", lw=2, label="ambient → steel  (tankWall+bottom+top)")
ax.plot(t, flu, color="#1f77b4", lw=2, label="steel → cryogen  (solid_to_cryogen)")
ax.plot(t, sto, color="#2ca02c", lw=2, ls="--", label="stored in steel  (warms the wall)")
ax.set_xlabel("time [s]")
ax.set_ylabel("heat rate [W]  (5° wedge)")
ax.set_title("Multiphase LF_95 — actual wall heat-flux partition")
ax.grid(alpha=0.3)
ax.legend(frameon=False)
ax.set_ylim(0, None)
fig.tight_layout()
out = f"{MP}/wall_flux_partition_MP.png"
fig.savefig(out, dpi=140)
print("saved", out)
print(f"\n@ t={t[-1]:.0f}s (wedge):  ambient->steel={ext[-1]:.2f} W,  steel->fluid={flu[-1]:.2f} W,  stored={sto[-1]:.2f} W")
print(f"  fraction of ambient heat reaching the fluid: {flu[-1]/ext[-1]*100:.0f}%")
