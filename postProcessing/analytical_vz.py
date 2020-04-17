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

    dH_LV = (cryogen.h_V-cryogen.h_L)/cryogen.MW*1e3 # Cryogen Latent heat of vaporization in J/mol
    "Find the outlet velocity predicted from global energy balances on a cylindrical geometry"

    if(corr == True):
        rho_V = rho_IG
    else:
        # In the cryogen object, the properties are in a molar basis
        rho_V = cryogen.rho_V*cryogen.MW/1e3

    m_dot = Q_in / dH_LV # kg/s
    v_evap = (m_dot/rho_V)/(np.pi*(R_out**2-R_in**2)) # m3/s

    if isothermal == True:
        v_out = v_evap
    else:
        v_out = v_evap*(1 - 1/(cryogen.rho_L*cryogen.MW/1e3))
    
    return v_out