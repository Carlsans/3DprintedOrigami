// Grid hexagon stairs: hexagon twists climbing in steps.
//
// A twist tessellation on a triangle grid, built from the twists of Sara
// Adams' "Origami Tessellation Basics" videos (happyfolding.com). Pleats are
// one grid spacing wide and run along the grid lines. Where three pleats cross
// they make a hexagon twist: its hexagon has sides of one grid unit, on the
// grid lines. Where three pleats meet they make a triangle twist, squashed so
// that its triangle's sides join grid points sqrt(3) apart, off the grid.
//
// The tiling behind it: 1 hexagon and 4 triangles per repeat, vertices 3.3.6.6 x2; 3.3.3.3.6 x2.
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
//   grid = 7, shift = [0.5264, 0.7579]            default
//   grid = 6, shift = [0.8121, 0.0436]            smaller twists
//   sheetwidth = sheetheight = 200, shift = [0.5264, 0.7579]
// Levels (tools/levels.py: their STL files and guides are here too):
//   grid = 10, sheetwidth = sheetheight = 80, shift = [0.7654, 0.1087]           test
//   grid = 14, sheetwidth = sheetheight = 200, shift = [0.0988, 0.5671]          easy
//   grid = 10, sheetwidth = sheetheight = 200, shift = [0.5988, 0.3587]          medium
//   grid = 7, sheetwidth = sheetheight = 200, shift = [0.7654, 0.3171]           hard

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
shift = [0.5264, 0.7579];   // where the pattern sits under the sheet (fractions of the cell)

// cell: begin (tools/gridtwist.py --chi 60,30 --pick 0 -- 5,0 1,1 0,0; mountains and valleys: tools/foldcell.py --arrange)
cell = [
  [10.500000000000, -11.258330249198], [5.500000000000, -0.866025403784],
  [[0.500000000000, -0.866025403784],
   [1.000000000000, 0.000000000000],
   [0.500000000000, 0.866025403784],
   [-0.500000000000, 0.866025403784],
   [-1.000000000000, 0.000000000000],
   [-0.500000000000, -0.866025403784],
   [6.000000000000, -3.464101615138],
   [6.000000000000, -5.196152422707],
   [7.500000000000, -4.330127018922],
   [7.000000000000, -5.196152422707],
   [8.500000000000, -6.062177826491],
   [8.500000000000, -4.330127018922],
   [7.500000000000, -6.062177826491],
   [7.500000000000, -7.794228634060],
   [9.000000000000, -6.928203230276],
   [8.500000000000, -7.794228634060],
   [10.000000000000, -8.660254037844],
   [10.000000000000, -6.928203230276]],
  [[0, 1, 0, 0, 1], [1, 2, 0, 0, 1], [2, 3, 0, 0, 1], [3, 4, 0, 0, -1],
   [4, 5, 0, 0, -1], [5, 0, 0, 0, -1], [6, 7, 0, 0, 1], [7, 8, 0, 0, 1],
   [8, 6, 0, 0, 1], [9, 10, 0, 0, -1], [10, 11, 0, 0, 1], [11, 9, 0, 0, -1],
   [12, 13, 0, 0, -1], [13, 14, 0, 0, 1], [14, 12, 0, 0, 1], [15, 16, 0, 0, -1],
   [16, 17, 0, 0, -1], [17, 15, 0, 0, -1], [0, 4, 0, 1, -1], [1, 3, 0, 1, 1],
   [1, 13, -1, 1, -1], [2, 12, -1, 1, 1], [2, 16, -1, 0, -1], [3, 15, -1, 0, 1],
   [4, 11, 0, -2, 1], [5, 10, 0, -2, -1], [5, 6, 0, -1, 1], [0, 8, 0, -1, -1],
   [6, 17, 0, -1, -1], [7, 16, 0, -1, 1], [7, 9, 0, 0, -1], [8, 11, 0, 0, 1],
   [9, 12, 0, 0, 1], [10, 14, 0, 0, -1], [13, 15, 0, 0, -1], [14, 17, 0, 0, 1]]
];
// cell: end

size = [sheetwidth, sheetheight];
origin = grid * (shift[0] * cell[0] + shift[1] * cell[1]);
crease_sheet(size, periodic_creases(cell, grid, size, origin),
             periodic_points(cell, grid, size, origin, holediameter),
             sheetthickness, creasethickness, creasewidth, holediameter, mvsides, verify);
