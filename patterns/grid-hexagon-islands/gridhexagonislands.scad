// Grid hexagon islands: lone hexagon twists in a sea of triangle twists.
//
// A twist tessellation on a triangle grid, built from the twists of Sara
// Adams' "Origami Tessellation Basics" videos (happyfolding.com). Pleats are
// one grid spacing wide and run along the grid lines. Where three pleats cross
// they make a hexagon twist: its hexagon has sides of one grid unit, on the
// grid lines. Where three pleats meet they make a triangle twist, squashed so
// that its triangle's sides join grid points sqrt(3) apart, off the grid.
//
// The tiling behind it: 1 hexagon and 18 triangles per repeat,
// vertices 3.3.3.3.6 x6; 3.3.3.3.3.3 x5.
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
//   grid = 7, shift = [0.1685, 0.7805]            default
//   grid = 6, shift = [0.0685, 0.8305]            smaller twists
// Levels (tools/levels.py: their STL files and guides are here too):
//   grid = 10, sheetwidth = sheetheight = 80, shift = [0.3487, 0.4004]         test
//   grid = 14, sheetwidth = sheetheight = 200, shift = [0.4737, 0.6088]        easy
//   grid = 10, sheetwidth = sheetheight = 200, shift = [0.0571, 0.7754]        medium
//   grid = 7, sheetwidth = sheetheight = 200, shift = [0.6685, 0.2305]         hard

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
shift = [0.1685, 0.7805];   // where the pattern sits under the sheet (fractions of the cell)

// cell: begin (tools/gridtwist.py --chi 60,30 --pick 0 -- 3,0 1,4 0,0; mountains and valleys: tools/foldcell.py --arrange)
cell = [
  [7.500000000000, -9.526279441629], [16.500000000000, -0.866025403784],
  [[0.500000000000, -0.866025403784],
   [1.000000000000, 0.000000000000],
   [0.500000000000, 0.866025403784],
   [-0.500000000000, 0.866025403784],
   [-1.000000000000, 0.000000000000],
   [-0.500000000000, -0.866025403784],
   [2.500000000000, -0.866025403784],
   [4.000000000000, -1.732050807569],
   [4.000000000000, 0.000000000000],
   [3.500000000000, -2.598076211353],
   [3.500000000000, -4.330127018922],
   [5.000000000000, -3.464101615138],
   [4.500000000000, -4.330127018922],
   [6.000000000000, -5.196152422707],
   [6.000000000000, -3.464101615138],
   [6.500000000000, -2.598076211353],
   [6.500000000000, -4.330127018922],
   [8.000000000000, -3.464101615138],
   [9.500000000000, -4.330127018922],
   [11.000000000000, -5.196152422707],
   [11.000000000000, -3.464101615138],
   [11.500000000000, -2.598076211353],
   [11.500000000000, -4.330127018922],
   [13.000000000000, -3.464101615138],
   [12.500000000000, -4.330127018922],
   [14.000000000000, -5.196152422707],
   [14.000000000000, -3.464101615138],
   [10.000000000000, -5.196152422707],
   [10.000000000000, -6.928203230276],
   [11.500000000000, -6.062177826491],
   [11.000000000000, -6.928203230276],
   [12.500000000000, -7.794228634060],
   [12.500000000000, -6.062177826491],
   [13.000000000000, -5.196152422707],
   [13.000000000000, -6.928203230276],
   [14.500000000000, -6.062177826491],
   [14.000000000000, -6.928203230276],
   [15.500000000000, -7.794228634060],
   [15.500000000000, -6.062177826491],
   [17.000000000000, -3.464101615138],
   [17.000000000000, -5.196152422707],
   [18.500000000000, -4.330127018922],
   [18.000000000000, -5.196152422707],
   [19.500000000000, -6.062177826491],
   [19.500000000000, -4.330127018922],
   [12.000000000000, -8.660254037844],
   [12.000000000000, -10.392304845413],
   [13.500000000000, -9.526279441629],
   [13.000000000000, -10.392304845413],
   [14.500000000000, -11.258330249198],
   [14.500000000000, -9.526279441629],
   [15.000000000000, -8.660254037844],
   [15.000000000000, -10.392304845413],
   [16.500000000000, -9.526279441629],
   [18.000000000000, -10.392304845413],
   [19.500000000000, -11.258330249198],
   [19.500000000000, -9.526279441629],
   [20.000000000000, -8.660254037844],
   [20.000000000000, -10.392304845413],
   [21.500000000000, -9.526279441629]],
  [[0, 1, 0, 0, 1], [1, 2, 0, 0, 1], [2, 3, 0, 0, 1], [3, 4, 0, 0, -1],
   [4, 5, 0, 0, -1], [5, 0, 0, 0, -1], [6, 7, 0, 0, -1], [7, 8, 0, 0, 1],
   [8, 6, 0, 0, -1], [9, 10, 0, 0, -1], [10, 11, 0, 0, -1], [11, 9, 0, 0, 1],
   [12, 13, 0, 0, -1], [13, 14, 0, 0, -1], [14, 12, 0, 0, 1], [15, 16, 0, 0, 1],
   [16, 17, 0, 0, -1], [17, 15, 0, 0, -1], [18, 19, 0, 0, -1], [19, 20, 0, 0, -1],
   [20, 18, 0, 0, 1], [21, 22, 0, 0, 1], [22, 23, 0, 0, -1], [23, 21, 0, 0, -1],
   [24, 25, 0, 0, -1], [25, 26, 0, 0, 1], [26, 24, 0, 0, 1], [27, 28, 0, 0, -1],
   [28, 29, 0, 0, -1], [29, 27, 0, 0, 1], [30, 31, 0, 0, -1], [31, 32, 0, 0, -1],
   [32, 30, 0, 0, 1], [33, 34, 0, 0, 1], [34, 35, 0, 0, -1], [35, 33, 0, 0, 1],
   [36, 37, 0, 0, 1], [37, 38, 0, 0, -1], [38, 36, 0, 0, 1], [39, 40, 0, 0, 1],
   [40, 41, 0, 0, -1], [41, 39, 0, 0, 1], [42, 43, 0, 0, -1], [43, 44, 0, 0, 1],
   [44, 42, 0, 0, 1], [45, 46, 0, 0, -1], [46, 47, 0, 0, 1], [47, 45, 0, 0, 1],
   [48, 49, 0, 0, 1], [49, 50, 0, 0, -1], [50, 48, 0, 0, -1], [51, 52, 0, 0, 1],
   [52, 53, 0, 0, 1], [53, 51, 0, 0, -1], [54, 55, 0, 0, 1], [55, 56, 0, 0, 1],
   [56, 54, 0, 0, -1], [57, 58, 0, 0, -1], [58, 59, 0, 0, 1], [59, 57, 0, 0, 1],
   [0, 6, 0, 0, -1], [1, 8, 0, 0, 1], [1, 28, -1, 0, -1], [2, 27, -1, 0, 1],
   [2, 13, -1, 0, -1], [3, 12, -1, 0, 1], [3, 59, -1, -1, 1], [4, 58, -1, -1, -1],
   [4, 26, 0, -1, 1], [5, 25, 0, -1, -1], [5, 39, 0, -1, 1], [0, 41, 0, -1, -1],
   [6, 9, 0, 0, 1], [7, 11, 0, 0, -1], [7, 46, -1, 0, -1], [8, 45, -1, 0, 1],
   [9, 44, 0, -1, 1], [10, 43, 0, -1, -1], [10, 12, 0, 0, 1], [11, 14, 0, 0, -1],
   [13, 16, 0, 0, 1], [14, 15, 0, 0, -1], [16, 18, 0, 0, 1], [17, 20, 0, 0, -1],
   [17, 49, -1, 0, 1], [15, 48, -1, 0, -1], [18, 27, 0, 0, 1], [19, 29, 0, 0, -1],
   [19, 22, 0, 0, 1], [20, 21, 0, 0, -1], [22, 24, 0, 0, 1], [23, 26, 0, 0, -1],
   [23, 55, -1, 0, 1], [21, 54, -1, 0, -1], [24, 33, 0, 0, 1], [25, 35, 0, 0, -1],
   [28, 30, 0, 0, 1], [29, 32, 0, 0, -1], [30, 45, 0, 0, 1], [31, 47, 0, 0, -1],
   [31, 34, 0, 0, 1], [32, 33, 0, 0, -1], [34, 36, 0, 0, 1], [35, 38, 0, 0, -1],
   [36, 51, 0, 0, -1], [37, 53, 0, 0, 1], [37, 40, 0, 0, 1], [38, 39, 0, 0, -1],
   [40, 42, 0, 0, 1], [41, 44, 0, 0, -1], [42, 57, 0, 0, 1], [43, 59, 0, 0, -1],
   [46, 48, 0, 0, -1], [47, 50, 0, 0, 1], [49, 52, 0, 0, 1], [50, 51, 0, 0, -1],
   [52, 54, 0, 0, -1], [53, 56, 0, 0, 1], [55, 58, 0, 0, -1], [56, 57, 0, 0, 1]]
];
// cell: end

size = [sheetwidth, sheetheight];
origin = grid * (shift[0] * cell[0] + shift[1] * cell[1]);
crease_sheet(size, periodic_creases(cell, grid, size, origin),
             periodic_points(cell, grid, size, origin, holediameter),
             sheetthickness, creasethickness, creasewidth, holediameter, mvsides, verify);
