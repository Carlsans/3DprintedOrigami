// Yoshimura (diamond) pattern: rows of triangles. Horizontal lines are valleys,
// diagonals are mountains, every vertex is degree 6. A flat sheet curls into a
// barrel vault as it folds; rolled into a tube (join the left and right edges)
// it makes the classic buckled cylinder and collapses flat. Every vertex can
// fold flat (checked by tools/verify_creases.py), but a flat sheet can't be
// pressed completely flat: its rows would wrap around themselves.
//
// For the "all diagonals mountain" assignment to fold flat, the diagonals must
// be at 60 degrees or less from the horizontal (big-little-big lemma), i.e.
// the triangles must not be taller than equilateral ones.
use <../../lib/creasesheet.scad>

sheetwidth = 150;
sheetheight = 150;
sheetthickness = 0.4;
creasethickness = 0.2;
creasewidth = 0.5;
holediameter = 2.5;    // 0 = no holes
mvsides = false;       // true = every groove on the outside of its fold: half of them on the glass side
verify = false;        // set by tools/verify_creases.py

columns = 6;           // triangles per row (base of a triangle = sheetwidth / columns)
rows = 10;             // rows of triangles

base = sheetwidth / columns;
height = sheetheight / rows;
diagonalangle = atan2(height, base / 2);
echo(str("Yoshimura diagonal angle: ", diagonalangle, " degrees"));
assert(diagonalangle <= 60 + 1e-9,
       "triangles taller than equilateral: use fewer rows or more columns");

// vertex i of horizontal line j (odd lines are shifted half a triangle)
function yoshi_point(i, j) = [(i + (j % 2) / 2) * base, j * height];

function yoshimura_creases() = concat(
  // horizontal valleys (rows 0 and `rows` are the sheet edges)
  [for (j = [1:rows - 1]) [[0, j * height], [sheetwidth, j * height], -1]],
  // diagonal mountains, run one column past each side and clipped to the sheet
  [for (j = [0:rows - 1]) for (i = [-1:columns + 1]) for (s = [-1, 1])
    let(p = yoshi_point(i, j))
      [p, p + [s * base / 2, height], 1]]
);

function yoshimura_holes() =
  [for (j = [1:rows - 1]) for (i = [0:columns]) let(p = yoshi_point(i, j))
    if (p[0] > 1e-6 && p[0] < sheetwidth - 1e-6) p];

crease_sheet([sheetwidth, sheetheight], yoshimura_creases(), yoshimura_holes(),
             sheetthickness, creasethickness, creasewidth, holediameter, mvsides, verify);
