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
// SHA1 = 8771dadf7b2048a99c1006e76cbd77c539beb184
//
// unique function name that can be checked if the correct library version
// has been loaded
extern "C" void vapourMultiphaseConvectionConduction_8771dadf7b2048a99c1006e76cbd77c539beb184(bool load)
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
    vapourMultiphaseConvectionConductionMixedValueFvPatchScalarField
);


// * * * * * * * * * * * * * * * * Constructors  * * * * * * * * * * * * * * //

vapourMultiphaseConvectionConductionMixedValueFvPatchScalarField::
vapourMultiphaseConvectionConductionMixedValueFvPatchScalarField
(
    const fvPatch& p,
    const DimensionedField<scalar, volMesh>& iF
)
:
    mixedFvPatchField<scalar>(p, iF)
{
    if (false)
    {
        printMessage("Construct vapourMultiphaseConvectionConduction : patch/DimensionedField");
    }
}


vapourMultiphaseConvectionConductionMixedValueFvPatchScalarField::
vapourMultiphaseConvectionConductionMixedValueFvPatchScalarField
(
    const vapourMultiphaseConvectionConductionMixedValueFvPatchScalarField& ptf,
    const fvPatch& p,
    const DimensionedField<scalar, volMesh>& iF,
    const fvPatchFieldMapper& mapper
)
:
    mixedFvPatchField<scalar>(ptf, p, iF, mapper)
{
    if (false)
    {
        printMessage("Construct vapourMultiphaseConvectionConduction : patch/DimensionedField/mapper");
    }
}


vapourMultiphaseConvectionConductionMixedValueFvPatchScalarField::
vapourMultiphaseConvectionConductionMixedValueFvPatchScalarField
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
        printMessage("Construct vapourMultiphaseConvectionConduction : patch/dictionary");
    }
}


vapourMultiphaseConvectionConductionMixedValueFvPatchScalarField::
vapourMultiphaseConvectionConductionMixedValueFvPatchScalarField
(
    const vapourMultiphaseConvectionConductionMixedValueFvPatchScalarField& ptf
)
:
    mixedFvPatchField<scalar>(ptf)
{
    if (false)
    {
        printMessage("Copy construct vapourMultiphaseConvectionConduction");
    }
}


vapourMultiphaseConvectionConductionMixedValueFvPatchScalarField::
vapourMultiphaseConvectionConductionMixedValueFvPatchScalarField
(
    const vapourMultiphaseConvectionConductionMixedValueFvPatchScalarField& ptf,
    const DimensionedField<scalar, volMesh>& iF
)
:
    mixedFvPatchField<scalar>(ptf, iF)
{
    if (false)
    {
        printMessage("Construct vapourMultiphaseConvectionConduction : copy/DimensionedField");
    }
}


// * * * * * * * * * * * * * * * * Destructor  * * * * * * * * * * * * * * * //

vapourMultiphaseConvectionConductionMixedValueFvPatchScalarField::
~vapourMultiphaseConvectionConductionMixedValueFvPatchScalarField()
{
    if (false)
    {
        printMessage("Destroy vapourMultiphaseConvectionConduction");
    }
}


// * * * * * * * * * * * * * * * Member Functions  * * * * * * * * * * * * * //

void vapourMultiphaseConvectionConductionMixedValueFvPatchScalarField::updateCoeffs()
{
    if (this->updated())
    {
        return;
    }

    if (false)
    {
        printMessage("updateCoeffs vapourMultiphaseConvectionConduction");
    }

//{{{ begin code
    const fvPatch& boundaryPatch = patch();     // Access to the patch
            const scalarField& deltaCoeffs = boundaryPatch.deltaCoeffs();            
            const phaseSystem& fluid = this->db().objectRegistry::lookupObject<phaseSystem>("phaseProperties");
            const phaseModel& phase = fluid.phases()[0]; // 0 gas 1 liquid
            const fluidThermo& thermo = phase.thermo();
            const fvPatchScalarField& T = thermo.T().boundaryField()[patch().index()];
            const scalarField kappaEff (phase.kappaEff(patch().index()));
            const fvPatchScalarField& alpha = phase.boundaryField()[patch().index()]; // 1 gas 0 liquid
            scalarField alphakappaEff = alpha*kappaEff;

            // We will include a relaxation factor
            const scalar relax = 1;//0.012;//0.012;
 
            //const volScalarField& kApp = thermo.kappa();
            const scalar U = 1.9000e-02; // U is corrected by the initial U_star = LF_physical/LF_numerical
            this->refValue() = 288.15; 
            this->refGrad() = 0;    
            this->valueFraction() = this->valueFraction() * (1-relax) + relax*1.0/(1.0 + kappaEff/(U*(1/deltaCoeffs)) ); // Robin BC
            // this->valueFraction() = 1.0/(1.0 + k/(U*(1/deltaCoeffs)) ); // Robin BC
//}}} end code

    this->mixedFvPatchField<scalar>::updateCoeffs();
}


// * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * //

} // End namespace Foam

// ************************************************************************* //

