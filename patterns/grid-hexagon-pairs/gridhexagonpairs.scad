// Grid hexagon pairs: hexagon twists two by two among triangle twists.
//
// A twist tessellation on a triangle grid, built from the twists of Sara
// Adams' "Origami Tessellation Basics" videos (happyfolding.com). Pleats are
// one grid spacing wide and run along the grid lines. Where three pleats cross
// they make a hexagon twist: its hexagon has sides of one grid unit, on the
// grid lines. Where three pleats meet they make a triangle twist, squashed so
// that its triangle's sides join grid points sqrt(3) apart, off the grid.
//
// The tiling behind it: 2 hexagons and 14 triangles per repeat,
// vertices 3.3.3.3.6 x8; 3.3.6.6 x2; 3.3.3.3.3.3 x1.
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
//   grid = 7, shift = [0.9185, 0.5305]            default
//   grid = 6, shift = [0.5685, 0.5305]            smaller twists
// Levels (tools/levels.py: their STL files and guides are here too):
//   grid = 10, sheetwidth = sheetheight = 80, shift = [0.1821, 0.8171]         test
//   grid = 14, sheetwidth = sheetheight = 200, shift = [0.4321, 0.8588]        easy
//   grid = 10, sheetwidth = sheetheight = 200, shift = [0.5988, 0.4837]        medium
//   grid = 7, sheetwidth = sheetheight = 200, shift = [0.2185, 0.6805]         hard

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
shift = [0.9185, 0.5305];   // where the pattern sits under the sheet (fractions of the cell)

// cell: begin (tools/gridtwist.py --chi 60,30 --pick 0 -- 13,0 2,1 0,0 5,0; mountains and valleys: tools/foldcell.py --arrange)
cell = [
  [31.500000000000, -37.239092362731], [8.000000000000, -5.196152422707],
  [[0.500000000000, -0.866025403784],
   [1.000000000000, 0.000000000000],
   [0.500000000000, 0.866025403784],
   [-0.500000000000, 0.866025403784],
   [-1.000000000000, 0.000000000000],
   [-0.500000000000, -0.866025403784],
   [13.000000000000, -15.588457268120],
   [13.500000000000, -14.722431864335],
   [13.000000000000, -13.856406460551],
   [12.000000000000, -13.856406460551],
   [11.500000000000, -14.722431864335],
   [12.000000000000, -15.588457268120],
   [2.500000000000, -0.866025403784],
   [4.000000000000, -1.732050807569],
   [4.000000000000, 0.000000000000],
   [4.000000000000, -3.464101615138],
   [4.000000000000, -5.196152422707],
   [5.500000000000, -4.330127018922],
   [9.000000000000, -8.660254037844],
   [9.000000000000, -10.392304845413],
   [10.500000000000, -9.526279441629],
   [10.000000000000, -10.392304845413],
   [11.500000000000, -11.258330249198],
   [11.500000000000, -9.526279441629],
   [15.000000000000, -15.588457268120],
   [16.500000000000, -16.454482671904],
   [16.500000000000, -14.722431864335],
   [16.500000000000, -18.186533479473],
   [16.500000000000, -19.918584287042],
   [18.000000000000, -19.052558883258],
   [21.500000000000, -23.382685902180],
   [21.500000000000, -25.114736709749],
   [23.000000000000, -24.248711305964],
   [22.500000000000, -25.114736709749],
   [24.000000000000, -25.980762113533],
   [24.000000000000, -24.248711305964],
   [23.000000000000, -25.980762113533],
   [23.000000000000, -27.712812921102],
   [24.500000000000, -26.846787517318],
   [25.000000000000, -27.712812921102],
   [26.500000000000, -28.578838324886],
   [26.500000000000, -26.846787517318],
   [25.500000000000, -28.578838324886],
   [25.500000000000, -30.310889132455],
   [27.000000000000, -29.444863728671],
   [27.500000000000, -30.310889132455],
   [29.000000000000, -31.176914536240],
   [29.000000000000, -29.444863728671],
   [28.000000000000, -31.176914536240],
   [28.000000000000, -32.908965343809],
   [29.500000000000, -32.042939940024],
   [29.000000000000, -32.908965343809],
   [30.500000000000, -33.774990747593],
   [30.500000000000, -32.042939940024]],
  [[0, 1, 0, 0, 1], [1, 2, 0, 0, 1], [2, 3, 0, 0, 1], [3, 4, 0, 0, -1],
   [4, 5, 0, 0, -1], [5, 0, 0, 0, -1], [6, 7, 0, 0, -1], [7, 8, 0, 0, 1],
   [8, 9, 0, 0, 1], [9, 10, 0, 0, 1], [10, 11, 0, 0, -1], [11, 6, 0, 0, -1],
   [12, 13, 0, 0, -1], [13, 14, 0, 0, 1], [14, 12, 0, 0, -1], [15, 16, 0, 0, -1],
   [16, 17, 0, 0, 1], [17, 15, 0, 0, 1], [18, 19, 0, 0, -1], [19, 20, 0, 0, 1],
   [20, 18, 0, 0, 1], [21, 22, 0, 0, -1], [22, 23, 0, 0, 1], [23, 21, 0, 0, -1],
   [24, 25, 0, 0, -1], [25, 26, 0, 0, 1], [26, 24, 0, 0, 1], [27, 28, 0, 0, -1],
   [28, 29, 0, 0, -1], [29, 27, 0, 0, 1], [30, 31, 0, 0, -1], [31, 32, 0, 0, -1],
   [32, 30, 0, 0, 1], [33, 34, 0, 0, -1], [34, 35, 0, 0, 1], [35, 33, 0, 0, 1],
   [36, 37, 0, 0, -1], [37, 38, 0, 0, -1], [38, 36, 0, 0, 1], [39, 40, 0, 0, -1],
   [40, 41, 0, 0, 1], [41, 39, 0, 0, 1], [42, 43, 0, 0, -1], [43, 44, 0, 0, 1],
   [44, 42, 0, 0, 1], [45, 46, 0, 0, -1], [46, 47, 0, 0, 1], [47, 45, 0, 0, -1],
   [48, 49, 0, 0, -1], [49, 50, 0, 0, 1], [50, 48, 0, 0, 1], [51, 52, 0, 0, -1],
   [52, 53, 0, 0, 1], [53, 51, 0, 0, -1], [0, 12, 0, 0, -1], [1, 14, 0, 0, 1],
   [1, 43, -1, 1, -1], [2, 42, -1, 1, 1], [2, 52, -1, 0, -1], [3, 51, -1, 0, 1],
   [3, 17, 0, -1, 1], [4, 16, 0, -1, -1], [4, 8, 0, -2, 1], [5, 7, 0, -2, -1],
   [5, 18, 0, -1, 1], [0, 20, 0, -1, -1], [6, 24, 0, 0, 1], [7, 26, 0, 0, -1],
   [8, 22, 0, 0, -1], [9, 21, 0, 0, 1], [9, 29, 0, -1, -1], [10, 28, 0, -1, 1],
   [10, 41, 0, -2, 1], [11, 40, 0, -2, -1], [11, 30, 0, -1, 1], [6, 32, 0, -1, -1],
   [12, 15, 0, 0, 1], [13, 17, 0, 0, -1], [13, 49, -1, 1, -1], [14, 48, -1, 1, 1],
   [15, 23, 0, -1, 1], [16, 22, 0, -1, -1], [18, 26, 0, -1, 1], [19, 25, 0, -1, -1],
   [19, 21, 0, 0, -1], [20, 23, 0, 0, 1], [24, 27, 0, 0, 1], [25, 29, 0, 0, -1],
   [27, 35, 0, -1, 1], [28, 34, 0, -1, -1], [30, 47, 0, -1, 1], [31, 46, 0, -1, -1],
   [31, 33, 0, 0, 1], [32, 35, 0, 0, -1], [33, 36, 0, 0, 1], [34, 38, 0, 0, -1],
   [36, 53, 0, -1, 1], [37, 52, 0, -1, -1], [37, 39, 0, 0, 1], [38, 41, 0, 0, -1],
   [39, 42, 0, 0, 1], [40, 44, 0, 0, -1], [43, 45, 0, 0, -1], [44, 47, 0, 0, 1],
   [45, 48, 0, 0, 1], [46, 50, 0, 0, -1], [49, 51, 0, 0, -1], [50, 53, 0, 0, 1]]
];
// cell: end

size = [sheetwidth, sheetheight];
origin = grid * (shift[0] * cell[0] + shift[1] * cell[1]);
crease_sheet(size, periodic_creases(cell, grid, size, origin),
             periodic_points(cell, grid, size, origin, holediameter),
             sheetthickness, creasethickness, creasewidth, holediameter, mvsides, verify);
