//Inputs by Felipe Huerta (2018)
// Imperial College London
radius = 0.105;
height = 0.213;
gridsize = 0.01*radius;

Point(1) = {0, 0, height};
Point(2) = {0, 0, 0};
Point(3) = {radius, 0, 0};
Point(4) = {radius, 0, height};

Line(5) = {1,2};
Line(6) = {2,3};
Line(7) = {3,4};
Line(8) = {4,1};

// Make non-uniform mesh in R
Transfinite Line{6} = 40;
Transfinite Line{8} = 40;

Transfinite Line{7} = 60;
Transfinite Line{5} = 60;

Line Loop(9) = {5:8};
Plane Surface(10) = {9};
Transfinite Surface{10} = {1,2,3,4};

Rotate {{0,0,1},{0,0,0},2.5*Pi/180.0}
{
	Surface{10};
}

Recombine Surface{10};

new_entities[] = Extrude {{0,0,1},{0,0,0},-5*Pi/180.0}
{
	Surface{10};
	Layers{1};
	Recombine;
};

Physical Surface("front") = {10};
Physical Surface("back") = {new_entities[0]};
Physical Surface("bottom") = {new_entities[2]};
Physical Surface("tankWall") = {new_entities[3]};
Physical Surface("top") = {new_entities[4]};

Physical Volume(1000) = {new_entities[1]};
