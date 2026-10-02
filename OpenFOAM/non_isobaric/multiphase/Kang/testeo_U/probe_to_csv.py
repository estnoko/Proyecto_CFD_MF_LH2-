#!/usr/bin/env python3
"""
Converts OpenFOAM pressureProbe postProcessing data to p.csv and plots p vs t.

Directory structure expected:
    <case_dir>/postProcessing/pressureProbe/<region>/<time>/p

Usage:
    python3 probe_to_csv.py              # uses current working directory
    python3 probe_to_csv.py LF_80_n3_8  # relative or absolute path to case
"""

import os
import sys
import glob
import pandas as pd
import matplotlib.pyplot as plt

# ── Experimental data (Kang et al. 2018) ────────────────────────────────────
EXP_DATA_DIR = os.path.join(
    os.environ.get("CRYODIR", ""),
    "validation", "non_isobaric", "Kang_2018_LN2", "exp_data",
)
EXP_P_FILES = {
    "LF_30": "LF_30_P.csv",
    "LF_50": "LF_50_P.csv",
    "LF_80": "LF_80_P.csv",
}

# ── Case directory ───────────────────────────────────────────────────────────
case_dir = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.getcwd())
case_name = os.path.basename(case_dir)
print(f"Case : {case_name}")
print(f"Path : {case_dir}")

# ── Locate region sub-directory under pressureProbe/ ────────────────────────
probe_root = os.path.join(case_dir, "postProcessing", "pressureProbe")
if not os.path.isdir(probe_root):
    raise FileNotFoundError(f"pressureProbe directory not found:\n  {probe_root}")

region_dirs = sorted(
    d for d in glob.glob(os.path.join(probe_root, "*")) if os.path.isdir(d)
)
if not region_dirs:
    raise FileNotFoundError(f"No region sub-directory found in {probe_root}")
region_dir = region_dirs[0]          # e.g. .../pressureProbe/cryogen
print(f"Region: {os.path.basename(region_dir)}")

# ── Collect time directories, sorted numerically ────────────────────────────
time_dirs = sorted(
    (d for d in glob.glob(os.path.join(region_dir, "*")) if os.path.isdir(d)),
    key=lambda d: float(os.path.basename(d)),
)
if not time_dirs:
    raise FileNotFoundError(f"No time directories found in {region_dir}")
print(f"Time directories found: {[os.path.basename(d) for d in time_dirs]}")

# ── Parse each p file ────────────────────────────────────────────────────────
records = []
probe_info = None

for td in time_dirs:
    p_file = os.path.join(td, "p")
    if not os.path.isfile(p_file):
        print(f"  Skipping {os.path.basename(td)}: no 'p' file found")
        continue
    with open(p_file) as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            if line.startswith("#"):
                if probe_info is None and "Probe" in line:
                    probe_info = line.lstrip("# ")
                continue
            parts = line.split()
            if len(parts) >= 2:
                try:
                    records.append((float(parts[0]), float(parts[1])))
                except ValueError:
                    pass

if not records:
    raise ValueError("No numerical data found in pressureProbe files.")

# ── Build DataFrame: sort by time, drop duplicate time steps ────────────────
df = pd.DataFrame(records, columns=["t", "p"])
df.sort_values("t", inplace=True)
df.drop_duplicates(subset="t", keep="last", inplace=True)
df.reset_index(drop=True, inplace=True)

# ── Write CSV ────────────────────────────────────────────────────────────────
csv_path = os.path.join(case_dir, "p.csv")
df.to_csv(csv_path, index=False)
print(f"\nCSV saved  : {csv_path}  ({len(df)} rows)")

# ── Detect fill level from case name (e.g. LF_80_n3_8 -> LF_80) ───────────
lf_key = None
for key in EXP_P_FILES:
    if key in case_name:
        lf_key = key
        break

# ── Read CSV back and plot ───────────────────────────────────────────────────
df_plot = pd.read_csv(csv_path)

fig, ax = plt.subplots(figsize=(10, 5))
ax.plot(df_plot["t"], df_plot["p"] / 1e3,
        color="steelblue", linewidth=1.2, label=f"{case_name} (CFD)")

# ── Overlay experimental dots if available ───────────────────────────────────
if lf_key is not None:
    exp_file = os.path.join(EXP_DATA_DIR, EXP_P_FILES[lf_key])
    if os.path.isfile(exp_file):
        df_exp = pd.read_csv(exp_file)
        ax.scatter(df_exp["t"], df_exp["P"] / 1e3,
                   color="#ca0020", s=60, zorder=5,
                   edgecolors="k", linewidths=0.5,
                   label=f"Kang et al. (2018) {lf_key.replace('_', '=')}")
        print(f"Exp. data  : {exp_file}  ({len(df_exp)} points)")
    else:
        print(f"Exp. data file not found: {exp_file}")

ax.set_xlabel("Time  [s]", fontsize=12)
ax.set_ylabel("Pressure  [kPa]", fontsize=12)

title = f"Pressure probe — {case_name}"
if probe_info:
    title += f"\n{probe_info}"
ax.set_title(title, fontsize=11)
ax.legend(fontsize=10)
ax.grid(True, linestyle="--", alpha=0.5)
fig.tight_layout()

png_path = os.path.join(case_dir, "p_vs_t.png")
fig.savefig(png_path, dpi=150)
plt.close(fig)
print(f"Plot saved : {png_path}")
