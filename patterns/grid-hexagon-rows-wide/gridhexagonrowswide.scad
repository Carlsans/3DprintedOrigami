// Grid wide hexagon rows: rows of hexagon twists far apart, with many triangle twists between.
//
// A twist tessellation on a triangle grid, built from the twists of Sara
// Adams' "Origami Tessellation Basics" videos (happyfolding.com). Pleats are
// one grid spacing wide and run along the grid lines. Where three pleats cross
// they make a hexagon twist: its hexagon has sides of one grid unit, on the
// grid lines. Where three pleats meet they make a triangle twist, squashed so
// that its triangle's sides join grid points sqrt(3) apart, off the grid.
//
// The tiling behind it: 1 hexagon and 18 triangles per repeat,
// vertices 3.3.3.3.6 x4; 3.3.3.3.3.3 x6; 3.6.3.6 x1.
// Every hexagon of the tiling is a hexagon twist, every triangle a triangle
// twist, every edge a pleat (1, 2, 3 grid units long between the twists).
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
//   grid = 7, shift = [0.3185, 0.1805]            default
//   grid = 6, shift = [0.2685, 0.9305]            smaller twists
// Levels (tools/levels.py: their STL files and guides are here too):
//   grid = 10, sheetwidth = sheetheight = 80, shift = [0.8071, 0.1087]         test
//   grid = 14, sheetwidth = sheetheight = 200, shift = [0.0571, 0.0254]        easy
//   grid = 10, sheetwidth = sheetheight = 200, shift = [0.8071, 0.3171]        medium
//   grid = 7, sheetwidth = sheetheight = 200, shift = [0.9185, 0.9305]         hard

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
shift = [0.3185, 0.1805];   // where the pattern sits under the sheet (fractions of the cell)

// cell: begin (tools/gridtwist.py --chi 60,30 --pick 0 -- 2,0 0,6 0,0; mountains and valleys: tools/foldcell.py --arrange)
cell = [
  [4.000000000000, -5.196152422707], [19.000000000000, 1.732050807569],
  [[0.500000000000, -0.866025403784],
   [1.000000000000, 0.000000000000],
   [0.500000000000, 0.866025403784],
   [-0.500000000000, 0.866025403784],
   [-1.000000000000, 0.000000000000],
   [-0.500000000000, -0.866025403784],
   [1.500000000000, -0.866025403784],
   [3.000000000000, -1.732050807569],
   [3.000000000000, 0.000000000000],
   [3.500000000000, 0.866025403784],
   [3.500000000000, -0.866025403784],
   [5.000000000000, 0.000000000000],
   [5.500000000000, -0.866025403784],
   [7.000000000000, -1.732050807569],
   [7.000000000000, 0.000000000000],
   [7.500000000000, 0.866025403784],
   [7.500000000000, -0.866025403784],
   [9.000000000000, 0.000000000000],
   [8.500000000000, -0.866025403784],
   [10.000000000000, -1.732050807569],
   [10.000000000000, 0.000000000000],
   [10.500000000000, 0.866025403784],
   [10.500000000000, -0.866025403784],
   [12.000000000000, 0.000000000000],
   [12.500000000000, -0.866025403784],
   [14.000000000000, -1.732050807569],
   [14.000000000000, 0.000000000000],
   [14.500000000000, 0.866025403784],
   [14.500000000000, -0.866025403784],
   [16.000000000000, 0.000000000000],
   [15.500000000000, -0.866025403784],
   [17.000000000000, -1.732050807569],
   [17.000000000000, 0.000000000000],
   [6.000000000000, -1.732050807569],
   [6.000000000000, -3.464101615138],
   [7.500000000000, -2.598076211353],
   [7.000000000000, -3.464101615138],
   [8.500000000000, -4.330127018922],
   [8.500000000000, -2.598076211353],
   [9.000000000000, -1.732050807569],
   [9.000000000000, -3.464101615138],
   [10.500000000000, -2.598076211353],
   [11.000000000000, -3.464101615138],
   [12.500000000000, -4.330127018922],
   [12.500000000000, -2.598076211353],
   [13.000000000000, -1.732050807569],
   [13.000000000000, -3.464101615138],
   [14.500000000000, -2.598076211353],
   [14.000000000000, -3.464101615138],
   [15.500000000000, -4.330127018922],
   [15.500000000000, -2.598076211353],
   [16.000000000000, -1.732050807569],
   [16.000000000000, -3.464101615138],
   [17.500000000000, -2.598076211353],
   [18.000000000000, -3.464101615138],
   [19.500000000000, -4.330127018922],
   [19.500000000000, -2.598076211353],
   [20.000000000000, -1.732050807569],
   [20.000000000000, -3.464101615138],
   [21.500000000000, -2.598076211353]],
  [[0, 1, 0, 0, 1], [1, 2, 0, 0, 1], [2, 3, 0, 0, 1], [3, 4, 0, 0, -1],
   [4, 5, 0, 0, -1], [5, 0, 0, 0, -1], [6, 7, 0, 0, -1], [7, 8, 0, 0, 1],
   [8, 6, 0, 0, -1], [9, 10, 0, 0, -1], [10, 11, 0, 0, -1], [11, 9, 0, 0, 1],
   [12, 13, 0, 0, -1], [13, 14, 0, 0, -1], [14, 12, 0, 0, 1], [15, 16, 0, 0, 1],
   [16, 17, 0, 0, -1], [17, 15, 0, 0, -1], [18, 19, 0, 0, -1], [19, 20, 0, 0, -1],
   [20, 18, 0, 0, 1], [21, 22, 0, 0, 1], [22, 23, 0, 0, -1], [23, 21, 0, 0, -1],
   [24, 25, 0, 0, -1], [25, 26, 0, 0, 1], [26, 24, 0, 0, 1], [27, 28, 0, 0, -1],
   [28, 29, 0, 0, 1], [29, 27, 0, 0, -1], [30, 31, 0, 0, 1], [31, 32, 0, 0, 1],
   [32, 30, 0, 0, -1], [33, 34, 0, 0, -1], [34, 35, 0, 0, -1], [35, 33, 0, 0, 1],
   [36, 37, 0, 0, -1], [37, 38, 0, 0, -1], [38, 36, 0, 0, 1], [39, 40, 0, 0, 1],
   [40, 41, 0, 0, -1], [41, 39, 0, 0, 1], [42, 43, 0, 0, 1], [43, 44, 0, 0, -1],
   [44, 42, 0, 0, 1], [45, 46, 0, 0, 1], [46, 47, 0, 0, -1], [47, 45, 0, 0, 1],
   [48, 49, 0, 0, 1], [49, 50, 0, 0, -1], [50, 48, 0, 0, 1], [51, 52, 0, 0, 1],
   [52, 53, 0, 0, 1], [53, 51, 0, 0, -1], [54, 55, 0, 0, 1], [55, 56, 0, 0, 1],
   [56, 54, 0, 0, -1], [57, 58, 0, 0, -1], [58, 59, 0, 0, 1], [59, 57, 0, 0, 1],
   [0, 6, 0, 0, -1], [1, 8, 0, 0, 1], [1, 34, -1, 0, -1], [2, 33, -1, 0, 1],
   [2, 7, -1, 0, -1], [3, 6, -1, 0, 1], [3, 59, -1, -1, 1], [4, 58, -1, -1, -1],
   [4, 32, 0, -1, 1], [5, 31, 0, -1, -1], [5, 57, 0, -1, 1], [0, 59, 0, -1, -1],
   [7, 10, 0, 0, -1], [8, 9, 0, 0, 1], [10, 12, 0, 0, 1], [11, 14, 0, 0, -1],
   [11, 37, -1, 0, -1], [9, 36, -1, 0, 1], [12, 33, 0, 0, 1], [13, 35, 0, 0, -1],
   [13, 16, 0, 0, 1], [14, 15, 0, 0, -1], [16, 18, 0, 0, 1], [17, 20, 0, 0, -1],
   [17, 43, -1, 0, 1], [15, 42, -1, 0, -1], [18, 39, 0, 0, 1], [19, 41, 0, 0, -1],
   [19, 22, 0, 0, 1], [20, 21, 0, 0, -1], [22, 24, 0, 0, 1], [23, 26, 0, 0, -1],
   [23, 49, -1, 0, 1], [21, 48, -1, 0, -1], [24, 45, 0, 0, 1], [25, 47, 0, 0, -1],
   [25, 28, 0, 0, -1], [26, 27, 0, 0, 1], [28, 30, 0, 0, -1], [29, 32, 0, 0, 1],
   [29, 55, -1, 0, 1], [27, 54, -1, 0, -1], [30, 51, 0, 0, -1], [31, 53, 0, 0, 1],
   [34, 36, 0, 0, 1], [35, 38, 0, 0, -1], [37, 40, 0, 0, 1], [38, 39, 0, 0, -1],
   [40, 42, 0, 0, 1], [41, 44, 0, 0, -1], [43, 46, 0, 0, 1], [44, 45, 0, 0, -1],
   [46, 48, 0, 0, 1], [47, 50, 0, 0, -1], [49, 52, 0, 0, 1], [50, 51, 0, 0, -1],
   [52, 54, 0, 0, -1], [53, 56, 0, 0, 1], [55, 58, 0, 0, -1], [56, 57, 0, 0, 1]]
];
// cell: end

size = [sheetwidth, sheetheight];
origin = grid * (shift[0] * cell[0] + shift[1] * cell[1]);
crease_sheet(size, periodic_creases(cell, grid, size, origin),
             periodic_points(cell, grid, size, origin, holediameter),
             sheetthickness, creasethickness, creasewidth, holediameter, mvsides, verify);
