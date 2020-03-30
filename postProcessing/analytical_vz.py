import numpy as np
def analytical_vz(R_in, R_out, Q_in, cryogen, corr=True, rho_IG = 1.7298, isothermal=False):
    """ Calculate the analytical outlet velocity based on heat ingress, cryogen and tank internal
    and external radius. This function assumes a cylindrical annular valve.
    
    Parameters:
    R_in: valve internal radius [m]
    R_out: valve external radius [m]
    Q_in: Total liquid heat ingress, excluding Q_VL [W]
    cryogen: Cryogen object which is a container of thermophysical properties
    
    rho_IG = ideal gas density
    """

    dH_LV = (cryogen.h_V-cryogen.h_L) # Cryogen Latent heat of vaporization in J/mol
    "Find the outlet velocity predicted from global energy balances on a cylindrical geometry"
    mdot = Q_in / dH_LV # mol/s
    v_evap = (mdot/cryogen.rho_V)/(np.pi*(R_out**2-R_in**2)) # m3/s
    if isothermal == True:
        v_out = v_evap
    else:
        v_out = v_evap*(1 - 1/(cryogen.rho_L*cryogen.MW/1e3))
    
    if corr:
        rho_V = cryogen.rho_V*cryogen.MW/1e3
        v_out = v_out * rho_V/rho_IG
    
    return v_out