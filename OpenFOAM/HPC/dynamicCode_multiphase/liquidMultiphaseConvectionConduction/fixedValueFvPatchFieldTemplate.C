/*---------------------------------------------------------------------------*\
  =========                 |
  \\      /  F ield         | OpenFOAM: The Open Source CFD Toolbox
   \\    /   O peration     |
    \\  /    A nd           | Copyright (C) 2011, 2019 OpenCFD Ltd.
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
// SHA1 = 809ee64a721793824ef41035661b10b09d5fc78a
//
// unique function name that can be checked if the correct library version
// has been loaded
extern "C" void liquidMultiphaseConvectionConduction_809ee64a721793824ef41035661b10b09d5fc78a(bool load)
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
    // Turn this on to look the debug flags
            bool debug = false;
            const scalar LF_0 = 0.97; // Initial liquid filling
            
            const scalarField& Tp = *this;
            scalarField A(Tp.size(), Zero);
            scalarField B(Tp.size(), Zero);
            scalarField q(Tp.size(), Zero);

            const fvPatch& boundaryPatch = patch();     // Access to the patch
            const fvMesh& mesh = patch().boundaryMesh().mesh();
            const scalarField& deltaCoeffs = boundaryPatch.deltaCoeffs();            
            const phaseSystem& fluid = this->db().objectRegistry::lookupObject<phaseSystem>("phaseProperties");
            const phaseModel& phase = fluid.phases()[1]; // 0 gas 1 liquid
            const fluidThermo& thermo = phase.thermo();

            const fvPatchScalarField& alpha = 
                phase.boundaryField()[patch().index()]; // 1 gas 0 liquid
            
            
            // Heat ingress scaling calculation (Feb 2020)
            const volScalarField alpha_V = this->db().objectRegistry::lookupObject<volScalarField> ("alpha.liquid");
            const scalar V_pool = gSum(mesh.V()); // Pool volume
            

            const scalar V_tank = V_pool/(2*(1-LF_0)); // 0.06 for LF = 0.97, assumption on the pool size
            //const volScalarField& kApp = thermo.kappa();
            const scalar U = 0.97/0.03*1.9000e-02; // U is corrected by the initial U_star = LF_physical/LF_numerical
            const scalar V_L_pool = fvc::domainIntegrate(alpha_V).value();
            // const scalar U_star = 1.9e-2 * (1 + (V_tank * LF_0)/V_L_pool);
            const scalar U_star = 1.9e-2 * (1 + (V_tank * (2*LF_0-1))/V_L_pool);

            const fvPatchScalarField& T = 
                thermo.T().boundaryField()[patch().index()];
            
            const scalarField kappaEff (phase.kappaEff(patch().index()));

            // We will include a relaxation factor
            const scalar relax = 1;//0.012;//0.012;
 

            
            
            // scalar V_L = fvc::domainIntegrate(phase.alpha).value();
            // Info << "V_L = " << V_L << endl;


            q = U_star*(288.15-Tp);
            scalar Tmin_ = 111.538;

            // From fixedMultiPhaseHeatFlux
            A += T.patchInternalField()*alpha*kappaEff*patch().deltaCoeffs();
            B += alpha*kappaEff*patch().deltaCoeffs();

            

            if(debug==true)
            {
                Info << "U_star = " << U_star << endl;
                Info << "U = " << U;
                Info << "q = " << q << " W " << endl; 
                Info << "Hello " << endl;
                Info << "A " << A << endl;
                Info << "B " << B << endl;
                Info << "T " << q/(patch().deltaCoeffs()*kappaEff) + T.patchInternalField() << endl;
                Info << "V_tank = " << V_tank << endl;

                Info << "V_L_pool = " << V_L_pool << endl;
                Info << "V_tank = " << V_tank << endl;
                Info << "alpha_V = " << fvc::domainIntegrate(alpha_V).value() << endl;
            }

//     I       Info << "T_wall" << ((1 - relax)*Tp + relax*max(Tmin_,(q + A)/(B))) << endl;
            operator==((1 - relax)*Tp + relax*q/(patch().deltaCoeffs()*kappaEff) + T.patchInternalField() );

            // this->refValue() = 288.15; 
            // this->refGrad() = 0;    
            // this->valueFraction() = this->valueFraction() * (1-relax) + relax*1.0/(1.0 + alpha*kappaEff/(U*(1/deltaCoeffs)) ); // Robin BC
//}}} end code

    this->fixedValueFvPatchField<scalar>::updateCoeffs();
}


// * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * //

} // End namespace Foam

// ************************************************************************* //

