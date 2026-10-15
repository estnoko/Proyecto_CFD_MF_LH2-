import os
import re
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

# Define directories
multiphase_dir = "/home/fhuerta/antonia_camilo/cryo-foam/OpenFOAM/non_isobaric/multiphase/Kang/tank_h2/LF_95_n3_H2"
singlephase_dir = "/home/fhuerta/antonia_camilo/cryo-foam/OpenFOAM/non_isobaric/singlephase/Kang/neq_new_etawall/LF_95"

def get_singlephase_eta():
    """Reads the constant eta_evap value from single-phase transportProperties."""
    path = os.path.join(singlephase_dir, "constant", "transportProperties")
    if not os.path.exists(path):
        print(f"Warning: single-phase transportProperties not found at {path}. Using default 0.9847.")
        return 0.9847
    with open(path) as f:
        content = f.read()
    match = re.search(r"eta_evap\s+(\d+\.\d+);", content)
    if match:
        return float(match.group(1))
    return 0.9847

def load_multiphase_eta():
    """Loads the dynamic eta_w computed by the coded function object in multiphase case."""
    dat_path = os.path.join(multiphase_dir, "postProcessing", "calcEta", "results.dat")
    if not os.path.exists(dat_path):
        raise FileNotFoundError(f"Multiphase eta results not found at {dat_path}")
        
    with open(dat_path) as f:
        lines = f.readlines()
    
    data_lines = [line.strip().split() for line in lines if not line.startswith('#')]
    times = []
    etas = []
    for line in data_lines:
        if len(line) >= 4:
            try:
                times.append(float(line[0]))
                etas.append(float(line[3]))
            except ValueError:
                pass
                
    df = pd.DataFrame({
        'Time': times,
        'Eta_w': etas
    })
    # Drop duplicate timesteps
    df = df.drop_duplicates(subset=['Time']).reset_index(drop=True)
    return df

def plot_eta_comparison():
    # Load data
    df_mp = load_multiphase_eta()
    sp_eta = get_singlephase_eta()
    
    # Filter time 0 where eta might be 0 due to initialization
    df_mp_filtered = df_mp[df_mp['Time'] > 0]
    
    plt.figure(figsize=(8, 5))
    
    # Plot multiphase dynamic eta
    plt.plot(df_mp_filtered['Time'], df_mp_filtered['Eta_w'], 
             label='Multiphase Model (Dynamic $\eta_w$)', 
             color='#ca0020', linewidth=2.5)
    
    # Plot singlephase constant eta
    plt.axhline(y=sp_eta, color='#0571b0', linestyle='--', linewidth=2,
                label=f'Single-phase Model (Constant $\eta_{{evap}} = {sp_eta}$)')
    
    plt.title('Bypass Heat Partitioning Coefficient ($\eta$) Comparison', fontsize=14, fontweight='bold', pad=15)
    plt.xlabel('Time (s)', fontsize=12)
    plt.ylabel('Heat Partitioning Coefficient ($\eta$)', fontsize=12)
    
    # Grid and styling
    plt.grid(True, linestyle=':', alpha=0.6)
    plt.legend(fontsize=11, loc='best')
    
    # Zoom in Y axis to show the comparison clearly
    y_min = min(df_mp_filtered['Eta_w'].min(), sp_eta) - 0.002
    y_max = 1.002
    plt.ylim(y_min, y_max)
    
    # Annotation explaining the connection
    final_mp_eta = df_mp_filtered['Eta_w'].iloc[-1]
    plt.annotate(f'Final Multiphase $\eta_w \approx {final_mp_eta:.5f}$',
                 xy=(df_mp_filtered['Time'].iloc[-1], final_mp_eta),
                 xytext=(df_mp_filtered['Time'].iloc[-1] - 30, final_mp_eta - 0.004),
                 arrowprops=dict(facecolor='black', shrink=0.08, width=1, headwidth=6),
                 fontsize=10, fontweight='bold')
                 
    plt.tight_layout()
    plot_path = os.path.join(multiphase_dir, 'eta_comparison.png')
    plt.savefig(plot_path, dpi=300)
    print(f"Saved eta comparison plot to {plot_path}")

if __name__ == '__main__':
    plot_eta_comparison()
