/*---------------------------------------------------------------------------*\
  =========                 |
  \\      /  F ield         | OpenFOAM: The Open Source CFD Toolbox
   \\    /   O peration     |
    \\  /    A nd           | Copyright (C) 2019 OpenCFD Ltd.
     \\/     M anipulation  |
-------------------------------------------------------------------------------
                            | Copyright (C) YEAR AUTHOR,AFFILIATION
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

#include "mixedFvPatchFieldTemplate.H"
#include "addToRunTimeSelectionTable.H"
#include "fvPatchFieldMapper.H"
#include "volFields.H"
#include "surfaceFields.H"
#include "unitConversion.H"

//{{{ begin codeInclude
#include "fvCFD.H"
            #include "dynamicFvMesh.H"
            #include "rhoThermo.H"
            #include "turbulentFluidThermoModel.H"
            #include "radiationModel.H"
            #include "fvOptions.H"
            #include "pimpleControl.H"
            #include "pressureControl.H"
//}}} end codeInclude


// * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * //

namespace Foam
{

// * * * * * * * * * * * * * * * Local Functions * * * * * * * * * * * * * * //

//{{{ begin localCode

//}}} end localCode

// * * * * * * * * * * * * * * * Global Functions  * * * * * * * * * * * * * //

// dynamicCode:
// SHA1 = 96009821804f50d665e65f3a0ece408dba88ca02
//
// unique function name that can be checked if the correct library version
// has been loaded
extern "C" void convection_Conduction_96009821804f50d665e65f3a0ece408dba88ca02(bool load)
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
    convection_ConductionMixedValueFvPatchScalarField
);


// * * * * * * * * * * * * * * * * Constructors  * * * * * * * * * * * * * * //

convection_ConductionMixedValueFvPatchScalarField::
convection_ConductionMixedValueFvPatchScalarField
(
    const fvPatch& p,
    const DimensionedField<scalar, volMesh>& iF
)
:
    mixedFvPatchField<scalar>(p, iF)
{
    if (false)
    {
        printMessage("Construct convection_Conduction : patch/DimensionedField");
    }
}


convection_ConductionMixedValueFvPatchScalarField::
convection_ConductionMixedValueFvPatchScalarField
(
    const convection_ConductionMixedValueFvPatchScalarField& ptf,
    const fvPatch& p,
    const DimensionedField<scalar, volMesh>& iF,
    const fvPatchFieldMapper& mapper
)
:
    mixedFvPatchField<scalar>(ptf, p, iF, mapper)
{
    if (false)
    {
        printMessage("Construct convection_Conduction : patch/DimensionedField/mapper");
    }
}


convection_ConductionMixedValueFvPatchScalarField::
convection_ConductionMixedValueFvPatchScalarField
(
    const fvPatch& p,
    const DimensionedField<scalar, volMesh>& iF,
    const dictionary& dict
)
:
    mixedFvPatchField<scalar>(p, iF, dict)
{
    if (false)
    {
        printMessage("Construct convection_Conduction : patch/dictionary");
    }
}


convection_ConductionMixedValueFvPatchScalarField::
convection_ConductionMixedValueFvPatchScalarField
(
    const convection_ConductionMixedValueFvPatchScalarField& ptf
)
:
    mixedFvPatchField<scalar>(ptf)
{
    if (false)
    {
        printMessage("Copy construct convection_Conduction");
    }
}


convection_ConductionMixedValueFvPatchScalarField::
convection_ConductionMixedValueFvPatchScalarField
(
    const convection_ConductionMixedValueFvPatchScalarField& ptf,
    const DimensionedField<scalar, volMesh>& iF
)
:
    mixedFvPatchField<scalar>(ptf, iF)
{
    if (false)
    {
        printMessage("Construct convection_Conduction : copy/DimensionedField");
    }
}


// * * * * * * * * * * * * * * * * Destructor  * * * * * * * * * * * * * * * //

convection_ConductionMixedValueFvPatchScalarField::
~convection_ConductionMixedValueFvPatchScalarField()
{
    if (false)
    {
        printMessage("Destroy convection_Conduction");
    }
}


// * * * * * * * * * * * * * * * Member Functions  * * * * * * * * * * * * * //

void convection_ConductionMixedValueFvPatchScalarField::updateCoeffs()
{
    if (this->updated())
    {
        return;
    }

    if (false)
    {
        printMessage("updateCoeffs convection_Conduction");
    }

//{{{ begin code
    const fvPatch& boundaryPatch = patch();     // Access to the patch
            const fvMesh& mesh = patch().boundaryMesh().mesh(); // Access to the mesh
            const scalarField& deltaCoeffs = boundaryPatch.deltaCoeffs();

            const compressibleTurbulenceModel& tur = this->db().objectRegistry::lookupObject<compressibleTurbulenceModel>("turbulenceProperties");
            // Read turbulent thermal difussivity
            const volScalarField& alphat = this->db().objectRegistry::lookupObject<volScalarField>("alphat");
            const volScalarField& rho = this->db().objectRegistry::lookupObject<volScalarField>("rho");
            const auto thermoPhys = this->db().objectRegistry::lookupObject<IOdictionary>("thermophysicalProperties");

            // Read laminar Prandtl number from thermophysicalProperties dictionary
            const scalar Pr = readScalar(thermoPhys.subDict("mixture").subDict("transport").lookup("Pr"));
            const scalar Cp = readScalar(thermoPhys.subDict("mixture").subDict("thermodynamics").lookup("Cp"));
            // Get laminar viscosity
            const volScalarField nu  = tur.nu();///rho; // This is the dynamic viscosity
            const volScalarField alphaEff = alphat/rho + nu/Pr; // Alphat is in kg/(m*s) where it should be m^2/s.

            // Find Patch ID of the tank wall
            label tankWall = mesh.boundaryMesh().findPatchID("tank_wall");
            // Wall thermal diffusivity
            const fvPatchField<double>& alphatWall = alphaEff.boundaryField()[tankWall];
            const fvPatchField<double>& rhoWall = rho.boundaryField()[tankWall];
            const scalarField k_eff = alphatWall*rhoWall*Cp;

            const scalar U = readScalar(thermoPhys.subDict("tank").lookup("U"));
            const scalar T_air = readScalar(thermoPhys.subDict("tank").lookup("T_air"));

            bool debug = false;

            if(debug)
            {
            Info << "alpha =" << nu[0]/Pr << endl;
            Info << "alphaEff =" << alphatWall[0] << endl;
            Info << "rhoWall =" << rhoWall << endl;
            Info << "alphat =" << alphat.boundaryField()[tankWall] << endl;
            //Info << "alphat 2 =" << tur.nut().boundaryField()[tankWall]/Prt << endl;
            Info << "kEff = " << k_eff << endl;
            Info << "k_lam =" << nu[0]/Pr*rho[0]*Cp << endl;
            Info << Pr << endl;
            }
            Info << "U = " << U << endl;
            Info << "T_air = " << T_air << endl;

            // Update boundary conditions
            this->refValue() = T_air;
            this->refGrad() = 0;       // 0 for convection-conduction bc
            this->valueFraction() = 1.0/(1.0 + k_eff/(U*(1/deltaCoeffs)) ); // Robin BC
//}}} end code

    this->mixedFvPatchField<scalar>::updateCoeffs();
}


// * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * //

} // End namespace Foam

// ************************************************************************* //

