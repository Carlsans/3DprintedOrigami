// Rigid square flagstone tessellation: the creases of
// flagstone-square/flagstonesquare.scad (square flagstones, a square twist at
// every grid corner, parallelogram pleats), with mountains and valleys chosen
// so that the whole sheet folds with every panel staying flat (rigid folding),
// from flat to flat, in one smooth motion.
//
// In flagstonesquare.scad the four edges of each twist are all of one kind,
// so the four corners of a twist are the same kind of degree-4 vertex and the
// fold-angle ratios multiply to more than 1 around it: the sheet only folds if
// the panels bend. Here every tile is the same: its top and left edges, with
// the twist edges leaving its top-right and top-left corners, are mountains;
// its bottom and right edges, with the twist edges at the other two corners,
// are valleys. Every twist, flagstone and pleat then has corners of both kinds
// in the right order and the ratios agree around every loop (checked with
// tools/rigid.py; tools/foldsim.py gives a peak strain of 0.3 % in PETG,
// against 16 % and a jam for flagstonesquare.scad).
// The same limits as flagstonesquare.scad apply: too much rotation with too
// little shrinking makes pleats overlap, and the twists need their pleats at
// 45 degrees or more from their edge normals for the layers to stack.
//
// Variations (all checked with tools/check_all.py and tools/rigid.py):
//   rotation = 30,   shrink = 0.5   default
//   rotation = 20,   shrink = 0.7   big flagstones, narrow pleats
//   rotation = 45,   shrink = 0.4   small flagstones, big twists
//   tiles = 7                       more, smaller flagstones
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

// flagstone_tile_creases gives, for each corner k of a tile (k = 0 top right,
// 1 top left, 2 bottom left, 3 bottom right), the edge from corner k to corner
// k + 1 and the twist edge leaving corner k: keep the lines, set the kinds.
function rigid_tile_creases(t) = let(c = flagstone_tile_creases(t, shrink, rotation))
  [for (i = [0:len(c) - 1]) [c[i][0], c[i][1], floor(i / 2) < 2 ? 1 : -1]];

crease_sheet([sheetwidth, sheetheight], [for (t = grid) each rigid_tile_creases(t)],
             flagstone_holes(grid, shrink, rotation),
             sheetthickness, creasethickness, creasewidth, holediameter, mvsides, verify);
