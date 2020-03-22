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

//}}} end codeInclude


// * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * //

namespace Foam
{

// * * * * * * * * * * * * * * * Local Functions * * * * * * * * * * * * * * //

//{{{ begin localCode

//}}} end localCode


// * * * * * * * * * * * * * * * Global Functions  * * * * * * * * * * * * * //

// dynamicCode:
// SHA1 = 5cb5d6d566c4c3ff1a09d9db88116374fcef7ed0
//
// unique function name that can be checked if the correct library version
// has been loaded
extern "C" void surfaceEvaporationVelocity_5cb5d6d566c4c3ff1a09d9db88116374fcef7ed0(bool load)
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
    fvPatchVectorField,
    surfaceEvaporationVelocityFixedValueFvPatchVectorField
);


// * * * * * * * * * * * * * * * * Constructors  * * * * * * * * * * * * * * //

surfaceEvaporationVelocityFixedValueFvPatchVectorField::
surfaceEvaporationVelocityFixedValueFvPatchVectorField
(
    const fvPatch& p,
    const DimensionedField<vector, volMesh>& iF
)
:
    fixedValueFvPatchField<vector>(p, iF)
{
    if (false)
    {
        printMessage("Construct surfaceEvaporationVelocity : patch/DimensionedField");
    }
}


surfaceEvaporationVelocityFixedValueFvPatchVectorField::
surfaceEvaporationVelocityFixedValueFvPatchVectorField
(
    const surfaceEvaporationVelocityFixedValueFvPatchVectorField& ptf,
    const fvPatch& p,
    const DimensionedField<vector, volMesh>& iF,
    const fvPatchFieldMapper& mapper
)
:
    fixedValueFvPatchField<vector>(ptf, p, iF, mapper)
{
    if (false)
    {
        printMessage("Construct surfaceEvaporationVelocity : patch/DimensionedField/mapper");
    }
}


surfaceEvaporationVelocityFixedValueFvPatchVectorField::
surfaceEvaporationVelocityFixedValueFvPatchVectorField
(
    const fvPatch& p,
    const DimensionedField<vector, volMesh>& iF,
    const dictionary& dict
)
:
    fixedValueFvPatchField<vector>(p, iF, dict)
{
    if (false)
    {
        printMessage("Construct surfaceEvaporationVelocity : patch/dictionary");
    }
}


surfaceEvaporationVelocityFixedValueFvPatchVectorField::
surfaceEvaporationVelocityFixedValueFvPatchVectorField
(
    const surfaceEvaporationVelocityFixedValueFvPatchVectorField& ptf
)
:
    fixedValueFvPatchField<vector>(ptf)
{
    if (false)
    {
        printMessage("Copy construct surfaceEvaporationVelocity");
    }
}


surfaceEvaporationVelocityFixedValueFvPatchVectorField::
surfaceEvaporationVelocityFixedValueFvPatchVectorField
(
    const surfaceEvaporationVelocityFixedValueFvPatchVectorField& ptf,
    const DimensionedField<vector, volMesh>& iF
)
:
    fixedValueFvPatchField<vector>(ptf, iF)
{
    if (false)
    {
        printMessage("Construct surfaceEvaporationVelocity : copy/DimensionedField");
    }
}


// * * * * * * * * * * * * * * * * Destructor  * * * * * * * * * * * * * * * //

surfaceEvaporationVelocityFixedValueFvPatchVectorField::
~surfaceEvaporationVelocityFixedValueFvPatchVectorField()
{
    if (false)
    {
        printMessage("Destroy surfaceEvaporationVelocity");
    }
}


// * * * * * * * * * * * * * * * Member Functions  * * * * * * * * * * * * * //

void surfaceEvaporationVelocityFixedValueFvPatchVectorField::updateCoeffs()
{
    if (this->updated())
    {
        return;
    }

    if (false)
    {
        printMessage("updateCoeffs surfaceEvaporationVelocity");
    }

//{{{ begin code
    // Parameters
            // Tank 
            const scalar tankHeight = 12.603; 
            const scalar valve_radius = 0.02; // Can be read from the mesh in the future
            const scalar U_L = 1.1000e-02;
            const scalar R_T = 2.85/2; // Tank radius [m]
            const scalar T_air = 288.1500; // Air temperature [K]
            // Thermophysical
            const scalar k_V = 0.0117; // Vapour thermal conductivity [W/mK]
            const scalar rho_V = 128.1975*16.0429e-3; //
            const scalar dH_LV = (8.2684e3-98.9155) / (16.0429e-3);// JkgK

            // Access to the patch and the mesh
            const fvMesh& mesh = patch().boundaryMesh().mesh();
            const scalarField& V = mesh.V(); // Get the volume of the mesh
            const scalar V_vap = gSum(V);

            // Get the area of the bottom patch
            label interface_1 = mesh.boundaryMesh().findPatchID("bottom_1");
            label interface_2 = mesh.boundaryMesh().findPatchID("bottom_2");
            const scalarField& interfaceAreas1 = mesh.boundary()[interface_1].magSf();
            const scalarField& interfaceAreas2 = mesh.boundary()[interface_2].magSf();

            const scalar A1 = gSum(interfaceAreas1);
            const scalar A2 = gSum(interfaceAreas2);
            

            // Calculate the liquid height
            const scalar liquidHeight = tankHeight - V_vap/(A1+A2);

            // Calculate heat transfer areas
            const scalar A_wall = 2*constant::mathematical::pi*R_T*liquidHeight;
            const scalar A_bottom = constant::mathematical::pi*pow(R_T,2);

            // Access to the liquid temperature
            const volScalarField& T = this->db().objectRegistry::lookupObject<volScalarField>  ("T");
            const fvPatchField<double>& T_int_1 = T.boundaryField()[interface_1];
            const fvPatchField<double>& T_int_2 = T.boundaryField()[interface_2];

            const scalarField grad_T_int_1 = T_int_1.snGrad();
            const scalarField grad_T_int_2 = T_int_2.snGrad();

            // Recall that the wedge mesh is divided in 360/2.5 parts
            // We will calculate the average gradient at the interface
            // And then multiply it by the area of the cylinder

            const scalar A1_exact = constant::mathematical::pi * pow((valve_radius*R_T),2);
            const scalar A2_exact = A_bottom - A1_exact;

            const double Q_VL_1 = - k_V * A1_exact * sumProd(grad_T_int_1, interfaceAreas1)/A1;
            const double Q_VL_2 = - k_V * A2_exact * sumProd(grad_T_int_2, interfaceAreas2)/A2;

            // Info << "grad_T_int_1 = " << grad_T_int_1 << endl;
            // Info << "Q_VL_1 = " << Q_VL_1 << endl;

            //Info << "grad_T_int_2 = " << grad_T_int_2 << endl;
            // Info << "Q_VL_2 = " << Q_VL_2 << endl;

            // Total interface area
            // Info << "A_int = " << totalInterfaceArea << " m^2 " << endl;

            const scalar T_interface = T_int_1.internalField()[0];
            // Info << "T_interface = " << T_interface << " K " << endl;

            // Calculate wall heat ingress
             const scalar Q_L = U_L*(A_wall+A_bottom)*(T_air-T_interface);
            // Calculate vapour to liquid heat ingress

             const scalar Q_VL = Q_VL_1 + Q_VL_2;
            // Calculate total heat ingress (W)
             const scalar Q_L_tot = Q_VL + Q_L;

             //Info << "Q_VL = " << Q_VL << " W " << endl;
             //Info << "Q_L = " << Q_L << " W " << endl;
             //Info << "Liquid heat ingress = " << Q_L_tot << " W " << endl;

             // Calculate inlet velocity
             const scalar v_evap = Q_L_tot/(dH_LV*rho_V*A_bottom);
             // Info << "v_inlet = " << v_evap << endl;
             const vector axis (0,1,0);
             vectorField v(this->patch().Cf());

             v.replace(vector::X, 0);
             v.replace(vector::Y, v_evap);
             v.replace(vector::Z, 0);

             // Info << v << endl;
            // Set velocity
             operator==(v);

             //const vector v_inlet(0, v_evap, 0);
             //vectorField v_in (v_inlet);
             //operator==(v_in);


            // Info << "Vapour volume = " << V_vap << endl;
            // Info << "Interface area =" << A1 + A2 <<  endl;
            // Info << "Vapour length =" << V_vap/(A1+A2) <<  endl;
            // Info << "Liquid Height = " << liquidHeight << " m " << endl;
            // Info << "Wall wet area = " << A_wall << " m^2 " << endl;;
            // Info << "Bottom area = " << A_bottom<<" m^2 " << endl;
//}}} end code

    this->fixedValueFvPatchField<vector>::updateCoeffs();
}


// * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * //

} // End namespace Foam

// ************************************************************************* //

