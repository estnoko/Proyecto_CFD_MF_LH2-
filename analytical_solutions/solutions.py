import numpy as np
import matplotlib.pyplot as plt


def equilibrium_sols(tank):
    """Calculates coefficients C and D in the analytical solution

    Return values:    C, D, V_L0    """
    C = (
        -4
        * tank.d_o
        / tank.d_i ** 2
        * (tank.T_air - tank.cryogen.T_sat)
        / (tank.cryogen.rho_L * (tank.cryogen.h_V - tank.cryogen.h_L))
        * (tank.U_L - tank.U_V)
    )

    D = (
        -1
        / (tank.cryogen.rho_L * (tank.cryogen.h_V - tank.cryogen.h_L))
        * (
            4
            * tank.d_o
            / tank.d_i ** 2
            * (tank.T_air - tank.cryogen.T_sat)
            * tank.U_V
            * tank.V
            + tank.Q_b
        )
    )

    V_L0 = tank.V * tank.LF

    return C, D, V_L0


def V_L(t, C, D, V_L0):
    """Analytical solution for the liquid volume"""
    if C != 0:
        V_L = D / C * (np.exp(C * t) - 1) + V_L0 * np.exp(C * t)
    else:
        V_L = D * t + V_L0
    return V_L


# We can also define the BOG rate
def BOG(t, cryogen, C, D, V_L0):
    """BOG in mol/s"""
    return (cryogen.rho_V - cryogen.rho_L) * (C * V_L(t, C, D, V_L0) + D)


def tau_evap(C, D, V_L0):
    """tau_evap(C,D,V_L0) estimates the evaporation time"""
    if C != 0:
        tau_evap = -1 / C * np.log(1 + V_L0 * C / D)
    else:
        tau_evap = -V_L0 / D
    return tau_evap


# PDE coefficients
def analytical_T_neq(tank):
    """ Calculates the parameters for the vapour temperature
    profile & vapour to liquid heat transfer rate

    Return values:
    chi_minus, chi_plus, c_1, c_2
    """
    name_BC = tank.roof_BC
    cryo = tank.cryogen
    H = cryo.rho_V * cryo.cp_V * tank.v_z
    S = 4 * tank.U_V * tank.d_o / tank.d_i ** 2
    E = S * tank.T_air
    # Temperature gradient at the tank roof, if defined
    try:
        gradT_roof = tank.Q_roof / (tank.k_V_roof * tank.A_T)
    except:
        gradT_roof = tank.Q_roof / (cryo.k_V * tank.A_T)
    # Chi plus minus
    chi_plus = (H + np.sqrt(H ** 2 + 4 * cryo.k_V * S)) / (2 * cryo.k_V)
    chi_minus = (H - np.sqrt(H ** 2 + 4 * cryo.k_V * S)) / (2 * cryo.k_V)

    b_plus = np.exp(tank.l_V * chi_plus)
    b_minus = np.exp(tank.l_V * chi_minus)

    a_plus = chi_plus * b_plus
    a_minus = chi_minus * b_minus

    if name_BC == "Neumann":
        c_1 = (a_plus * (cryo.T_sat - tank.T_air) - gradT_roof) / (a_plus - a_minus)
        c_2 = (a_minus * (tank.T_air - cryo.T_sat) + gradT_roof) / (a_plus - a_minus)
    elif name_BC == "Robin":
        try:
            gamma = tank.U_roof / tank.k_V_roof
        except:
            gamma = tank.U_V / tank.k_V_roof
        c_1 = (
            (cryo.T_sat - tank.T_air)
            * (a_plus + gamma * b_plus)
            / ((a_plus + gamma * b_plus) - (a_minus + gamma * b_minus))
        )
        c_2 = (
            (tank.T_air - cryo.T_sat)
            * (a_minus + gamma * b_minus)
            / ((a_plus + gamma * b_plus) - (a_minus + gamma * b_minus))
        )
    else:
        raise Exception("Unsupported BC, use Neumann or Robin")
    return chi_minus, chi_plus, c_1, c_2


def T_V(z, c_1, c_2, chi_minus, chi_plus, T_air):
    """Outputs the vapour temperature profile.
    z must be a length vector with 0 < z < l_V.
    The coefficients of the vapour T profile are also inputs"""
    TV = c_1 * np.exp(z * chi_minus) + c_2 * np.exp(z * chi_plus) + T_air
    return TV


def Q_VL(tank):
    """Calculates the vapour to liquid heat ingress"""
    chi_minus, chi_plus, c_1, c_2 = analytical_T_neq(tank)
    Q = (
        np.pi
        * tank.d_i ** 2
        / 4
        * tank.cryogen.k_int
        * (c_1 * chi_minus + c_2 * chi_plus)
    )
    return Q


def Tv_avg(tank):
    """Calculates the average vapour temperature
    for the non-equilibrium model"""
    chi_minus, chi_plus, c_1, c_2 = analytical_T_neq(tank)
    Tv_avg = tank.T_air + 1 / tank.l_V * (
        c_1 / chi_minus * (np.exp(tank.l_V * chi_minus) - 1)
        + c_2 / chi_plus * (np.exp(tank.l_V * chi_plus) - 1)
    )
    return Tv_avg


def analytical_neq(tank):
    """Calculates C_neq and D_neq coefficients"""
    C_neq = (
        -4
        * tank.d_o
        / tank.d_i ** 2
        * (tank.T_air - tank.cryogen.T_sat)
        / (tank.cryogen.rho_L * (tank.cryogen.h_V - tank.cryogen.h_L))
        * tank.U_L
    )

    D_neq = -(tank.Q_b + tank.Q_VL) / (
        tank.cryogen.rho_L * (tank.cryogen.h_V - tank.cryogen.h_L)
    )
    return C_neq, D_neq


def Tv_plot(tank):
    """Returns zspan, vapour length span and
    vapour temperature, to be plotted"""
    zspan = np.linspace(0, tank.l_V, 100)
    chi_minus, chi_plus, c_1, c_2 = analytical_T_neq(tank)
    Tv_an = T_V(
        zspan,
        c_1=c_1,
        c_2=c_2,
        chi_minus=chi_minus,
        chi_plus=chi_plus,
        T_air=tank.T_air,
    )
    # plt.plot(zspan, Tv_an, 'r')
    # plt.xlabel("Height")
    # plt.ylabel("Vapour Temperature")
    return zspan, Tv_an
