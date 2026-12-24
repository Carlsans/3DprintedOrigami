// Grid hexagon weave: hexagon twists woven with pairs of triangle twists.
//
// A twist tessellation on a triangle grid, built from the twists of Sara
// Adams' "Origami Tessellation Basics" videos (happyfolding.com). Pleats are
// one grid spacing wide and run along the grid lines. Where three pleats cross
// they make a hexagon twist: its hexagon has sides of one grid unit, on the
// grid lines. Where three pleats meet they make a triangle twist, squashed so
// that its triangle's sides join grid points sqrt(3) apart, off the grid.
//
// The tiling behind it: 2 hexagons and 6 triangles per repeat, vertices 3.3.6.6 x4; 3.3.3.3.6 x2; 3.6.3.6 x1.
// Every hexagon of the tiling is a hexagon twist, every triangle a triangle
// twist, every edge a pleat (1, 2, 3, 4, 5 grid units long between the twists).
// tools/gridtwist.py computed the cell below: the twists' corners in grid
// units and the creases with their mountains and valleys. tools/check_all.py
// checks that every vertex folds flat, the whole sheet folds flat, and the
// layers stack. The mountains and valleys are an arrangement found by folding
// one repeat (tools/foldcell.py): with it the whole fold is proved.
//
// grid scales the pattern (the grid unit, mm: the pleats are 0.87 grid wide).
// shift moves the sheet over it: tools/gridtwist.py --shift picks one that
// keeps the sheet's edges and corners clear of the crease vertices.
//
// Variations (all checked with tools/check_all.py):
//   grid = 7, shift = [0.7407, 0.6864]            default
//   grid = 6, shift = [0.955, 0.1864]            smaller twists
//   sheetwidth = sheetheight = 200, shift = [0.1693, 0.9007]
// Levels (tools/levels.py: their STL files and guides are here too):
//   grid = 10, sheetwidth = sheetheight = 80, shift = [0.7654, 0.2338]           test
//   grid = 14, sheetwidth = sheetheight = 200, shift = [0.1404, 0.4837]          easy
//   grid = 10, sheetwidth = sheetheight = 200, shift = [0.0154, 0.6088]          medium
//   grid = 7, sheetwidth = sheetheight = 200, shift = [0.0988, 0.5254]           hard

use <../../lib/creasesheet.scad>
use <../../lib/periodic.scad>

sheetwidth = 150;
sheetheight = 150;
sheetthickness = 0.4;
creasethickness = 0.2;
creasewidth = 0.5;
holediameter = 2;      // 0 = no holes
mvsides = false;       // true = every groove on the outside of its fold: half of them on the glass side
verify = false;        // set by tools/verify_creases.py

grid = 7;             // grid unit (mm)
shift = [0.7407, 0.6864];   // where the pattern sits under the sheet (fractions of the cell)

// cell: begin (tools/gridtwist.py --chi 120,150 --pick 0 -- 3,0 1,3 0,0 0,2; mountains and valleys: tools/foldcell.py --arrange)
cell = [
  [9.500000000000, -4.330127018922], [9.000000000000, 5.196152422707],
  [[1.000000000000, 0.000000000000],
   [0.500000000000, 0.866025403784],
   [-0.500000000000, 0.866025403784],
   [-1.000000000000, 0.000000000000],
   [-0.500000000000, -0.866025403784],
   [0.500000000000, -0.866025403784],
   [14.000000000000, 0.000000000000],
   [13.500000000000, 0.866025403784],
   [12.500000000000, 0.866025403784],
   [12.000000000000, 0.000000000000],
   [12.500000000000, -0.866025403784],
   [13.500000000000, -0.866025403784],
   [3.000000000000, 0.000000000000],
   [3.000000000000, 1.732050807569],
   [1.500000000000, 0.866025403784],
   [4.500000000000, -2.598076211353],
   [6.000000000000, -1.732050807569],
   [4.500000000000, -0.866025403784],
   [7.000000000000, -1.732050807569],
   [7.000000000000, 0.000000000000],
   [5.500000000000, -0.866025403784],
   [6.000000000000, 0.000000000000],
   [7.500000000000, 0.866025403784],
   [6.000000000000, 1.732050807569],
   [8.500000000000, 0.866025403784],
   [8.500000000000, 2.598076211353],
   [7.000000000000, 1.732050807569],
   [10.000000000000, -1.732050807569],
   [11.500000000000, -0.866025403784],
   [10.000000000000, 0.000000000000]],
  [[0, 1, 0, 0, 1], [1, 2, 0, 0, 1], [2, 3, 0, 0, 1], [3, 4, 0, 0, -1],
   [4, 5, 0, 0, -1], [5, 0, 0, 0, -1], [6, 7, 0, 0, 1], [7, 8, 0, 0, 1],
   [8, 9, 0, 0, 1], [9, 10, 0, 0, -1], [10, 11, 0, 0, -1], [11, 6, 0, 0, -1],
   [12, 13, 0, 0, -1], [13, 14, 0, 0, 1], [14, 12, 0, 0, -1], [15, 16, 0, 0, -1],
   [16, 17, 0, 0, -1], [17, 15, 0, 0, 1], [18, 19, 0, 0, -1], [19, 20, 0, 0, 1],
   [20, 18, 0, 0, 1], [21, 22, 0, 0, -1], [22, 23, 0, 0, 1], [23, 21, 0, 0, 1],
   [24, 25, 0, 0, -1], [25, 26, 0, 0, 1], [26, 24, 0, 0, -1], [27, 28, 0, 0, -1],
   [28, 29, 0, 0, 1], [29, 27, 0, 0, 1], [0, 12, 0, 0, 1], [1, 14, 0, 0, -1],
   [1, 28, -1, 0, 1], [2, 27, -1, 0, -1], [2, 19, -1, 0, 1], [3, 18, -1, 0, -1],
   [3, 7, -1, -1, -1], [4, 6, -1, -1, 1], [4, 26, 0, -1, -1], [5, 25, 0, -1, 1],
   [5, 9, 0, -1, -1], [0, 8, 0, -1, 1], [7, 16, 0, 1, 1], [8, 15, 0, 1, -1],
   [9, 29, 0, 0, -1], [10, 28, 0, 0, 1], [10, 14, 1, 0, -1], [11, 13, 1, 0, 1],
   [11, 21, 1, 0, -1], [6, 23, 1, 0, 1], [12, 15, 0, 0, -1], [13, 17, 0, 0, 1],
   [16, 18, 0, 0, -1], [17, 20, 0, 0, 1], [19, 22, 0, 0, 1], [20, 21, 0, 0, -1],
   [22, 24, 0, 0, 1], [23, 26, 0, 0, -1], [24, 27, 0, 0, -1], [25, 29, 0, 0, 1]]
];
// cell: end

size = [sheetwidth, sheetheight];
origin = grid * (shift[0] * cell[0] + shift[1] * cell[1]);
crease_sheet(size, periodic_creases(cell, grid, size, origin),
             periodic_points(cell, grid, size, origin, holediameter),
             sheetthickness, creasethickness, creasewidth, holediameter, mvsides, verify);
