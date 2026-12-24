// Rigid square, triangle and hexagon twists: square twists and triangle twists
// in one sheet that folds rigidly, from flat to flat, in one smooth motion,
// with every panel staying flat.
//
// The tiling is the trihexagonal one (triangles and hexagons, as in
// rigid-triangle-hexagon) with a row of squares along every horizontal line
// of edges: the 2-uniform tiling [3.4.4.6; 3.6.3.6]. Every tile is a twist:
// it turns and shrinks in place, with pleats along its sides and a small
// four-sided panel at every vertex of the tiling.
//
// The usual ways of mixing squares and triangles don't work. The snub
// square (3.3.4.3.4) and elongated triangular (3.3.3.4.4) tilings have five
// tiles at a vertex, and 3.4.6.4 (triangles, squares and hexagons) has four.
// For none of them, at any size of repeating cell tried, does any choice of
// mountains and valleys pass the two counting tests below (rule 2, and the
// sign part of rule 3): see tools/rigidify.py and the README. This tiling
// passes them, and then the vertices can be moved until (as in
// rigid-triangle-hexagon):
//   1. at every vertex the opposite angles add up to 180 degrees (it folds flat);
//   2. three creases of every vertex are of one kind and the fourth of the other,
//      and every crease has the same kind at both of its ends;
//   3. going round every panel, the fold-rate factors of its corners multiply to 1.
// The squares and hexagons start turned the same way as the triangles; the
// fold rates of all creases stay within a factor of 2.9 of each other and no
// angle is under 30 degrees (tools/foldsim.py: panels flat). tools/rigid.py
// checks point 3 on the whole sheet, independently.
//
// The cell below is data computed by tools/rigidify.py: moving one vertex by
// hand breaks the rigid folding. cellsize scales it (the repeat distance along
// the rows); shift moves the sheet over it (tools/rigidify.py --shift picks one
// that keeps the sheet's edges clear of the crease vertices).
//
// Variations (all checked with tools/check_all.py and tools/rigid.py):
//   cellsize = 44, shift = [0.6528, 0.5694]           default
//   cellsize = 36, shift = [0.2083, 0.9167]           smaller twists
//   cellsize = 56, shift = [0.3889, 0.5278]           bigger twists
//   sheetwidth = sheetheight = 200, shift = [0.25, 0.7917]

use <../../lib/creasesheet.scad>
use <../../lib/periodic.scad>

sheetwidth = 150;
sheetheight = 150;
sheetthickness = 0.4;
creasethickness = 0.2;
creasewidth = 0.5;
holediameter = 2.5;    // 0 = no holes
mvsides = false;       // true = every groove on the outside of its fold: half of them on the glass side
verify = false;        // set by tools/verify_creases.py

cellsize = 44;         // repeat distance of the pattern (mm)
shift = [0.6528, 0.5694];   // where the pattern sits under the sheet (fractions of the cell)

// cell: begin (tools/rigidify.py 3.4.4.6+3.6.3.6 --cells 1x1 --want 40 --pick 2)
cell = [
  [1.000000000000, 0.000000000000], [0.462128895930, 1.341089760165],
  [[0.121106275431, -0.375598473675],
   [0.132429725533, -0.607901657059],
   [0.362262804906, -0.471878215921],
   [0.220856892499, -0.316562488836],
   [0.156482617612, -0.142371256561],
   [0.314528558727, 0.010281492494],
   [0.182212591945, 0.090565798766],
   [-0.046987706483, 0.195375772474],
   [-0.024948286777, 0.394901720728],
   [-0.269088231105, 0.543036572023],
   [-0.462640453426, 0.356089165373],
   [-0.485968791183, 0.144894461770],
   [-0.248457086588, 0.000781374753],
   [-0.107931414199, -0.206410576104],
   [-0.348670560678, -0.348888618038],
   [-0.207264648271, -0.504204345122],
   [-0.096607964097, -0.438713759488],
   [0.306870330095, 0.449230383732],
   [0.333889222479, 0.693836194407],
   [0.167926123580, 0.533536454282]],
  [[0, 1, 0, 0, 1], [0, 13, 0, 0, 1], [1, 16, 0, 0, -1], [1, 2, 0, 0, -1],
   [1, 10, 1, -1, -1], [2, 9, 1, -1, 1], [2, 3, 0, 0, -1], [2, 15, 1, 0, -1],
   [3, 14, 1, 0, 1], [0, 3, 0, 0, 1], [3, 5, 0, 0, 1], [0, 4, 0, 0, -1],
   [4, 5, 0, 0, -1], [5, 6, 0, 0, -1], [5, 12, 1, 0, -1], [6, 11, 1, 0, 1],
   [4, 6, 0, 0, 1], [6, 8, 0, 0, 1], [4, 7, 0, 0, -1], [7, 8, 0, 0, -1],
   [8, 9, 0, 0, -1], [8, 17, 0, 0, -1], [9, 19, 0, 0, 1], [9, 10, 0, 0, 1],
   [10, 11, 0, 0, 1], [10, 18, -1, 0, 1], [11, 17, -1, 0, -1], [11, 12, 0, 0, 1],
   [7, 12, 0, 0, -1], [12, 14, 0, 0, -1], [7, 13, 0, 0, 1], [13, 14, 0, 0, 1],
   [14, 15, 0, 0, 1], [15, 16, 0, 0, -1], [15, 19, 0, -1, -1], [16, 18, 0, -1, 1],
   [13, 16, 0, 0, -1], [17, 18, 0, 0, -1], [18, 19, 0, 0, 1], [17, 19, 0, 0, 1]]
];
// cell: end

size = [sheetwidth, sheetheight];
origin = cellsize * (shift[0] * cell[0] + shift[1] * cell[1]);
crease_sheet(size, periodic_creases(cell, cellsize, size, origin),
             periodic_points(cell, cellsize, size, origin, holediameter),
             sheetthickness, creasethickness, creasewidth, holediameter, mvsides, verify);
