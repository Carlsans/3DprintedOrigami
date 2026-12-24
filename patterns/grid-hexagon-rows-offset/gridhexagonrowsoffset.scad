// Grid offset hexagon rows: spaced hexagon rows, every other one shifted.
//
// A twist tessellation on a triangle grid, built from the twists of Sara
// Adams' "Origami Tessellation Basics" videos (happyfolding.com). Pleats are
// one grid spacing wide and run along the grid lines. Where three pleats cross
// they make a hexagon twist: its hexagon has sides of one grid unit, on the
// grid lines. Where three pleats meet they make a triangle twist, squashed so
// that its triangle's sides join grid points sqrt(3) apart, off the grid.
//
// The tiling behind it: 1 hexagon and 10 triangles per repeat, vertices 3.3.3.3.6 x4; 3.3.3.3.3.3 x2; 3.6.3.6 x1.
// Every hexagon of the tiling is a hexagon twist, every triangle a triangle
// twist, every edge a pleat (1, 2, 3, 4 grid units long between the twists).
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
//   grid = 7, shift = [0.5979, 0.0436]            default
//   grid = 6, shift = [0.0979, 0.7579]            smaller twists
//   sheetwidth = sheetheight = 200, shift = [0.455, 0.2579]
// Levels (tools/levels.py: their STL files and guides are here too):
//   grid = 10, sheetwidth = sheetheight = 80, shift = [0.7654, 0.2338]           test
//   grid = 14, sheetwidth = sheetheight = 200, shift = [0.2238, 0.7754]          easy
//   grid = 10, sheetwidth = sheetheight = 200, shift = [0.1404, 0.0671]          medium
//   grid = 7, sheetwidth = sheetheight = 200, shift = [0.3487, 0.9004]           hard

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
shift = [0.5979, 0.0436];   // where the pattern sits under the sheet (fractions of the cell)

// cell: begin (tools/gridtwist.py --chi 120,150 --pick 0 -- 2,0 1,4 0,0; mountains and valleys: tools/foldcell.py --arrange)
cell = [
  [7.000000000000, -1.732050807569], [12.000000000000, 8.660254037844],
  [[1.000000000000, 0.000000000000],
   [0.500000000000, 0.866025403784],
   [-0.500000000000, 0.866025403784],
   [-1.000000000000, 0.000000000000],
   [-0.500000000000, -0.866025403784],
   [0.500000000000, -0.866025403784],
   [5.000000000000, 0.000000000000],
   [5.000000000000, 1.732050807569],
   [3.500000000000, 0.866025403784],
   [7.500000000000, 0.866025403784],
   [9.000000000000, 1.732050807569],
   [7.500000000000, 2.598076211353],
   [10.000000000000, 1.732050807569],
   [10.000000000000, 3.464101615138],
   [8.500000000000, 2.598076211353],
   [9.000000000000, 3.464101615138],
   [10.500000000000, 4.330127018922],
   [9.000000000000, 5.196152422707],
   [11.500000000000, 4.330127018922],
   [11.500000000000, 6.062177826491],
   [10.000000000000, 5.196152422707],
   [11.000000000000, 0.000000000000],
   [12.500000000000, 0.866025403784],
   [11.000000000000, 1.732050807569],
   [13.500000000000, 0.866025403784],
   [13.500000000000, 2.598076211353],
   [12.000000000000, 1.732050807569],
   [12.500000000000, 2.598076211353],
   [14.000000000000, 3.464101615138],
   [12.500000000000, 4.330127018922],
   [15.000000000000, 3.464101615138],
   [15.000000000000, 5.196152422707],
   [13.500000000000, 4.330127018922],
   [14.000000000000, 5.196152422707],
   [15.500000000000, 6.062177826491],
   [14.000000000000, 6.928203230276]],
  [[0, 1, 0, 0, 1], [1, 2, 0, 0, 1], [2, 3, 0, 0, 1], [3, 4, 0, 0, -1],
   [4, 5, 0, 0, -1], [5, 0, 0, 0, -1], [6, 7, 0, 0, -1], [7, 8, 0, 0, -1],
   [8, 6, 0, 0, -1], [9, 10, 0, 0, -1], [10, 11, 0, 0, -1], [11, 9, 0, 0, 1],
   [12, 13, 0, 0, 1], [13, 14, 0, 0, -1], [14, 12, 0, 0, 1], [15, 16, 0, 0, 1],
   [16, 17, 0, 0, -1], [17, 15, 0, 0, -1], [18, 19, 0, 0, -1], [19, 20, 0, 0, 1],
   [20, 18, 0, 0, 1], [21, 22, 0, 0, 1], [22, 23, 0, 0, 1], [23, 21, 0, 0, -1],
   [24, 25, 0, 0, -1], [25, 26, 0, 0, 1], [26, 24, 0, 0, -1], [27, 28, 0, 0, -1],
   [28, 29, 0, 0, 1], [29, 27, 0, 0, 1], [30, 31, 0, 0, 1], [31, 32, 0, 0, -1],
   [32, 30, 0, 0, -1], [33, 34, 0, 0, 1], [34, 35, 0, 0, 1], [35, 33, 0, 0, 1],
   [0, 6, 0, 0, 1], [1, 8, 0, 0, -1], [1, 10, -1, 0, 1], [2, 9, -1, 0, -1],
   [2, 7, -1, 0, 1], [3, 6, -1, 0, -1], [3, 35, -1, -1, -1], [4, 34, -1, -1, 1],
   [4, 20, 0, -1, -1], [5, 19, 0, -1, 1], [5, 33, 0, -1, -1], [0, 35, 0, -1, 1],
   [7, 22, -1, 0, -1], [8, 21, -1, 0, 1], [10, 12, 0, 0, -1], [11, 14, 0, 0, 1],
   [11, 25, -1, 0, 1], [9, 24, -1, 0, -1], [12, 21, 0, 0, 1], [13, 23, 0, 0, -1],
   [13, 16, 0, 0, -1], [14, 15, 0, 0, 1], [16, 18, 0, 0, -1], [17, 20, 0, 0, 1],
   [17, 31, -1, 0, -1], [15, 30, -1, 0, 1], [18, 27, 0, 0, -1], [19, 29, 0, 0, 1],
   [22, 24, 0, 0, 1], [23, 26, 0, 0, -1], [25, 28, 0, 0, 1], [26, 27, 0, 0, -1],
   [28, 30, 0, 0, 1], [29, 32, 0, 0, -1], [31, 34, 0, 0, -1], [32, 33, 0, 0, 1]]
];
// cell: end

size = [sheetwidth, sheetheight];
origin = grid * (shift[0] * cell[0] + shift[1] * cell[1]);
crease_sheet(size, periodic_creases(cell, grid, size, origin),
             periodic_points(cell, grid, size, origin, holediameter),
             sheetthickness, creasethickness, creasewidth, holediameter, mvsides, verify);
