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

def load_field(fpath, n_cells):
    val = parse_of_field(fpath)
    if isinstance(val, float):
        return np.full(n_cells, val)
    else:
        arr = np.array(val)
        if len(arr) != n_cells:
            raise ValueError(f"Field {fpath} length {len(arr)} does not match cell count {n_cells}")
        return arr

# Load coordinates
print("Loading coordinates...")
Cx_sp = load_field(os.path.join(sp_dir, "10", "Cx"), 325440)
Cz_sp = load_field(os.path.join(sp_dir, "10", "Cz"), 325440)

Cx_mp = load_field(os.path.join(mp_dir, "10", "cryogen", "Cx"), 375160)
Cz_mp = load_field(os.path.join(mp_dir, "10", "cryogen", "Cz"), 375160)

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
    # Single-phase liquid temperature
    T_sp = load_field(os.path.join(sp_dir, str(t), "T"), 325440)
    # Mask for this radial column
    mask = np.abs(Cx_sp - r_val) < 1e-5
    z_col = Cz_sp[mask]
    T_col = T_sp[mask]
    # Sort by z
    sort_idx = np.argsort(z_col)
    return z_col[sort_idx], T_col[sort_idx]

def extract_mp_profile(t, r_val, phase='liquid'):
    # Multiphase temperature and alpha
    if phase == 'liquid':
        T_mp = load_field(os.path.join(mp_dir, str(t), "cryogen", "T.liquid"), 375160)
    else:
        T_mp = load_field(os.path.join(mp_dir, str(t), "cryogen", "T.gas"), 375160)
    
    alpha_gas = load_field(os.path.join(mp_dir, str(t), "cryogen", "alpha.gas"), 375160)
    
    mask = np.abs(Cx_mp - r_val) < 1e-5
    z_col = Cz_mp[mask]
    T_col = T_mp[mask]
    ag_col = alpha_gas[mask]
    
    # Sort by z
    sort_idx = np.argsort(z_col)
    z_sorted = z_col[sort_idx]
    T_sorted = T_col[sort_idx]
    ag_sorted = ag_col[sort_idx]
    
    # Filter by phase
    if phase == 'liquid':
        # Liquid region (alpha.gas < 0.5)
        liq_mask = ag_sorted < 0.5
        return z_sorted[liq_mask], T_sorted[liq_mask]
    else:
        # Vapour region (alpha.gas > 0.5)
        vap_mask = ag_sorted >= 0.5
        return z_sorted[vap_mask], T_sorted[vap_mask]

# ----------------- Plotting Liquid Temperature Profiles -----------------
fig, axs = plt.subplots(1, 3, figsize=(15, 6), sharey=True)
colors = {
    'mp10': '#fb9a99', 'mp60': '#e31a1c',  # light red, dark red
    'sp10': '#a6cee3', 'sp60': '#1f78b4'   # light blue, dark blue
}

print("Extracting and plotting liquid profiles...")
for i, (rt_sp, rt_mp, label) in enumerate(zip(r_vals_sp, r_vals_mp, r_labels)):
    # Extract profiles
    z_sp10, T_sp10 = extract_sp_profile(10, rt_sp)
    z_sp60, T_sp60 = extract_sp_profile(60, rt_sp)
    
    z_mp10, T_mp10 = extract_mp_profile(10, rt_mp, 'liquid')
    z_mp60, T_mp60 = extract_mp_profile(60, rt_mp, 'liquid')
    
    # Plot
    axs[i].plot(T_mp10, z_mp10, label='Multiphase 10 s', color=colors['mp10'], linewidth=2.5)
    axs[i].plot(T_mp60, z_mp60, label='Multiphase 60 s', color=colors['mp60'], linewidth=2.5)
    axs[i].plot(T_sp10, z_sp10, label='Single-phase 10 s', color=colors['sp10'], linewidth=2, linestyle='--')
    axs[i].plot(T_sp60, z_sp60, label='Single-phase 60 s', color=colors['sp60'], linewidth=2, linestyle='--')
    
    axs[i].set_title(label, fontsize=12, fontweight='bold')
    axs[i].set_xlabel('Temperature (K)')
    if i == 0:
        axs[i].set_ylabel('Height Z (m)')
    axs[i].grid(True, linestyle=':', alpha=0.6)
    axs[i].legend()

plt.suptitle('Liquid Phase Vertical Temperature Profiles', fontsize=14, fontweight='bold', y=0.98)
plt.tight_layout()
plt.savefig('liquid_temp_profiles.png', dpi=300)
print("Saved liquid_temp_profiles.png")

# ----------------- Plotting Vapour Temperature Profiles -----------------
fig, axs = plt.subplots(1, 3, figsize=(15, 6), sharey=True)

print("Extracting and plotting vapour profiles...")
for i, (rt_sp, rt_mp, label) in enumerate(zip(r_vals_sp, r_vals_mp, r_labels)):
    # Extract multiphase vapour profile
    z_mp10, T_mp10 = extract_mp_profile(10, rt_mp, 'vapour')
    z_mp60, T_mp60 = extract_mp_profile(60, rt_mp, 'vapour')
    
    # Load 1-D single-phase vapour profiles (same for all r, located in processor0)
    vmesh_sp10 = np.array(parse_of_field(os.path.join(sp_dir, "processor0", "10", "vap_mesh.csv")))
    vtemp_sp10 = np.array(parse_of_field(os.path.join(sp_dir, "processor0", "10", "vap_temp.csv")))
    
    vmesh_sp60 = np.array(parse_of_field(os.path.join(sp_dir, "processor0", "60", "vap_mesh.csv")))
    vtemp_sp60 = np.array(parse_of_field(os.path.join(sp_dir, "processor0", "60", "vap_temp.csv")))
    
    # Convert relative height to physical height (interface is at 13.279 m)
    z_sp10 = 13.279 + vmesh_sp10
    z_sp60 = 13.279 + vmesh_sp60
    
    # Plot
    axs[i].plot(T_mp10, z_mp10, label='Multiphase 10 s', color=colors['mp10'], linewidth=2.5)
    axs[i].plot(T_mp60, z_mp60, label='Multiphase 60 s', color=colors['mp60'], linewidth=2.5)
    axs[i].plot(vtemp_sp10, z_sp10, label='Single-phase 10 s (1-D)', color=colors['sp10'], linewidth=2, linestyle='--')
    axs[i].plot(vtemp_sp60, z_sp60, label='Single-phase 60 s (1-D)', color=colors['sp60'], linewidth=2, linestyle='--')
    
    axs[i].set_title(label, fontsize=12, fontweight='bold')
    axs[i].set_xlabel('Temperature (K)')
    if i == 0:
        axs[i].set_ylabel('Height Z (m)')
    axs[i].grid(True, linestyle=':', alpha=0.6)
    axs[i].legend()

plt.suptitle('Vapour Phase Vertical Temperature Profiles', fontsize=14, fontweight='bold', y=0.98)
plt.tight_layout()
plt.savefig('vapour_temp_profiles.png', dpi=300)
print("Saved vapour_temp_profiles.png")
