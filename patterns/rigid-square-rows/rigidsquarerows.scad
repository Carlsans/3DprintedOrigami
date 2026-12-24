// Rigid square rows: double rows of square twists between strips of triangle
// and hexagon twists, in one sheet that folds rigidly, from flat to flat, in
// one smooth motion, with every panel staying flat.
//
// The tiling is the trihexagonal one (triangles and hexagons) with two rows of
// squares along every horizontal line of edges: a 3-uniform tiling with
// vertices 3.6.3.6 inside the strips, 3.4.4.6 along their edges and 4.4.4.4
// between the two rows of squares. Every tile is a twist. It is the next step
// from rigid-square-triangle-hexagon (one row of squares): a bigger repeating
// cell (28 crease vertices instead of 20), with more freedom, found the same
// way (tools/rigidify.py; see the README):
//   1. at every vertex the opposite angles add up to 180 degrees (it folds flat);
//   2. three creases of every vertex are of one kind and the fourth of the other,
//      and every crease has the same kind at both of its ends;
//   3. going round every panel, the fold-rate factors of its corners multiply to 1.
// The fold rates of all creases stay within a factor of 2.5 of each other and
// no angle is under 25 degrees (tools/foldsim.py: panels flat). tools/rigid.py
// checks point 3 on the whole sheet, independently.
//
// The cell below is data computed by tools/rigidify.py: moving one vertex by
// hand breaks the rigid folding. cellsize scales it (the repeat distance along
// the rows; the cell is 3.7 times as tall); shift moves the sheet over it
// (tools/rigidify.py --shift picks one that keeps the sheet's edges clear of
// the crease vertices). The default sheet is 200 mm, to hold two repeats.
//
// Variations (all checked with tools/check_all.py and tools/rigid.py):
//   cellsize = 40, shift = [0.0694, 0.2083]           default (200 x 200 mm)
//   cellsize = 48, shift = [0.4583, 0.2917]           bigger twists
//   sheetwidth = sheetheight = 150, shift = [0.3333, 0.5278]

use <../../lib/creasesheet.scad>
use <../../lib/periodic.scad>

sheetwidth = 200;
sheetheight = 200;
sheetthickness = 0.4;
creasethickness = 0.2;
creasewidth = 0.5;
holediameter = 2.5;    // 0 = no holes
mvsides = false;       // true = every groove on the outside of its fold: half of them on the glass side
verify = false;        // set by tools/verify_creases.py

cellsize = 40;         // repeat distance of the pattern (mm)
shift = [0.0694, 0.2083];   // where the pattern sits under the sheet (fractions of the cell)

// cell: begin (tools/rigidify.py 3.4.4.6+3.6.3.6+4.4.4.4 --cells 1x1 --want 40 --even 25 --pick 0)
cell = [
  [1.000000000000, 0.000000000000], [0.486964123325, 1.813825216974],
  [[0.110946980079, -0.641480979653],
   [0.203370589485, -0.894863136885],
   [0.472625200747, -0.734559136879],
   [0.252832953490, -0.557484984453],
   [0.201724622387, -0.413298509684],
   [0.398938081330, -0.338505057780],
   [0.193235238069, -0.269356721370],
   [-0.093424353967, -0.173538993015],
   [-0.113403912355, 0.165224485726],
   [-0.270236796991, 0.217944870603],
   [-0.413041763660, 0.163837852847],
   [-0.393236164466, -0.171976060107],
   [-0.232115535690, -0.226137797809],
   [-0.201154649923, -0.444334360648],
   [-0.492954453787, -0.617078814069],
   [-0.267603340589, -0.798631429622],
   [-0.106834557612, -0.702915783875],
   [0.300124685110, 0.262605146989],
   [0.291795447768, 0.403831562638],
   [0.098203866968, 0.330482131282],
   [0.258140534143, 0.570445344540],
   [0.388631779829, 0.646696666205],
   [0.298645801879, 0.898860174362],
   [0.034519635157, 0.743524500315],
   [0.000357607733, 0.623934966525],
   [-0.229282424255, 0.801672839188],
   [-0.391365326384, 0.706349997207],
   [-0.299439744498, 0.448751227424]],
  [[0, 1, 0, 0, 1], [0, 13, 0, 0, 1], [1, 16, 0, 0, -1], [1, 2, 0, 0, -1],
   [1, 26, 1, -1, -1], [2, 25, 1, -1, 1], [2, 3, 0, 0, 1], [2, 15, 1, 0, 1],
   [3, 14, 1, 0, -1], [0, 3, 0, 0, 1], [3, 5, 0, 0, 1], [0, 4, 0, 0, -1],
   [4, 5, 0, 0, -1], [5, 6, 0, 0, 1], [5, 12, 1, 0, 1], [6, 11, 1, 0, -1],
   [4, 6, 0, 0, 1], [6, 8, 0, 0, 1], [4, 7, 0, 0, -1], [7, 8, 0, 0, -1],
   [8, 9, 0, 0, 1], [8, 17, 0, 0, 1], [9, 19, 0, 0, -1], [9, 10, 0, 0, 1],
   [9, 24, 0, 0, 1], [10, 27, 0, 0, -1], [10, 11, 0, 0, 1], [10, 18, -1, 0, 1],
   [11, 17, -1, 0, -1], [11, 12, 0, 0, -1], [7, 12, 0, 0, -1], [12, 14, 0, 0, -1],
   [7, 13, 0, 0, 1], [13, 14, 0, 0, 1], [14, 15, 0, 0, -1], [15, 16, 0, 0, -1],
   [15, 23, 0, -1, -1], [16, 22, 0, -1, 1], [13, 16, 0, 0, -1], [17, 18, 0, 0, -1],
   [18, 19, 0, 0, 1], [18, 21, 0, 0, 1], [19, 20, 0, 0, -1], [17, 19, 0, 0, -1],
   [20, 21, 0, 0, -1], [21, 22, 0, 0, -1], [21, 27, 1, 0, -1], [22, 26, 1, 0, 1],
   [22, 23, 0, 0, 1], [20, 23, 0, 0, -1], [23, 25, 0, 0, -1], [20, 24, 0, 0, 1],
   [24, 25, 0, 0, 1], [25, 26, 0, 0, 1], [26, 27, 0, 0, 1], [24, 27, 0, 0, -1]]
];
// cell: end

size = [sheetwidth, sheetheight];
origin = cellsize * (shift[0] * cell[0] + shift[1] * cell[1]);
crease_sheet(size, periodic_creases(cell, cellsize, size, origin),
             periodic_points(cell, cellsize, size, origin, holediameter),
             sheetthickness, creasethickness, creasewidth, holediameter, mvsides, verify);
