#!/usr/bin/env python3
"""Quick VoF (isoAdvector) vs Euler comparison at a matched time."""
import re, os, numpy as np, matplotlib.pyplot as plt

VOF = "/home/fhuerta/antonia_camilo/cryo-foam/OpenFOAM/non_isobaric/multiphase/Kang/tank_h2/LF_95_n3_H2_VoF"
EUL = "/home/fhuerta/antonia_camilo/cryo-foam/OpenFOAM/non_isobaric/multiphase/Kang/tank_h2/LF_95_n3_H2"
T = "0.5"

def rd(path):
    txt = open(path).read().split("boundaryField")[0]
    if "nonuniform" in txt:
        body = txt.split("(", 1)[1].rsplit(")", 1)[0]
        return np.array([float(x) for x in body.split()])
    m = re.search(r'uniform\s+([-\d.eE]+)', txt)
    return float(m.group(1))

def region(base, reg):
    d = f"{base}/{T}/{reg}"
    return d

# --- cryogen fields ---
vz  = rd(f"{VOF}/{T}/cryogen/Cz")
val = rd(f"{VOF}/{T}/cryogen/alpha.liquid"); vag = 1.0 - val
vT  = rd(f"{VOF}/{T}/cryogen/T")

ez  = rd(f"{EUL}/{T}/cryogen/Cz")
eag = rd(f"{EUL}/{T}/cryogen/alpha.gas"); eal = 1.0 - eag
eTl = rd(f"{EUL}/{T}/cryogen/T.liquid")
eTg = rd(f"{EUL}/{T}/cryogen/T.gas")

# --- bulk temperatures (liquid-fraction / gas-fraction weighted) ---
def wavg(x, w): return float(np.sum(x*w)/np.sum(w)) if np.sum(w) > 1e-12 else float("nan")
vTl = wavg(vT, val); vTg = wavg(vT, vag)
eTl_a = wavg(eTl, eal); eTg_a = wavg(eTg, eag)
# wall
vTw = float(np.mean(rd(f"{VOF}/{T}/solid/T")))
eTw = float(np.mean(rd(f"{EUL}/{T}/solid/T")))

# --- interface sharpness: fraction of cells with 0.01 < alpha_liq < 0.99 ---
def ifrac(al): return float(np.mean((al > 0.01) & (al < 0.99)))
print(f"=== VoF vs Euler @ t={T}s ===")
print(f"{'':14}{'VoF(isoAdv)':>14}{'Euler':>12}")
print(f"{'T_liquid [K]':14}{vTl:14.5f}{eTl_a:12.5f}")
print(f"{'T_vapour [K]':14}{vTg:14.5f}{eTg_a:12.5f}")
print(f"{'T_wall   [K]':14}{vTw:14.5f}{eTw:12.5f}")
print(f"{'T_min/T_max':14}{f'{vT.min():.3f}/{vT.max():.3f}':>14}{f'{min(eTl.min(),eTg.min()):.3f}/{max(eTl.max(),eTg.max()):.3f}':>12}")
print(f"{'interface frac':14}{ifrac(val):14.4f}{ifrac(eal):12.4f}   (lower = sharper)")
try:
    ia = rd(f"{VOF}/{T}/cryogen/interfaceArea")
    print(f"VoF interfaceArea (sum) = {np.sum(ia):.3e};  mDot_v sum = {np.sum(rd(f'{VOF}/{T}/cryogen/mDot_v')):.3e}")
except Exception:
    pass

# --- plots ---
fig, ax = plt.subplots(1, 2, figsize=(12, 5.5))
# interface: alpha.liquid vs z (zoom near the ~13 m interface)
o = np.argsort(vz); ax[0].plot(val[o], vz[o], '.', ms=2, color="#1f77b4", label="VoF (isoAdvector)")
o = np.argsort(ez); ax[0].plot(eal[o], ez[o], '.', ms=2, color="#d62728", label="Euler")
ax[0].set_ylim(12.8, 13.6); ax[0].set_xlabel("alpha.liquid"); ax[0].set_ylabel("z [m]")
ax[0].set_title("Interface sharpness @ t=0.5 s"); ax[0].legend(); ax[0].grid(alpha=.3)
# temperature vs z (mixture / phase)
ax[1].plot(vT, vz, '.', ms=2, color="#1f77b4", label="VoF  T")
ax[1].plot(np.where(eal>0.5, eTl, eTg), ez, '.', ms=2, color="#d62728", label="Euler T(phase)")
ax[1].set_xlabel("T [K]"); ax[1].set_ylabel("z [m]"); ax[1].set_title("Vertical T profile @ t=0.5 s")
ax[1].legend(); ax[1].grid(alpha=.3)
fig.tight_layout()
out = f"{VOF}/compare_vof_euler_t0.5.png"
fig.savefig(out, dpi=140); print("saved", out)
