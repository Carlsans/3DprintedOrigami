// One plate, two tests (200 x 200 mm): a cube of 6 flat twist tiles, and 3 folded units
// that make a double pyramid. Simulated only, not printed yet.
use <../../lib/interlock.scad>
use <../../lib/foldedunit.scad>
edge = 60;
sheetthickness = 0.6;      // two layers of 0.3 mm
layer = 0.3;

module tile() offset(delta = -0.05)                        // the fit of your two-hole tetrahedron
  twist_shape(4, edge, 90, sheetthickness, neck = 3.5, flare = 0.4, lead = 2, bite = 0.75);

module unit()                                             // the first folded unit, with one hook on a side: only for the double pyramid
  twist_shape(4, edge, 90, sheetthickness, neck = 4, flare = 0.5, lead = 2, bite = 0.7, up = 3, out = 2.5, blunt = 2.5);

// a little askew, so that the hooks of neighbours pass each other with 2.8 mm between them
translate([0, 0.07]) {
  for (x = [-1:1], y = [0, 1]) translate([x * 66.35, y * 66.35]) linear_extrude(height = sheetthickness) rotate(53) tile();
  for (x = [-1:1]) translate([x * 66.3, -66.25]) rotate(54) folded_unit(edge, sheetthickness, layer, ends = 2.5) unit();
}
