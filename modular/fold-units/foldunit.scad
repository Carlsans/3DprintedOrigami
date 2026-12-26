// The joint (bite, play) is the best of the nine printed with modular/joint-test. The unit itself isn't printed yet:
// the one before it, with bite 0.7 and play 0.1, went together but didn't stay.
// Folded twist unit: one square with a crease, for every Sonobe-like model. Two hooks on every side.
use <../../lib/interlock.scad>
use <../../lib/foldedunit.scad>
edge = 60;
tip = 90;                  // corners beside the crease, degrees; more: a rhombus, for flatter models
shift = 0;                 // then the hooks stand this much further from those corners
angle = 90;                // the wings always meet at this angle, whatever the model
sheetthickness = 0.6;      // two layers of 0.3 mm
layer = 0.3;               // what is left at the crease: the first layer
fit = 0;                   // as the one-hole tetrahedron; looser: -0.05
neck = 4;                  // of a hook
petal = 2.6;               // the hook beyond its slit
play = 0.2;                // of the slit
flare = 0.5;               // the slit is this much wider at its mouth
lead = 1.5;                // and its corner is cut off this far
bite = 1.3;                // height of the tooth that clicks
ramp = 3;                  // length of the tooth
loose = 0.08;              // room for the neighbour's tab, along the side, in front of the tooth
stop = 0.04;               // and between the two tabs, on each
near = 0.04;               // the sides stay this much further inside than the sheet needs
spread = 14;               // the hooks stand this far left and right of the middle of a side
turn = 20;                 // degrees the unit is twisted when it is pressed down
spare = 0.5;               // room beside the hooks on their way in
deep = 2.5;                // and under them, while the unit is still turned
slots = 3;                 // in the crease; 0: a full crease
bridge = 5;
ends = 13;                 // the crease stops this far from the corners of the square
folded_unit(edge, sheetthickness, layer, 0.8, slots, bridge, ends, tip)
  offset(delta = fit) twist2_shape(4, edge, angle, sheetthickness, neck, petal, play, flare, lead, bite, ramp, loose, stop, near, spread = spread, turn = turn, spare = spare, deep = deep, tip = tip, shift = shift);
