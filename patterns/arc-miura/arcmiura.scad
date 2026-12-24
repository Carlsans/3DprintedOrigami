// Arc Miura-ori: a Miura-ori whose zigzag angle changes from row to row. Each
// zigzag row keeps a constant angle, so every vertex still satisfies Kawasaki;
// rows with steeper zigzags shrink more as they fold, so the sheet curls into
// an arch while folding.
//
// Variations (all checked with tools/check_all.py):
//   angle1 = 10, angle2 = 35          default
//   angle1 = 35, angle2 = 10          arch the other way round
//   angle1 = 5,  angle2 = 45, rows = 10   strong curvature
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
angle1 = 10;           // zigzag angle of the first zigzag row (degrees)
angle2 = 35;           // zigzag angle of the last zigzag row

panelwidth = sheetwidth / columns;
panelheight = sheetheight / rows;
function zigangle(j) = rows <= 2 ? angle1 : angle1 + (angle2 - angle1) * (j - 1) / (rows - 2);
function zigzag(j) = panelwidth * tan(zigangle(j));
assert(max([for (j = [1:rows - 2]) (zigzag(j) + zigzag(j + 1)) / 2]) < panelheight,
       "zigzags too steep for this many rows: neighbouring zigzags would cross");

function point(i, j) = [i * panelwidth, j * panelheight + (i % 2 == 0 ? -zigzag(j) : zigzag(j)) / 2];
function row_mv(j) = j % 2 == 0 ? 1 : -1;

arc_creases = concat(
  [for (j = [1:rows - 1]) for (i = [0:columns - 1]) [point(i, j), point(i + 1, j), row_mv(j)]],
  [for (i = [1:columns - 1]) for (j = [0:rows - 1])
    [j == 0 ? [i * panelwidth, 0] : point(i, j),
     j == rows - 1 ? [i * panelwidth, sheetheight] : point(i, j + 1),
     (i % 2 == 0 ? 1 : -1) * row_mv(j + 1)]]
);

crease_sheet([sheetwidth, sheetheight], arc_creases,
             [for (i = [1:columns - 1]) for (j = [1:rows - 1]) point(i, j)],
             sheetthickness, creasethickness, creasewidth, holediameter, mvsides, verify);
