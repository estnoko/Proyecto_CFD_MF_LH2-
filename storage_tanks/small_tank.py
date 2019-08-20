from tank import Tank
# Tank properties
def create_small(LF=0.97):
    Q_roof = 0 # [W]
    d_i = 1.604 # [m]
    d_o = 1.630 # [m]
    V_tank = 8 # [m^3]
    T_air = 288.15 # [K]
    U_V = 0.019 # W/[m^2*K]
    small_tank = Tank(d_i, d_o, V_tank, LF)
    small_tank.Q_VL = 0
    small_tank.set_HeatTransProps(U_V, U_V, Q_roof = Q_roof, T_air = T_air)
    return small_tank