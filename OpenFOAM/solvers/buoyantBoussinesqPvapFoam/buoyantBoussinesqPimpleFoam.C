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
    dimensionedScalar rho_L;
    dimensionedScalar V_vap;
    dimensionedScalar T_vap;
    dimensionedScalar rho_gas;
    dimensionedScalar n_evaporated;
    dimensionedScalar qL_int_flux;
    dimensionedScalar p_new;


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
            // r_q = Q_VL/Q_V_in.
            dimensionedScalar F_prime = Cv * T_vap * (1 - rho_gas/rho_L) +
            p[0]* (1 / rho_gas - 1 / rho_L);
            
            dimensionedScalar dpdtdim = 8.314 / (V_vap * Cv) *
                ( 
                    Q_V * ( 1 - r_q.value() * (1 - F_prime/deltaH) )  +
                    qL_int_flux * F_prime / deltaH
                );
            dpdt[0] = dpdtdim.value();
        } else {
            // The vapour is at equilibrium with the liquid
            dimensionedScalar F = deltaH/V_vap * pow((Cv*T_sat + (deltaH/(8.314*T_sat)-1) * rho_L / (rho_L - rho_gas) *
            (deltaH - p[0] * (1/rho_gas - 1/rho_L) )), -1);
            dimensionedScalar dpdtdim = (F * (Q_V-Q_VL));
            dpdt[0] = dpdtdim.value();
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

    pvODE ode;

    // Create ODEsystem
    ode.Q_V = Q_V;
    ode.Q_VL = Q_VL;
    ode.T_sat = T_sat;
    ode.deltaH = deltaH;
    ode.Cv = Cv;
    ode.rho_L = rho_L;
    ode.V_vap = V_vap;
    ode.qL_int_flux = qL_int_flux;
    ode.n_evaporated = n_evaporated;
    ode.rho_gas = rho_gas;
    ode.T_vap = T_vap;
    ode.p_new = p_new;
    ode.r_q = r_q;

    dictionary dict;
    dict.add("solver", "RKF45");
    // Create the selected ODE system ODESolver
    autoPtr<ODESolver> odeSolver = ODESolver::New(ode,dict);

    scalarField dpdt(ode.nEqns());
    scalarField p_RK(ode.nEqns()); // Initialize Runge Kutta integration
    // Initial pressure
    p_RK[0] = pvap[1];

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
        
        // Recover the whole disk from the 5 degree wedge
        qL_int_flux *= 360/5 * k_L.value() ;
        // Liquid to interface heat transfer rate
        Info << "Q_LI = " << qL_int_flux.value() << " W "< endl;

        T_old = T_sat;
        //#include "calcEvapMol.H" // Calculate evaporated moles
        T_sat = 264.651 / (3.7362 - Foam::log10(p_RK[0]/1e5) ) + 6.788;

        T_new = T_sat;

        // P-V-T isochoric loop

        p_old = p_RK[0];
        // Info << "p_old = " << p_old.value() << " Pa " << endl;
        dimensionedScalar rho_gas = n_evaporated / V_vap;

        T_vap = p_RK[0] / (8.314 * rho_gas);

        A_dry = V_vap/A_T * constant::mathematical::pi * d_i;
        Info << "V_vap = " << V_vap.value() << " m3 " << endl;
        Info << "A_dry = " << A_dry.value() << " m2 " << endl;

        Q_V = U_dry*A_dry*(298.15-T_vap);
        Q_VL = - qL_int_flux;

        nvap_dt = (r_q*Q_V + qL_int_flux)*runTime.deltaTValue()/deltaH;
        // Acumulate vapour
        n_evaporated += nvap_dt;
        // Update vapour volume
        
        if (r_q.value() < 1){
            // V_vap = n_evaporated * 8.314 * T_vap / p_RK[0];
            V_vap += nvap_dt / rho_L;
        }
        else {
            V_vap = n_evaporated * 8.314 * T_sat / p_RK[0];
        }

        Info << "number of moles evaporated = " << nvap_dt.value() << endl;
        Info << "Q_V =" << Q_V.value() << endl;

        // --- Solve ODE system ---
        // Update ODE coefficients
        ode.Q_V = Q_V;
        ode.T_sat = T_sat;
        ode.V_vap = V_vap;
        ode.qL_int_flux = qL_int_flux;
        ode.n_evaporated = n_evaporated;
        ode.rho_gas = rho_gas;
        ode.T_vap = T_vap;
        // Estimate a delta t estimate
        scalar dtEst = 0.1 * runTime.deltaTValue();
        // Solve ODE; p_RK is automatically updated
        odeSolver->solve(runTime.timeOutputValue(), runTime.deltaTValue()+runTime.timeOutputValue(), p_RK, dtEst);

        // Output important variables of the solver
        Info << "pvap = " << p_RK << endl;
        Info << "T_sat = " << T_sat.value() << endl;
        Info << "T_vap = " << T_vap.value() << endl;
        Info << "rho_gas = " << rho_gas.value() << endl;
        Info << "T_new - T_old = " << T_new.value() - T_old.value() << endl;
        Info << "n_evaporated = " << n_evaporated.value() << endl;

        // Set the vapour pressure at the new pressure in all nodes
        volScalarField& pv = pvap;

        forAll(pv, i)
        {
            pv[i] = p_RK[0];
        }

        runTime.write();
        runTime.printExecutionTime(Info);
    }

    Info<< "End\n" << endl;

    return 0;
}


// ************************************************************************* //
