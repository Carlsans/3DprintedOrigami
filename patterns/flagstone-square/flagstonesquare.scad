// Square flagstone tessellation (shrink-rotate of the square tiling 4.4.4.4):
// square flagstones with a square twist at every grid corner, all twists
// turning the same way. Unlike squaretwisttessellation.scad (pleats along the
// grid, twists alternating), the pleats here are parallelograms.
// Too much rotation with too little shrinking makes pleats overlap (rotation
// 45 needs shrink <= 0.6, rotation 60 needs about 0.4): run the checker.
// Too little rotation for the flagstones' size makes the folded layers pass
// through each other: each twist is a square twist, and a square twist only
// stacks when its pleats leave at 45 degrees or more from its edge normals
// (fs_twist_angle in flagstones.scad; asserted below, checked with
// tools/layers.py, which agrees on every setting tried):
//          0.4  0.5  0.6  0.7  0.8
//   10     no   no   no   no   no
//   15     no   no   no   no   OK
//   20     no   no   OK   OK   OK
//   25     no   OK   OK   OK   OK
//   30     OK   OK   OK   OK   OK
//
// Variations (all checked with tools/check_all.py):
//   rotation = 30,   shrink = 0.5   default
//   rotation = 20,   shrink = 0.7   big flagstones, narrow pleats
//   rotation = 22.5, shrink = 0.6
//   rotation = 45,   shrink = 0.4   small flagstones, big twists
//   aspect = 1.5                    rectangular flagstones
use <../../lib/creasesheet.scad>
use <../../lib/flagstones.scad>

sheetwidth = 150;
sheetheight = 150;
sheetthickness = 0.4;
creasethickness = 0.2;
creasewidth = 0.5;
holediameter = 2.5;    // 0 = no holes
mvsides = false;       // true = every groove on the outside of its fold: half of them on the glass side
verify = false;        // set by tools/verify_creases.py

tiles = 5;             // flagstones across the sheet
rotation = 30;         // turn of each flagstone (degrees)
shrink = 0.5;          // flagstone size / tile size
aspect = 1;            // tile height / tile width

assert(aspect != 1 || fs_twist_angle(rotation, shrink) >= 45 - 1e-6,
       "flagstones too big for this rotation: the folded layers would pass through each other (turn more or shrink more)");

w = sheetwidth / tiles;
h = w * aspect;
rows = ceil(sheetheight / h);
grid = [for (i = [-1:tiles]) for (j = [-1:rows])
  fs_rect_tile([(i + 0.5) * w, (j + 0.5) * h], w, h, fs_mod2(i + j))];

crease_sheet([sheetwidth, sheetheight], flagstone_creases(grid, shrink, rotation),
             flagstone_holes(grid, shrink, rotation),
             sheetthickness, creasethickness, creasewidth, holediameter, mvsides, verify);
