""" Utilities for non_isobaric storage """
import sys
import os
# Visualization
import matplotlib.pyplot as plt
import numpy as np
# Data manipulation
import pandas as pd
# Parameter fitting
from scipy.optimize import least_squares

# Source CRYODIR
sys.path.append(os.environ["CRYODIR"])
# Import BOG functionality
from analytical_solutions import Tank
from analytical_solutions import cryogen
from analytical_solutions import cryogens_init
from analytical_solutions import Tv_plot, Q_VL

def plot_temp_fit(tank, z_exp, temp_exp):
    z_an, temp_an = Tv_plot(tank)
    # Displace vertical coordinate through the interface location
    z_an = z_an + (tank.l - tank.l_V)

    plt.plot(z_exp, temp_exp, 'ro', label = 'exp')
    plt.plot(z_an, temp_an, label='analytical')
    plt.xlabel('Height / m')
    plt.ylabel('Temperature / K')
    plt.xlim(z_exp[0],z_exp[-1])
    plt.legend()
    
    ### Calculate approximate temperature gradient at the tank roof and compare with the predictions of the analytical solution 
    dTdz_roof = (temp_exp[-1] - temp_exp[-2])/(z_exp[-1] - z_exp[-2])
    print('dTdz_roof approx,exp = %.1f K/m' % dTdz_roof)
    dTdz_roof_an = (temp_an[-1] - temp_an[-2])/(z_an[-1] - z_an[-2])
    print('dTdz_roof analytical = %.1f K/m' % dTdz_roof_an)
    
    plt.show()

def dTdz_roof(z, temp):
    ''' Provides vapour temperature gradient at the roof'''
    return (temp[-1] - temp[-2])/(z[-1] - z[-2])

def source_seo_temp(filepath, tank, plot=False, phase='vapour', col_name = 'T_0'):
    '''
    Source Seo et al temperature profile
    from a .csv file with a specific format
    defined in ...
    
    Inputs:
        filepath: path of the *Tvz.csv file
        
        plot(bool): set it to True if the dataset
        should be visualized
        
        phase(string): vapour or liquid
        
        col_name(string): Name of the column
        where the temperature profile is stored.
    
    Returns:
        z_exp: experimental height
        temp_exp: experimental temperature of the vapour
    '''
    df_temp = pd.read_csv(filepath)
    # Correct height

    # Calculate exact locations of the termocouples
    # Following Seo et al methods section
    z_l = 11e-3 + np.linspace(0, 8*20e-3,9)
    z_vap = tank.l - 7e-3 -  (np.linspace(0,15e-3,6))
    z_vap = np.flip(z_vap)
    z = np.append(z_l,z_vap)
    df_temp['z'] = z

    # Subset the vapour phase
    df_temp[df_temp['phase']== phase]
    z_exp = df_temp[df_temp['phase']== phase]['z'].values
    temp_exp = df_temp[df_temp['phase']== phase][col_name].values
    if plot:
        plt.plot(z_exp, temp_exp, 'ro')
        plt.show()
    return z_exp, temp_exp

def print_fitparams(tank, z_exp):
    '''
    Prints important fitted params
    '''
    MSE = tank.sol.cost/tank.nx
    # Print solution
    print('U_V = %.4f W m^-2 K^-1' % tank.sol.x[0])
    print('Q_roof = %.4f W' % tank.sol.x[1])
    print('MSE = %.3f K' % MSE)

def iso_temp_fit(x0, tank, z_exp, temp_exp, fit = 'both'):
    ''' 
    Fits U_V and Q_roof based on experimental data
    
    WARNING: modify the syntax to make the function
    call generalisable
    
    x0[0]: U_V vapour wall heat transfer coefficient Wm^-2K^-1 
    x0[1]: Vapour heat ingress through the roof Q_roof / W
    '''
    
    U_V = x0[0]
    Q_roof = x0[1]
    
    if fit == 'U_V':
        U_V = x0[0]
        Q_roof = tank.Q_roof
    elif fit == 'Q_roof':
        U_V = tank.U_V
        Q_roof = x0[1]
    else:
        U_V = x0[0]
        Q_roof = x0[1]
        

    # Set fittable parameters to the tank object
    tank.set_HeatTransProps(U_L = tank.U_L, U_V = U_V, T_air = tank.T_air, Q_b_fixed = tank.Q_b, Q_roof = Q_roof)
    # Obtain analytical temperature profiles
    z_an, temp_an = Tv_plot(tank)
    # Displace vertical coordinate through the interface location
    z_an = z_an + (tank.l - tank.l_V)
    # Interpolate on experimental grid
    temp_an_interp = np.interp(z_exp, z_an, temp_an)
    # Calculate sum of squared errors
    SSQ = sum((temp_an_interp - temp_exp)**2)
    tank.nx = len(z_exp)
    return SSQ

def n_v_ideal(tank, P = 100000):
    '''
    Prints the number of moles in the
    vapour phase assuming ideal gas
    '''
    R = 8.314 # J/ mol K
    # Get vapour volume
    V_vap = tank.A_T * tank.l_V
    # Obtain saturation temperature of the cryogen
    T_V0 = tank.cryogen.T_sat
    # Calculate number of moles assuming ideal gas
    n_vapour = P*V_vap/(R*T_V0)
    print(n_vapour)
    
def fit_eq_params(tank):
    '''
    Inputs:
        tank(Tank): storage tank after being
        fitted
             
    '''
    U_V = tank.sol.x[0]
    Q_roof = tank.sol.x[1]

    # Calculate average fitted vapour temperature
    z_an, temp_an = Tv_plot(tank)
    temp_av_0 = np.trapz(temp_an, z_an)/z_an[-1]
    # Calculate vapour heat ingress
    A_V = tank.A_L * ((1-tank.LF)/tank.LF)
    Q_V = U_V * A_V * (tank.T_air - temp_av_0)
    # Calculate total vapour heat ingress
    Q_tot = Q_V + Q_roof
    # 
    U_V_eq = Q_tot / (A_V * (tank.T_air - temp_av_0))
    U_V_eq_roof =  Q_roof / (A_V * (tank.T_air - temp_av_0))
    # Calculate U_roof
    U_roof = Q_roof / (tank.A_T * (tank.T_air - temp_an[-1]))
    print('Q_V = %.4f W' % Q_V )
    print('Q_roof = %.4f W' % Q_roof )
    print('Q_tot = %.4f W' % Q_tot )
    
    print('U_roof = %.4f W m^-2 K^-1' % U_roof)
    print("U_V_eq = %.4f W m^-2 K^-1" % U_V_eq)
    print("U_V_eq_roof = %.4f W m^-2 K^-1" % U_V_eq_roof)
    # Fit U_L
    Q_L = tank.Q_b - Q_VL(tank)
    U_L = Q_L/(seo_tank.A_L * (tank.T_air - tank.cryogen.T_sat))
    U_L_liqheat = tank.Q_b/(seo_tank.A_L * (tank.T_air - tank.cryogen.T_sat))
    
    qvl_over_qtot = Q_VL(tank)/Q_tot
    print("U_L_fitted = %.4f W m^-2 K^-1" % U_L)
    print("U_L_noqvl = %.4f W m^-2 K^-1" % U_L_liqheat)
    print("Q_VL/Q_V_tot = f =  %.3f" % qvl_over_qtot)

## Fit overall heat transfer coefficient

def fit_U(tank, dTdz_L, dTdz_V, Tv_av, T_roof, dTdz_roof, P, dPdt, k_L = 0.145):
    '''
    Calculate vapour phase overall heat transfer coefficient
    followinn thermodynamic identities and experimental
    data for temperature and pressure.
    '''
    # The calculation is based in molar units
    dH_LV = tank.cryogen.h_V - tank.cryogen.h_L
    # Cryogen saturation temperature
    T_sat = tank.cryogen.T_sat ## Aprox

    # Calculate vapour temperature gradient at the interface

    # Calculate Q_IL
    Q_IL = k_L * tank.A_T * dTdz_L
    print('Q_IL = %.3f W' % Q_IL)
    # Calculate Q_VI
    Q_VI = tank.cryogen.k_V * tank.A_T * dTdz_V
    print('Q_VI = %.3f W' % Q_VI)
    # Calculate evaporation rate
    B_L = (Q_VI - Q_IL)/dH_LV
    print("B_L = %.3e mol s^{-1}" % B_L)

    # Define R
    R = 8.314
    # Set U_roof based on experimental data
    U_roof = tank.cryogen.k_V * dTdz_roof / (tank.T_air - tank.cryogen.T_sat)
    # Nitrogen heat capacity, J/molK, to be consistent with R
    cp_V = tank.cryogen.cp_V
    # Initial vapour volume, assumed to change slowly during the evaporation
    V_V = tank.V * (1 - tank.LF)
    # Vapour length
    z_v = V_V / tank.A_T
    # Vapour area
    A_V = np.pi * tank.d_i * z_v

    # Estimate U_V
    U_V = 1 / (A_V*(tank.T_air - Tv_av)) * (tank.cryogen.cp_V / R * (V_V * dPdt + P*B_L/tank.cryogen.rho_L) - 
        U_roof*tank.A_T*(tank.T_air-T_roof) + Q_VI - (Q_VI-Q_IL)*tank.cryogen.cp_V*tank.cryogen.T_sat/dH_LV)
    print("U_V =  %.4f W m^-2 K^-1" % U_V)
    print("U_roof = %.4f W m^-2 K^-1" % U_roof)
    
    # Estimate U_L
    U_L = (tank.Q_b - Q_VI) / (tank.A_L * (tank.T_air - tank.cryogen.T_sat))
    print("U_L = %.4f W m^-2 K^-1" % U_L)
