// Grid triangle twists: triangle twists only, the happy folding way.
//
// A twist tessellation on a triangle grid, built from the twists of Sara
// Adams' "Origami Tessellation Basics" videos (happyfolding.com). Pleats are
// one grid spacing wide and run along the grid lines. Where three pleats cross
// they make a hexagon twist: its hexagon has sides of one grid unit, on the
// grid lines. Where three pleats meet they make a triangle twist, squashed so
// that its triangle's sides join grid points sqrt(3) apart, off the grid.
//
// The tiling behind it: 0 hexagons and 2 triangles per repeat, vertices 3.3.3.3.3.3 x1.
// Every hexagon of the tiling is a hexagon twist, every triangle a triangle
// twist, every edge a pleat (1 grid units long between the twists).
// tools/gridtwist.py computed the cell below: the twists' corners in grid
// units and the creases with their mountains and valleys. tools/check_all.py
// checks that every vertex folds flat, the whole sheet folds flat, and the
// layers stack.
//
// grid scales the pattern (the grid unit, mm: the pleats are 0.87 grid wide).
// shift moves the sheet over it: tools/gridtwist.py --shift picks one that
// keeps the sheet's edges and corners clear of the crease vertices.
//
// Variations (all checked with tools/check_all.py):
//   grid = 8, shift = [0.7407, 0.9007]            default
//   grid = 6, shift = [0.8121, 0.1864]            smaller twists
//   sheetwidth = sheetheight = 200, shift = [0.8121, 0.1864]
// Levels (tools/levels.py: their STL files and guides are here too):
//   grid = 10, sheetwidth = sheetheight = 80, shift = [0.1404, 0.3587]           test
//   grid = 14, sheetwidth = sheetheight = 200, shift = [0.0571, 0.7754]          easy
//   grid = 10, sheetwidth = sheetheight = 200, shift = [0.0988, 0.3587]          medium
//   grid = 7, sheetwidth = sheetheight = 200, shift = [0.0988, 0.0254]           hard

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

grid = 8;             // grid unit (mm)
shift = [0.7407, 0.9007];   // where the pattern sits under the sheet (fractions of the cell)

// cell: begin (tools/gridtwist.py --chi 120,30 --pick 0 --mv 0 -- 1,0 0,1)
cell = [
  [1.500000000000, -2.598076211353], [3.000000000000, 0.000000000000],
  [[-0.500000000000, 0.866025403784],
   [-0.500000000000, -0.866025403784],
   [1.000000000000, 0.000000000000],
   [0.500000000000, -0.866025403784],
   [2.000000000000, -1.732050807569],
   [2.000000000000, 0.000000000000]],
  [[0, 1, 0, 0, -1], [1, 2, 0, 0, -1], [2, 0, 0, 0, -1], [3, 4, 0, 0, 1],
   [4, 5, 0, 0, 1], [5, 3, 0, 0, 1], [0, 5, 0, -1, 1], [1, 4, 0, -1, -1],
   [1, 3, 0, 0, 1], [2, 5, 0, 0, -1], [2, 4, -1, 0, 1], [0, 3, -1, 0, -1]]
];
// cell: end

size = [sheetwidth, sheetheight];
origin = grid * (shift[0] * cell[0] + shift[1] * cell[1]);
crease_sheet(size, periodic_creases(cell, grid, size, origin),
             periodic_points(cell, grid, size, origin, holediameter),
             sheetthickness, creasethickness, creasewidth, holediameter, mvsides, verify);
