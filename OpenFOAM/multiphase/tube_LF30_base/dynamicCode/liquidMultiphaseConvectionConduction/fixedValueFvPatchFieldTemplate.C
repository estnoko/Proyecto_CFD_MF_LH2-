/*---------------------------------------------------------------------------*\
  =========                 |
  \\      /  F ield         | OpenFOAM: The Open Source CFD Toolbox
   \\    /   O peration     |
    \\  /    A nd           | www.openfoam.com
     \\/     M anipulation  |
-------------------------------------------------------------------------------
    Copyright (C) 2019 OpenCFD Ltd.
    Copyright (C) YEAR AUTHOR, AFFILIATION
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

\*---------------------------------------------------------------------------*/

#include "fixedValueFvPatchFieldTemplate.H"
#include "addToRunTimeSelectionTable.H"
#include "fvPatchFieldMapper.H"
#include "volFields.H"
#include "surfaceFields.H"
#include "unitConversion.H"

//{{{ begin codeInclude
#include "fvCFD.H"
            #include "fvPatchFieldMapper.H"
            #include "addToRunTimeSelectionTable.H"
            #include "phaseSystem.H"
            #include "compressibleTurbulenceModel.H"
            #include "ThermalDiffusivity.H"
            #include "PhaseCompressibleTurbulenceModel.H"
//}}} end codeInclude


// * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * //

namespace Foam
{

// * * * * * * * * * * * * * * * Local Functions * * * * * * * * * * * * * * //

//{{{ begin localCode

//}}} end localCode


// * * * * * * * * * * * * * * * Global Functions  * * * * * * * * * * * * * //

// dynamicCode:
// SHA1 = c6d4a60a2e560cf9dae607a9e2b7fefc19085dd3
//
// unique function name that can be checked if the correct library version
// has been loaded
extern "C" void liquidMultiphaseConvectionConduction_c6d4a60a2e560cf9dae607a9e2b7fefc19085dd3(bool load)
{
    if (load)
    {
        // Code that can be explicitly executed after loading
    }
    else
    {
        // Code that can be explicitly executed before unloading
    }
}

// * * * * * * * * * * * * * * Static Data Members * * * * * * * * * * * * * //

makeRemovablePatchTypeField
(
    fvPatchScalarField,
    liquidMultiphaseConvectionConductionFixedValueFvPatchScalarField
);


// * * * * * * * * * * * * * * * * Constructors  * * * * * * * * * * * * * * //

liquidMultiphaseConvectionConductionFixedValueFvPatchScalarField::
liquidMultiphaseConvectionConductionFixedValueFvPatchScalarField
(
    const fvPatch& p,
    const DimensionedField<scalar, volMesh>& iF
)
:
    fixedValueFvPatchField<scalar>(p, iF)
{
    if (false)
    {
        printMessage("Construct liquidMultiphaseConvectionConduction : patch/DimensionedField");
    }
}


liquidMultiphaseConvectionConductionFixedValueFvPatchScalarField::
liquidMultiphaseConvectionConductionFixedValueFvPatchScalarField
(
    const liquidMultiphaseConvectionConductionFixedValueFvPatchScalarField& ptf,
    const fvPatch& p,
    const DimensionedField<scalar, volMesh>& iF,
    const fvPatchFieldMapper& mapper
)
:
    fixedValueFvPatchField<scalar>(ptf, p, iF, mapper)
{
    if (false)
    {
        printMessage("Construct liquidMultiphaseConvectionConduction : patch/DimensionedField/mapper");
    }
}


liquidMultiphaseConvectionConductionFixedValueFvPatchScalarField::
liquidMultiphaseConvectionConductionFixedValueFvPatchScalarField
(
    const fvPatch& p,
    const DimensionedField<scalar, volMesh>& iF,
    const dictionary& dict
)
:
    fixedValueFvPatchField<scalar>(p, iF, dict)
{
    if (false)
    {
        printMessage("Construct liquidMultiphaseConvectionConduction : patch/dictionary");
    }
}


liquidMultiphaseConvectionConductionFixedValueFvPatchScalarField::
liquidMultiphaseConvectionConductionFixedValueFvPatchScalarField
(
    const liquidMultiphaseConvectionConductionFixedValueFvPatchScalarField& ptf
)
:
    fixedValueFvPatchField<scalar>(ptf)
{
    if (false)
    {
        printMessage("Copy construct liquidMultiphaseConvectionConduction");
    }
}


liquidMultiphaseConvectionConductionFixedValueFvPatchScalarField::
liquidMultiphaseConvectionConductionFixedValueFvPatchScalarField
(
    const liquidMultiphaseConvectionConductionFixedValueFvPatchScalarField& ptf,
    const DimensionedField<scalar, volMesh>& iF
)
:
    fixedValueFvPatchField<scalar>(ptf, iF)
{
    if (false)
    {
        printMessage("Construct liquidMultiphaseConvectionConduction : copy/DimensionedField");
    }
}


// * * * * * * * * * * * * * * * * Destructor  * * * * * * * * * * * * * * * //

liquidMultiphaseConvectionConductionFixedValueFvPatchScalarField::
~liquidMultiphaseConvectionConductionFixedValueFvPatchScalarField()
{
    if (false)
    {
        printMessage("Destroy liquidMultiphaseConvectionConduction");
    }
}


// * * * * * * * * * * * * * * * Member Functions  * * * * * * * * * * * * * //

void liquidMultiphaseConvectionConductionFixedValueFvPatchScalarField::updateCoeffs()
{
    if (this->updated())
    {
        return;
    }

    if (false)
    {
        printMessage("updateCoeffs liquidMultiphaseConvectionConduction");
    }

//{{{ begin code
    // Read thermophysical properties
            // Tank properties are stored in liquid thermophysical properties
            const auto thermoPhys = this->db().objectRegistry::lookupObject<IOdictionary>("thermophysicalProperties.liquid");
            // Input output
            // const auto thermoPhys = this->db().objectRegistry::lookupObject<IOdictionary>("thermophysicalProperties");
            const scalar U = readScalar(thermoPhys.subDict("tank").lookup("U"));
            const scalar T_air = readScalar(thermoPhys.subDict("tank").lookup("T_air"));
            const scalar height = readScalar(thermoPhys.subDict("tank").lookup("tankHeight"));
            const scalar r_in = readScalar(thermoPhys.subDict("tank").lookup("R_T"));
            const scalar r_ext = readScalar(thermoPhys.subDict("tank").lookup("radius_ext"));
            const scalar relax = readScalar(thermoPhys.subDict("tank").lookup("relax"));
            const scalar V_tank = constant::mathematical::pi * pow((r_in),2) * height;
            // Turn this on to look the debug flags

            bool debug = false;
            
            const scalarField& Tp = *this;
            scalarField A(Tp.size(), Zero);
            scalarField B(Tp.size(), Zero);
            scalarField q(Tp.size(), Zero);

            // Retrieve mesh properties
            const fvMesh& mesh = patch().boundaryMesh().mesh(); // Access to the mesh
            const scalarField& V = mesh.V(); // Get the volume of the mesh
            const scalar V_mesh = gSum(V);

            const phaseSystem& fluid = this->db().objectRegistry::lookupObject<phaseSystem>("phaseProperties");
            const phaseModel& phase = fluid.phases()[1]; // 0 gas 1 liquid
            const fluidThermo& thermo = phase.thermo();

            const fvPatchScalarField& T = 
                thermo.T().boundaryField()[patch().index()];
            
            const scalarField kappaEff (phase.kappaEff(patch().index()));

            // Overall heat transfer calculation

            // Define vapour properties
            const volScalarField& alpha_gas = this->db().objectRegistry::lookupObject<volScalarField>("alpha.gas");
            const dimensionedScalar V_vap = alpha_gas.weightedAverage(mesh.V()) * gSum(mesh.V());
            // Calculate pool volume
            const dimensionedScalar V_pool = V_mesh - V_vap;

            // Area/volume consistency
            // Convert wedge area to cylindrical equivalent
            const scalar cyl_over_wedge = 2.5 / 180 * constant::mathematical::pi / 
            sin(2.5 / 180 * constant::mathematical::pi);

            // Convert form Wedge to Cylinder
            const dimensionedScalar pool_filling = cyl_over_wedge*(360/2.5)*V_pool/V_tank;
            // Define tank volume here, as it should be the demoninator 
            const dimensionedScalar LF = 1 - cyl_over_wedge * (360/2.5*V_vap)/V_tank;
 
            const dimensionedScalar U_corr = U * (LF / pool_filling) * r_ext/r_in; // U is corrected by the initial U_star = LF_physical/LF_numerical


            q = U_corr.value()*(T_air-Tp);

            // From fixedMultiPhaseHeatFlux
            A += T.patchInternalField()*kappaEff*patch().deltaCoeffs();
            B += kappaEff*patch().deltaCoeffs();



            if(debug==true)
            {
                Info << "q = " << q << " W " << endl; 
                Info << "Hello " << endl;
                Info << "A " << A << endl;
                Info << "B " << B << endl;
                Info << "T " << q/(patch().deltaCoeffs()*kappaEff) + T.patchInternalField() << endl;
                Info << "U = " << U << " W/m^2 " <<  endl;
                Info << "U* = " << U_corr << " W/m^2 " << endl;
                Info << "V_mesh = " << V_mesh << "m^3" << endl;
                Info << "V_vap " << V_vap << endl;
                Info << "LF = " << LF << endl;
                Info << "cyl_over_wedge = " << cyl_over_wedge << endl;
            }
            //operator==((1 - relax)*Tp + relax*q/(patch().deltaCoeffs()*kappaEff) + T.patchInternalField() );
            operator==( (U_corr.value()*T_air + T.patchInternalField()*kappaEff*patch().deltaCoeffs())/(U_corr.value() + kappaEff*patch().deltaCoeffs()));
//}}} end code

    this->fixedValueFvPatchField<scalar>::updateCoeffs();
}


// * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * //

} // End namespace Foam

// ************************************************************************* //

