// Dodecagon flagstone tessellation (shrink-rotate of the truncated
// trihexagonal tiling 4.6.12): dodecagon, hexagon and square flagstones with a
// 30-60-90 triangle twist at every vertex of the tiling.
//
// The layers only stack without passing through each other when the
// flagstones turn enough for their size (checked with tools/layers.py, which
// found the table below; flagstones that are big and barely turned fail).
//
//          0.5  0.6  0.7  0.8  0.85
//    5      ?   no   no   no   OK
//   10     no   no   no   OK   OK
//   15     no   no   OK   OK   OK
//   20     no   OK   OK   OK   OK
//   25     OK   OK   OK   OK   OK
//
// Variations (all checked with tools/check_all.py):
//   rotation = 20, shrink = 0.7     default (edge 13)
//   rotation = 5,  shrink = 0.85    big flagstones, thin pleats
//   rotation = 25, shrink = 0.6
use <../../lib/creasesheet.scad>
use <../../lib/flagstones.scad>

sheetwidth = 200;
sheetthickness = 0.4;
creasethickness = 0.2;
creasewidth = 0.5;
holediameter = 2;      // 0 = no holes
mvsides = false;       // true = every groove on the outside of its fold: half of them on the glass side
verify = false;        // set by tools/verify_creases.py

edge = 13;             // edge length of all the polygons
rotation = 20;         // turn of each flagstone (degrees)
shrink = 0.7;          // flagstone size / tile size

L = edge;
a12 = fs_apothem(12, L);
D = L * (3 + sqrt(3));                      // dodecagon to dodecagon
a1 = D * cs_dir(0);
a2 = D * cs_dir(60);
N = ceil(sheetwidth / D) + 2;
centre = [sheetwidth / 2, sheetwidth / 2];
// Dodecagon edges alternate hexagon / square neighbours; each dodecagon owns the
// squares at 0, 60, 120 degrees and the hexagons at 30, 90 degrees.
// Vertex classes (from walking the tiling's edges): dodecagons 1, squares 0,
// hexagons at 30 degrees 1, at 90 degrees 0.
function cell(c) = concat(
  [fs_regular_tile(c, 12, L, 15, 1, [for (k = [0:11]) k % 2 == 0 ? 6 : 4], [6, 12])],
  [for (m = [0:2]) fs_regular_tile(c + (a12 + L / 2) * cs_dir(60 * m), 4, L, 60 * m + 45, 0, [6, 12, 6, 12], [6, 12])],
  [for (m = [0:1]) fs_regular_tile(c + L * (1 + sqrt(3)) * cs_dir(30 + 60 * m), 6, L, 0, m == 0 ? 1 : 0,
     [for (k = [0:5]) (k + m) % 2 == 1 ? 12 : 4], [6, 12])]
);
tiles = [for (i = [-N:N]) for (j = [-N:N]) let(c = centre + i * a1 + j * a2)
  if (cs_inside(c, [sheetwidth, sheetwidth], 2 * D)) each [for (t = cell(c)) if (cs_inside(t[0], [sheetwidth, sheetwidth], 4 * L)) t]];

crease_sheet([sheetwidth, sheetwidth], flagstone_creases(tiles, shrink, rotation),
             flagstone_holes(tiles, shrink, rotation),
             sheetthickness, creasethickness, creasewidth, holediameter, mvsides, verify);
