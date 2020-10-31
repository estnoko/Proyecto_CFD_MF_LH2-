//volScalarField T1 = thermo.T();

T_sat = 264.651 / (3.7362 - Foam::log10(pvap[1]/1e5) ) + 6.788;
nvap_dt = 0;
forAll(mesh.C(),i)
{
   if(T[i] > T_sat)
   {
      Info << "The temperature is higher than the saturation temperature in the cell " << i << endl;
       nvap_dt += (T[i] - T_sat) * mesh.V()[i] * (rho_L * 1000 /MW) * cp/deltaH;
   }
}
