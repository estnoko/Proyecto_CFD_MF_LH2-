/*---------------------------------------------------------------------------*\
  =========                 |
  \\      /  F ield         | OpenFOAM: The Open Source CFD Toolbox
   \\    /   O peration     |
    \\  /    A nd           | www.openfoam.com
     \\/     M anipulation  |
-------------------------------------------------------------------------------
    Copyright (C) 2016-2019 OpenFOAM Foundation
    Copyright (C) 2020 OpenCFD Ltd.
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

#include "KimKim.H"
#include "addToRunTimeSelectionTable.H"
#include "uniformDimensionedFields.H"
#include "phasePairKey.H"
#include "phaseSystem.H"

// * * * * * * * * * * * * * * Static Data Members * * * * * * * * * * * * * //

namespace Foam
{
namespace wallBoilingModels
{
namespace departureDiameterModels
{
    defineTypeNameAndDebug(KimKim, 0);
    addToRunTimeSelectionTable
    (
        departureDiameterModel,
        KimKim,
        dictionary
    );
}
}
}


// * * * * * * * * * * * * * * * * Constructors  * * * * * * * * * * * * * * //

Foam::wallBoilingModels::departureDiameterModels::
KimKim::KimKim
(
    const dictionary& dict
)
:
    departureDiameterModel(),
    n_(dict.getOrDefault<scalar>("n", 0.1649)),
    Ja_exp_(dict.getOrDefault<scalar>("Ja_exp", 0.7))
{}


// * * * * * * * * * * * * * * * * Destructor  * * * * * * * * * * * * * * * //

Foam::wallBoilingModels::departureDiameterModels::
KimKim::~KimKim()
{}


// * * * * * * * * * * * * * * * Member Functions  * * * * * * * * * * * * * //

Foam::tmp<Foam::scalarField>
Foam::wallBoilingModels::departureDiameterModels::
KimKim::dDeparture
(
    const phaseModel& liquid,
    const phaseModel& vapor,
    const label patchi,
    const scalarField& Tl,
    const scalarField& Tsatw,
    const scalarField& L
) const
{
    // Get fluid surface tension at the wall temperature
    const phasePairKey pair(liquid.name(), vapor.name());
    const scalarField sigma
    (
        liquid.fluid().sigma(pair)().boundaryField()[patchi]
    );

    // Get gravitational acceleration and densities

    const uniformDimensionedVectorField& g =
        liquid.mesh().time().lookupObject<uniformDimensionedVectorField>("g");

    const scalarField rhoLiquid(liquid.thermo().rho(patchi));
    const scalarField rhoVapor(vapor.thermo().rho(patchi));

    const scalarField CpLiquid(liquid.thermo().Cp());

    // Compute Jakob number


    const scalarField Ja =
        max(rhoLiquid*CpLiquid*(Tl - Tsatw)
        /(rhoVapor*L), 1e-10);
    


    // Debug prints  

    bool debug = false;

    if(debug == true){

        const scalar d_max = max(max(n_*sqrt(sigma/(mag(g.value())*(rhoLiquid-rhoVapor) )) *
        pow(Ja, Ja_exp_) ,1e-6));
    
        Info << endl;
        Info << "Max Ja = " << max(Ja) << endl;
        Info << "Max d_B = " << d_max << endl;
        Info << "Cp_liquid = " << max(CpLiquid) << endl;
        Info << endl;
    }

    return max(n_*sqrt(sigma/(mag(g.value())*(rhoLiquid-rhoVapor) )) *
        pow(Ja, Ja_exp_) ,3e-4);

}


void Foam::wallBoilingModels::departureDiameterModels::
KimKim::write(Ostream& os) const
{
    departureDiameterModel::write(os);
    os.writeEntry("n", n_);
    os.writeEntry("Ja_exp", Ja_exp_);
}


// ************************************************************************* //
