/*---------------------------------------------------------------------------*\
  =========                 |
  \\      /  F ield         | OpenFOAM: The Open Source CFD Toolbox
   \\    /   O peration     |
    \\  /    A nd           | Copyright (C) 2011-2017 OpenFOAM Foundation
     \\/     M anipulation  |
-------------------------------------------------------------------------------
License
    This file is part of OpenFOAM.

    OpenFOAM is free software: you can redistribute it and/or modify it
    under the terms of the GNU General Public License as published by
    the Free Software Foundation, either version 3 of the License, or
    (at your option) any later version.

    OpenFOAM is distributed in the hope that it will be useful, but WITHOUT
    ANY WARRANTY; without even the implied warranty of MERCHANTABILITY or
    FITNESS FOR A PARTICULAR PURPOSE.  See the GNU General Public License
    for more details.

    You should have received a copy of the GNU General Public License
    along with OpenFOAM.  If not, see <http://www.gnu.org/licenses/>.

Application
    buoyantBoussinesqPimpleFoam

Group
    grpHeatTransferSolvers

Description
    Transient solver for buoyant, turbulent flow of incompressible fluids.

    Uses the Boussinesq approximation:
    \f[
        rho_{k} = 1 - beta(T - T_{ref})
    \f]

    where:
        \f$ rho_{k} \f$ = the effective (driving) kinematic density
        beta = thermal expansion coefficient [1/K]
        T = temperature [K]
        \f$ T_{ref} \f$ = reference temperature [K]

    Valid when:
    \f[
        \frac{beta(T - T_{ref})}{rho_{ref}} << 1
    \f]

\*---------------------------------------------------------------------------*/

#include "fvCFD.H"
#include "singlePhaseTransportModel.H"
#include "turbulentTransportModel.H"
#include "radiationModel.H"
#include "fvOptions.H"
#include "pimpleControl.H"
#include "ODESystem.H"
#include "ODESolver.H"
#include "trapezoidal.H"
#include <algorithm>

// * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * //

class pvODE
:
    public ODESystem
{

public:

    // Empty constructor
    pvODE()
    {}

    label nEqns() const
    {
        return 1;
    }

    // Define public variables that can be accessed
    // In the ODE system
    dimensionedScalar r_q;
    dimensionedScalar Q_V;
    dimensionedScalar Q_VL;
    dimensionedScalar T_sat;
    dimensionedScalar deltaH;
    dimensionedScalar Cv;
    dimensionedScalar Cp_V;
    dimensionedScalar rho_L;
    dimensionedScalar V_vap;
    dimensionedScalar T_vap;
    dimensionedScalar rho_gas;
    dimensionedScalar n_evaporated;
    dimensionedScalar qL_int_flux;
    dimensionedScalar p_new;
    dimensionedScalar vapourHeatTransferModel;
    dimensionedScalar A_T;
    dimensionedScalar h_VL;
    dimensionedScalar dmdt_wall;
    dimensionedScalar Q_VI;
    dimensionedScalar Q_L_wb;
    dimensionedScalar eta_evap;
    //
    dimensionedScalar dmdt;
    bool debug;


    void derivatives
    (
        const scalar t,
        const scalarField& p,
        scalarField& dpdt
    ) const
    {
        if (r_q.value() < 1) { 
            // The vapour is allowed to be superheated, and the
            // vapour to liquid heat ingress is controlled by
            // r_q = Q_VL/Q_V_in. or a convection coefficient
            dimensionedScalar Q_VI(0);
            // Define vapour to liquid heat ingress
            if (vapourHeatTransferModel.value() == 2)
                {
                    // Fixed r_q
                    Q_VI = r_q*Q_V;
                }
            else if (vapourHeatTransferModel.value() == 3)
            {
                // convectionCoefficient model
                Q_VI = h_VL * A_T * (T_vap - T_sat);
                Info << "Q_VI convection = " << Q_VI.value() << endl;
            }
  
            dimensionedScalar LHS =  (Q_V - Q_VI) + (Q_VI + qL_int_flux + dmdt_wall * deltaH + Q_L_wb)*Cp_V*T_sat/(deltaH);

            // Info << " LHS = " << LHS.value() << endl;
            // Info << " Q_VI = " << Q_VI.value() << endl;

            dimensionedScalar dpdtdim = 8.314 / (Cp_V*V_vap) * LHS - p[0] * (Q_VI + qL_int_flux + dmdt_wall*deltaH + Q_L_wb) / (deltaH * rho_L);

            dpdt[0] = dpdtdim.value();
        } else {
            // The vapour is at equilibrium with the liquid
            dimensionedScalar F = deltaH/ V_vap * pow((Cv*T_sat + (deltaH/(8.314*T_sat)-1) * rho_L / (rho_L - rho_gas) *
            (deltaH - p[0] * (1/rho_gas - 1/rho_L) )), -1);
            dimensionedScalar dpdtdim = (F * (Q_V + qL_int_flux + Q_L_wb + dmdt_wall*deltaH));

            dpdt[0] = dpdtdim.value();
            
            // Optional debug prints
            if(debug == true)
            {
                Info << "Q_V_ode = " << Q_V.value() << "W" << endl;
                Info << "qL_int_flux = " << qL_int_flux.value() << "W" << endl;
                Info << "Q_L_wb = " << Q_L_wb.value() << endl;
            }
        }
    }

    // No jacobian at the beginning
    void jacobian
    (
        const scalar x,
        const scalarField& y,
        scalarField& dfdx,
        scalarSquareMatrix& dfdy
    ) const
    {

    }
};

class tempv_ODE
:
    public ODESystem
{

public:

    // Empty constructor
    tempv_ODE()
    {}

    label nEqns() const
    {
        return nz_v;
    }

    // Define public variables that can be accessed
    // In the ODE system
    // Number of nodes
    label nz_v;
    // Heat flux ratio
    dimensionedScalar r_q;
    dimensionedScalar Q_V;
    dimensionedScalar Q_VL;
    dimensionedScalar T_sat;
    dimensionedScalar deltaH;
    dimensionedScalar Cv;
    dimensionedScalar Cp_V;
    dimensionedScalar rho_L;
    dimensionedScalar V_vap;
    dimensionedScalar T_vap;
    dimensionedScalar rho_gas;
    dimensionedScalar n_evaporated;
    dimensionedScalar qL_int_flux;
    dimensionedScalar p_new;
    dimensionedScalar vapourHeatTransferModel;
    dimensionedScalar A_T;
    dimensionedScalar h_VL;
    dimensionedScalar dmdt_wall;
    dimensionedScalar Q_VI;
    dimensionedScalar Q_L_wb;
    dimensionedScalar eta_evap;
    // Grid spacing in the vertical direction, uniform mesh
    dimensionedScalar dz_v;
    // Vapour phase thermal conductivity
    dimensionedScalar k_V;
    // Vapour phase heat transfer coefficient
    dimensionedScalar U_dry;
    // Tank internal and external diameters
    dimensionedScalar d_o;
    dimensionedScalar d_i;
    // Temperature of the surroundings
    dimensionedScalar T_air;
    dimensionedScalar dmdt;
    // Bulk evaporation and condesation coefficients
    scalar f_e;
    scalar f_c;
    bool debug;
    // Roof boundary condition
    word roof_bc;
    dimensionedScalar q_roof;
    dimensionedScalar U_roof;
    
    // Pointer to global wall temperature field
    const scalarField* T_side_wall_ptr;
    label nWallFaces;

    void derivatives
    (
        const scalar t,
        const scalarField& temp_v,
        scalarField& dTv_dt
    ) const
    {
    // Huerta and Vesovic (2019) vapour phase 1-D model extended with evaporation
    // and condensation switches
    // Vapour thermal conductivity
    // Initial vertical spacing
    // Info << "deltaz_v = " << dz_v << "m" << endl; 
    // Finite difference coefficients
    double alpha_v = k_V.value() / (rho_gas.value() * Cp_V.value());
    // Advective velocity
    double v_z = dmdt.value() / (A_T.value() * rho_gas.value());
    // Info << "Vapour velocity "  << v_z << "m/s" << endl;
    // Info << "alpha_V  "  << alpha_v << "m^2/s" << endl;
    // Just for completeness, BC declared outside
    dTv_dt[0] = 0;
    
    // Wall heating, dependent on vapour temperature 
    dimensionedScalar S_wall;
    dimensionedScalar dtv_dt;
    // Bulk condensation
    dimensionedScalar S_c(0);

    // Info << "Vapour temperature array " <<  temp_v << endl;

    for(label i=1; i < temp_v.size() - 1; i++) 
    {
        // Bulk condensation source term
        if(temp_v[i] < temp_v[0]){
            S_c = f_c * (temp_v[0]- temp_v[1]);
        } else {
            S_c = 0;
        }

        // Conjugate Heat Transfer wall source term
        // The dry wall index is (nWallFaces + i). The inner surface temperature is at node 4.
        scalar T_wall_inner = (*T_side_wall_ptr)[5 * (nWallFaces + i) + 4];
        S_wall = 4 * 5.0 * (1.0 - eta_evap.value()) / d_i.value() * (T_wall_inner - temp_v[i]);

        // Heat diffusion
        dtv_dt = alpha_v * (temp_v[i+1] - 2*temp_v[i] + temp_v[i-1]) / pow(dz_v,2)
        // Advection
        // - v_z * (temp_v[i+1] - temp_v[i-1]) / (2*dz_v) +
        + 
        // Source term
        alpha_v/k_V.value() * S_wall - S_c;
                // Info << "dtv_dt" << dtv_dt << "K/s" << endl;
        dTv_dt[i] = dtv_dt.value();
        
        if(debug)
            {
            Info << "Diffusion term = " << alpha_v * (temp_v[i+1] - 2*temp_v[i] + temp_v[i-1]) / pow(dz_v,2) 
            << "K/s" << endl; 
            Info << "Advection term = " << v_z * (temp_v[i+1] - temp_v[i-1]) / (2*dz_v) <<
            " K/s " << endl;
            Info << "S_wall term = " << alpha_v/k_V.value() * S_wall << "K/s" << endl;
            } 
    }

    // No flux at the roof  boundary condition
    dTv_dt[temp_v.size()-1] = 1/3.0 * ( 4*dTv_dt[temp_v.size()-2] - dTv_dt[temp_v.size()-3]);

    }

    // No jacobian at the beginning
    void jacobian
    (
        const scalar x,
        const scalarField& y,
        scalarField& dfdx,
        scalarSquareMatrix& dfdy
    ) const
    {

    }
};

int main(int argc, char *argv[])
{
    #include "postProcess.H"

    #include "addCheckCaseOptions.H"
    #include "setRootCase.H"
    #include "createTime.H"
    #include "createMesh.H"
    #include "createControl.H"
    #include "createFields.H"
    #include "createTimeControls.H"
    #include "CourantNo.H"
    #include "setInitialDeltaT.H"
    #include "initContinuityErrs.H"
    turbulence->validate();

    // * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * //

    Info<< "\nStarting time loop\n" << endl;
    // Liquid thermal conductivity
    Info << "k_L input = " << k_L << endl;

    Info << "\nReading non-standard transport properties" << endl;
    Info << "Cv = " << Cv.value() << endl;
    Info << "DH_LV = " << deltaH.value() << endl;
    Info << "MW = " << MW.value() << endl;
    Info<< "\n Reading tank heat transfer properties" << endl;
    Info << "U_dry = " << U_dry.value() << endl;
    Info << "A_T =" << A_T.value() << endl;
    Info << "A_dry = " << A_dry.value() << endl;
    Info << "Creating ODE system for pressure evolution integration" << endl;
    Info << "V_tank = " << V_tank.value() << endl;
    // Vapour to liquid to total vapour heat ingress ratio
    Info << "r_q = " << r_q.value() << endl;
    Info << "rho_L = " << rho_L.value() << endl;
    
    Info << " Vapour heat transfer model = " << vapourHeatTransferModel << endl;
    Info << "Roof boundary condition: " << roof_bc << endl;
    // Non-equilibrium model prints
    Info << "f_e = " << f_e << endl;
    Info << "f_c = " << f_c << endl;


    // Pressure ODE
    pvODE ode;
    // Temperature ODE system
    tempv_ODE ode_temp;
    label nWallFaces = 0;

    // Create ODEsystem
    ode.Q_V = Q_V;
    ode.Q_VL = Q_VL;
    ode.T_sat = T_sat;
    ode.deltaH = deltaH;
    ode.Cv = Cv;
    ode.Cp_V = Cp_V;
    ode.rho_L = rho_L;
    ode.V_vap = V_vap;
    ode.qL_int_flux = qL_int_flux;
    ode.n_evaporated = n_evaporated;
    ode.rho_gas = rho_gas;
    ode.T_vap = T_vap;
    ode.p_new = p_new;
    ode.r_q = r_q;
    ode.h_VL = h_VL;
    ode.A_T = A_T;
    ode.vapourHeatTransferModel = vapourHeatTransferModel;

    dictionary dict;
    dict.add("solver", "RKF45");
    // Create ODE solver for pressure
    autoPtr<ODESolver> odeSolver = ODESolver::New(ode,dict);
    Info << "Initialisiting ODE solver for temperature" << endl;
    // Read vapour properties
    const label nz_v = nz_V.value();
    // Initialise mesh
    scalar dz_v = (V_vap.value()/A_T.value()) / (nz_v);
    // Vapour temperature 1-D array initialisation
    scalarField temp_v(nz_v);
    // Create dimensionless vapour mesh with the initial vapour volume
    scalarField vapour_mesh(nz_v);
    #include "odetemp_init.H"
    Info << "Create temperature object" << endl;
    // Create ODE solver for temperature
    autoPtr<ODESolver> odeSolver_temp = ODESolver::New(ode_temp,dict);
    // Vapour temperature derivative
    scalarField dTv_dt(ode_temp.nEqns());

    // Pressure and pressure derivative
    scalarField p_RK(ode.nEqns()); // Initialize Runge Kutta integration
    scalarField dpdt(ode.nEqns());
    // Initial pressure

    p_RK[0] = pvap[1];
    // Initialize temperature
    if (r_q.value() == 1)
    {
        T_vap = p_RK[0] / (8.314 * rho_gas);
    }

    // If the analytical solutions are being used, initialise the temperature
    // to the pseudo-steady state value for vapour temperature
    if(vapourHeatTransferModel.value() == 4)
    {
        T_old = T_vap;
        scalar err = 1;
        while (err > 1e-4) {
            #include "analytical_pss.H"
            #include "analytical_T_vap.H"
            err = T_vap.value() - T_old.value();
            T_old = T_vap;
        }
    }
    rho_gas = pvap[1] / (8.314 * T_vap);
    // Update n_evaporated to provide consistent
    // initial Pressure
    n_evaporated = V_vap * rho_gas;
    Info << "p0 = " << p_RK[0] << "Pa" << endl;
    Info << "T_vap_0 " << T_vap.value() << endl;
    // Initialize liquid temperature
    auto TL_av = T.weightedAverage(mesh.V());

    while (runTime.run())
    {
        #include "readTimeControls.H"
        #include "CourantNo.H"
        #include "setDeltaT.H"

        runTime++;

        Info<< "Time = " << runTime.timeName() << nl << endl;

        // --- Pressure-velocity PIMPLE corrector loop
        while (pimple.loop())
        {
            #include "UEqn.H"
            #include "TEqn.H"

            // --- Pressure corrector loop
            while (pimple.correct())
            {
                #include "pEqn.H"
            }

            if (pimple.turbCorr())
            {
                laminarTransport.correct();
                turbulence->correct();
            }
        }

        // Access interphase temperature values

        // Find Patch ID for the interphase
        label interface = mesh.boundaryMesh().findPatchID("interphase");

        // Compute T gradients at the interface
        surfaceScalarField SnGrad
        (
            fvc::snGrad(T)
        );
        scalarField gradTL_int = SnGrad.boundaryField()[interface];

        // Get the areas of each face in the interphase boundary
        const scalarField magInterfaceAreas (mesh.magSf().boundaryField()[interface]);
        
        // Add the heat flux along all the sides of the interface

        dimensionedScalar qL_int_flux = 0;
        forAll(magInterfaceAreas, i)
        {
            qL_int_flux += -magInterfaceAreas[i] * gradTL_int[i];
        }
        
        // Recover the whole disk from the wedge
        qL_int_flux *= scaling_factor * k_L.value() ;
        // Liquid to interface heat transfer rate
        Info << "Q_LI = " << qL_int_flux.value() << " W "<< endl;

        T_old = T_sat;
        //T_sat = 264.651 / (3.7362 - Foam::log10(p_RK[0]/1e5) ) + 6.788;
        T_sat = B_ant / (A_ant - Foam::log10(p_RK[0]/1e5)) - C_ant;
        // Construct vapour temperature polynomials
        #include "analytical_pss.H"

        // Calculate roof temperature
        if (vapourHeatTransferModel.value() == 4)
        {
            // Calculate roof temperature
            #include "analytical_Tv_roof.H"
        }
        else if (vapourHeatTransferModel.value() == 5)
        {
            // Set roof temperature as the vapour temperature of the last node
            Tv_roof = temp_v[nz_v-1];
        }
        
        #include "calcEvapMol.H" // Calculate evaporated moles
        T_new = T_sat;

        // P-V-T isochoric loop
        p_old = p_RK[0];
        // Info << "p_old = " << p_old.value() << " Pa " << endl;
        // dimensionedScalar rho_gas = n_evaporated / V_vap;

        A_dry = V_vap/A_T * constant::mathematical::pi * d_o;
        A_wet = (V_tank-V_vap)/A_T * constant::mathematical::pi * d_o;
        Info << "V_vap = " << V_vap.value() << " m3 " << endl;
        Info << "A_dry = " << A_dry.value() << " m2 " << endl;
        Info << "A_wet = " << A_wet.value() << " m2 " << endl;

        // 2-D Wall Model for Side Wall, Bottom, and Roof
        const scalar rho_w = 7900.0;
        const scalar Cp_w = 500.0;
        const scalar k_w = 16.2;
        const scalar L_w = 0.021;
        const label M = 4;
        const scalar dx = L_w / M;
        const scalar alpha_w = k_w / (rho_w * Cp_w);

        // Dynamic sizes determined at runtime
        static label nBottomFaces = 0;
        static label nz_v = 0;

        static scalarField T_side_wall;
        static scalarField T_bottom_wall;
        static scalarField T_roof_wall(5, 30.53712);

        static labelList global_idx;
        static labelList bottom_idx;
        static scalarField z_global;
        static bool initialized = false;

        label wallPatchID_conduction = mesh.boundaryMesh().findPatchID("tank_wall");
        const fvPatch& wallPatch = mesh.boundary()[wallPatchID_conduction];

        label bottomPatchID_conduction = mesh.boundaryMesh().findPatchID("bottom");
        const fvPatch& bottomPatch = mesh.boundary()[bottomPatchID_conduction];

        if (!initialized)
        {
            nWallFaces = wallPatch.size();
            reduce(nWallFaces, sumOp<label>());

            nBottomFaces = bottomPatch.size();
            reduce(nBottomFaces, sumOp<label>());

            nz_v = temp_v.size();

            T_side_wall.setSize((nWallFaces + nz_v) * 5, 30.53712);
            T_bottom_wall.setSize(nBottomFaces * 5, 30.53712);
            z_global.setSize(nWallFaces + nz_v, 0.0);

            // 1. Wet wall global indices (ordered by Z)
            scalarField z_local(wallPatch.size());
            forAll(wallPatch.Cf(), i)
            {
                z_local[i] = wallPatch.Cf()[i].component(vector::Z);
            }
            scalarField all_z;
            if (Pstream::master())
            {
                DynamicList<scalar> all_z_dyn;
                forAll(z_local, i)
                {
                    all_z_dyn.append(z_local[i]);
                }
                for (label procI = 1; procI < Pstream::nProcs(); ++procI)
                {
                    IPstream fromProc(Pstream::commsTypes::blocking, procI);
                    scalarField proc_z;
                    fromProc >> proc_z;
                    forAll(proc_z, j)
                    {
                        all_z_dyn.append(proc_z[j]);
                    }
                }
                all_z.transfer(all_z_dyn);
                std::sort(all_z.begin(), all_z.end());
            }
            else
            {
                OPstream toMaster(Pstream::commsTypes::blocking, 0);
                toMaster << z_local;
            }
            Pstream::broadcast(all_z);

            global_idx.setSize(wallPatch.size());
            forAll(z_local, i)
            {
                label min_idx = 0;
                scalar min_dist = GREAT;
                forAll(all_z, j)
                {
                    scalar dist = mag(all_z[j] - z_local[i]);
                    if (dist < min_dist)
                    {
                        min_dist = dist;
                        min_idx = j;
                    }
                }
                global_idx[i] = min_idx;
            }

            // 2. Bottom wall global indices (ordered by X)
            scalarField x_local(bottomPatch.size());
            forAll(bottomPatch.Cf(), i)
            {
                x_local[i] = bottomPatch.Cf()[i].component(vector::X);
            }
            scalarField all_x;
            if (Pstream::master())
            {
                DynamicList<scalar> all_x_dyn;
                forAll(x_local, i)
                {
                    all_x_dyn.append(x_local[i]);
                }
                for (label procI = 1; procI < Pstream::nProcs(); ++procI)
                {
                    IPstream fromProc(Pstream::commsTypes::blocking, procI);
                    scalarField proc_x;
                    fromProc >> proc_x;
                    forAll(proc_x, j)
                    {
                        all_x_dyn.append(proc_x[j]);
                    }
                }
                all_x.transfer(all_x_dyn);
                std::sort(all_x.begin(), all_x.end());
            }
            else
            {
                OPstream toMaster(Pstream::commsTypes::blocking, 0);
                toMaster << x_local;
            }
            Pstream::broadcast(all_x);

            bottom_idx.setSize(bottomPatch.size());
            forAll(x_local, i)
            {
                label min_idx = 0;
                scalar min_dist = GREAT;
                forAll(all_x, j)
                {
                    scalar dist = mag(all_x[j] - x_local[i]);
                    if (dist < min_dist)
                    {
                        min_dist = dist;
                        min_idx = j;
                    }
                }
                bottom_idx[i] = min_idx;
            }

            // 3. Populate wet wall z coordinates in z_global directly from sorted all_z
            for (label k = 0; k < nWallFaces; ++k)
            {
                z_global[k] = all_z[k];
            }

            initialized = true;
        }

        // 4. Update dry wall z coordinates dynamically as V_vap changes
        for (label j = 0; j < nz_v; ++j)
        {
            z_global[nWallFaces + j] = 13.279 + vapour_mesh[j] * V_vap.value() / A_T.value();
        }

        static scalar last_time_wall = -1.0;
        scalar cur_time = runTime.timeOutputValue();
        scalar dt = runTime.deltaTValue();

        if (cur_time != last_time_wall && dt > 1e-9)
        {
            // 1. Gather fluid temperatures and Htc next to the side wall
            scalarField T_c_side_local(nWallFaces + nz_v, 0.0);
            scalarField h_int_side_local(nWallFaces + nz_v, 0.0);

            scalarField T_c_wall(T.boundaryField()[wallPatchID_conduction].patchInternalField());
            const scalarField& deltaCoeffs_wall = wallPatch.deltaCoeffs();

            const turbulenceModel& tur = mesh.lookupObject<turbulenceModel>("turbulenceProperties");
            const volScalarField& alphat = mesh.lookupObject<volScalarField>("alphat");
            const volScalarField& rhok = mesh.lookupObject<volScalarField>("rhok");
            const auto& transport = mesh.lookupObject<IOdictionary>("transportProperties");

            const scalar rho_0 = readScalar(transport.lookup("rho_L"));
            const volScalarField rho = rho_0 * rhok;
            const scalar Pr = readScalar(transport.lookup("Pr"));
            
            scalar Cp = readScalar(transport.lookup("cp"));
            const scalar MW = readScalar(transport.lookup("MW"));
            Cp = Cp * 1000 / MW;

            const volScalarField nu  = tur.nu();
            const volScalarField alphaEff = alphat/rho + nu/Pr;

            const fvPatchField<double>& alphaEffPatch_wall = alphaEff.boundaryField()[wallPatchID_conduction];
            const fvPatchField<double>& rhoPatch_wall = rho.boundaryField()[wallPatchID_conduction];
            const scalarField k_eff_wall = alphaEffPatch_wall * rhoPatch_wall * Cp;

            forAll(wallPatch.Cf(), i)
            {
                label k = global_idx[i];
                T_c_side_local[k] = T_c_wall[i];
                h_int_side_local[k] = k_eff_wall[i] * deltaCoeffs_wall[i];
            }

            scalarField T_c_side(nWallFaces + nz_v, 0.0);
            scalarField h_int_side(nWallFaces + nz_v, 0.0);
            for (label k = 0; k < nWallFaces; ++k)
            {
                T_c_side[k] = T_c_side_local[k];
                reduce(T_c_side[k], sumOp<scalar>());
                h_int_side[k] = h_int_side_local[k];
                reduce(h_int_side[k], sumOp<scalar>());
            }

            for (label j = 0; j < nz_v; ++j)
            {
                T_c_side[nWallFaces + j] = temp_v[j];
                h_int_side[nWallFaces + j] = 5.0; // dry wall heat transfer coefficient
            }

            // 2. Gather fluid temperatures and Htc next to bottom wall
            scalarField T_c_bot_local(nBottomFaces, 0.0);
            scalarField h_int_bot_local(nBottomFaces, 0.0);

            scalarField T_c_bottom(T.boundaryField()[bottomPatchID_conduction].patchInternalField());
            const scalarField& deltaCoeffs_bottom = bottomPatch.deltaCoeffs();

            const fvPatchField<double>& alphaEffPatch_bot = alphaEff.boundaryField()[bottomPatchID_conduction];
            const fvPatchField<double>& rhoPatch_bot = rho.boundaryField()[bottomPatchID_conduction];
            const scalarField k_eff_bot = alphaEffPatch_bot * rhoPatch_bot * Cp;

            forAll(bottomPatch.Cf(), i)
            {
                label k = bottom_idx[i];
                T_c_bot_local[k] = T_c_bottom[i];
                h_int_bot_local[k] = k_eff_bot[i] * deltaCoeffs_bottom[i];
            }

            scalarField T_c_bot(nBottomFaces, 0.0);
            scalarField h_int_bot(nBottomFaces, 0.0);
            for (label k = 0; k < nBottomFaces; ++k)
            {
                T_c_bot[k] = T_c_bot_local[k];
                reduce(T_c_bot[k], sumOp<scalar>());
                h_int_bot[k] = h_int_bot_local[k];
                reduce(h_int_bot[k], sumOp<scalar>());
            }

            // --- Conjugate wall -> liquid heat-flux diagnostic ---------------
            // Integrated heat rate the liquid receives at the wetted side wall
            // and the bottom, using the same k_eff = alphaEff*rho*Cp that the
            // temperature equation transports with. Positive = into the liquid.
            // Directly comparable (same 5 deg wedge) to the multiphase
            // solid_to_cryogen wallHeatFlux integral.
            const scalarField& magSf_wall = wallPatch.magSf();
            const scalar Q_wall_liquid = gSum
            (
                k_eff_wall * deltaCoeffs_wall
              * (T.boundaryField()[wallPatchID_conduction] - T_c_wall)
              * magSf_wall
            );

            const scalarField& magSf_bot = bottomPatch.magSf();
            const scalar Q_bot_liquid = gSum
            (
                k_eff_bot * deltaCoeffs_bottom
              * (T.boundaryField()[bottomPatchID_conduction] - T_c_bottom)
              * magSf_bot
            );

            if (Pstream::master())
            {
                static autoPtr<OFstream> qWallFile;
                if (!qWallFile.valid())
                {
                    mkDir(runTime.path()/"postProcessing/wallLiquidFlux/0");
                    qWallFile.reset
                    (
                        new OFstream
                        (
                            runTime.path()/"postProcessing/wallLiquidFlux/0/flux.dat"
                        )
                    );
                    qWallFile() << "# Time\tQ_tankWall_to_liquid[W]\tQ_bottom_to_liquid[W]\n";
                }
                qWallFile() << runTime.timeOutputValue() << "\t"
                            << Q_wall_liquid << "\t" << Q_bot_liquid << "\n";
                qWallFile().flush();
            }

            // 3. Solve 2-D conduction for Side Wall
            scalarField T_side_wall_old = T_side_wall;
            for (label k = 0; k < nWallFaces + nz_v; ++k)
            {
                scalar T0 = T_side_wall_old[5*k + 0];
                scalar T1 = T_side_wall_old[5*k + 1];
                scalar T2 = T_side_wall_old[5*k + 2];
                scalar T3 = T_side_wall_old[5*k + 3];
                scalar T4 = T_side_wall_old[5*k + 4];

                // Outer surface convection with T_air (semi-implicit)
                scalar coeff0 = (rho_w * Cp_w * dx) / (2.0 * dt);
                scalar T0_new = (coeff0 * T0 + U_dry.value() * T_air.value() + (k_w / dx) * T1) /
                                (coeff0 + U_dry.value() + (k_w / dx));

                // Internal nodes (radial + vertical conduction), solved with a
                // stability-clamped explicit (max-principle) update. Each node is
                // written as a convex combination of its own and its neighbours'
                // old temperatures; where the mesh is well resolved this is the
                // exact FTCS scheme, and where the wall inherits a very small
                // vertical spacing dz from the graded fluid mesh near the liquid
                // surface (which would otherwise violate the explicit diffusion
                // limit dt*alpha_w/dz^2 <= 1/2 and blow up) the weights are scaled
                // down so the update stays bounded.

                // Radial (through-thickness) diffusion number
                const scalar Fo_r = dt * alpha_w / (dx*dx);

                // Vertical (axial) neighbour conductances for this column
                const scalar dz_min = 1e-6;
                scalar aL = 0.0, aR = 0.0, aRoof = 0.0;
                label kL = -1, kR = -1;
                if (k > 0 && k < nWallFaces + nz_v - 1)
                {
                    scalar dz_left  = z_global[k]   - z_global[k-1];
                    scalar dz_right = z_global[k+1] - z_global[k];
                    if (dz_left > dz_min && dz_right > dz_min)
                    {
                        scalar dz_avg = 0.5*(dz_left + dz_right);
                        aL = dt * alpha_w / (dz_left  * dz_avg); kL = k-1;
                        aR = dt * alpha_w / (dz_right * dz_avg); kR = k+1;
                    }
                }
                else if (k == 0) // bottom of the wall stack: insulated
                {
                    scalar dz_right = z_global[1] - z_global[0];
                    if (dz_right > dz_min) { aR = dt * alpha_w / (dz_right*dz_right); kR = 1; }
                }
                else // top of the wall stack: connects to the roof outer edge
                {
                    scalar dz_left = z_global[k] - z_global[k-1];
                    if (dz_left > dz_min) { aL = dt * alpha_w / (dz_left*dz_left); kL = k-1; }
                    scalar dz_roof = 13.958 - z_global[k];
                    if (dz_roof > 1e-4) { aRoof = dt * alpha_w / (dz_roof*dz_roof); }
                }

                // Stability clamp: keep the total off-diagonal weight (and hence
                // the self weight) within the max-principle bound, with a small
                // safety margin.
                const scalar sumOff = 2.0*Fo_r + aL + aR + aRoof;
                const scalar wScale = (sumOff > 0.98) ? (0.98/sumOff) : 1.0;
                const scalar wr = Fo_r*wScale;
                const scalar wL = aL*wScale, wR = aR*wScale, wRoof = aRoof*wScale;
                const scalar wSelf = 1.0 - (2.0*wr + wL + wR + wRoof);

                scalar Tint[5] = {T0, T1, T2, T3, T4};
                scalar Tint_new[5] = {T0, T1, T2, T3, T4};
                for (label i = 1; i <= 3; ++i)
                {
                    scalar TL    = (kL >= 0) ? T_side_wall_old[5*kL + i] : 0.0;
                    scalar TR    = (kR >= 0) ? T_side_wall_old[5*kR + i] : 0.0;
                    scalar TRoof = (aRoof > 0.0) ? T_roof_wall[i] : 0.0;
                    Tint_new[i] =
                        wSelf*Tint[i]
                      + wr*Tint[i-1] + wr*Tint[i+1]
                      + wL*TL + wR*TR + wRoof*TRoof;
                }
                scalar T1_new = Tint_new[1];
                scalar T2_new = Tint_new[2];
                scalar T3_new = Tint_new[3];

                // Inner surface convection (semi-implicit)
                scalar coeff4 = (rho_w * Cp_w * dx) / (2.0 * dt);
                scalar h_int = h_int_side[k];
                scalar T4_new = (coeff4 * T4 + (k_w / dx) * T3 + h_int * T_c_side[k]) /
                                (coeff4 + (k_w / dx) + h_int);

                T_side_wall[5*k + 0] = T0_new;
                T_side_wall[5*k + 1] = T1_new;
                T_side_wall[5*k + 2] = T2_new;
                T_side_wall[5*k + 3] = T3_new;
                T_side_wall[5*k + 4] = T4_new;
            }

            // 4. Solve 1-D Conduction for Bottom Wall
            scalarField T_bottom_wall_old = T_bottom_wall;
            for (label k = 0; k < nBottomFaces; ++k)
            {
                scalar T0 = T_bottom_wall_old[5*k + 0];
                scalar T1 = T_bottom_wall_old[5*k + 1];
                scalar T2 = T_bottom_wall_old[5*k + 2];
                scalar T3 = T_bottom_wall_old[5*k + 3];
                scalar T4 = T_bottom_wall_old[5*k + 4];

                scalar coeff0 = (rho_w * Cp_w * dx) / (2.0 * dt);
                scalar T0_new = (coeff0 * T0 + U_bot.value() * T_air.value() + (k_w / dx) * T1) /
                                (coeff0 + U_bot.value() + (k_w / dx));

                scalar T1_new = T1 + dt * alpha_w * (T0 - 2.0*T1 + T2) / (dx*dx);
                scalar T2_new = T2 + dt * alpha_w * (T1 - 2.0*T2 + T3) / (dx*dx);
                scalar T3_new = T3 + dt * alpha_w * (T2 - 2.0*T3 + T4) / (dx*dx);

                scalar coeff4 = (rho_w * Cp_w * dx) / (2.0 * dt);
                scalar h_int = h_int_bot[k];
                scalar T4_new = (coeff4 * T4 + (k_w / dx) * T3 + h_int * T_c_bot[k]) /
                                (coeff4 + (k_w / dx) + h_int);

                T_bottom_wall[5*k + 0] = T0_new;
                T_bottom_wall[5*k + 1] = T1_new;
                T_bottom_wall[5*k + 2] = T2_new;
                T_bottom_wall[5*k + 3] = T3_new;
                T_bottom_wall[5*k + 4] = T4_new;
            }

            // 5. Solve 1-D Conduction for Roof
            scalar T0 = T_roof_wall[0];
            scalar T1 = T_roof_wall[1];
            scalar T2 = T_roof_wall[2];
            scalar T3 = T_roof_wall[3];
            scalar T4 = T_roof_wall[4];

            scalar coeff0 = (rho_w * Cp_w * dx) / (2.0 * dt);
            scalar T0_new = (coeff0 * T0 + U_roof.value() * T_air.value() + (k_w / dx) * T1) /
                            (coeff0 + U_roof.value() + (k_w / dx));

            scalar T1_new = T1 + dt * alpha_w * (T0 - 2.0*T1 + T2) / (dx*dx);
            scalar T2_new = T2 + dt * alpha_w * (T1 - 2.0*T2 + T3) / (dx*dx);
            scalar T3_new = T3 + dt * alpha_w * (T2 - 2.0*T3 + T4) / (dx*dx);

            scalar coeff4 = (rho_w * Cp_w * dx) / (2.0 * dt);
            scalar h_int_roof = 5.0;
            scalar T4_new = (coeff4 * T4 + (k_w / dx) * T3 + h_int_roof * Tv_roof.value()) /
                            (coeff4 + (k_w / dx) + h_int_roof);

            T_roof_wall[0] = T0_new;
            T_roof_wall[1] = T1_new;
            T_roof_wall[2] = T2_new;
            T_roof_wall[3] = T3_new;
            T_roof_wall[4] = T4_new;

            last_time_wall = cur_time;
        }

        // Compute heat rates using the 2D wall inner surfaces
        scalar h_int_dry = 5.0;
        scalar h_int_roof = 5.0;

        // Sum heat rates over all dry wall layers
        scalar Q_dry_sum = 0.0;
        for (label j = 0; j < nz_v; ++j)
        {
            scalar dz_j = (j == 0) ? (z_global[nWallFaces + 1] - z_global[nWallFaces]) : 
                          (j == nz_v - 1) ? (z_global[nWallFaces + nz_v - 1] - z_global[nWallFaces + nz_v - 2]) : 
                          0.5 * (z_global[nWallFaces + j + 1] - z_global[nWallFaces + j - 1]);
            scalar A_dry_j = dz_j * constant::mathematical::pi * d_o.value();
            Q_dry_sum += h_int_dry * A_dry_j * (T_side_wall[5 * (nWallFaces + j) + 4] - temp_v[j]);
        }
        
        dimensionedScalar Q_dry("Q_dry", dimless, Q_dry_sum);
        scalar Q_roof_val = h_int_roof * A_T.value() * (T_roof_wall[4] - Tv_roof.value());
        dimensionedScalar Q_roof_new("Q_roof_new", dimless, Q_roof_val);

        // Update fluid boundary fields
        {
            scalarField T_w_face_local(wallPatch.size());
            forAll(wallPatch.Cf(), i)
            {
                label k = global_idx[i];
                T_w_face_local[i] = T_side_wall[5 * k + 4];
            }
            T.boundaryFieldRef()[wallPatchID_conduction] == T_w_face_local;

            scalarField T_bot_face_local(bottomPatch.size());
            forAll(bottomPatch.Cf(), i)
            {
                label k = bottom_idx[i];
                T_bot_face_local[i] = T_bottom_wall[5 * k + 4];
            }
            T.boundaryFieldRef()[bottomPatchID_conduction] == T_bot_face_local;
        }

        // Vapor heat ingress through the roof and dry wall
        Q_V = Q_dry * (1.0 - eta_evap.value()) + Q_roof_new;
        Q_L_wb = eta_evap.value() * Q_dry.value();

        Info << "Tv_roof = " << Tv_roof.value() << " K " << endl;
        Info << "Q_roof = " << Q_roof_new.value() << "W" << endl;

        Q_VL = - qL_int_flux;

        Info << "Q_L_wb = " << Q_L_wb.value() << endl;

        // Store old density and volume
        dimensionedScalar rho_old = rho_gas;
        dimensionedScalar V_old = V_vap;
        // Update vapour volume
        bool debug = false;

        // --- Solve ODE system ---
        // Update ODE coefficients
        ode.Q_V = Q_V;
        ode.T_sat = T_sat;
        ode.V_vap = V_vap;
        ode.qL_int_flux = qL_int_flux;
        ode.Q_L_wb = Q_L_wb;
        ode.n_evaporated = n_evaporated;
        ode.rho_gas = rho_gas;
        ode.T_vap = T_vap;
        ode.dmdt_wall = nvap_wall/runTime.deltaTValue();
        ode.debug = debug;

        // Estimate a delta t estimate
        scalar dtEst = 0.1 * runTime.deltaTValue();
        // Calculate saturation pressure from average density and vapour temperature
        if (vapourHeatTransferModel.value() == 4 ||vapourHeatTransferModel.value() == 5)
            {
                p_RK[0] = rho_gas.value() * 8.314 * T_vap.value();
            }
        else
        // Solve ODE; p_RK is automatically updated
        {
        odeSolver->solve(runTime.timeOutputValue(), runTime.deltaTValue()+runTime.timeOutputValue(), p_RK, dtEst);
        }

        // Vapour temperature profile, BC at the vapour liquid interface
        temp_v[0] = T_sat.value();

        // Roof boundary condition
        if(roof_bc == "Neumann")
        {
           temp_v[nz_v-1] = 1.0/3.0 * (4 * dz_v * q_roof.value()/k_V.value() + 4 * temp_v[nz_v-2] - temp_v[nz_v-3]);
        }
        else if (roof_bc == "Robin")
        {
           temp_v[nz_v-1] = (U_roof.value() * (1-eta_evap.value()) /k_V.value() * 2.0 * dz_v * T_air.value() +
            2.0 * temp_v[nz_v-2] - 1.0/2.0 * temp_v[nz_v-3]) /
           (3.0/2.0 + U_roof.value() * (1-eta_evap.value()) /k_V.value() * 2.0 * dz_v);
        }
        
        ode_temp.T_side_wall_ptr = &T_side_wall;
        ode_temp.nWallFaces = nWallFaces;
        odeSolver_temp->solve(runTime.timeOutputValue(), runTime.deltaTValue()+runTime.timeOutputValue(), temp_v, dtEst);
        
        Info << "Roof temperature = " << temp_v[temp_v.size()-1] << " K " << endl;

        // rho_gas calculation
        if (r_q.value() < 1){
            // Calculate evaporation rate for non-equilibrium evaporation
            dimensionedScalar Q_VI(0);
            if (vapourHeatTransferModel.value() == 2)
                {
                    // Fixed r_q
                    Q_VI = r_q*Q_V;
                    // Update average vapour temperature
                    T_vap = p_RK[0] / (8.314 * rho_gas);
                }
            else if (vapourHeatTransferModel.value() == 3)
            {
                // convectionCoefficient model
                Q_VI = h_VL * A_T * (T_vap - T_sat);
                Info << "Q_VI convection = " << Q_VI.value() << endl;
                // Update average vapour temperature
                T_vap = p_RK[0] / (8.314 * rho_gas);

            }
            else if (vapourHeatTransferModel.value() == 4)
            {
                // Calculate Q_VI using Huerta and Vesovic (2019) analytical
                // solutions setting v_z = 0
                #include "analytical_QVI.H"
                // Calculate T_vap using Huerta and Vesovic (2019) analytical
                // solutions setting v_z = 0
                #include "analytical_T_vap.H"
            }
            // Vapour 1-D model
            else if (vapourHeatTransferModel.value() == 5)
            {
                // Calculate average vapour temperature
                T_vap = trapezoidalRule(temp_v, dz_v);
                // Vapour to liquid heat transfer rate
                Q_VI = k_V.value() * A_T.value() * (-3/2.0 * temp_v[0] + 2*temp_v[1] - 1/2.0*temp_v[2]) / dz_v;
                // Update vapour thermal conductivity and density
                k_V = kV_a0 + kV_a1 * T_vap + kV_a2 * pow(T_vap, 2) + kV_a3 * pow(T_vap, 3);
                k_V_roof = k_V;
                ode_temp.k_V = k_V;
                Info << "ode_temp_rho" << ode_temp.rho_gas.value() << endl;
                // Info << "Q_VL " << Q_VL_neq << "W" << endl;
                // Info << "Average vapour temperature using trapz = " << temp_average <<  " K " << endl;
            }


            // Add phase change through wall boiling and local superheating
            dmdt = (Q_VI + qL_int_flux + Q_L_wb)/deltaH + nvap_wall/runTime.deltaTValue();
            
            nvap_dt = dmdt * runTime.deltaTValue();
            // Update numbers of moles evaporated
            n_evaporated += nvap_dt;
            // Update vapour volume
            #include "liquidThermalExpansion.H"
            V_vap += nvap_dt/rho_L + (V_tank - V_vap) / rho_L * drho_L_dt.value() * runTime.deltaTValue(); 
            Info << "thermal exp term: " << (V_tank - V_vap) / rho_L * drho_L_dt.value() * runTime.deltaTValue() << " m^3 s^-1" << endl;

            // Update vapour density
            rho_gas = n_evaporated / V_vap;

            // Alternative mass balance calculation
            dimensionedScalar rho_gas_alt = rho_old + (dmdt / V_old) * (rho_L - rho_old) / rho_L * runTime.deltaTValue();


            // Alternative rho_Gas calculation
            // rho_gas = p_RK[0] / (8.314 * T_vap);
            Info << "Non-equilibrium evaporation rate = " << dmdt.value() << "mol s^-1" << endl;
            Info << "rho_gas_mb = " << rho_gas_alt.value() << "mol m^-3" << endl;
        }
        else {
            // Equilibrium routine
            // Update vapour temperature after pressure build-up
            T_sat = 264.651 / (3.7362 - Foam::log10(p_RK[0]/1e5) ) + 6.788;
            // Update vapour density after pressure build-up
            rho_gas = p_RK[0] / (8.314 * T_sat);
            // Calculate evaporation rate using first order forward differences
            dmdt = (rho_gas - rho_old)/runTime.deltaTValue() * V_old * (rho_L / (rho_L - rho_old) );
            // Add wall and surface evaporation rate
            // dmdt += nvap_wall/runTime.deltaTValue();
            // Calculate moles evaporated in a time-step
            nvap_dt = dmdt * runTime.deltaTValue();  
            // Acumulate vapour
            n_evaporated += dmdt;
            // Calculate rho_L and drho_L/dt
            #include "liquidThermalExpansion.H"
            // Update vapour volume considering liquid thermal expansion
            V_vap += nvap_dt/rho_L + (V_tank - V_vap) / rho_L * drho_L_dt.value() * runTime.deltaTValue(); 
            // Set vapour temperature equal to saturation owing to thermal equilibrium assumption
            T_vap = T_sat;
        }

        if(debug == true)
            {
                Info << "Equilibrium evaporation rate = " << dmdt.value() << "mol s^-1 " << endl;
                Info << "Mass balance debug" << endl;
                Info << "rho_old = " << rho_old.value() << "mol m^-3 " << endl;
                Info << "rho_new = " << rho_gas.value() << "mol m^-3 " << endl;
                Info << "V_old = " << V_old.value() << "m^-3 " << endl;
                Info << "V_new = " << V_vap.value() << "m^-3 " << endl;
            }


        Info << "number of moles evaporated = " << nvap_dt.value() << endl;
        Info << "Q_V =" << Q_V.value() << endl;

        // Output important variables of the solver
        Info << "pvap = " << p_RK << endl;
        Info << "T_sat = " << T_sat.value() << endl;
        Info << "T_vap = " << T_vap.value() << endl;
        Info << "rho_gas = " << rho_gas.value() << endl;
        Info << "T_new - T_old = " << T_new.value() - T_old.value() << endl;
        Info << "n_evaporated = " << n_evaporated.value() << endl;

        // Trial, delete this asap: update vapour volume dodgily
        // V_vap = V_V_exp;
 
        // Set the vapour pressure at the new pressure in all nodes
        volScalarField& pv = pvap;
        
        // This is the average vapour temperature
        volScalarField& Tv = Tvap;
        volScalarField& nvap = n_evap;

        // Store pressure, vapour temperature
        // and evaporated moles in OpenFOAM 
        // volScalarFields to facilitate post processing.
        forAll(pv, i)
        {
            pv[i] = p_RK[0];
            Tv[i] = T_vap.value();
            T_roof[i] = temp_v[nz_v-1];
            nvap[i] = n_evaporated.value();
            V_vapfield[i] = V_vap.value();
        }

        // Compute Wall Average Temperature
        label bottomPatchID = mesh.boundaryMesh().findPatchID("bottom");
        label tankWallPatchID = mesh.boundaryMesh().findPatchID("tank_wall");

        scalar T_bottom_avg = 30.53712;
        scalar A_bot_wedge = 0.0;
        if (bottomPatchID != -1)
        {
            A_bot_wedge = gSum(mesh.magSf().boundaryField()[bottomPatchID]);
            if (A_bot_wedge > 1e-9)
            {
                T_bottom_avg = gSum(T.boundaryField()[bottomPatchID] * mesh.magSf().boundaryField()[bottomPatchID]) / A_bot_wedge;
            }
        }

        scalar T_wet_avg = 30.53712;
        scalar A_wet_wedge = 0.0;
        if (tankWallPatchID != -1)
        {
            A_wet_wedge = gSum(mesh.magSf().boundaryField()[tankWallPatchID]);
            if (A_wet_wedge > 1e-9)
            {
                T_wet_avg = gSum(T.boundaryField()[tankWallPatchID] * mesh.magSf().boundaryField()[tankWallPatchID]) / A_wet_wedge;
            }
        }

        scalar T_dry_sum = 0.0;
        for (label j = 0; j < nz_v; ++j)
        {
            const label kk = nWallFaces + j;
            T_dry_sum += (0.5 * T_side_wall[5 * kk + 0] + T_side_wall[5 * kk + 1] + T_side_wall[5 * kk + 2] + T_side_wall[5 * kk + 3] + 0.5 * T_side_wall[5 * kk + 4]) / 4.0;
        }
        scalar T_dry_avg = T_dry_sum / nz_v;
        scalar T_roof_avg = (0.5 * T_roof_wall[0] + T_roof_wall[1] + T_roof_wall[2] + T_roof_wall[3] + 0.5 * T_roof_wall[4]) / 4.0;

        scalar A_dry_wedge = A_dry.value() / scaling_factor;
        scalar A_roof_wedge = A_T.value() / scaling_factor;

        scalar A_wall_total = A_bot_wedge + A_wet_wedge + A_dry_wedge + A_roof_wedge;
        scalar T_wall_avg = 30.53712;
        if (A_wall_total > 1e-9)
        {
            T_wall_avg = (T_bottom_avg * A_bot_wedge + T_wet_avg * A_wet_wedge + T_dry_avg * A_dry_wedge + T_roof_avg * A_roof_wedge) / A_wall_total;
        }

        if (Pstream::master())
        {
            static autoPtr<OFstream> T_wall_file;
            if (!T_wall_file.valid())
            {
                mkDir(runTime.path()/"postProcessing/T_wall_average/0");
                T_wall_file.reset(new OFstream(runTime.path()/"postProcessing/T_wall_average/0/volFieldValue.dat"));
                T_wall_file() << "# Time\tvolAverage(T_wall)\n";
            }
            T_wall_file() << runTime.timeOutputValue() << "\t" << T_wall_avg << "\n";
            T_wall_file().flush();
        }

        Info << "Wall average temperature = " << T_wall_avg << " K" << endl;

        runTime.write();

        // Write vapour temperature
        // If data must be read in this time-step, based on 
        // writeinterval...
        
        if(runTime.outputTime())
        {
            // Define a fileName for the vapour tempreature object
            fileName outDir(runTime.path()/runTime.timeName());
            // Create OFstream
            OFstream os(outDir/"vap_temp.csv");
            // Write the array to os
            os << "Vapour Temperature" << temp_v << endl;
            // Mesh
            OFstream os2(outDir/"vap_mesh.csv");
            os2 << "Vapour mesh" << (vapour_mesh* V_vap.value()/A_T.value()) << endl;
        }        
        runTime.printExecutionTime(Info);
    }

    Info<< "End\n" << endl;

    return 0;
}

// ************************************************************************* //
