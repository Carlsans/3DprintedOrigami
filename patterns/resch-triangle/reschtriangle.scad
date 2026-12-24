// Resch triangle tessellation (Ron Resch's pattern of the 1960s, as drawn in
// the Origami Simulator library): a 3D relief, not a flat fold. A grid of
// equilateral triangles stands up as a surface of tiles, while three-pointed
// stars fold away underneath, closing the gaps between them. It folds rigidly
// (every panel stays flat) in one smooth motion all the way to its shape.
//
// The grid lines are mountains. One downward triangle in three is a star:
// its edges are left out, its centre is joined to its three corners by short
// mountains and, by valleys, to the three grid points beyond its edges (each
// valley splits the upward triangle next to the star in two). The stars are
// chosen so that every grid point is the corner of exactly one star, which
// makes every vertex of degree 6.
// Finished shape: the star valleys folded flat (the star collapses into a
// three-bladed fin under the surface), the star mountains folded to 60 degrees
// and the grid lines to 90 degrees. Those are the creases' fourth values (part
// of a full fold): tools/verify_creases.py doesn't ask this sheet to fold flat,
// and tools/foldsim.py folds it into that shape (peak strain 0.3 % in PETG).
//
// Variations (all checked with tools/check_all.py):
//   side = 12.5, columns = 8, rows = 13     default: 150 x 140.7 mm
//   side = 18.75, columns = 5, rows = 9     bigger tiles
//   side = 10, columns = 13, rows = 21      more, smaller tiles (195 x 181.9 mm)
use <../../lib/creasesheet.scad>

side = 12.5;           // side of the grid triangles (mm)
columns = 8;           // star columns across (1.5 sides each)
rows = 13;             // grid rows (side x sqrt(3) / 2 each)
// the sheet's edges lie on grid rows and on the vertical creases through the
// star centres, so they cut no thin slivers off the panels
sheetwidth = columns * 1.5 * side;
sheetheight = rows * side * sqrt(3) / 2;
sheetthickness = 0.4;
creasethickness = 0.2;
creasewidth = 0.5;
holediameter = 2;      // 0 = no holes
mvsides = false;       // true = every groove on the outside of its fold: half of them on the glass side
verify = false;        // set by tools/verify_creases.py

// part of a full fold each kind of crease ends at
gridfold = 1 / 2;      // grid lines: 90 degrees
starfold = 1 / 3;      // star mountains: 60 degrees
valleyfold = 1;        // star valleys: flat

assert(side >= 6, "triangles too small to fold: side should be at least 6 mm");

ex = [side, 0];
ey = [side / 2, side * sqrt(3) / 2];
// grid point (i, j): row 0 on the bottom edge; star centres are at
// x = origin + side + 1.5 side (j + 3 k), so x = 0 is a column of them
origin = [side / 2, 0];
function P(i, j) = origin + i * ex + j * ey;
function m3(x) = ((x % 3) + 3) % 3;
// downward triangle (i, j): corners P(i + 1, j) (bottom), P(i, j + 1), P(i + 1, j + 1)
function star(i, j) = m3(i - j) == 0;

// only the cells near the sheet (the rest would be clipped anyway)
J = ceil(max(sheetwidth, sheetheight) / ey[1]) + 2;
function near(i, j) = let(c = P(i, j) + (ex + ey) / 2)
  c[0] > -2 * side && c[0] < sheetwidth + 2 * side && c[1] > -2 * side && c[1] < sheetheight + 2 * side;
cells = [for (j = [-J:J]) for (i = [-2 * J:2 * J]) if (near(i, j)) [i, j]];

function grid_creases(i, j) = [
  // horizontal, 60 degree and 120 degree grid edges of cell (i, j), left out
  // where they are the edge of a star
  if (!star(i, j - 1)) [P(i, j), P(i + 1, j), 1, gridfold],
  if (!star(i - 1, j)) [P(i, j), P(i, j + 1), 1, gridfold],
  if (!star(i, j)) [P(i + 1, j), P(i, j + 1), 1, gridfold]
];

function star_creases(i, j) = let(
    corners = [P(i + 1, j), P(i, j + 1), P(i + 1, j + 1)],
    c = (corners[0] + corners[1] + corners[2]) / 3
  ) [for (v = corners) each [[c, v, 1, starfold], [c, 3 * c - 2 * v, -1, valleyfold]]];

creases = [for (k = cells) each concat(grid_creases(k[0], k[1]),
                                       star(k[0], k[1]) ? star_creases(k[0], k[1]) : [])];

// a hole at every vertex inside the sheet (none on its edges)
function inside(p) = p[0] > 0.01 && p[0] < sheetwidth - 0.01 && p[1] > 0.01 && p[1] < sheetheight - 0.01;
holes = [for (k = cells) for (h = concat([P(k[0], k[1])],
  star(k[0], k[1]) ? [(P(k[0] + 1, k[1]) + P(k[0], k[1] + 1) + P(k[0] + 1, k[1] + 1)) / 3] : [])) if (inside(h)) h];

crease_sheet([sheetwidth, sheetheight], creases, holes,
             sheetthickness, creasethickness, creasewidth, holediameter, mvsides, verify);
