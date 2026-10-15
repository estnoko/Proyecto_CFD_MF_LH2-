#!/usr/bin/env python3
"""Build a VoF + conjugate-wall case of one Aydelott (1967) test from tests/<test>.json.

    python3 build_aydelott.py tests/<test>.json <case_dir> --mesh coarse|medium|fine [--np 4]

Reuses the validated numerics of cvof/template (as build_cvof_from_ee.py does) and adds:
  * the sphere-wedge mesh (make_sphere_wedge.py) with heater patches wallNorth/Equator/South;
  * fluid properties of H2 at the initial saturation state from CoolProp (liquid density linear
    in T, constant cp, mu, k; vapour Peng-Robinson with constant cp; latent heat via Href);
  * Antoine coefficients fitted to CoolProp T_s(p) over p0 .. 3 p0 (printed fit error);
  * solid external BCs: fixed heat flux per heater patch (externalWallHeatFluxTemperature).
Refuses to build while the test file has any TO-FILL.
Mesh levels (3-mesh study, SM2): coarse na=24, medium na=34, fine na=48 (ratio ~1.41 in 2-D).
"""
import argparse, json, os, re, shutil, subprocess, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
TEMPLATE = os.path.normpath(os.path.join(HERE, "..", "..", "cvof", "template"))
LEVELS = {"coarse": (24, 18, 4), "medium": (34, 25, 6), "fine": (48, 36, 8)}


def todo(d, path=""):
    out = []
    if isinstance(d, dict):
        for k, v in d.items():
            if not k.startswith("_"):
                out += todo(v, f"{path}.{k}")
    elif isinstance(d, list):
        for i, v in enumerate(d):
            out += todo(v, f"{path}[{i}]")
    elif isinstance(d, str) and "TO-FILL" in d:
        out.append(path)
    return out


def props(fluid, p0):
    import CoolProp.CoolProp as CP
    Ts = CP.PropsSI("T", "P", p0, "Q", 0, fluid)
    g = lambda k, q: CP.PropsSI(k, "P", p0, "Q", q, fluid)
    dT = 0.5
    rl1 = CP.PropsSI("D", "T", Ts - dT, "P", p0 * 1.01, fluid); rl0 = g("D", 0)
    b1 = (rl0 - rl1) / dT; b0 = rl0 - b1 * Ts               # rho_L = b0 + b1 T
    M = CP.PropsSI("M", fluid) * 1e3
    out = dict(Ts=Ts, M=M, rhoL=(b0, b1), cpL=g("C", 0), muL=g("V", 0), kL=g("L", 0),
               cpV=g("C", 1), muV=g("V", 1), kV=g("L", 1), hfg=g("H", 1) - g("H", 0),
               Tc=CP.PropsSI("Tcrit", fluid), Pc=CP.PropsSI("pcrit", fluid),
               Vc=M / CP.PropsSI("rhocrit", fluid), omega=CP.PropsSI("acentric", fluid))
    ps = np.linspace(p0, 3 * p0, 40); T = np.array([CP.PropsSI("T", "P", p, "Q", 0, fluid) for p in ps])
    # ln p = A + B/(T + C): fit C by scan, A,B linear
    best = None
    for C in np.linspace(-10, 20, 601):
        X = np.c_[np.ones_like(T), 1 / (T + C)]; co, *_ = np.linalg.lstsq(X, np.log(ps), rcond=None)
        e = np.max(np.abs(co[1] / (np.log(ps) - co[0]) - C - T))
        if best is None or e < best[0]:
            best = (e, co[0], co[1], C)
    out["antoine"] = best[1:]; out["antoine_err_K"] = best[0]
    return out


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("test"); ap.add_argument("case")
    ap.add_argument("--mesh", default="medium", choices=LEVELS); ap.add_argument("--np", type=int, default=4)
    a = ap.parse_args()
    J = json.load(open(a.test)); miss = todo(J)
    if miss:
        sys.exit("refusing to build: TO-FILL entries remain:\n  " + "\n  ".join(miss))
    T = J["tank"]; fluid = J["fluid"].split()[0]; p0 = float(J["p0_Pa"])
    P = props(fluid, p0)
    print(f"{fluid} at {p0:g} Pa: Ts {P['Ts']:.4f} K, hfg {P['hfg']:.0f} J/kg, Antoine fit error "
          f"{1e3*P['antoine_err_K']:.2f} mK")
    dst = os.path.abspath(a.case); shutil.copytree(TEMPLATE, dst)
    na, nr, nw = LEVELS[a.mesh]
    R, t = float(T["inner_radius_m"]), float(T["wall_thickness_m"])
    bmd = subprocess.run([sys.executable, os.path.join(HERE, "make_sphere_wedge.py"), "--R", str(R), "--t", str(t),
                          "--na", str(na), "--nr", str(nr), "--nw", str(nw),
                          "--split", str(J["heater_boundary_latitude_deg"])], capture_output=True, text=True, check=True).stdout
    open(f"{dst}/system/blockMeshDict", "w").write(bmd)
    # liquid level: sphere cap volume fraction -> z_int (sphere centre at z = 0)
    f = float(J["fill_fraction"]); from scipy.optimize import brentq
    cap = lambda h: np.pi * h * h * (3 * R - h) / 3 / (4 / 3 * np.pi * R ** 3) - f
    zi = brentq(cap, 0, 2 * R) - R
    print(f"fill {f} -> interface z = {zi:+.5f} m (centre 0)")
    open(f"{dst}/README.md", "w").write(
        f"# Aydelott (1967) test {J['test']} ({J['heating']} heating), mesh {a.mesh}\n\nBuilt by build_aydelott.py from {a.test}.\n"
        f"p0 {p0} Pa, Ts {P['Ts']:.4f} K, fill {f} (z_int {zi:+.5f} m), q {J['q_W_m2']} W/m2.\n"
        f"Properties: CoolProp {fluid} at saturation {P}.\n\n"
        "STILL TO DO BY HAND (first build, review with Felipe): thermophysicalProperties.liquid/gas from the\n"
        "numbers above, solid properties, solid BCs (externalWallHeatFluxTemperature, mode flux, per heater\n"
        "patch), setFields/setExprFields at z_int, probes. Then sbatch (never the login node).\n")
    json.dump({k: (list(v) if isinstance(v, tuple) else v) for k, v in P.items()}, open(f"{dst}/properties.json", "w"), indent=1)
    print(f"built mesh + property set in {dst}; finish the dictionaries listed in its README")


if __name__ == "__main__":
    main()
