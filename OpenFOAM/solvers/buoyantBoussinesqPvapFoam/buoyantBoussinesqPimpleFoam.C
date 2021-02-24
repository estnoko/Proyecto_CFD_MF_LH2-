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
        // Non-equilibrium evaporation
        if (r_q.value() < 1) { 

            dimensionedScalar F_prime = Cv * T_vap * (1 - rho_gas/rho_L) +
            p_new * (1 / rho_gas - 1 / rho_L);

            Info << "FprimeRK = " << F_prime.value() << endl;
            
            dimensionedScalar dpdtdim = 8.314 / (V_vap * Cv) *
                ( 
                    Q_V * ( 1 - r_q.value() * (1 - F_prime/deltaH) )  +
                    qL_int_flux * F_prime / deltaH
                );
            dpdt[0] = dpdtdim.value();

            Info << "Q_V RK = " << deltaH.value() << endl;
            Info << "r_q RK = " << deltaH.value() << endl;
            Info << "V_vap RK = " << V_vap.value() << endl;


        } else {
            dimensionedScalar rho_gas = (p[0])/(8.314*T_sat);   // Density, mol/m3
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

    Info<< "\nReading non-standard transport properties" << endl;
    Info << "Cv = " << Cv.value() << endl;
    Info << "DH_LV = " << deltaH.value() << endl;
    Info << "MW = " << MW.value() << endl;
    Info<< "\nReading tank heat transfer properties" << endl;
    Info << "U_dry = " << U_dry.value() << endl;
    Info << "A_T =" << A_T.value() << endl;
    Info << "A_dry = " << A_dry.value() << endl;
    Info << "Creating ODE system for pressure evolution integration" << endl;
    Info << "V_tank = " << V_tank.value() << endl;
    // Vapour to liquid to total vapour heat ingress ratio
    Info << "r_q = " << r_q.value() << endl;


    pvODE ode;
    dictionary dict;
    dict.add("solver", "RKF45");
    // Create the selected ODE system ODESolver
    autoPtr<ODESolver> odeSolver = ODESolver::New(ode,dict);

    scalar tStart = 0.0; // Initialize time
    scalarField dpdt(ode.nEqns());
    scalarField p_RK(ode.nEqns()); // Initialize Runge Kutta integration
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
        //const fvMesh& mesh = patch().boundaryMesh().mesh();

        // Find Patch ID for the interphase
        label interface = mesh.boundaryMesh().findPatchID("interphase");
        Info << "Temperature gradient at the interface" << endl;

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
        double k_l = 0.138; // liquid thermal conductivity
        qL_int_flux *= 360/5 * k_l ;
        Info << "interfacial heat flux" << qL_int_flux << endl;

        T_old = T_sat;
        //#include "calcEvapMol.H" // Calculate evaporated moles
        T_sat = 264.651 / (3.7362 - Foam::log10(pvap[1]/1e5) ) + 6.788;
        // nvap_dt = 0;
        T_new = T_sat;
        // P-T-V isochoric loop
        p_old = pvap[1];

        // Calculate new vapour volume
        // V_vap = (n_evaporated * 8.314 * T_vap) / (p_old);
        // V_vap = (n_evaporated * 8.314 * T_sat) / (p_old);

        // dimensionedScalar A_dry = 0.06792; // m^2
        dimensionedScalar rho_gas = n_evaporated / V_vap;
        // dimensionedScalar rho_gas = (p_old)/(8.314*T_sat);

        T_vap = p_old / (8.314 * rho_gas);
        
        A_dry = V_vap/A_T * constant::mathematical::pi * d_i;
        Info << "V_vap = " << V_vap.value() << " m3 " << endl;
        Info << "A_dry = " << A_dry.value() << " m2 " << endl;

        Q_V = U_dry*A_dry*(298.15-T_vap);
        Q_VL = - qL_int_flux;

        nvap_dt = (r_q*Q_V + qL_int_flux)*runTime.deltaTValue()/deltaH;
        
        n_evaporated += nvap_dt;

        V_vap += nvap_dt/rho_L;

        Info << "number of moles evaporated = " << nvap_dt.value() << endl;
        Info << "Q_V =" << Q_V.value() << "Q_VL =" << Q_VL.value() << endl;
    
        dimensionedScalar F = deltaH/V_vap * pow((Cv*T_sat + (deltaH/(8.314*T_sat)-1) * rho_L / (rho_L - rho_gas) *
        (deltaH - p_old * (1/rho_gas - 1/rho_L) )), -1);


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
        scalar dtEst = 0.1 * runTime.deltaTValue();
        odeSolver->solve(runTime.timeOutputValue(), runTime.deltaTValue()+runTime.timeOutputValue(), p_RK, dtEst);

        // Non equilibrium modelling
        if (r_q.value() < 1) {
            
            dimensionedScalar F_prime = Cv * T_vap * (1 - rho_gas/rho_L) +
            p_old * (1 / rho_gas - 1 / rho_L);

            Info << "Fprime_euler = " << F_prime.value() << endl;
            
            p_new = p_old + 8.314 / (V_vap * Cv) *
                ( 
                    Q_V * (1 - r_q * (1 - F_prime/deltaH) ) +
                    qL_int_flux * F_prime / deltaH
                ) * runTime.deltaTValue();
        } else {
            p_new = p_old + F * (Q_V-Q_VL)*runTime.deltaTValue();
        }

        // p_new = p_RK[0];

        Info << "pvap_rk45 = " << p_RK << endl;
        Info << "pvap_euler = " << p_new.value() << endl;
        Info << "T_sat = " << T_sat.value() << endl;
        Info << "T_vap = " << T_vap.value() << endl;
        Info << "rho_gas = " << rho_gas.value() << endl;
        Info << "T_new - T_old = " << T_new.value() - T_old.value() << endl;
        Info << "n_evaporated = " << n_evaporated.value() << endl;

        volScalarField& pv = pvap;
        const scalarField& pv_cells = pv.internalField();

        forAll(pv, i)
        {
            pv[i] = p_new.value();
        }

        runTime.write();
        runTime.printExecutionTime(Info);
    }

    Info<< "End\n" << endl;

    return 0;
}


// ************************************************************************* //
