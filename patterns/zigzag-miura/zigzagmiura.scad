// Zigzag Miura-ori: a Miura-ori whose "straight" lines zigzag too, so every
// panel is a skewed quadrilateral and the folded block shears sideways. Every
// vertex has sectors 90-a-b, 90-a+b, 90+a+b, 90+a-b (a, b = the two zigzag
// angles), so Kawasaki holds for any angles; the Miura mountain/valley pattern
// works while a + b < 90.
//
// Variations (all checked with tools/check_all.py):
//   rowangle = 20, columnangle = 10    default
//   rowangle = 25, columnangle = 25    strong double zigzag
//   rowangle = 10, columnangle = 20    zigzag mostly along the columns
use <../../lib/creasesheet.scad>

sheetwidth = 150;
sheetheight = 150;
sheetthickness = 0.4;
creasethickness = 0.2;
creasewidth = 0.5;
holediameter = 2;      // 0 = no holes
mvsides = false;       // true = every groove on the outside of its fold: half of them on the glass side
verify = false;        // set by tools/verify_creases.py

columns = 10;          // panels along x
rows = 8;              // panels along y
rowangle = 20;         // zigzag angle of the rows (from the x axis)
columnangle = 10;      // zigzag angle of the columns (from the y axis)

a = sheetwidth / columns;
b = sheetheight / rows;
dy = a * tan(rowangle);
dx = b * tan(columnangle);
assert(dy < b && dx < a, "zigzags too steep: neighbouring lines would cross");

function m2(i) = ((i % 2) + 2) % 2;
function point(i, j) = [i * a + (m2(j) == 0 ? -dx : dx) / 2, j * b + (m2(i) == 0 ? -dy : dy) / 2];
function row_mv(j) = m2(j) == 0 ? 1 : -1;

// generated one row/column past the sheet and clipped
zigzag_creases = concat(
  [for (j = [-1:rows + 1]) for (i = [-1:columns]) [point(i, j), point(i + 1, j), row_mv(j)]],
  [for (i = [-1:columns + 1]) for (j = [-1:rows]) [point(i, j), point(i, j + 1), (m2(i) == 0 ? 1 : -1) * row_mv(j + 1)]]
);

crease_sheet([sheetwidth, sheetheight], zigzag_creases,
             [for (i = [0:columns]) for (j = [0:rows]) let(p = point(i, j))
                if (min(p[0], p[1], sheetwidth - p[0], sheetheight - p[1]) > 1e-6) p],
             sheetthickness, creasethickness, creasewidth, holediameter, mvsides, verify);
