#!/usr/bin/env python3
"""Generate blockMeshDict for a 2-D full circular cross-section of a spherical tank with conjugate wall
and a strictly horizontal block boundary at the liquid-vapour interface z = z_int.

Regions:
  - cryogen (8 blocks): Core Lower/Upper, East Fluid Lower/Upper, West Fluid Lower/Upper, North/South caps
  - solid   (6 blocks): East Solid Lower/Upper, West Solid Lower/Upper, North/South wall caps
"""
import argparse
import math

# Parametros geometricos y de mallado configurables por linea de comandos
ap = argparse.ArgumentParser()
ap.add_argument("--R", type=float, default=1.1, help="Inner sphere radius [m]")
ap.add_argument("--t", type=float, default=0.00208, help="Solid wall thickness [m]")
ap.add_argument("--z-int", type=float, default=-0.0146677, help="Initial liquid-vapour interface height [m]")
ap.add_argument("--nx", type=int, default=36, help="Horizontal cells across core [-A, +A]")
ap.add_argument("--nz-lo", type=int, default=24, help="Vertical cells in lower equatorial band [-A, z_int]")
ap.add_argument("--nz-up", type=int, default=24, help="Vertical cells in upper equatorial band [z_int, +A]")
ap.add_argument("--nr", type=int, default=20, help="Radial cells from core to inner wall")
ap.add_argument("--nw", type=int, default=6, help="Radial cells across solid wall")
ap.add_argument("--core", type=float, default=0.5, help="Core half-size as fraction of R")
ap.add_argument("--split", type=float, default=45.0, help="Cap split latitude [deg]")
ap.add_argument("--grade-r", type=float, default=0.2, help="Radial grading towards inner wall (< 1 refines at wall)")
ap.add_argument("--grade-i", type=float, default=0.25, help="Vertical grading towards z_int (< 1 refines at interface)")
ap.add_argument("--dy", type=float, default=0.05, help="2-D slab thickness in y [m]")
a = ap.parse_args()

# Radios interno/externo, semiancho del nucleo cuadrado y semiespesor en y
R = a.R
Ro = a.R + a.t
A = a.core * R
zi = a.z_int
hy = 0.5 * a.dy

# Angulos de latitud para dividir los casquetes polares (45 deg) y ubicar la interfaz (z_int)
lat_split = math.radians(a.split)
s45, c45 = math.sin(lat_split), math.cos(lat_split)

lat_int = math.asin(zi / R)
c_int = math.cos(lat_int)
s_int = math.sin(lat_int)

# Puntos 2-D (x, z) en el plano meridional completo:
#   c_*: nucleo central | f_*: pared interna (r = R) | w_*: pared externa (r = Ro)
#   sw/se: sur | iw/ie: linea horizontal exacta de la interfaz z = zi | nw/ne: norte
P2 = {
    # Core vertices
    "c_sw": (-A, -A),
    "c_se": (+A, -A),
    "c_iw": (-A, zi),
    "c_ie": (+A, zi),
    "c_nw": (-A, +A),
    "c_ne": (+A, +A),
    # Inner wall circle (r = R)
    "f_sw": (-R * c45, -R * s45),
    "f_se": (+R * c45, -R * s45),
    "f_iw": (-R * c_int, R * s_int),
    "f_ie": (+R * c_int, R * s_int),
    "f_nw": (-R * c45, +R * s45),
    "f_ne": (+R * c45, +R * s45),
    # Outer wall circle (r = Ro)
    "w_sw": (-Ro * c45, -Ro * s45),
    "w_se": (+Ro * c45, -Ro * s45),
    "w_iw": (-Ro * c_int, Ro * s_int),
    "w_ie": (+Ro * c_int, Ro * s_int),
    "w_nw": (-Ro * c45, +Ro * s45),
    "w_ne": (+Ro * c45, +Ro * s45),
}

# Duplicar cada punto 2-D en las caras front (+hy) y back (-hy) para formar celdas 3-D de espesor dy
verts, F, B = [], {}, {}
for k, (x, z) in P2.items():
    F[k] = len(verts); verts.append((x, +hy, z))
    B[k] = len(verts); verts.append((x, -hy, z))


def hexv(q):
    # Ordena los 8 vertices del hexaedro (4 de front seguidos de 4 de back)
    return " ".join(str(F[k]) for k in q) + " " + " ".join(str(B[k]) for k in q)


# Factores de refinamiento (simpleGrading) y sus inversos para orientacion opuesta de bloques
nx, nz_lo, nz_up, nr, nw = a.nx, a.nz_lo, a.nz_up, a.nr, a.nw
gr, gi = a.grade_r, a.grade_i
inv_gr, inv_gi = 1.0 / gr, 1.0 / gi

# Each quad is ordered counter-clockwise in (x, z) so F -> B is right-handed
blocks = [
    # Fluid (cryogen) - 8 blocks
    (("c_sw", "c_se", "c_ie", "c_iw"), "cryogen", (nx, nz_lo), f"1 {gi:g} 1"),
    (("c_iw", "c_ie", "c_ne", "c_nw"), "cryogen", (nx, nz_up), f"1 {inv_gi:g} 1"),
    (("c_se", "f_se", "f_ie", "c_ie"), "cryogen", (nr, nz_lo), f"{gr:g} {gi:g} 1"),
    (("c_ie", "f_ie", "f_ne", "c_ne"), "cryogen", (nr, nz_up), f"{gr:g} {inv_gi:g} 1"),
    (("f_sw", "c_sw", "c_iw", "f_iw"), "cryogen", (nr, nz_lo), f"{inv_gr:g} {gi:g} 1"),
    (("f_iw", "c_iw", "c_nw", "f_nw"), "cryogen", (nr, nz_up), f"{inv_gr:g} {inv_gi:g} 1"),
    (("c_nw", "c_ne", "f_ne", "f_nw"), "cryogen", (nx, nr),    f"1 {gr:g} 1"),
    (("f_sw", "f_se", "c_se", "c_sw"), "cryogen", (nx, nr),    f"1 {inv_gr:g} 1"),
    # Solid wall (solid) - 6 blocks
    (("f_se", "w_se", "w_ie", "f_ie"), "solid",   (nw, nz_lo), f"1 {gi:g} 1"),
    (("f_ie", "w_ie", "w_ne", "f_ne"), "solid",   (nw, nz_up), f"1 {inv_gi:g} 1"),
    (("w_sw", "f_sw", "f_iw", "w_iw"), "solid",   (nw, nz_lo), f"1 {gi:g} 1"),
    (("w_iw", "f_iw", "f_nw", "w_nw"), "solid",   (nw, nz_up), f"1 {inv_gi:g} 1"),
    (("f_nw", "f_ne", "w_ne", "w_nw"), "solid",   (nx, nw),    "1 1 1"),
    (("w_sw", "w_se", "f_se", "f_sw"), "solid",   (nx, nw),    "1 1 1"),
]


def arc_pt(p, q, x_mid, z_mid):
    # Define arcos circulares en las caras front y back usando el punto medio (x_mid, z_mid)
    out = []
    for side, y_val in ((F, +hy), (B, -hy)):
        out.append(f"    arc {side[p]} {side[q]} ({x_mid:.9g} {y_val:.9g} {z_mid:.9g})")
    return out


edges = []
lat_lo_mid = 0.5 * (-lat_split + lat_int)
lat_up_mid = 0.5 * (lat_int + lat_split)

for rad, prefix in ((R, "f"), (Ro, "w")):
    # East lower arc: se -> ie
    edges += arc_pt(f"{prefix}_se", f"{prefix}_ie", +rad * math.cos(lat_lo_mid), rad * math.sin(lat_lo_mid))
    # East upper arc: ie -> ne
    edges += arc_pt(f"{prefix}_ie", f"{prefix}_ne", +rad * math.cos(lat_up_mid), rad * math.sin(lat_up_mid))
    # West lower arc: sw -> iw
    edges += arc_pt(f"{prefix}_sw", f"{prefix}_iw", -rad * math.cos(lat_lo_mid), rad * math.sin(lat_lo_mid))
    # West upper arc: iw -> nw
    edges += arc_pt(f"{prefix}_iw", f"{prefix}_nw", -rad * math.cos(lat_up_mid), rad * math.sin(lat_up_mid))
    # North cap arc: nw -> ne through (0, +rad)
    edges += arc_pt(f"{prefix}_nw", f"{prefix}_ne", 0.0, +rad)
    # South cap arc: sw -> se through (0, -rad)
    edges += arc_pt(f"{prefix}_sw", f"{prefix}_se", 0.0, -rad)


def face(q):
    # Cara de contorno exterior extruida entre front y back
    p, r_ = q
    return f"({F[p]} {F[r_]} {B[r_]} {B[p]})"


def plane_faces(side):
    # Recopila todas las caras de los 14 bloques sobre los planos 2-D (front/back)
    S = F if side == "front" else B
    return "\n".join(f"            ({' '.join(str(S[k]) for k in q)})" for q, *_ in blocks)


print(f"""FoamFile {{ version 2.0; format ascii; class dictionary; object blockMeshDict; }}
// GENERATED by make_sphere_full2d.py --R {R} --t {a.t} --z-int {zi} --nx {nx} --nz-lo {nz_lo} --nz-up {nz_up} --nr {nr} --nw {nw}
scale 1;
vertices
(
""" + "\n".join(f"    ({x:.9g} {y:.9g} {z:.9g})  // {i}" for i, (x, y, z) in enumerate(verts)) + """
);
blocks
(
""" + "\n".join(f"    hex ({hexv(q)}) {zn} ({n1} {n2} 1) simpleGrading ({gr_s})" for q, zn, (n1, n2), gr_s in blocks) + """
);
edges
(
""" + "\n".join(edges) + f"""
);
boundary
(
    front {{ type empty; faces (
{plane_faces('front')}
    ); }}
    back {{ type empty; faces (
{plane_faces('back')}
    ); }}
    wallEquator {{ type wall; faces (
            {face(('w_se', 'w_ie'))}
            {face(('w_ie', 'w_ne'))}
            {face(('w_iw', 'w_sw'))}
            {face(('w_nw', 'w_iw'))}
    ); }}
    wallNorth   {{ type wall; faces ( {face(('w_ne', 'w_nw'))} ); }}
    wallSouth   {{ type wall; faces ( {face(('w_sw', 'w_se'))} ); }}
);
mergePatchPairs ();
""")
