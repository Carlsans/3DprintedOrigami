// Square twist tessellation: a checkerboard of square twists joined by pleats.
// Neighbouring twists turn in opposite directions (needed so that a pleat
// leaving one twist lands exactly on the next one).
// With twistangle = 45 and pleatwidth = spacing / 4 every crease lies on a
// square grid of pleatwidth, so the same pattern can be folded on the square guide
// (accessories/folding-guides).
//
// A twist only folds flat without its pleats passing through each other when
// twistangle >= 180 / n degrees, 45 for a square (checked with tools/layers.py).
//
// Variations (all checked with tools/check_all.py):
//   twistangle = 45                         default
//   twistangle = 50                         a little more turned
//   twists = 3                              bigger twists
//   pleatwidth = 7.5, twistangle = 60       narrow pleats
//   twists = 5, sheetwidth = 200            bigger sheet
use <../../lib/creasesheet.scad>
use <../../lib/twists.scad>

sheetwidth = 150;
sheetthickness = 0.4;
creasethickness = 0.2;
creasewidth = 0.5;
holediameter = 3;      // 0 = no holes
mvsides = false;       // true = every groove on the outside of its fold: half of them on the glass side
verify = false;        // set by tools/verify_creases.py

twists = 4;                        // twists per side
spacing = sheetwidth / twists;     // distance between twist centres
pleatwidth = spacing / 4;          // width of each pleat
twistangle = 45;                   // angle between pleats and the central square's edge normals (>= 45)

assert(twistangle >= 45 && twistangle < 90, "twistangle must be between 45 and 90 degrees");

// circumradius of the central square
R = pleatwidth / (sqrt(2) * cos(twistangle));
assert(2 * pleatwidth + 2 * R * sin(abs(twistangle)) < spacing,
       "pleats too wide for this spacing: neighbouring twists would overlap");

function center(i, j) = [(i + 0.5) * spacing, (j + 0.5) * spacing];
function on_sheet(i, j) = i >= 0 && i < twists && j >= 0 && j < twists;

function square_twist(i, j) = let(
    turn = (i + j) % 2 == 0 ? 1 : -1,   // checkerboard of turning directions
    beta = turn * twistangle,
    phase = -45 - beta,                 // puts the pleats along the x and y axes
    // pleat k leaves along direction 90 * k
    nb = [for (k = [0:3]) let(d = [round(cos(90 * k)), round(sin(90 * k))])
            on_sheet(i + d[0], j + d[1]) ? center(i + d[0], j + d[1]) : undef]
  ) twist_creases(center(i, j), 4, R, phase, beta, 1, nb);

function squaretwist_creases() = [for (i = [0:twists - 1]) for (j = [0:twists - 1]) each square_twist(i, j)];

function squaretwist_holes() = [for (i = [0:twists - 1]) for (j = [0:twists - 1])
  let(turn = (i + j) % 2 == 0 ? 1 : -1) each twist_vertices(center(i, j), 4, R, -45 - turn * twistangle)];

crease_sheet([sheetwidth, sheetwidth], squaretwist_creases(), squaretwist_holes(),
             sheetthickness, creasethickness, creasewidth, holediameter, mvsides, verify);
