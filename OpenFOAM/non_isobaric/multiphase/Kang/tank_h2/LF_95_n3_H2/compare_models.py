import os
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

# Define directories
multiphase_dir = "/home/fhuerta/antonia_camilo/cryo-foam/OpenFOAM/non_isobaric/multiphase/Kang/tank_h2/LF_95_n3_H2"
singlephase_dir = "/home/fhuerta/antonia_camilo/cryo-foam/OpenFOAM/non_isobaric/singlephase/Kang/neq_new_etawall/LF_95"

def load_multiphase_data():
    """Loads extracted multiphase simulation results from CSV."""
    csv_path = os.path.join(multiphase_dir, "multiphase_results.csv")
    if not os.path.exists(csv_path):
        raise FileNotFoundError(f"Multiphase results CSV not found at {csv_path}")
    df = pd.read_csv(csv_path)
    return df

def load_singlephase_fobj(fobj_name, col_name):
    """Loads a single-phase function object dat file from postProcessing."""
    dat_path = os.path.join(singlephase_dir, "postProcessing", fobj_name, "0", "volFieldValue.dat")
    if not os.path.exists(dat_path):
        dat_path = os.path.join(singlephase_dir, "postProcessing", fobj_name, "0", "surfaceFieldValue.dat")
    if not os.path.exists(dat_path):
        dat_path = os.path.join(singlephase_dir, "processor0", "postProcessing", fobj_name, "0", "volFieldValue.dat")
    if not os.path.exists(dat_path):
        dat_path = os.path.join(singlephase_dir, "processor0", "postProcessing", fobj_name, "0", "surfaceFieldValue.dat")
        
    if not os.path.exists(dat_path):
        raise FileNotFoundError(f"Single-phase data not found for {fobj_name} at {dat_path}")
        
    # Read the data, skipping comment lines starting with #
    with open(dat_path) as f:
        lines = f.readlines()
    
    data_lines = [line.strip().split() for line in lines if not line.startswith('#')]
    # Parse to float
    times = []
    vals = []
    for line in data_lines:
        if len(line) >= 2:
            try:
                times.append(float(line[0]))
                vals.append(float(line[1]))
            except ValueError:
                pass
                
    df = pd.DataFrame({
        'Time': times,
        col_name: vals
    })
    return df

def load_singlephase_data():
    """Loads and merges all single-phase function object outputs."""
    df_p = load_singlephase_fobj('p_average', 'P_average')
    df_tv = load_singlephase_fobj('Tv_average', 'Tv_average')
    df_tl = load_singlephase_fobj('Tl_average', 'Tl_average')
    df_v = load_singlephase_fobj('V_vap', 'V_vap')
    try:
        df_tw = load_singlephase_fobj('T_wall_average', 'T_wall_average')
    except Exception:
        df_tw = pd.DataFrame({'Time': df_p['Time'], 'T_wall_average': np.nan})
    
    # Merge on Time
    df = df_p.merge(df_tv, on='Time').merge(df_tl, on='Time').merge(df_v, on='Time').merge(df_tw, on='Time')
    return df

def plot_comparison(df_mp, df_sp, df_1d=None):
    """
    Plots the comparison between multiphase, single-phase, and optional 1D models.
    Supports future expansion to 1-D models by passing df_1d.
    """
    fig, axs = plt.subplots(3, 2, figsize=(12, 14))
    fig.suptitle("Model Comparison (LF=95% Hydrogen Tank)", fontsize=16, fontweight='bold')
    
    # Color palette
    colors = {
        'multiphase': '#ca0020', # red
        'singlephase': '#0571b0', # blue
        '1d': '#525252' # grey
    }
    
    # Spacing for widely separated symbols (about 6 symbols displayed)
    mark_ev = max(4, len(df_sp) // 6)
    
    # 1. Pressure build-up
    axs[0, 0].plot(df_mp['Time'], df_mp['P_average']/1e3, label='Multiphase (with solid wall)', color=colors['multiphase'], linewidth=2)
    axs[0, 0].plot(df_sp['Time'], df_sp['P_average']/1e3, label='Single-phase (with solid wall)', color=colors['singlephase'], linewidth=2, linestyle='--', marker='o', markevery=mark_ev)
    if df_1d is not None and 'P' in df_1d.columns:
        axs[0, 0].plot(df_1d['Time'], df_1d['P']/1e3, label='1-D Model', color=colors['1d'], linewidth=2, linestyle=':')
    axs[0, 0].set_title('Pressure Rise')
    axs[0, 0].set_xlabel('Time (s)')
    axs[0, 0].set_ylabel('Pressure (kPa)')
    axs[0, 0].grid(True, linestyle=':', alpha=0.6)
    axs[0, 0].legend()
    
    # 2. Liquid temperature
    axs[0, 1].plot(df_mp['Time'], df_mp['Tl_average'], label='Multiphase', color=colors['multiphase'], linewidth=2)
    axs[0, 1].plot(df_sp['Time'], df_sp['Tl_average'], label='Single-phase', color=colors['singlephase'], linewidth=2, linestyle='--', marker='o', markevery=mark_ev)
    if df_1d is not None and 'Tl' in df_1d.columns:
        axs[0, 1].plot(df_1d['Time'], df_1d['Tl'], label='1-D Model', color=colors['1d'], linewidth=2, linestyle=':')
    axs[0, 1].set_title('Volume-Average Liquid Temperature')
    axs[0, 1].set_xlabel('Time (s)')
    axs[0, 1].set_ylabel('Temperature (K)')
    axs[0, 1].grid(True, linestyle=':', alpha=0.6)
    axs[0, 1].legend()
    
    # 3. Vapour temperature
    axs[1, 0].plot(df_mp['Time'], df_mp['Tv_average'], label='Multiphase', color=colors['multiphase'], linewidth=2)
    axs[1, 0].plot(df_sp['Time'], df_sp['Tv_average'], label='Single-phase', color=colors['singlephase'], linewidth=2, linestyle='--', marker='o', markevery=mark_ev)
    if df_1d is not None and 'Tv' in df_1d.columns:
        axs[1, 0].plot(df_1d['Time'], df_1d['Tv'], label='1-D Model', color=colors['1d'], linewidth=2, linestyle=':')
    axs[1, 0].set_title('Volume-Average Vapour Temperature')
    axs[1, 0].set_xlabel('Time (s)')
    axs[1, 0].set_ylabel('Temperature (K)')
    axs[1, 0].grid(True, linestyle=':', alpha=0.6)
    axs[1, 0].legend()
    
    # 4. Vapour volume
    axs[1, 1].plot(df_mp['Time'], df_mp['V_vap'] * 871.37, label='Multiphase (Scaled to 360°)', color=colors['multiphase'], linewidth=2)
    axs[1, 1].plot(df_sp['Time'], df_sp['V_vap'], label='Single-phase', color=colors['singlephase'], linewidth=2, linestyle='--', marker='o', markevery=mark_ev)
    if df_1d is not None and 'V_vap' in df_1d.columns:
        axs[1, 1].plot(df_1d['Time'], df_1d['V_vap'], label='1-D Model', color=colors['1d'], linewidth=2, linestyle=':')
    axs[1, 1].set_title('Vapour Volume')
    axs[1, 1].set_xlabel('Time (s)')
    axs[1, 1].set_ylabel('Volume (m3)')
    axs[1, 1].grid(True, linestyle=':', alpha=0.6)
    axs[1, 1].legend()

    # 5. Average Wall Temperature
    axs[2, 0].plot(df_mp['Time'], df_mp['T_wall_average'], label='Multiphase (Solid Region)', color=colors['multiphase'], linewidth=2)
    axs[2, 0].plot(df_sp['Time'], df_sp['T_wall_average'], label='Single-phase (1D Conduction)', color=colors['singlephase'], linewidth=2, linestyle='--', marker='o', markevery=mark_ev)
    axs[2, 0].set_title('Average Wall Temperature')
    axs[2, 0].set_xlabel('Time (s)')
    axs[2, 0].set_ylabel('Temperature (K)')
    axs[2, 0].grid(True, linestyle=':', alpha=0.6)
    axs[2, 0].legend()

    # Hide the unused subplot axs[2, 1]
    axs[2, 1].axis('off')
    
    plt.tight_layout(rect=[0, 0, 1, 0.95])
    plt.savefig('comparison_LF95.png', dpi=300)
    print("Saved comparison plot to comparison_LF95.png")

if __name__ == "__main__":
    print("Loading multiphase results...")
    df_mp = load_multiphase_data()
    
    print("Loading single-phase results...")
    df_sp = load_singlephase_data()
    
    print("Plotting comparisons...")
    plot_comparison(df_mp, df_sp)
