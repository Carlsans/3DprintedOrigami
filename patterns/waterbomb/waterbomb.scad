// Waterbomb tessellation: horizontal lines plus two families of 45 degree
// diagonals, meeting at degree-6 vertices (a waterbomb base at each one).
// Rows of waterbomb bases alternate with rows shifted by half a base. In 3D
// the sheet puffs up into a bumpy surface and curls into a tube: the "magic
// ball" is this pattern.
//
// Variations (all checked with tools/check_all.py):
//   cells = 8   default
//   cells = 6   bigger bases
use <../../lib/creasesheet.scad>

sheetwidth = 150;
sheetthickness = 0.4;
creasethickness = 0.2;
creasewidth = 0.5;
holediameter = 2.5;    // 0 = no holes
mvsides = false;       // true = every groove on the outside of its fold: half of them on the glass side
verify = false;        // set by tools/verify_creases.py

cells = 8;                    // waterbomb bases across the sheet
hmv = 1;                      // horizontal lines (1 = mountain, -1 = valley)
dmv = -1;                     // diagonals
u = sheetwidth / cells / 2;   // half a base: row height and diagonal spacing
n = ceil(sheetwidth / u);

waterbomb_creases = concat(
  // horizontal lines: mountains
  [for (j = [1:n - 1]) [[0, j * u], [sheetwidth, j * u], hmv]],
  // diagonals x - y = 2ku and x + y = 2ku: valleys
  [for (k = [-n:n]) [[2 * k * u, 0], [2 * k * u + sheetwidth, sheetwidth], dmv]],
  [for (k = [0:2 * n]) [[2 * k * u, 0], [2 * k * u - sheetwidth, sheetwidth], dmv]]
);

waterbomb_holes = [for (j = [1:n - 1]) for (i = [0:n]) if ((i + j) % 2 == 0) [i * u, j * u]];

crease_sheet([sheetwidth, sheetwidth], waterbomb_creases, waterbomb_holes,
             sheetthickness, creasethickness, creasewidth, holediameter, mvsides, verify);
