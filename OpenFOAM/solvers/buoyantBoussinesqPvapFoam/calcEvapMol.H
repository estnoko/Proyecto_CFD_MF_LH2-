// Wall evaporation
scalar nvap_wall = 0;
double relax = 0.1;
forAll(mesh.C(),i)
{
   if(T[i] > T_sat.value())
   {
      // Convert sensible heat in latent heat and evaporation rate
       nvap_wall = nvap_wall + relax * (T[i] - T_sat.value()) * mesh.V()[i] * (rho_L.value()) * Cp_l.value()/deltaH.value();
      // Set cell temperature to T_sat
      T[i] = T[i] + (T_sat.value()-T[i])*relax;
      // Info << " T[i] = " << T[i] << endl;
   }
}
nvap_wall *= 360/5;
Info << " mdot_wall = " << nvap_wall << endl;
