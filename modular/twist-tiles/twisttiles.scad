// Being tested in the simulator (tools/modproof.py): not ready to print yet.
// Twist tiles: flat polygons that lock into each other with a twist. No folds, no tabs.
use <../../lib/interlock.scad>
sides = 3;
edge = 60;
neck = 3;
petal = 3;
gap = 0.8;
flare = 0.4;
lead = 1;
lock = 0.35;
ramp = 3;
flap = 0;              // 8: a key tile
slant = 3;
wide = 7;
tip = 1.5;
slot = 0.6;
deep = 2.6;
play = 4;
stop = 0.05;
loose = 0.15;
taper = 0;
easy = 0.05;
inset = 0.4;
sheetthickness = 0.4;
linear_extrude(height = sheetthickness) twist_shape(sides, edge, neck, petal, gap, flare, lead, lock, ramp, flap, slant, wide, tip, slot, deep, play, stop, loose, taper, easy, inset);
