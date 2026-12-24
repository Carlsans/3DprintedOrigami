// Printed: tetrahedra go together and stay (three fits tried, 24 December 2026). Other solids: simulated only.
// Twist tiles: flat polygons that lock into each other with a twist. No folds, no tabs.
use <../../lib/interlock.scad>
sides = 3;                 // of the tile
edge = 60;                 // of the solid, mm
angle = 70.5;              // between two faces: tetrahedron 70.5, cube 90, octahedron 109.5,
                           // dodecahedron 116.6, cuboctahedron 125.3, icosahedron 138.2, icosidodecahedron 142.6
sheetthickness = 0.6;
fit = -0.05;               // the best one in print; too tight: -0.1; too loose: 0 (every line moves by this, mm)
neck = 3;
petal = 2.6;
play = 0.1;                // of the slit
flare = 0.2;
lead = 1;
bite = 0.7;
ramp = 3;
loose = 0.08;
stop = 0.04;
room = 4;
ear = 4;
up = 1.5;
near = 0.04;
out = 0;                   // the ear stands this much nearer to the corner
linear_extrude(height = sheetthickness) offset(delta = fit)
  twist_shape(sides, edge, angle, sheetthickness, neck, petal, play, flare, lead, bite, ramp, loose, stop, room, ear, up, near, out = out);
