// Rigid triangle and hexagon twists: the twist tessellation of the
// trihexagonal tiling (3.6.3.6, a triangle on every side of every hexagon),
// reshaped so that the whole sheet folds rigidly, from flat to flat, in one
// smooth motion, with every panel staying flat.
//
// Every hexagon and every triangle is a twist: it turns and shrinks in place,
// with a pleat along each side and a small four-sided panel at each corner of the
// tiling. With the regular shapes (hex-twist-tessellation) no choice of
// mountains and valleys folds rigidly: a triangle has three corners, and
// three alike corners can't bring the fold rates back to where they started.
// Here every crease vertex has been moved, by a few degrees, until (see
// tools/rigidify.py and the README):
//   1. at every vertex the opposite angles add up to 180 degrees (it folds flat);
//   2. three creases of every vertex are of one kind and the fourth of the other,
//      and every crease has the same kind at both of its ends;
//   3. going round every panel, the fold-rate factors of its corners multiply to 1.
// The fold rates of all creases stay within a factor of 1.9 of each other and
// no angle is under 30 degrees, so the printed sheet folds evenly
// (tools/foldsim.py: panels flat). tools/rigid.py checks point 3 on the whole
// sheet, independently of the program that moved the vertices.
//
// The cell below is data computed by tools/rigidify.py: moving one vertex by
// hand breaks the rigid folding. cellsize scales it; shift moves the sheet over
// it (tools/rigidify.py --shift picks one that keeps the sheet's edges clear of
// the crease vertices, for a given cellsize and sheet size).
//
// Variations (all checked with tools/check_all.py and tools/rigid.py):
//   cellsize = 42, shift = [0.2222, 0.3611]           default
//   cellsize = 40, shift = [0.4583, 0.25]             smaller twists
//   cellsize = 56, shift = [0.9028, 0.3472]           bigger twists
//   sheetwidth = sheetheight = 200, shift = [0.875, 0.625]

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

cellsize = 42;         // repeat distance of the pattern (mm)
shift = [0.2222, 0.3611];   // where the pattern sits under the sheet (fractions of the cell)

// cell: begin (tools/rigidify.py 3.6.3.6 --cells 1x1 --want 40 --pick 0)
cell = [
  [1.000000000000, 0.000000000000], [0.539264543339, 0.937348896000],
  [[-0.053241088761, -0.109069385679],
   [-0.056811727385, -0.394147964261],
   [0.153124997267, -0.420791139084],
   [0.281020991428, -0.359921559093],
   [0.289028225777, -0.068613228558],
   [0.089495033648, -0.039580173092],
   [0.096544581651, 0.237158606420],
   [0.328101751780, 0.346155129011],
   [0.102258928776, 0.377832620959],
   [-0.334848044748, 0.227376262181],
   [-0.559877783433, 0.116696325469],
   [-0.334795866000, 0.086904505727]],
  [[0, 1, 0, 0, 1], [0, 9, 0, 0, 1], [1, 11, 0, 0, -1], [1, 2, 0, 0, -1],
   [1, 8, 0, -1, -1], [2, 7, 0, -1, 1], [2, 3, 0, 0, -1], [2, 10, 1, -1, -1],
   [3, 9, 1, -1, 1], [3, 4, 0, 0, -1], [3, 6, 1, -1, -1], [4, 8, 1, -1, 1],
   [4, 5, 0, 0, 1], [4, 11, 1, 0, 1], [5, 10, 1, 0, -1], [0, 5, 0, 0, 1],
   [5, 7, 0, 0, 1], [0, 6, 0, 0, -1], [6, 7, 0, 0, -1], [7, 8, 0, 0, 1],
   [6, 8, 0, 0, 1], [9, 10, 0, 0, 1], [10, 11, 0, 0, -1], [9, 11, 0, 0, -1]]
];
// cell: end

size = [sheetwidth, sheetheight];
origin = cellsize * (shift[0] * cell[0] + shift[1] * cell[1]);
crease_sheet(size, periodic_creases(cell, cellsize, size, origin),
             periodic_points(cell, cellsize, size, origin, holediameter),
             sheetthickness, creasethickness, creasewidth, holediameter, mvsides, verify);
