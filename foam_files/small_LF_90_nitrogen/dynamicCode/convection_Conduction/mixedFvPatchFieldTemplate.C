/*---------------------------------------------------------------------------*\
  =========                 |
  \\      /  F ield         | OpenFOAM: The Open Source CFD Toolbox
   \\    /   O peration     |
    \\  /    A nd           | Copyright (C) YEAR AUTHOR,AFFILIATION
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

\*---------------------------------------------------------------------------*/

#include "mixedFvPatchFieldTemplate.H"
#include "addToRunTimeSelectionTable.H"
#include "fvPatchFieldMapper.H"
#include "volFields.H"
#include "surfaceFields.H"
#include "unitConversion.H"
//{{{ begin codeInclude

//}}} end codeInclude


// * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * //

namespace Foam
{

// * * * * * * * * * * * * * * * Local Functions * * * * * * * * * * * * * * //

//{{{ begin localCode

//}}} end localCode


// * * * * * * * * * * * * * * * Global Functions  * * * * * * * * * * * * * //

extern "C"
{
    // dynamicCode:
    // SHA1 = 158628fe8b6689c80454efe6cd6dc9dde6bade8d
    //
    // unique function name that can be checked if the correct library version
    // has been loaded
    void convection_Conduction_158628fe8b6689c80454efe6cd6dc9dde6bade8d(bool load)
    {
        if (load)
        {
            // code that can be explicitly executed after loading
        }
        else
        {
            // code that can be explicitly executed before unloading
        }
    }
}

// * * * * * * * * * * * * * * Static Data Members * * * * * * * * * * * * * //

makeRemovablePatchTypeField
(
    fvPatchScalarField,
    convection_ConductionMixedValueFvPatchScalarField
);


const char* const convection_ConductionMixedValueFvPatchScalarField::SHA1sum =
    "158628fe8b6689c80454efe6cd6dc9dde6bade8d";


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
        Info<<"construct convection_Conduction sha1: 158628fe8b6689c80454efe6cd6dc9dde6bade8d"
            " from patch/DimensionedField\n";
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
        Info<<"construct convection_Conduction sha1: 158628fe8b6689c80454efe6cd6dc9dde6bade8d"
            " from patch/DimensionedField/mapper\n";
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
        Info<<"construct convection_Conduction sha1: 158628fe8b6689c80454efe6cd6dc9dde6bade8d"
            " from patch/dictionary\n";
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
        Info<<"construct convection_Conduction sha1: 158628fe8b6689c80454efe6cd6dc9dde6bade8d"
            " as copy\n";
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
        Info<<"construct convection_Conduction sha1: 158628fe8b6689c80454efe6cd6dc9dde6bade8d "
            "as copy/DimensionedField\n";
    }
}


// * * * * * * * * * * * * * * * * Destructor  * * * * * * * * * * * * * * * //

convection_ConductionMixedValueFvPatchScalarField::
~convection_ConductionMixedValueFvPatchScalarField()
{
    if (false)
    {
        Info<<"destroy convection_Conduction sha1: 158628fe8b6689c80454efe6cd6dc9dde6bade8d\n";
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
        Info<<"updateCoeffs convection_Conduction sha1: 158628fe8b6689c80454efe6cd6dc9dde6bade8d\n";
    }

//{{{ begin code
    #line 0 "/home/felipe/Dropbox/weathering/CryoFoam/foam_files/small_LF_90_nitrogen/0/T.boundaryField.tank_wall"
const fvPatch& boundaryPatch = patch();     // Access to the patch
            const scalarField& deltaCoeffs = boundaryPatch.deltaCoeffs();
        //    const dimensionedScalar &U_dry = readScalar(transportProperties.lookup("U_dry"));
            const scalar U = 1.9000e-02;
            const scalar k = 0.0072; // Thermal conductivity
            this->refValue() = 288.1500;
            this->refGrad() = 0;       // 0 for convection-conduction bc
            this->valueFraction() = 1.0/(1.0 + k/(U*(1/deltaCoeffs)) ); // Robin BC
            // this->valueFraction() = 1.0/(1.0 + 0.1415/(U_dry.value()*(1/deltaCoeffs)) );
//}}} end code

    this->mixedFvPatchField<scalar>::updateCoeffs();
}


// * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * //

} // End namespace Foam

// ************************************************************************* //

