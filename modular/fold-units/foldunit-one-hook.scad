// The first folded twist unit, with one hook on a side: only on next-print.stl, for the double pyramid.
// It doesn't hold in bigger models. foldunit.scad, with two hooks, does; the two don't fit each other.
use <../../lib/interlock.scad>
use <../../lib/foldedunit.scad>
edge = 60;
sheetthickness = 0.6;
layer = 0.3;               // what is left at the crease: the first layer
fit = 0;                   // as the one-hole tetrahedron; looser: -0.05
neck = 4;
petal = 2.6;
play = 0.1;                // of the slit
flare = 0.5;               // the slit is this much wider at its mouth
lead = 2;
bite = 0.7;                // height of the tooth that clicks
ramp = 3;
loose = 0.08;
stop = 0.04;
room = 4;
ear = 4;
up = 3;
near = 0.04;
out = 2.5;                 // the ear stands this much nearer to the corner
blunt = 2.5;               // cut off every corner: thin points slip past each other and lock
slots = 3;                 // in the crease; 0: a full crease
bridge = 5;
folded_unit(edge, sheetthickness, layer, 0.8, slots, bridge, blunt)
  offset(delta = fit) twist_shape(4, edge, 90, sheetthickness, neck, petal, play, flare, lead, bite, ramp, loose, stop, room, ear, up, near, out = out, blunt = blunt);
