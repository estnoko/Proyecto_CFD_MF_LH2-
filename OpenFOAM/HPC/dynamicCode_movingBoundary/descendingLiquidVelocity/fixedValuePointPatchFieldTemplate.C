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

#include "fixedValuePointPatchFieldTemplate.H"
#include "addToRunTimeSelectionTable.H"
#include "pointPatchFieldMapper.H"
#include "pointFields.H"
#include "unitConversion.H"

//{{{ begin codeInclude
#include "fvCFD.H"
//}}} end codeInclude


// * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * //

namespace Foam
{

// * * * * * * * * * * * * * * * Local Functions * * * * * * * * * * * * * * //

//{{{ begin localCode

//}}} end localCode


// * * * * * * * * * * * * * * * Global Functions  * * * * * * * * * * * * * //

// dynamicCode:
// SHA1 = 259c2eab97dd8747304e356b346a50c1b6cffcd8
//
// unique function name that can be checked if the correct library version
// has been loaded
extern "C" void descendingLiquidVelocity_259c2eab97dd8747304e356b346a50c1b6cffcd8(bool load)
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

makePointPatchTypeField
(
    pointPatchScalarField,
    descendingLiquidVelocityFixedValuePointPatchScalarField
);


// * * * * * * * * * * * * * * * * Constructors  * * * * * * * * * * * * * * //

descendingLiquidVelocityFixedValuePointPatchScalarField::
descendingLiquidVelocityFixedValuePointPatchScalarField
(
    const pointPatch& p,
    const DimensionedField<scalar, pointMesh>& iF
)
:
    fixedValuePointPatchField<scalar>(p, iF)
{
    if (false)
    {
        printMessage("Construct descendingLiquidVelocity : patch/DimensionedField");
    }
}


descendingLiquidVelocityFixedValuePointPatchScalarField::
descendingLiquidVelocityFixedValuePointPatchScalarField
(
    const descendingLiquidVelocityFixedValuePointPatchScalarField& ptf,
    const pointPatch& p,
    const DimensionedField<scalar, pointMesh>& iF,
    const pointPatchFieldMapper& mapper
)
:
    fixedValuePointPatchField<scalar>(ptf, p, iF, mapper)
{
    if (false)
    {
        printMessage("Construct descendingLiquidVelocity : patch/DimensionedField/mapper");
    }
}


descendingLiquidVelocityFixedValuePointPatchScalarField::
descendingLiquidVelocityFixedValuePointPatchScalarField
(
    const pointPatch& p,
    const DimensionedField<scalar, pointMesh>& iF,
    const dictionary& dict,
    const bool valueRequired
)
:
    fixedValuePointPatchField<scalar>(p, iF, dict, valueRequired)
{
    if (false)
    {
        printMessage("Construct descendingLiquidVelocity : patch/dictionary");
    }
}


descendingLiquidVelocityFixedValuePointPatchScalarField::
descendingLiquidVelocityFixedValuePointPatchScalarField
(
    const descendingLiquidVelocityFixedValuePointPatchScalarField& ptf
)
:
    fixedValuePointPatchField<scalar>(ptf)
{
    if (false)
    {
        printMessage("Copy construct descendingLiquidVelocity");
    }
}


descendingLiquidVelocityFixedValuePointPatchScalarField::
descendingLiquidVelocityFixedValuePointPatchScalarField
(
    const descendingLiquidVelocityFixedValuePointPatchScalarField& ptf,
    const DimensionedField<scalar, pointMesh>& iF
)
:
    fixedValuePointPatchField<scalar>(ptf, iF)
{
    if (false)
    {
        printMessage("Construct descendingLiquidVelocity : copy/DimensionedField");
    }
}


// * * * * * * * * * * * * * * * * Destructor  * * * * * * * * * * * * * * * //

descendingLiquidVelocityFixedValuePointPatchScalarField::
~descendingLiquidVelocityFixedValuePointPatchScalarField()
{
    if (false)
    {
        printMessage("Destroy descendingLiquidVelocity");
    }
}


// * * * * * * * * * * * * * * * Member Functions  * * * * * * * * * * * * * //

void descendingLiquidVelocityFixedValuePointPatchScalarField::updateCoeffs()
{
    if (this->updated())
    {
        return;
    }

    if (false)
    {
        printMessage("updateCoeffs descendingLiquidVelocity");
    }

//{{{ begin code
    const scalar rho_V = 128.1975*16.0429e-3;
            const scalar rho_L =  2.6205e4*16.0429e-3;
            // Access to the inlet patch velocity
            const pointMesh& mesh = patch().boundaryMesh().mesh(); // Reading the mesh from the volVectorField
            const volVectorField& U = mesh.thisDb().objectRegistry::lookupObject<volVectorField>("U");
            label interface_1 = mesh.boundary().findPatchID("bottom_1");
            const fvPatchField<Vector<double>>& U_in = U.boundaryField()[interface_1];
            const vector v_in = max(U_in);
            const scalar v_L = - v_in.y() * rho_V/rho_L; 
            Info << "Label 1" << interface_1 << endl;
            Info << "v_L = " << v_L << endl;
            operator==(v_L);
//}}} end code

    this->fixedValuePointPatchField<scalar>::updateCoeffs();
}


// * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * //

} // End namespace Foam

// ************************************************************************* //

