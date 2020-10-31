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

    dimensionedScalar Q_V;
    dimensionedScalar Q_VL;
    dimensionedScalar T_sat;
    dimensionedScalar deltaH;
    dimensionedScalar cp;
    dimensionedScalar rho_L;
    dimensionedScalar V_vap;
    void derivatives
    (
        const scalar t,
        const scalarField& p,
        scalarField& dpdt
    ) const
    {
        dimensionedScalar rho_gas = (p[0])/(8.314*T_sat);   // Density, mol/m3
        dimensionedScalar F = deltaH/V_vap * pow((cp*T_sat + (deltaH/(8.314*T_sat)-1) * rho_L / (rho_L - rho_gas) *
        (deltaH - p[0] * (1/rho_gas - 1/rho_L) )), -1);
        dimensionedScalar dpdtdim = (F * (Q_V-Q_VL));
        dpdt[0] = dpdtdim.value();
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
    Info << "cp = " << cp.value() << endl;
    Info << "DH_LV = " << deltaH.value() << endl;
    Info << "MW = " << MW.value() << endl;
    Info<< "\nReading tank heat transfer properties" << endl;
    Info << "U_dry = " << U_dry.value() << endl;
    Info << "A_T =" << A_T.value() << endl;
    Info << "A_dry = " << A_dry.value() << endl;
    Info << "Creating ODE system for pressure evolution integration" << endl;
    Info << "V_tank = " << V_tank.value() << endl;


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

        // Compute T gradients
        surfaceScalarField SnGrad
        (
            fvc::snGrad(T)
        );

        scalarField gradTL_int = SnGrad.boundaryField()[interface];

        // Get the areas of each face in the interphase boundary
        const vectorField interfaceAreas (mesh.boundaryMesh()[interface].faceAreas());
        // Loop over the interfaceAreas vector which has the same indexation
        // of gradTL_int

        // Instead of looping, try reduce
        // vectorField qL_flux = interfaceAreas*gradTL_int;

        dimensionedScalar qL_int_flux = 0;
        forAll(interfaceAreas, i)
        {
            //Info << interfaceAreas[i][1] * gradTL_int[i] << endl;
            qL_int_flux += -interfaceAreas[i][1] * gradTL_int[i];
        }

        // Recover the whole disk from the 5 degree wedge
        double k_l = 0.138; // liquid thermal conductivity
        qL_int_flux *= 360/5 * k_l ;
        Info << "interfacial heat flux" << qL_int_flux << endl;

        // Store T gradients in he interphase
        // surfaceScalarField gradT_int
        //(
        //    SnGrad.boundaryField()[interface]
        //);

        //forAll(T_interface,i)
        //{
        //   Info << (T_interface[i]) << endl;
        //}

        T_old = T_sat;
        //#include "calcEvapMol.H" // Calculate evaporated moles
        T_sat = 264.651 / (3.7362 - Foam::log10(pvap[1]/1e5) ) + 6.788;
        nvap_dt = 0;
        T_new = T_sat;
        // P-T-V isochoric loop
        p_old = pvap[1];

        // dimensionedScalar A_dry = 0.06792; // m^2
        V_vap = (n_evaporated * 8.314 * T_new) / (p_old);
        A_dry = V_vap/A_T * constant::mathematical::pi * d_i;
        Info << "V_vap = " << V_vap.value() << " m3 " << endl;
        Info << "A_dry = " << A_dry.value() << " m2 " << endl;

        dimensionedScalar rho_gas = (p_old)/(8.314*T_sat);

        Q_V = U_dry*A_dry*(298.15-T_sat);
        Q_VL = - qL_int_flux; // Negative sign because this heat comes from V

        nvap_dt += (Q_V-qL_int_flux)*runTime.deltaTValue()/deltaH;

        n_evaporated += nvap_dt;
        Info << "number of moles evaporated = " << nvap_dt << endl;
        Info << "Q_V =" << Q_V.value() << "Q_VL =" << Q_VL.value() << endl;
        // old model
        //p_new = p_old + 8.314/V_vap * (nvap_det * T_vap + (dT_vap_avg)*n_evaporated);

        // new radiationModel

        dimensionedScalar F = deltaH/V_vap * pow((cp*T_sat + (deltaH/(8.314*T_sat)-1) * rho_L / (rho_L - rho_gas) *
        (deltaH - p_old * (1/rho_gas - 1/rho_L) )), -1);

        // Info << "F" << F << endl;

        // Create ODEsystem
        ode.Q_V = Q_V;
        ode.Q_VL = Q_VL;
        ode.T_sat = T_sat;
        ode.deltaH = deltaH;
        ode.cp = cp;
        ode.rho_L = rho_L;
        ode.V_vap = V_vap;

        scalar dtEst = 0.1 * runTime.deltaTValue();
        odeSolver->solve(runTime.timeOutputValue(), runTime.deltaTValue()+runTime.timeOutputValue(), p_RK, dtEst);
        p_new = p_old + F * (Q_V-Q_VL)*runTime.deltaTValue();

            //T_new = p_new*V_vap / (8.314 * n_evaporated);
            //pbuild_err = abs(T_vap - T_new);
            //T_vap = T_new;
        //}
        Info << "pvap_rk45 = " << p_RK << endl;
        Info << "T_sat = " << T_sat.value() << endl;
        Info << "T_new - T_old = " << T_new.value() - T_old.value() << endl;
        Info << "n_evaporated = " << n_evaporated.value() << endl;
        // const scalar dt = runTime.deltaTValue(); get the time
        volScalarField& pv = pvap;
        const scalarField& pv_cells = pv.internalField();

        forAll(pv, i)
        {
            pv[i] = p_new.value();
        }


//         forAll(pvap,i)
//        {
//            //const scalar p_new = pvap[1] +100*dt;
//            pvap[i] = p_new;
        // Pressure build-up foam
        // const scalar t = runTime.value(); // Works
        runTime.write();
        runTime.printExecutionTime(Info);
    }

    Info<< "End\n" << endl;

    return 0;
}


// ************************************************************************* //
