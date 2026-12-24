// Being tested in the simulator (tools/modproof.py): not ready to print yet.
// Twist tiles: flat polygons that lock into each other with a twist. No folds, no tabs.
use <../../lib/interlock.scad>
sides = 3;
edge = 60;
neck = 3;
petal = 4;
gap = 0.7;
flare = 0.4;
lock = 0.3;
ramp = 2.5;
deep = 0;
play = 2;
stop = 0.05;
loose = 0.2;
inset = 0.6;
sheetthickness = 0.4;
linear_extrude(height = sheetthickness) twist_shape(sides, edge, neck, petal, gap, flare, lock, ramp, deep, play, stop, loose, inset);
