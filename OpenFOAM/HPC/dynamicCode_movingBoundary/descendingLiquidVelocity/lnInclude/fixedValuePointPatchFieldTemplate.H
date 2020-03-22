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

Description
    Template for use with dynamic code generation of a
    fixedValue pointPatchField.

    - without state

SourceFiles
    fixedValuePointPatchFieldTemplate.C

\*---------------------------------------------------------------------------*/

#ifndef fixedValuePointPatchTemplateScalarField_H
#define fixedValuePointPatchTemplateScalarField_H

#include "fixedValuePointPatchFields.H"

// * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * //

namespace Foam
{

/*---------------------------------------------------------------------------*\
                A templated FixedValuePointPatchField
\*---------------------------------------------------------------------------*/

class descendingLiquidVelocityFixedValuePointPatchScalarField
:
    public fixedValuePointPatchField<scalar>
{
    // Private Member Functions

        //- Report a message with the SHA1sum
        inline static void printMessage(const char* message)
        {
            Info<< message << " sha1: " << SHA1sum << '\n';
        }

public:

    //- SHA1 representation of the code content
    static constexpr const char* const SHA1sum = "259c2eab97dd8747304e356b346a50c1b6cffcd8";

    //- Runtime type information
    TypeName("descendingLiquidVelocity");


    // Constructors

        //- Construct from patch and internal field
        descendingLiquidVelocityFixedValuePointPatchScalarField
        (
            const pointPatch&,
            const DimensionedField<scalar, pointMesh>&
        );

        //- Construct from patch, internal field and dictionary
        descendingLiquidVelocityFixedValuePointPatchScalarField
        (
            const pointPatch&,
            const DimensionedField<scalar, pointMesh>&,
            const dictionary&,
            const bool valueRequired=true
        );

        //- Construct by mapping a copy onto a new patch
        descendingLiquidVelocityFixedValuePointPatchScalarField
        (
            const descendingLiquidVelocityFixedValuePointPatchScalarField&,
            const pointPatch&,
            const DimensionedField<scalar, pointMesh>&,
            const pointPatchFieldMapper&
        );

        //- Construct as copy
        descendingLiquidVelocityFixedValuePointPatchScalarField
        (
            const descendingLiquidVelocityFixedValuePointPatchScalarField&
        );

        //- Construct and return a clone
        virtual autoPtr<pointPatchField<scalar>> clone() const
        {
            return autoPtr<pointPatchField<scalar>>
            (
                new descendingLiquidVelocityFixedValuePointPatchScalarField(*this)
            );
        }

        //- Construct as copy setting internal field reference
        descendingLiquidVelocityFixedValuePointPatchScalarField
        (
            const descendingLiquidVelocityFixedValuePointPatchScalarField&,
            const DimensionedField<scalar, pointMesh>&
        );

        //- Construct and return a clone setting internal field reference
        virtual autoPtr<pointPatchField<scalar>> clone
        (
            const DimensionedField<scalar, pointMesh>& iF
        ) const
        {
            return autoPtr<pointPatchField<scalar>>
            (
                new descendingLiquidVelocityFixedValuePointPatchScalarField(*this, iF)
            );
        }


    //- Destructor
    virtual ~descendingLiquidVelocityFixedValuePointPatchScalarField();


    // Member Functions

        //- Update the coefficients associated with the patch field
        virtual void updateCoeffs();
};


// * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * //

} // End namespace Foam

// * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * //

#endif

// ************************************************************************* //

