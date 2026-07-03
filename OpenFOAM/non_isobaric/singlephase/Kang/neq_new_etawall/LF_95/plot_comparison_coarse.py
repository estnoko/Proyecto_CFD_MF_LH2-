import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

# Paths
sp_dir = "/home/fhuerta/antonia_camilo/cryo-foam/OpenFOAM/non_isobaric/singlephase/Kang/neq_new_etawall/LF_95"
mp_dir = "/home/fhuerta/antonia_camilo/cryo-foam/OpenFOAM/non_isobaric/multiphase/Kang/tank_h2/LF_95_n3_H2"

# Robust parser for OpenFOAM fields
def parse_of_field(fpath):
    with open(fpath) as f:
        content = f.read()
    
    # Ignore boundaryField
    content = content.split("boundaryField")[0]
    
    # Check if uniform scalar
    if "uniform" in content:
        parts = content.split("uniform")
        val_str = parts[-1].split(";")[0].strip()
        try:
            return float(val_str)
        except ValueError:
            pass
            
    # Find list
    start = content.find("\n(")
    if start == -1: start = content.find("\n\n(")
    if start == -1:
        parts = content.split("(")
        list_str = parts[-1].split(")")[0]
    else:
        list_str = content[start:].split(")")[0].replace("(","").strip()
        
    vals = [float(x) for x in list_str.split() if x]
    return vals

def load_field_dynamic(fpath, n_cells=None):
    val = parse_of_field(fpath)
    if isinstance(val, float):
        if n_cells is None:
            raise ValueError(f"Uniform field {fpath} requires n_cells to expand")
        return np.full(n_cells, val)
    else:
        return np.array(val)

# Load coordinates (using time 3 for SP which is reconstructed, and time 10 for MP which is fine)
print("Loading coordinates...")
Cx_sp = load_field_dynamic(os.path.join(sp_dir, "3", "Cx"))
n_sp_cells = len(Cx_sp)
Cz_sp = load_field_dynamic(os.path.join(sp_dir, "3", "Cz"))
print(f"Single-phase cell count: {n_sp_cells}")

Cx_mp = load_field_dynamic(os.path.join(mp_dir, "10", "cryogen", "Cx"))
n_mp_cells = len(Cx_mp)
Cz_mp = load_field_dynamic(os.path.join(mp_dir, "10", "cryogen", "Cz"))
print(f"Multiphase cell count: {n_mp_cells}")

# Find unique radial locations for both meshes
r_unique_sp = np.unique(np.round(Cx_sp, 6))
r_unique_mp = np.unique(np.round(Cx_mp, 6))

# Identify radial indices for r = 0, R/2, R
r_targets = [0.0, 0.597, 1.194]
r_labels = ["r = 0 (Axis)", "r = R/2 (Half-radius)", "r = R (Wall)"]

idx_sp = [np.argmin(np.abs(r_unique_sp - rt)) for rt in r_targets]
idx_mp = [np.argmin(np.abs(r_unique_mp - rt)) for rt in r_targets]

# Get the radial coordinates corresponding to these indices
r_vals_sp = [r_unique_sp[i] for i in idx_sp]
r_vals_mp = [r_unique_mp[i] for i in idx_mp]

print(f"SP Radial Values: {r_vals_sp}")
print(f"MP Radial Values: {r_vals_mp}")

# Extract profiles function
def extract_sp_profile(t, r_val):
    T_sp = load_field_dynamic(os.path.join(sp_dir, str(t), "T"), n_sp_cells)
    mask = np.abs(Cx_sp - r_val) < 1e-5
    z_col = Cz_sp[mask]
    T_col = T_sp[mask]
    sort_idx = np.argsort(z_col)
    return z_col[sort_idx], T_col[sort_idx]

def extract_mp_profile(t, r_val, phase='liquid'):
    if phase == 'liquid':
        T_mp = load_field_dynamic(os.path.join(mp_dir, str(t), "cryogen", "T.liquid"), n_mp_cells)
    else:
        T_mp = load_field_dynamic(os.path.join(mp_dir, str(t), "cryogen", "T.gas"), n_mp_cells)
    
    alpha_gas = load_field_dynamic(os.path.join(mp_dir, str(t), "cryogen", "alpha.gas"), n_mp_cells)
    
    mask = np.abs(Cx_mp - r_val) < 1e-5
    z_col = Cz_mp[mask]
    T_col = T_mp[mask]
    ag_col = alpha_gas[mask]
    
    sort_idx = np.argsort(z_col)
    z_sorted = z_col[sort_idx]
    T_sorted = T_col[sort_idx]
    ag_sorted = ag_col[sort_idx]
    
    if phase == 'liquid':
        liq_mask = ag_sorted < 0.5
        return z_sorted[liq_mask], T_sorted[liq_mask]
    else:
        vap_mask = ag_sorted >= 0.5
        return z_sorted[vap_mask], T_sorted[vap_mask]

# Detect available times in SP directory
available_times = []
for t_val in [10, 60]:
    if os.path.exists(os.path.join(sp_dir, str(t_val))):
        available_times.append(t_val)

print(f"Available times to plot: {available_times}")

if not available_times:
    print("No time directories 10 or 60 reconstructed yet.")
else:
    # ----------------- Plotting Liquid Temperature Profiles -----------------
    fig, axs = plt.subplots(1, 3, figsize=(15, 6), sharey=True)
    colors = {
        'mp10': '#fb9a99', 'mp60': '#e31a1c',
        'sp10': '#a6cee3', 'sp60': '#1f78b4'
    }
    
    for i, (rt_sp, rt_mp, label) in enumerate(zip(r_vals_sp, r_vals_mp, r_labels)):
        for t_val in available_times:
            z_sp, T_sp = extract_sp_profile(t_val, rt_sp)
            z_mp, T_mp = extract_mp_profile(t_val, rt_mp, 'liquid')
            
            axs[i].plot(T_mp, z_mp, label=f'Multiphase {t_val} s', color=colors[f'mp{t_val}'], linewidth=2.5)
            axs[i].plot(T_sp, z_sp, label=f'Single-phase {t_val} s', color=colors[f'sp{t_val}'], linewidth=2, linestyle='--')
        
        axs[i].set_title(label, fontsize=12, fontweight='bold')
        axs[i].set_xlabel('Temperature (K)')
        if i == 0:
            axs[i].set_ylabel('Height Z (m)')
        axs[i].grid(True, linestyle=':', alpha=0.6)
        axs[i].legend()
    
    plt.suptitle('Liquid Phase Vertical Temperature Profiles (Coarse Mesh 2-D Wall vs Multiphase)', fontsize=14, fontweight='bold', y=0.98)
    plt.tight_layout()
    plt.savefig('coarse_liquid_temp_profiles.png', dpi=300)
    print("Saved coarse_liquid_temp_profiles.png")
    
    # ----------------- Plotting Vapour Temperature Profiles -----------------
    fig, axs = plt.subplots(1, 3, figsize=(15, 6), sharey=True)
    
    for i, (rt_sp, rt_mp, label) in enumerate(zip(r_vals_sp, r_vals_mp, r_labels)):
        for t_val in available_times:
            z_mp, T_mp = extract_mp_profile(t_val, rt_mp, 'vapour')
            
            # Load 1-D vapour profile from single-phase (written to processor0/t/vap_mesh.csv)
            vmesh_sp = np.array(parse_of_field(os.path.join(sp_dir, "processor0", str(t_val), "vap_mesh.csv")))
            vtemp_sp = np.array(parse_of_field(os.path.join(sp_dir, "processor0", str(t_val), "vap_temp.csv")))
            z_sp = 13.279 + vmesh_sp
            
            axs[i].plot(T_mp, z_mp, label=f'Multiphase {t_val} s', color=colors[f'mp{t_val}'], linewidth=2.5)
            axs[i].plot(vtemp_sp, z_sp, label=f'Single-phase {t_val} s (1-D)', color=colors[f'sp{t_val}'], linewidth=2, linestyle='--')
            
        axs[i].set_title(label, fontsize=12, fontweight='bold')
        axs[i].set_xlabel('Temperature (K)')
        if i == 0:
            axs[i].set_ylabel('Height Z (m)')
        axs[i].grid(True, linestyle=':', alpha=0.6)
        axs[i].legend()
        
    plt.suptitle('Vapour Phase Vertical Temperature Profiles (Coarse Mesh 2-D Wall vs Multiphase)', fontsize=14, fontweight='bold', y=0.98)
    plt.tight_layout()
    plt.savefig('coarse_vapour_temp_profiles.png', dpi=300)
    print("Saved coarse_vapour_temp_profiles.png")
