// Grid snub hexagonal twists: one hexagon twist among eight triangle twists.
//
// A twist tessellation on a triangle grid, built from the twists of Sara
// Adams' "Origami Tessellation Basics" videos (happyfolding.com). Pleats are
// one grid spacing wide and run along the grid lines. Where three pleats cross
// they make a hexagon twist: its hexagon has sides of one grid unit, on the
// grid lines. Where three pleats meet they make a triangle twist, squashed so
// that its triangle's sides join grid points sqrt(3) apart, off the grid.
//
// The tiling behind it: 1 hexagon and 8 triangles per repeat, vertices 3.3.3.3.6 x6.
// Every hexagon of the tiling is a hexagon twist, every triangle a triangle
// twist, every edge a pleat (1, 2 grid units long between the twists).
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
//   grid = 7, shift = [0.2407, 0.5436]            default
//   grid = 6, shift = [0.8121, 0.6864]            smaller twists
//   sheetwidth = sheetheight = 200, shift = [0.8121, 0.615]
// Levels (tools/levels.py: their STL files and guides are here too):
//   grid = 10, sheetwidth = sheetheight = 80, shift = [0.6821, 0.9421]           test
//   grid = 14, sheetwidth = sheetheight = 200, shift = [0.0571, 0.7338]          easy
//   grid = 10, sheetwidth = sheetheight = 200, shift = [0.5154, 0.8171]          medium
//   grid = 7, sheetwidth = sheetheight = 200, shift = [0.0571, 0.8588]           hard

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
shift = [0.2407, 0.5436];   // where the pattern sits under the sheet (fractions of the cell)

// cell: begin (tools/gridtwist.py --chi 60,30 --pick 0 -- 7,0 2,1 0,0; mountains and valleys: tools/foldcell.py --arrange)
cell = [
  [15.000000000000, -17.320508075689], [7.500000000000, -4.330127018922],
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
   [8.000000000000, -6.928203230276],
   [8.000000000000, -8.660254037844],
   [9.500000000000, -7.794228634060],
   [9.000000000000, -8.660254037844],
   [10.500000000000, -9.526279441629],
   [10.500000000000, -7.794228634060],
   [9.500000000000, -9.526279441629],
   [9.500000000000, -11.258330249198],
   [11.000000000000, -10.392304845413],
   [11.500000000000, -11.258330249198],
   [13.000000000000, -12.124355652982],
   [13.000000000000, -10.392304845413],
   [12.000000000000, -12.124355652982],
   [12.000000000000, -13.856406460551],
   [13.500000000000, -12.990381056767],
   [13.000000000000, -13.856406460551],
   [14.500000000000, -14.722431864335],
   [14.500000000000, -12.990381056767]],
  [[0, 1, 0, 0, 1], [1, 2, 0, 0, 1], [2, 3, 0, 0, 1], [3, 4, 0, 0, -1],
   [4, 5, 0, 0, -1], [5, 0, 0, 0, -1], [6, 7, 0, 0, -1], [7, 8, 0, 0, 1],
   [8, 6, 0, 0, -1], [9, 10, 0, 0, -1], [10, 11, 0, 0, 1], [11, 9, 0, 0, 1],
   [12, 13, 0, 0, -1], [13, 14, 0, 0, 1], [14, 12, 0, 0, 1], [15, 16, 0, 0, 1],
   [16, 17, 0, 0, 1], [17, 15, 0, 0, -1], [18, 19, 0, 0, -1], [19, 20, 0, 0, 1],
   [20, 18, 0, 0, -1], [21, 22, 0, 0, 1], [22, 23, 0, 0, 1], [23, 21, 0, 0, -1],
   [24, 25, 0, 0, -1], [25, 26, 0, 0, 1], [26, 24, 0, 0, -1], [27, 28, 0, 0, -1],
   [28, 29, 0, 0, 1], [29, 27, 0, 0, -1], [0, 6, 0, 0, -1], [1, 8, 0, 0, 1],
   [1, 19, -1, 1, -1], [2, 18, -1, 1, 1], [2, 28, -1, 0, -1], [3, 27, -1, 0, 1],
   [3, 11, 0, -1, 1], [4, 10, 0, -1, -1], [4, 23, 0, -2, 1], [5, 22, 0, -2, -1],
   [5, 12, 0, -1, 1], [0, 14, 0, -1, -1], [6, 9, 0, 0, 1], [7, 11, 0, 0, -1],
   [7, 25, -1, 1, -1], [8, 24, -1, 1, 1], [9, 17, 0, -1, 1], [10, 16, 0, -1, -1],
   [12, 29, 0, -1, 1], [13, 28, 0, -1, -1], [13, 15, 0, 0, -1], [14, 17, 0, 0, 1],
   [15, 18, 0, 0, -1], [16, 20, 0, 0, 1], [19, 21, 0, 0, -1], [20, 23, 0, 0, 1],
   [21, 24, 0, 0, -1], [22, 26, 0, 0, 1], [25, 27, 0, 0, -1], [26, 29, 0, 0, 1]]
];
// cell: end

size = [sheetwidth, sheetheight];
origin = grid * (shift[0] * cell[0] + shift[1] * cell[1]);
crease_sheet(size, periodic_creases(cell, grid, size, origin),
             periodic_points(cell, grid, size, origin, holediameter),
             sheetthickness, creasethickness, creasewidth, holediameter, mvsides, verify);
