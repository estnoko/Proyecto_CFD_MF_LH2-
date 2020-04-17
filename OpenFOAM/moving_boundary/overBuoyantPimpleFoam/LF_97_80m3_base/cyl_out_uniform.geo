// Generates a 2D wedge mesh of a cylindrical tank
// of radius R, height h, appropriate for studying
// Cryogenic storage applications

// Multiphase model, uniform mesh

// Felipe Huerta (2019)
// 21th of August
// Imperial College London

// Model parameters
LF = 0.97;

// Tank properties
radius = 0.802;
height = 3.9591*(1-LF);
valve_r = radius*0.02;
v_out = height*0.5;

// Mesh creation parameters
dr = 1e-2;
dz = 1e-2;

r = 2; // mesh refinement
vr = 6; //valve_refinement
out_ref = 2; // outlet refinement
prog = 1;

r_bump = 0.2;
z_bump = 0.2;


// Calculation of the number of nodes
n_r = Round( (radius-valve_r)/dr );
n_r_valve = vr/2*Round(valve_r/(dr*r_bump));
n_z = Round(height*(1-LF)/dz);


n_z_out = out_ref * Round(v_out/dz);


Point(1) = {0, height*(1-LF)/2,0};
Point(2) = {0, -height*(1-LF)/2,0};
Point(3) = {valve_r, -height*(1-LF)/2,0};
Point(4) = {radius, -height*(1-LF)/2,0};
Point(5) = {radius, height*(1-LF)/2,0};
Point(6) = {valve_r, height*(1-LF)/2, 0};

// Outflow
Point(56) = {0, height*(1-LF)/2 + v_out,0};
Point(57) = {valve_r, height*(1-LF)/2 + v_out,0};

Line(7) = {1,2}; // cylinder axis
Line(8) = {2,3}; // bottom 1
Line(9) = {3,6}; // Internal division
Line(10) = {6,1}; // Outlet

Line(11) = {6,3}; // Internal division
Line(12) = {3,4}; // bottom 2
Line(13) = {4,5}; // wall
Line(14) = {5,6}; // top (roof/interphase)

// Outflow loop
Line(58) = {1,6};
Line(59) = {6,57};
Line(60) = {57,56};
Line(61) = {56,1};

// Outflow loop meshing
Transfinite Line{58} = r * n_r_valve;
Transfinite Line{59} = r * n_z_out Using Progression prog;
Transfinite Line{60} = r * n_r_valve;
Transfinite Line{61} = r * n_z_out Using Progression 1/prog;

// Vertical meshing
Transfinite Line{7} = r * n_z Using Bump z_bump;
Transfinite Line{9} = r * n_z Using Bump z_bump;
Transfinite Line{11} = r * n_z Using Bump z_bump;
Transfinite Line{13} = r * n_z Using Bump z_bump;

// Radial meshing
Transfinite Line{8} = r * n_r_valve;
Transfinite Line{12} = r * n_r Using Bump r_bump;
Transfinite Line{10} = r * n_r_valve;
Transfinite Line{14} = r * n_r Using Bump r_bump;


//Line Loop(12) = {6,7,8,9,10,11};
Line Loop(14) = {7,8,9,10};
Line Loop(15) = {11,12,13,14};
Line Loop(62) = {58,59,60,61};

Plane Surface(16) = {14}; // inlet domain
Plane Surface(17) = {15}; // outlet domain
Plane Surface(63) = {62};

Transfinite Surface{16} = {1,2,3,6};
Transfinite Surface{17} = {6,3,4,5};
Transfinite Surface{63} = {1,6,57,56};


Rotate {{0,1,0},{0,0,0},-1.25*Pi/180.0}
{
	Surface{16};
	Surface{17};
	Surface{63};
}

Recombine Surface{16,17,63};

new_entities[] = Extrude {{0,1,0},{0,0,0}, 2.5*Pi/180.0}
{
	Surface{16,17,63};
	Layers{1};
	Recombine;
};
Coherence;

Physical Surface("wedge_0") = {16};
Physical Surface("wedge_1") = {80};
Physical Surface("wedge_2") = {17};
Physical Surface("wedge_3") = {102};
Physical Surface("wedge_4") = {63};
Physical Surface("wedge_5") = {119};

Physical Surface("outlet") = {117};
Physical Surface("roof") = {101};



Physical Surface("tank_wall") = {97};
Physical Surface("valve_wall") = {114};


Physical Surface("bottom_1") = {72};
Physical Surface("bottom_2") = {93};

// Physical Surface("internalFace") = {30};

Physical Volume("volume") = {2,1,3};
