// Generates a 2D wedge mesh of a cylindrical tank
// of radius R, height h, appropriate for studying
// Cryogenic storage applications

// Multiphase model, uniform mesh

// Felipe Huerta (2019)
// 21th of August
// Imperial College London

// Model parameters
LF = 0.30;

// Tank properties
// Tank properties
radius = 0.1005;
height = 0.218;

// Mesh creation parameters
dr = 4e-3;
dz = 4e-3;
r = 1; //mesh refinement

// Initially uniform
r_bump = 1;
z_bump = 1;


// Calculation of the number of nodes
n_r = Round( (radius-valve_r)/dr );
n_z = Round(height*(1-LF)/dz);

Point(1) = {0, height*(LF)/2,0};
Point(2) = {0, -height*(LF)/2,0};
Point(3) = {radius, -height*(1-LF)/2,0};
Point(4) = {radius, height*(1-LF)/2,0};

Line(5) = {1,2}; // cylinder axis
Line(6) = {2,3}; // bottom
Line(7) = {3,4}; // wall
Line(8) = {4,5}; // top (roof/interphase)

// Vertical meshing
Transfinite Line{5} = r * n_z Using Bump z_bump;
Transfinite Line{7} = r * n_z Using Bump z_bump;

// Radial meshing
Transfinite Line{6} = r * n_r_valve;
Transfinite Line{8} = r * n_r Using Bump r_bump;

Line Loop(9) = {5,6,7,8};

Plane Surface(10) = {9}; // Convert to surface

// Include numbers that generate line
Transfinite Surface{11} = {5,6,7,8}

// Generate new rotated surface plane
Rotate {{0,1,0},{0,0,0},-1.25*Pi/180.0}
{
	Surface{10};
}

// Recombine all relevant surfaces
Recombine Surface{10};

new_entities[] = Extrude {{0,1,0},{0,0,0}, 2.5*Pi/180.0}
{
	Surface{10};
	Layers{1};
	Recombine;
};
Coherence;

// Surface numbers. Gmsh is required to determine these
// numbers for all except the first wedge
Physical Surface("wedge0") = {16};
Physical Surface("wedge_1") = {17};
Physical Surface("wedge_2") = {34};
Physical Surface("wedge_3") = {56};

Physical Surface("outlet") = {33};
Physical Surface("roof") = {55};

Physical Surface("tank_wall") = {51};

Physical Surface("bottom_1") = {26};
Physical Surface("bottom_2") = {47};

// Physical Surface("internalFace") = {30};

Physical Volume("volume") = {2,1,3};
