// Hexagon flagstone tessellation (shrink-rotate of the hexagonal tiling 6.6.6):
// hexagonal flagstones with a triangle twist at every corner of the honeycomb.
// The twists alternate mountain / valley, so the flagstones come out separated
// by a ring of pleats.
//
// The layers only stack without passing through each other when the
// flagstones turn enough for their size (checked with tools/layers.py, which
// found the table below; flagstones that are big and barely turned fail).
//
// Stacks (OK) or not (no), rotation down, shrink across:
//          0.4  0.5  0.6  0.7  0.8
//   15      -    -   no   no   no
//   20     no   no   no   no   OK
//   25     OK   no   no   OK   OK
//   30     OK   OK   OK   OK   OK
//   35     OK   OK   OK   OK   OK
//   40     OK   OK   OK   OK    -        (- = pleats overlap)
//
// Variations (all checked with tools/check_all.py):
//   rotation = 30, shrink = 0.6     default
//   rotation = 20, shrink = 0.8     big flagstones, thin pleats
//   rotation = 25, shrink = 0.7
//   rotation = 40, shrink = 0.4     small flagstones, big twists
use <../../lib/creasesheet.scad>
use <../../lib/flagstones.scad>

sheetwidth = 150;
sheetthickness = 0.4;
creasethickness = 0.2;
creasewidth = 0.5;
holediameter = 2.5;    // 0 = no holes
mvsides = false;       // true = every groove on the outside of its fold: half of them on the glass side
verify = false;        // set by tools/verify_creases.py

hexagonedge = 15;      // edge of a hexagon of the underlying honeycomb
rotation = 30;         // turn of each flagstone (degrees)
shrink = 0.6;          // flagstone size / tile size

L = hexagonedge;
a1 = sqrt(3) * L * cs_dir(30);
a2 = sqrt(3) * L * cs_dir(90);
N = ceil(sheetwidth / (sqrt(3) * L)) + 2;
centre = [sheetwidth / 2, sheetwidth / 2];
// every hexagon has its vertex 0 in the same class: lattice moves keep the honeycomb's two classes
honeycomb = [for (i = [-N:N]) for (j = [-N:N]) let(c = centre + i * a1 + j * a2)
  if (cs_inside(c, [sheetwidth, sheetwidth], 3 * L)) fs_regular_tile(c, 6, L, 0, 0, [6, 6, 6, 6, 6, 6])];

crease_sheet([sheetwidth, sheetwidth], flagstone_creases(honeycomb, shrink, rotation),
             flagstone_holes(honeycomb, shrink, rotation),
             sheetthickness, creasethickness, creasewidth, holediameter, mvsides, verify);
