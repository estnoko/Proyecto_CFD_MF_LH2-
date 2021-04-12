/*---------------------------------------------------------------------------*\
  =========                 |
  \\      /  F ield         | OpenFOAM: The Open Source CFD Toolbox
   \\    /   O peration     |
    \\  /    A nd           | www.openfoam.com
     \\/     M anipulation  |
-------------------------------------------------------------------------------
    Copyright (C) 2011-2018 OpenFOAM Foundation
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

#include "Wolfert.H"
#include "phasePair.H"
#include "addToRunTimeSelectionTable.H"
#include "phasePairKey.H"
#include "phaseSystem.H"
#include "dimensionSet.H"

// * * * * * * * * * * * * * * Static Data Members * * * * * * * * * * * * * //

namespace Foam
{
namespace heatTransferModels
{
    defineTypeNameAndDebug(Wolfert, 0);
    addToRunTimeSelectionTable(heatTransferModel, Wolfert, dictionary);
}
}

using Foam::constant::mathematical::pi;

// * * * * * * * * * * * * * * * * Constructors  * * * * * * * * * * * * * * //

Foam::heatTransferModels::Wolfert::Wolfert
(
    const dictionary& dict,
    const phasePair& pair
)
:
    heatTransferModel(dict, pair)
{}


// * * * * * * * * * * * * * * * * Destructor  * * * * * * * * * * * * * * * //

Foam::heatTransferModels::Wolfert::~Wolfert()
{}


// * * * * * * * * * * * * * * * Member Functions  * * * * * * * * * * * * * //

Foam::tmp<Foam::volScalarField>
Foam::heatTransferModels::Wolfert::K(const scalar residualAlpha) const
{
    // Calculate Jakob number
    // This model can only be used from liquid to bubble heat transfer
    // Use spherical for the vapour phase

    const phaseModel& liquid = pair_.continuous();
    const phaseModel& vapor = pair_.dispersed();

    const volScalarField& CpLiquid = liquid.thermo().Cp();
    const volScalarField& rhoLiquid = liquid.thermo().rho();
    const volScalarField& rhoVapor = vapor.thermo().rho();
    // Latent heat of vaporisation for LN2, hard-coded
    // dimensionedScalar L (197037.51, dimensionSet(0 0 0 0 0 0 0));
    // dimensionSet dims (0, 0, 0, 0, 0, 0, 0);
    // scalarField L("L", dimensionSet(0, 0, -2, 0, 0, 0, 0), 197037.51);
    const scalar L = 197037.51;
    // scalar L = 197037.51;

    const volScalarField& Tl = liquid.thermo().T(); 
    const volScalarField& Tv = vapor.thermo().T();

    // Obtain saturation temperature

    // const saturationModel& satModel =
    //     db().lookupObject<saturationModel>("saturationModel");

    // const tmp<volScalarField> tTsat =
    //     satModel.Tsat(liquid.thermo().p());

    // // Obtain latent heat of vaporisation
    // const scalarField hw
    //     (
    //     liquid.thermo().he().member() == "e"
    //     ? liquid.thermo().he()+ liquid.thermo().p()/rhoLiquid
    //     : liquid.thermo().he()
    //     );

    // const scalarField L
    // (
    //     vapor.thermo().he().member() == "e"
    //   ? vapor.thermo().he(vapor.thermo().p(), Tsatc) + vapor.thermo().p()/rhoVapor - hw
    //   : vapor.thermo().he(vapor.thermo().p(), Tsatc) - hw
    // );

    // Create a copy-constructor valid for the volScalarField that will operate below
    // This scalar field is dimensionless
    volScalarField Ja = pair_.Re();

    forAll(Ja, cellI)
    {
        Ja[cellI] = pos0(Tl[cellI] - Tv[cellI]) * CpLiquid[cellI] * rhoLiquid[cellI]/ (rhoVapor[cellI] * L);
    }

    // Debug prints

    volScalarField Nu(
        scalar(12) * Ja / pi + 2 / sqrt(pi) *
        sqrt(pair_.Re()*pair_.Pr())
        );

    // Info << endl;
    // Info << "Max Ja = " << max(Ja).value() << endl;
    // Info << "Max Re = " << max(pair_.Re()).value() << endl;
    // Info << "Max Nu = " << max(Nu).value() << endl;
    // Info << endl;

    return
        6.0
       *max(pair_.dispersed(), residualAlpha)
       *pair_.continuous().kappa()
       *Nu
       /sqr(pair_.dispersed().d());
}


// ************************************************************************* //
