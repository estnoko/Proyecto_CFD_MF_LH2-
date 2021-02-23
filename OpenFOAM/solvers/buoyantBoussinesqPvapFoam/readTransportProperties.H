singlePhaseTransportModel laminarTransport(U, phi);

// Thermal expansion coefficient [1/K]
dimensionedScalar beta
(
    "beta",
    dimless/dimTemperature,
    laminarTransport
);

// Reference temperature [K]
dimensionedScalar TRef("TRef", dimTemperature, laminarTransport);

// Laminar Prandtl number
dimensionedScalar Pr("Pr", dimless, laminarTransport);

// Turbulent Prandtl number
dimensionedScalar Prt("Prt", dimless, laminarTransport);

// Specific heat
dimensionedScalar cp = 64.614 ;// J/mol

// Latent heat of vaporization
// double deltaH = 6100; //J/mol
dimensionedScalar deltaH("deltaH", dimless, laminarTransport);

// Defining saturation temperature
dimensionedScalar T_sat = 264.651 / (3.7362 - Foam::log10(pvap[1]/1e5) ) + 6.788;
// Molar weight
// double MW = 14.0067;
dimensionedScalar MW("MW", dimensionSet(1, 0, 0, 0, -1, 0, 0), laminarTransport);

// Double rho
dimensionedScalar rho_L("rho_L", dimless, laminarTransport);
const volScalarField& nu = laminarTransport.nu();
dimensionedScalar k_L = nu.internalField()[0]*rho_L*1e3*cp/(MW*Pr);

// vapour to liquid to total vapour heat ingress ratio
dimensionedScalar r_q("r_q", dimless, laminarTransport);

// Vapour temperature
dimensionedScalar T_vap = T_sat;

// Error
dimensionedScalar pbuild_err = 1;

// Required for iterations
dimensionedScalar p_old, p_new;
dimensionedScalar T_old, T_new;


dimensionedScalar Q_V = 0;  // Vapour heat ingress
dimensionedScalar Q_VL = 0; // Estimation of the vapour to liquid heat transfer

// Tank transport properties

dimensionedScalar U_dry("U_dry", dimless, laminarTransport);
//dimensionedScalar U_dry = 0.039;

dimensionedScalar d_i("d_i", dimless, laminarTransport); // Internal diameter [m]
dimensionedScalar tank_height("tank_height", dimless, laminarTransport); // Tank height
dimensionedScalar LF("LF", dimless, laminarTransport); // Initial liquid filling
dimensionedScalar A_T = constant::mathematical::pi *pow(d_i,2)/4;
dimensionedScalar V_tank = A_T*tank_height;
// Vapour volume
dimensionedScalar V_vap = V_tank*(1-LF); //0.00174163;

// Defining number of moles evaporated
dimensionedScalar n_evaporated = pvap[1]*V_vap / (8.314 * T_vap); // Ideal gas
dimensionedScalar nvap_dt = 0; // Number of moles evaporated at each time-step
dimensionedScalar A_dry = V_vap/A_T * constant::mathematical::pi * d_i;
