// Miura-ori: straight crease lines in one direction, zigzag lines in the
// other. Every vertex is degree 4 and the pattern folds flat. It also folds
// rigidly (the panels stay flat while it folds), which suits printed panels.
use <../../lib/creasesheet.scad>

sheetwidth = 150;
sheetheight = 150;
sheetthickness = 0.4;
creasethickness = 0.2;
creasewidth = 0.5;
holediameter = 2;      // 0 = no holes
mvsides = false;       // true = every groove on the outside of its fold: half of them on the glass side
verify = false;        // set by tools/verify_creases.py

columns = 10;          // number of panels along x
rows = 8;              // number of panels along y
zigzagangle = 20;      // angle of the zigzag lines from the x axis (degrees, 0 = plain grid)

panelwidth = sheetwidth / columns;
panelheight = sheetheight / rows;
zigzag = panelwidth * tan(zigzagangle);   // vertical offset between zigzag corners
assert(zigzag < panelheight, "zigzagangle too steep for this many rows: zigzags would cross");

// corner i of zigzag line j
function miura_point(i, j) = [i * panelwidth, j * panelheight + (i % 2 == 0 ? -zigzag / 2 : zigzag / 2)];
// zigzag lines alternate mountain / valley
function miura_row_mv(j) = j % 2 == 0 ? 1 : -1;

function miura_creases() = concat(
  // zigzag lines (corners on the left and right edges are on the sheet border)
  [for (j = [1:rows - 1]) for (i = [0:columns - 1])
    [miura_point(i, j), miura_point(i + 1, j), miura_row_mv(j)]],
  // straight lines, cut into pieces between zigzags; each piece is the opposite
  // of the zigzag on the side where its corner angles are acute
  [for (i = [1:columns - 1]) for (j = [0:rows - 1])
    [j == 0 ? [i * panelwidth, 0] : miura_point(i, j),
     j == rows - 1 ? [i * panelwidth, sheetheight] : miura_point(i, j + 1),
     (i % 2 == 0 ? 1 : -1) * miura_row_mv(j + 1)]]
);

function miura_holes() = [for (i = [1:columns - 1]) for (j = [1:rows - 1]) miura_point(i, j)];

crease_sheet([sheetwidth, sheetheight], miura_creases(), miura_holes(),
             sheetthickness, creasethickness, creasewidth, holediameter, mvsides, verify);
