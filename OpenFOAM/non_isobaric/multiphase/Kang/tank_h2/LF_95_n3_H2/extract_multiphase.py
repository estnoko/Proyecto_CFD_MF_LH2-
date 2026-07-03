import os
import glob
import pandas as pd
import numpy as np

# Parser for OpenFOAM fields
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

# Load constant cell volumes (from time 80)
print("Loading cell volumes V...")
V = np.array(parse_of_field('80/cryogen/V'))
N_cells = len(V)
total_vol = np.sum(V)
print(f"Total cells: {N_cells}, Total volume: {total_vol} m3")

# Load solid cell volumes (from time 80)
print("Loading solid cell volumes V_solid...")
V_solid = np.array(parse_of_field('80/solid/V'))
N_solid_cells = len(V_solid)
total_solid_vol = np.sum(V_solid)
print(f"Solid cells: {N_solid_cells}, Solid volume: {total_solid_vol} m3")

# Find all time directories (must be numeric folders)
time_dirs = []
for d in glob.glob('[0-9]*'):
    if os.path.isdir(d):
        try:
            # Check if it is a float/int
            t = float(d)
            # Make sure it contains cryogen files
            if os.path.exists(os.path.join(d, 'cryogen', 'alpha.gas')):
                time_dirs.append((t, d))
        except ValueError:
            pass

# Sort by time
time_dirs.sort()
print(f"Found {len(time_dirs)} time steps.")

results = []

for t, d in time_dirs:
    # Load fields
    alpha_path = os.path.join(d, 'cryogen', 'alpha.gas')
    tl_path = os.path.join(d, 'cryogen', 'T.liquid')
    tg_path = os.path.join(d, 'cryogen', 'T.gas')
    p_path = os.path.join(d, 'cryogen', 'p')
    
    if not (os.path.exists(alpha_path) and os.path.exists(tl_path) and os.path.exists(tg_path) and os.path.exists(p_path)):
        print(f"Skipping time {t} due to missing files.")
        continue
        
    # Read alpha
    alpha_gas = parse_of_field(alpha_path)
    if isinstance(alpha_gas, float):
        alpha_gas = np.full(N_cells, alpha_gas)
    else:
        alpha_gas = np.array(alpha_gas)
        if len(alpha_gas) != N_cells:
            print(f"Skipping time {t} due to mesh size mismatch (cells: {len(alpha_gas)} vs {N_cells}).")
            continue
        
    alpha_liq = 1.0 - alpha_gas
    
    # Read T.liquid
    T_liq = parse_of_field(tl_path)
    if isinstance(T_liq, float):
        T_liq = np.full(N_cells, T_liq)
    else:
        T_liq = np.array(T_liq)
        
    # Read T.gas
    T_gas = parse_of_field(tg_path)
    if isinstance(T_gas, float):
        T_gas = np.full(N_cells, T_gas)
    else:
        T_gas = np.array(T_gas)
        
    # Read p
    p = parse_of_field(p_path)
    if isinstance(p, float):
        p = np.full(N_cells, p)
    else:
        p = np.array(p)
        
    # Calculations
    V_vap = np.sum(alpha_gas * V)
    V_liq = np.sum(alpha_liq * V)
    
    vap_mask = alpha_gas > 0.99
    p_avg = np.sum(p[vap_mask] * V[vap_mask]) / np.sum(V[vap_mask]) if np.sum(V[vap_mask]) > 1e-9 else p.mean()
    
    # Volume weighted average temperatures
    T_liq_avg = np.sum(T_liq * alpha_liq * V) / V_liq if V_liq > 1e-9 else T_liq.mean()
    T_gas_avg = np.sum(T_gas * alpha_gas * V) / V_vap if V_vap > 1e-9 else T_gas.mean()
    
    # Solid wall temperature average
    solid_t_path = os.path.join(d, 'solid', 'T')
    if os.path.exists(solid_t_path):
        T_solid = parse_of_field(solid_t_path)
        if isinstance(T_solid, float):
            T_solid = np.full(N_solid_cells, T_solid)
        else:
            T_solid = np.array(T_solid)
            if len(T_solid) != N_solid_cells:
                print(f"Skipping solid temperature for time {t} due to mesh mismatch.")
                T_solid = np.full(N_solid_cells, np.nan)
        T_wall_avg = np.sum(T_solid * V_solid) / total_solid_vol
    else:
        T_wall_avg = np.nan

    print(f"Time {t:5.1f} s | P_avg: {p_avg/1e3:6.1f} kPa | Tl_avg: {T_liq_avg:6.2f} K | Tg_avg: {T_gas_avg:6.2f} K | Tw_avg: {T_wall_avg:6.2f} K | V_vap: {V_vap:6.4f} m3")
    
    results.append({
        'Time': t,
        'P_average': p_avg,
        'Tl_average': T_liq_avg,
        'Tv_average': T_gas_avg,
        'V_vap': V_vap,
        'T_wall_average': T_wall_avg
    })

df = pd.DataFrame(results)
df.to_csv('multiphase_results.csv', index=False)
print("Saved results to multiphase_results.csv")
