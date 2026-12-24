// Herringbone: the pattern of archive/herringbones.scad on the shared library.
// Vertical pleat lines every `foldwidth`, crossed by rows of 45 degree
// chevrons. It is a Miura-ori with a 45 degree zigzag: every vertex is degree
// 4 and the sheet folds flat into a compact stack, rigidly (the panels stay
// flat), and springs back open.
//
// Variations (all checked with tools/check_all.py):
//   folds = 16, chevronangle = 45   default (same as archive/herringbones.scad)
//   folds = 12                      bigger panels
//   chevronangle = 30               shallower chevrons
use <../../lib/creasesheet.scad>

sheetwidth = 200;
sheetthickness = 0.4;
creasethickness = 0.2;
creasewidth = 0.5;
holediameter = 3;      // 0 = no holes
mvsides = false;       // true = every groove on the outside of its fold: half of them on the glass side
verify = false;        // set by tools/verify_creases.py

folds = 16;            // vertical pleat lines across the sheet (even)
chevronangle = 45;     // slope of the chevrons (degrees from horizontal)

assert(folds % 2 == 0, "folds must be even");
w = sheetwidth / folds;                 // pleat width (and row height)
rise = w * tan(chevronangle);           // height of a chevron
rows = ceil(sheetwidth / w) + 1;

// chevron corner i of row j: low at even i, high at odd i
function hb_point(i, j) = [i * w, j * w + (i % 2 == 0 ? 0 : rise)];
function row_mv(j) = j % 2 == 0 ? 1 : -1;

herringbone_creases = concat(
  // chevron rows (rows below the sheet start so the bottom edge is covered)
  [for (j = [-ceil(rise / w) - 1:rows]) for (i = [0:folds - 1])
    [hb_point(i, j), hb_point(i + 1, j), row_mv(j)]],
  // vertical lines, cut at every chevron; each piece takes the opposite of
  // the chevron on its acute side, like Miura-ori
  [for (i = [1:folds - 1]) for (j = [-ceil(rise / w) - 1:rows])
    [hb_point(i, j), hb_point(i, j + 1), (i % 2 == 0 ? 1 : -1) * row_mv(j + 1)]]
);

herringbone_holes = [for (i = [1:folds - 1]) for (j = [-ceil(rise / w) - 1:rows]) hb_point(i, j)];

crease_sheet([sheetwidth, sheetwidth], herringbone_creases, herringbone_holes,
             sheetthickness, creasethickness, creasewidth, holediameter, mvsides, verify);
