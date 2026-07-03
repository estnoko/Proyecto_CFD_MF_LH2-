#!/usr/bin/env python3
"""Interface sharpness at t=60s: isoAdvector VoF vs MULES vs Euler."""
import re, os, numpy as np, matplotlib.pyplot as plt

BASE = "/home/fhuerta/antonia_camilo/cryo-foam/OpenFOAM/non_isobaric/multiphase/Kang/tank_h2"
cases = {
    "isoAdvector VoF": (f"{BASE}/LF_95_n3_H2_VoF", "#1f77b4"),
    "MULES VoF":       (f"{BASE}/LF_95_n3_H2_MULES", "#2ca02c"),
    "Euler":           (f"{BASE}/LF_95_n3_H2", "#d62728"),
}
T = "60"

def rd(p):
    if not os.path.exists(p): return None
    t = re.sub(r'//[^\n]*', '', open(p).read()).split("boundaryField")[0]
    if "nonuniform" in t:
        return np.array([float(x) for x in t.split("(", 1)[1].rsplit(")", 1)[0].split()])
    m = re.search(r'internalField\s+uniform\s+([-\d.eE]+)', t)
    return float(m.group(1)) if m else None

fig, ax = plt.subplots(figsize=(7.5, 7))
# draw Euler first (dense, faint), VoF/MULES on top (prominent)
order = ["Euler", "MULES VoF", "isoAdvector VoF"]
styles = {"Euler": dict(ms=3, alpha=0.25, marker='.'),
          "MULES VoF": dict(ms=7, alpha=0.9, marker='s', mfc='none'),
          "isoAdvector VoF": dict(ms=5, alpha=0.9, marker='o')}
for name in order:
    case, col = cases[name]
    z = rd(f"{case}/{T}/cryogen/Cz")
    al = rd(f"{case}/{T}/cryogen/alpha.liquid")
    if al is None:
        al = 1.0 - rd(f"{case}/{T}/cryogen/alpha.gas")
    if z is None or al is None:
        print("skip", name); continue
    o = np.argsort(z)
    ax.plot(al[o], z[o], linestyle='none', color=col, label=f"{name} ({len(z)} cells)", **styles[name])

ax.set_ylim(13.2, 13.4)
ax.set_xlabel("alpha.liquid")
ax.set_ylabel("z [m]")
ax.set_title("Interface sharpness @ t=60 s\nsharp (isoAdvector) vs diffuse (MULES) vs Euler")
ax.grid(alpha=0.3)
ax.legend()
fig.tight_layout()
out = f"{BASE}/LF_95_n3_H2_VoF/interface_sharpness_t60.png"
fig.savefig(out, dpi=140)
print("saved", out)

# quantify: interface thickness = z-span where 0.05 < alpha < 0.95
for name, (case, col) in cases.items():
    z = rd(f"{case}/{T}/cryogen/Cz"); al = rd(f"{case}/{T}/cryogen/alpha.liquid")
    if al is None: al = 1.0 - rd(f"{case}/{T}/cryogen/alpha.gas")
    if z is None: continue
    m = (al > 0.05) & (al < 0.95)
    span = (z[m].max() - z[m].min()) if m.any() else 0.0
    print(f"{name:16s}: interface band (0.05<a<0.95) span = {span*1000:.0f} mm, {m.sum()} cells")
