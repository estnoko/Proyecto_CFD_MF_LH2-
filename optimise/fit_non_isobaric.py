"""
Parameter fitting to minimise the error between experimental results
and the results obtained with the singlephase (buoyantBoussinesqPvapFoam)
model.

Multiobjective optimisation to minimise a weighthed average
of the error:

J(x) = 0.70 * (p_mod - p_exp)**2 + 0.1 * (temp_l_mod - temp_l_exp)
+ 0.2 * (temp_v_mod - temp_v_exp)

Experimental datasets:
- Seo et al (2009): LN2 storage under low heat fluxes and small dP
- Kang et al (2018): LN2 storage under moderate heat fluxes and large dP

"""
import subprocess
import numpy as np
import os

from optimise import source_p_exp, source_p_mod
from optimise import of_update_dict
from optimise.data_source import (
    get_lasttime,
    source_tl_exp,
    source_tl_mod,
    source_tv_mod,
)
from optimise.data_source import source_tl_exp, source_tv_exp


def run_openfoam():
    """
    Runs OpenFOAM in the current working directory
    """
    with open("simulation.log", "w") as outfile:
        subprocess.run("buoyantBoussinesqPvapFoam", stdout=outfile)


def RMSE(x_exp, y_exp, x_mod, y_mod):
    """
    Calculate root mean squared error between a dependent
    variable y as a function of an independent variable x. 
    The subindices _exp and _mod correspond to experimental
    and modelled values

    Inputs:
        x_exp: measured independent variable
        y_exp: measured dependent variable
        x_mod: independent variable used in the model
        y_mod: dependent variable predicted by the model
    """
    # Interpolate predicted model variable
    # to experimental array of independent variables
    y_mod_int = np.interp(x_exp, x_mod, y_mod)

    # Compute variable residual
    res = y_mod_int - y_exp
    # Calculate root mean squared error
    rmse = np.mean(np.sqrt((y_mod_int - y_exp) ** 2))
    return rmse


def RMSE_av(x_exp, y_exp, X_mod, Y_mod):
    """
    Calculates average root mean squared error
    of spatial profiles of a dependent variable Y_mod
    in the X_mod grid across several timepsets. 
    
    The rows of the matrices X, Y represent positions, and
    the columns represent timesteps

    Returns:
        rmse_av(float): average root mean squared error

    """
    rmse_av = 0
    for i in range(len(Y_mod)):
        # Drop nan values in the data before calculating RMSE
        z_clean = x_exp[~np.isnan(y_exp[i])]
        temp_exp_clean = y_exp[i][~np.isnan(y_exp[i])]
        rmse = RMSE(z_clean, temp_exp_clean, X_mod[i], Y_mod[i])
        # t_mod_int = np.interp(z_clean, X_mod[i], Y_mod[i])
        # rmse = np.mean(np.sqrt((t_mod_int - temp_exp_clean) ** 2))
        rmse_av = rmse_av + rmse
    rmse_av = rmse_av / len(Y_mod)

    return rmse_av


def eta_u_fobj(
    x, t_exp, p_exp, zl_exp, tl_exp, zv_exp, tv_exp, height, LF, times, casedir=None
):
    """
    Objective function to minimize the error in
    pressure, vapour temperature and liquid temperature

    x: np.array
        x[0]: evaporative fraction eta_w
        x[1]: overall heat transfer coefficient 
    
    t_exp: experimental time / s
    p_exp: experimental pressure / Pa
    zl_exp: vertical distance of liquid thermocouples from tank bottom / m
    tl_exp: experimental liquid temperature, rows: zl_exp position, columns: timesteps / K
    zv_exp: vertical distance of liquid thermocouples from tank bottom / m
    tv_exp: experimental liquid temperature, rows: zl_exp position, columns: timesteps / K

    height: tank height / m

    LF: intitial liquid filling / -
    
    casedir: case directory 
    """
    # Get current working directory
    if casedir is None:
        casedir = os.getcwd()

    # Replace new guesses for eta_evap and U_dry
    of_update_dict(casedir, x)

    # Run OpenFOAM
    run_openfoam()

    # Create liquid temperature files based on the experimental times
    with open("tl.log", "w") as outfile:
        # add -time, and list of times
        subprocess.run(["postProcess", "-func", "singleGraph"], stdout=outfile)

    # Source liquid temperatures calculated by the model
    zl_mod, Tlz_mod = source_tl_mod(casedir, height, LF, times)

    # Source vapour temperatures calculated by the model
    zv_mod, Tvz_mod = source_tv_mod(casedir, height, LF, times)

    # Source model time and pressure
    t_mod, p_mod = source_p_mod(casedir, fobj_name="p_average")

    # Calculate pressure root mean squared error (RMSE)
    RMSE_p = RMSE(t_exp, p_exp, t_mod, p_mod)
    print("Pressure RMSE = %.1f Pa" % RMSE_p)

    # Source model vapour temperature
    zv_mod, tv_mod = source_tv_mod(casedir, height, LF, times)
    # Calculate vapour temperature RMSE
    RMSE_tv = RMSE_av(zv_exp, tv_exp, zv_mod, tv_mod)

    # Source model liquid temperature
    zl_mod, tl_mod = source_tl_mod(casedir, height, LF, times)
    # Calculate liquid temperature RMSE
    RMSE_tl = RMSE_av(zl_exp, tl_exp, zl_mod, tl_mod)

    print("Liquid temperature RMSE = %.3f K " % RMSE_tl)

    loss = (
        70 * RMSE_p / np.mean(p_exp)
        + 20 * RMSE_tv / np.mean(tv_exp[1])
        + 10 * RMSE_tl / np.mean(tl_exp[1])
    )

    print("Loss = %.3f, eta = %.3f, U = %.3f" % (loss, x[0], x[1]))

    # Remove postProcessing folder
    with open("del.log", "w") as outfile:
        subprocess.run(["rm", "-r", "postProcessing"], stdout=outfile)

    return loss

def update_eta_U(zv_exp, zv_mod, tv_exp, tv_mod, t_exp, t_mod, p_exp, p_mod, eta_1, U_1, method='integral'):
    '''
    Parameter fitting iteration for evaporative fraction (eta)
    and overall heat transfer coefficient U
    from buoyantBoussinesqPimpleFoam simulations.
    '''
    # Clean vapour height data
    zv_clean_i = zv_exp[~ np.isnan(tv_exp[0])]
    zv_clean_f = zv_exp[~ np.isnan(tv_exp[-1])]
    
    # Interpolate modelled results to the experimental grid
    tv_int_i = np.interp(zv_clean_i, zv_mod[0], tv_mod[0])
    tv_int_f = np.interp(zv_clean_f, zv_mod[-1], tv_mod[-1])
    
    if method == 'integral':
        # Calculate average increase in temperature
        dT_exp = tv_exp[-1][~ np.isnan(tv_exp[-1])] - tv_exp[0][~ np.isnan(tv_exp[0])]
        dT_mod = tv_int_f - tv_int_i
        # Calculates r_q = q_exp/q_mod ~ dT_exp/dT_mod
        r_q = np.mean(dT_exp)/np.mean(dT_mod)
    elif method == 'gradient':
        # Compare slops at steady state
        dT_exp = np.mean(np.diff(tv_exp[-1][~ np.isnan(tv_exp[-1])])/np.diff(zv_clean_f))
        dT_mod = np.mean(np.diff(tv_int_f)/np.diff(zv_clean_f))
        r_q = dT_exp/dT_mod
    else:
        r_q = 1
    print("r_q = %.3f" % r_q)

    # To modify the wall boiling term q_wb, we postulate
    # dPdt ~ q_evap
    # Hence r_wb = dPdt_exp/dPdt_mod ~ q_wb_new/q_wb_old
    P_mod_av = np.mean(np.interp(t_exp,t_mod,p_mod))
    P_exp_av = np.mean(p_exp)
    r_wb = P_exp_av/P_mod_av
    print('r_wb = %.3f ' % r_wb)
    
    # Finally, with these quantities we update the new values for the
    # evaporative fraction (eta) and the overall wall heat transfer
    # coefficient U

    K = r_wb/r_q * eta_1/(1-eta_1)
    eta_2 = K/(K+1)
    U_2 = (r_wb) * U_1 * eta_1/eta_2
    print('U_2 = %.4f, eta_2 = %.4f' % (U_2, eta_2))
    return eta_2, U_2