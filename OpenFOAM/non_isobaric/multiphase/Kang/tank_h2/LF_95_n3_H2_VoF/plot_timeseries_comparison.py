#!/usr/bin/env python3
"""
Time-series comparison of the VoF (isoAdvector, chtMultiRegionReactingInterIsoFoam)
and the Euler (chtMultiRegionTwoPhaseEulerFoam) LF_95 H2 tank models.

Plots vs time:  T_wall, T_liquid, T_vapour, pressure P, and evaporation rate.

All quantities are computed identically for both cases from the reconstructed
region fields (volume / phase-fraction weighted), so the two solvers are
compared like-for-like.  Run reconstructPar -allRegions + writeCellVolumes first
(the accompanying shell steps do this).
"""
import re, os, glob
import numpy as np
import matplotlib.pyplot as plt

VOF = "/home/fhuerta/antonia_camilo/cryo-foam/OpenFOAM/non_isobaric/multiphase/Kang/tank_h2/LF_95_n3_H2_VoF"
EUL = "/home/fhuerta/antonia_camilo/cryo-foam/OpenFOAM/non_isobaric/multiphase/Kang/tank_h2/LF_95_n3_H2"


def read_field(path, n=None):
    """Read an OpenFOAM scalar internalField (uniform or nonuniform)."""
    if not os.path.exists(path):
        return None
    txt = open(path).read()
    # strip // line comments so a commented-out internalField isn't matched
    txt = re.sub(r'//[^\n]*', '', txt)
    txt = txt.split("boundaryField")[0]
    if "nonuniform" in txt:
        body = txt.split("(", 1)[1].rsplit(")", 1)[0]
        return np.array([float(x) for x in body.split()])
    m = re.search(r'internalField\s+uniform\s+([-\d.eE]+)', txt)
    if m:
        v = float(m.group(1))
        return np.full(n, v) if n else v
    return None


def time_dirs(case):
    out = []
    for d in glob.glob(f"{case}/[0-9]*"):
        b = os.path.basename(d)
        try:
            out.append((float(b), b))
        except ValueError:
            pass
    return sorted(out)


def load_V(case, region):
    for _, tb in time_dirs(case):
        p = f"{case}/{tb}/{region}/V"
        if os.path.exists(p):
            return read_field(p)
    return None


def metrics(case, tb, Vc, Vs):
    d = f"{case}/{tb}"
    ag = read_field(f"{d}/cryogen/alpha.gas", len(Vc))
    if ag is None:
        al = read_field(f"{d}/cryogen/alpha.liquid", len(Vc))
        if al is None:
            return None
        ag = 1.0 - al
    # skip times whose field size doesn't match the (static) mesh V
    if np.ndim(ag) and len(ag) != len(Vc):
        return None
    al = 1.0 - ag
    Tl = read_field(f"{d}/cryogen/T.liquid", len(Vc))
    Tg = read_field(f"{d}/cryogen/T.gas", len(Vc))
    if Tl is None or Tg is None:
        T = read_field(f"{d}/cryogen/T", len(Vc))
        Tl = Tg = T
    p = read_field(f"{d}/cryogen/p", len(Vc))

    wl = al * Vc
    wg = ag * Vc
    TL = float(np.sum(Tl * wl) / np.sum(wl)) if np.sum(wl) > 1e-30 else np.nan
    TV = float(np.sum(Tg * wg) / np.sum(wg)) if np.sum(wg) > 1e-30 else np.nan
    vm = ag > 0.9
    P = float(np.sum(p[vm] * Vc[vm]) / np.sum(Vc[vm])) if (p is not None and vm.any()) else np.nan

    Ts = read_field(f"{d}/solid/T", len(Vs))
    TW = float(np.sum(Ts * Vs) / np.sum(Vs)) if Ts is not None else np.nan

    # Evaporation mass rate [kg/s, wedge]: net phase-change source integrated.
    evap = np.nan
    for fld, sign in [("mDot_v", 1.0), ("iDmdt.gasAndLiquid", 1.0)]:
        f = read_field(f"{d}/cryogen/{fld}", len(Vc))
        if f is not None:
            e = sign * float(np.sum(f * Vc))
            w = read_field(f"{d}/cryogen/wDmdt.gasAndLiquid", len(Vc))
            if w is not None:
                e += float(np.sum(w * Vc))
            evap = abs(e)
            break
    return dict(t=float(tb), TW=TW, TL=TL, TV=TV, P=P, evap=evap)


def series(case):
    Vc = load_V(case, "cryogen")
    Vs = load_V(case, "solid")
    if Vc is None or Vs is None:
        raise RuntimeError(f"cell volumes V not found for {case} (run writeCellVolumes)")
    rows = []
    for _, tb in time_dirs(case):
        m = metrics(case, tb, Vc, Vs)
        if m:
            rows.append(m)
    return {k: np.array([r[k] for r in rows]) for k in ["t", "TW", "TL", "TV", "P", "evap"]}


vof = series(VOF)
eul = series(EUL)

CV, CE = "#1f77b4", "#d62728"
panels = [("T_wall  [K]", "TW"), ("T_liquid  [K]", "TL"), ("T_vapour  [K]", "TV"),
          ("Pressure  [bar]", "P"), ("|Evaporation rate|  [kg/s, wedge]", "evap")]

fig, axes = plt.subplots(2, 3, figsize=(15, 8))
axes = axes.ravel()
for ax, (title, key) in zip(axes, panels):
    yv = vof[key] / 1e5 if key == "P" else vof[key]
    ye = eul[key] / 1e5 if key == "P" else eul[key]
    ax.plot(vof["t"], yv, "o-", color=CV, ms=4, label="VoF (isoAdvector)")
    ax.plot(eul["t"], ye, "s--", color=CE, ms=3, label="Euler")
    ax.set_title(title)
    ax.set_xlabel("time [s]")
    ax.grid(alpha=0.3)
    if key == "evap":
        ax.set_yscale("symlog", linthresh=1e-8)
    ax.legend(fontsize=8, frameon=False)
axes[-1].axis("off") if len(panels) < len(axes) else None
# limit x to the common window (VoF is the shorter run)
tmax = max(vof["t"].max(), 1e-9)
for ax in axes[:5]:
    ax.set_xlim(0, tmax)
fig.suptitle("LF_95 H2 tank — VoF vs Euler time-series comparison", y=1.01, fontsize=13)
fig.tight_layout()
out = f"{VOF}/timeseries_vof_euler.png"
fig.savefig(out, dpi=140, bbox_inches="tight")
print("saved", out)
print(f"\nVoF times: {vof['t']}")
print(f"@ t={vof['t'][-1]:.2f}s  VoF:  TW={vof['TW'][-1]:.4f}  TL={vof['TL'][-1]:.4f}  "
      f"TV={vof['TV'][-1]:.4f}  P={vof['P'][-1]:.1f}  evap={vof['evap'][-1]:.3e}")
