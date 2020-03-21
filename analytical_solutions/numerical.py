from .solutions import *
import copy
def direct(tank, timespan):
    C_neq, D_neq = analytical_neq(tank)
    my_tank = copy.deepcopy(tank)
    V_L_direct = V_L(timespan, C=C_neq, D=D_neq, V_L0 = my_tank.V*my_tank.LF)
    Q_VL_direct = np.zeros(len(V_L_direct))
    for i in range(0,len(V_L_direct),1):
        my_tank.set_LF(V_L_direct[i]/my_tank.V)
        # Get the temperature profile
        chi_minus, chi_plus, c_1r, c_2r = analytical_T_neq(my_tank)
        # Update Q_VL
        my_tank.Q_VL = Q_VL(my_tank)
        Q_VL_direct[i] = my_tank.Q_VL
        my_tank.set_advective_v()
        # Update advective velocity

    return V_L_direct, Q_VL_direct

def T_vec(T):
    """ Utility to calculate polynomials of 6th degree"""
    return np.array([T**6, T**5, T**4, T**3, T**2, T, 1])

def k_V(T, cryogen_name):
    """Vapour thermal conductivity in W/[m*K]"""
    if cryogen_name == "nitrogen":
        coef = np.array([1.2891e-17,- 1.6853e-14, 8.9835e-12,\
                         - 2.4280e-9, 2.7918e-7, 8.4564e-5, - 1.8214e-4])
    else:
        coef = np.array([1.05745348829032e-16,-1.66976160737431e-13,\
                         1.06067666935673e-10,-3.42308423973392e-08,\
                         5.92114833456723e-06, -0.000405925906877382,\
                         0.0169054855927478])
    k_V = np.dot(T_vec(T),coef)
    return k_V

def rho_V(T, cryogen_name):
    """Vapour density in mol/[m^3]"""
    if cryogen_name == "nitrogen":
        # P = 100 kPa
        coef = np.array([4.023e-12, - 5.3256e-9, 2.9169e-6,\
                         - 8.5257e-4, + 0.1429, - 13.5159, 658.0484])
    else:
        coef = np.array([2.18499589355086e-12, -3.14564341280599e-09,\
                         1.89240405227852e-06, -0.000614011250006166,\
                         0.115248233542307,\
                         -12.3574905769077,681.411457371657])
    rho_V = np.dot(T_vec(T),coef)
    return rho_V

def cp_V(T, cryogen_name):
    """ Vapour specific heat capacity in J/[mol*K] """
    if cryogen_name == "nitrogen":
        coef = np.array([4.8391e-13, - 6.2028e-10,\
                         3.2526e-7, - 8.9351e-5,\
                         0.0136, - 1.0915, 65.8080])
    else:
        coef = np.array([8.79997426965283e-13, -1.21803356592957e-09\
                         ,6.93498674769963e-07, \
                         -0.000207819771422151,\
                         0.0347286371956103,\
                         -3.08698360179143,\
                         148.487772497283])
    cp = np.dot(T_vec(T),coef)
    return cp

def thermophysprops(T,cryogen_name):
    return k_V(T,cryogen_name), rho_V(T, cryogen_name), cp_V(T, cryogen_name)

def thermophysical_iteration(tank):
    """Update k_V, rho_V and cp_V
    for a given liquid filling"""
    # Initialise old vapour temperature
    T_old = 0
    T_new = Tv_avg(tank)
    while abs(T_old-T_new) > 1e-2:
        T_old = T_new
        # Unpack thermophysical properties
        k, rho, cp = thermophysprops(T_old, tank.cryogen.name)
        # Update thermophysical properties
        tank.cryogen.k_V = k
        tank.cryogen.rho_V = rho
        tank.cryogen.cp_V = cp
        T_new = Tv_avg(tank)

def sequential_proc(tank, delta_t = 3600*24*7):
    """ Default timestep delta_t is a week
    delta_t must be in seconds

    Returns

    timespan: np.array, timestamps
    V_L_analytical: np.array, liquid volume
    Q_VL_analytical: np.array, vapour to liquid heat ingress
    T_V_analytical: np.array of i*j dimensions.
    T_V_analytical[i,j] corresponds to the
    temperature profile of the j node in the vapour
    at timespan[i], while     T_V_analytical[i,:]
    is the whole vapour temperature profile at timespan[i]
    """
    # Initialize Q_VL for the tank
    tank.set_advective_v()
    tank.Q_VL = Q_VL(tank)

    # Obtain C and D
    C_neq, D_neq = analytical_neq(tank)

    # Estimate evaporation time
    tau_neq = tau_evap(C_neq,D_neq,tank.V*tank.LF)

    # get n_timesteps approximating to
    # the highest nearest integer
    n_t = int(np.floor(tau_neq/(delta_t))+1)
    timespan = np.linspace(0,tau_neq,n_t)

    # Initialize V_L and Q_VL
    V_L_analytical = np.zeros(n_t)
    Q_VL_analytical = np.zeros(n_t)

    V_L_analytical[0] = tank.V*tank.LF
    Q_VL_analytical[0] = tank.Q_VL

    LF = copy.deepcopy(tank.LF)
    my_tank = copy.deepcopy(tank)

    # Initialize vapour temperature
    n_z = 100 # Number of nodes in the vapour domain
    T_V_analytical = np.zeros([n_t, n_z])
    chi_minus, chi_plus, c_1, c_2 = analytical_T_neq(my_tank)
    z = np.linspace(0,my_tank.l_V,n_z)
    T_V_analytical[0,:] = T_V(z, c_1, c_2, chi_minus, chi_plus, tank.T_air)


    for i in range(1, n_t,1):
        # Get V_L at t_0 + delta_t
        V_L_analytical[i] = V_L(delta_t, C=C_neq, D=D_neq,\
                                V_L0 = my_tank.V*my_tank.LF)
        # Update the liquid filling
        my_tank.set_LF(V_L_analytical[i]/my_tank.V)
        my_tank.set_advective_v()
        # If activated, update thermophysical properties
        if tank.thermophysical_it == True:
            thermophysical_iteration(my_tank)
        # Get the temperature profile for each time step
        chi_minus, chi_plus, c_1, c_2 = analytical_T_neq(my_tank)
        z = np.linspace(0,my_tank.l_V,n_z)
        T_V_analytical[i,:] = T_V(z, c_1, c_2, chi_minus, chi_plus, tank.T_air)
        # Update Q_VL
        my_tank.Q_VL = Q_VL(my_tank)
        Q_VL_analytical[i] = my_tank.Q_VL
        # Update C_neq, D_neq
        C_neq, D_neq = analytical_neq(my_tank)
    return timespan, V_L_analytical, Q_VL_analytical, T_V_analytical
