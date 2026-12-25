// The other 9 folded units of the star of 12 (200 x 200 mm). On hold, don't print: the first 3 don't stay together. See modular/joint-test.
use <../../lib/interlock.scad>
use <../../lib/foldedunit.scad>
edge = 60;
sheetthickness = 0.6;      // two layers of 0.3 mm
layer = 0.3;
pitch = 64.6;              // turned 36 degrees, the hooks of neighbours pass each other with 1.2 mm between them

module unit() folded_unit(edge, sheetthickness, layer)       // as modular/fold-units/foldunit.scad
  twist2_shape(4, edge, 90, sheetthickness);

for (x = [-1:1], y = [-1:1]) translate([x * pitch, y * pitch]) rotate(36) unit();
