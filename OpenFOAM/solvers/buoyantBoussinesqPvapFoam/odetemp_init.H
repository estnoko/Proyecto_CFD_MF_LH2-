    ode_temp.Q_V = Q_V;
    ode_temp.Q_VL = Q_VL;
    ode_temp.T_sat = T_sat;
    ode_temp.deltaH = deltaH;
    ode_temp.Cv = Cv;
    ode_temp.Cp_V = Cp_V;
    ode_temp.k_V = k_V;
    ode_temp.rho_L = rho_L;
    ode_temp.V_vap = V_vap;
    ode_temp.qL_int_flux = qL_int_flux;
    ode_temp.n_evaporated = n_evaporated;
    ode_temp.rho_gas = rho_gas;
    ode_temp.T_vap = T_vap;
    ode_temp.p_new = p_new;
    ode_temp.r_q = r_q;
    ode_temp.h_VL = h_VL;
    ode_temp.A_T = A_T;
    ode_temp.U_dry = U_dry;
    ode_temp.d_o = d_o;
    ode_temp.d_i = d_i;
    ode_temp.dmdt = dmdt;
    ode_temp.T_air = T_air.value();
    ode_temp.debug = false;
    // Read vapour properties
    const label nz_v = nz_V.value();
    // Initialise mesh
    scalar dz_v = (V_vap.value()/A_T.value()) / (nz_v);
    // Vapour temperature 1-D array initialisation
    // Template constructor: label n, value
    scalarField temp_v(nz_v);
    // Initialise vapor temperature at the saturation temperature
    // of the stored cryogen at the initial conditions
    for(label i=0; i <= temp_v.size(); i++)
    {
        temp_v[i] = T_vap.value();
    }
    ode_temp.dz_v = dz_v;
