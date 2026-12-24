// Grid hexagon chains: chains of hexagon twists joined edge to edge.
//
// A twist tessellation on a triangle grid, built from the twists of Sara
// Adams' "Origami Tessellation Basics" videos (happyfolding.com). Pleats are
// one grid spacing wide and run along the grid lines. Where three pleats cross
// they make a hexagon twist: its hexagon has sides of one grid unit, on the
// grid lines. Where three pleats meet they make a triangle twist, squashed so
// that its triangle's sides join grid points sqrt(3) apart, off the grid.
//
// The tiling behind it: 2 hexagons and 4 triangles per repeat, vertices 3.6.3.6 x4; 3.3.6.6 x2.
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
//   grid = 7, shift = [0.5264, 0.4007]            default
//   grid = 6, shift = [0.7407, 0.3293]            smaller twists
//   sheetwidth = sheetheight = 200, shift = [0.0979, 0.4007]
// Levels (tools/levels.py: their STL files and guides are here too):
//   grid = 10, sheetwidth = sheetheight = 80, shift = [0.4321, 0.1087]           test
//   grid = 14, sheetwidth = sheetheight = 200, shift = [0.3487, 0.4004]          easy
//   grid = 10, sheetwidth = sheetheight = 200, shift = [0.9321, 0.8588]          medium
//   grid = 7, sheetwidth = sheetheight = 200, shift = [0.8488, 0.5254]           hard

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
shift = [0.5264, 0.4007];   // where the pattern sits under the sheet (fractions of the cell)

// cell: begin (tools/gridtwist.py --chi 60,30 --pick 0 -- 2,0 1,4 0,0 0,2; mountains and valleys: tools/foldcell.py --arrange)
cell = [
  [3.500000000000, -4.330127018922], [11.000000000000, 0.000000000000],
  [[0.500000000000, -0.866025403784],
   [1.000000000000, 0.000000000000],
   [0.500000000000, 0.866025403784],
   [-0.500000000000, 0.866025403784],
   [-1.000000000000, 0.000000000000],
   [-0.500000000000, -0.866025403784],
   [8.500000000000, -4.330127018922],
   [9.000000000000, -3.464101615138],
   [8.500000000000, -2.598076211353],
   [7.500000000000, -2.598076211353],
   [7.000000000000, -3.464101615138],
   [7.500000000000, -4.330127018922],
   [1.500000000000, -0.866025403784],
   [3.000000000000, -1.732050807569],
   [3.000000000000, 0.000000000000],
   [5.000000000000, -1.732050807569],
   [5.000000000000, -3.464101615138],
   [6.500000000000, -2.598076211353],
   [9.500000000000, -4.330127018922],
   [11.000000000000, -5.196152422707],
   [11.000000000000, -3.464101615138],
   [11.500000000000, -2.598076211353],
   [11.500000000000, -4.330127018922],
   [13.000000000000, -3.464101615138]],
  [[0, 1, 0, 0, 1], [1, 2, 0, 0, 1], [2, 3, 0, 0, 1], [3, 4, 0, 0, -1],
   [4, 5, 0, 0, -1], [5, 0, 0, 0, -1], [6, 7, 0, 0, 1], [7, 8, 0, 0, 1],
   [8, 9, 0, 0, 1], [9, 10, 0, 0, -1], [10, 11, 0, 0, -1], [11, 6, 0, 0, -1],
   [12, 13, 0, 0, -1], [13, 14, 0, 0, 1], [14, 12, 0, 0, -1], [15, 16, 0, 0, -1],
   [16, 17, 0, 0, 1], [17, 15, 0, 0, 1], [18, 19, 0, 0, -1], [19, 20, 0, 0, 1],
   [20, 18, 0, 0, -1], [21, 22, 0, 0, -1], [22, 23, 0, 0, 1], [23, 21, 0, 0, 1],
   [0, 12, 0, 0, -1], [1, 14, 0, 0, 1], [1, 16, -1, 0, -1], [2, 15, -1, 0, 1],
   [2, 13, -1, 0, -1], [3, 12, -1, 0, 1], [3, 23, -1, -1, 1], [4, 22, -1, -1, -1],
   [4, 8, 0, -1, 1], [5, 7, 0, -1, -1], [5, 21, 0, -1, 1], [0, 23, 0, -1, -1],
   [6, 18, 0, 0, -1], [7, 20, 0, 0, 1], [8, 19, -1, 0, -1], [9, 18, -1, 0, 1],
   [9, 17, 0, 0, 1], [10, 16, 0, 0, -1], [10, 14, 1, 0, 1], [11, 13, 1, 0, -1],
   [11, 15, 1, 0, 1], [6, 17, 1, 0, -1], [19, 22, 0, 0, -1], [20, 21, 0, 0, 1]]
];
// cell: end

size = [sheetwidth, sheetheight];
origin = grid * (shift[0] * cell[0] + shift[1] * cell[1]);
crease_sheet(size, periodic_creases(cell, grid, size, origin),
             periodic_points(cell, grid, size, origin, holediameter),
             sheetthickness, creasethickness, creasewidth, holediameter, mvsides, verify);
