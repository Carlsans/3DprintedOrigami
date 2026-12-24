// Rigid square twist tessellation: the same creases as
// square-twist-tessellation/squaretwisttessellation.scad, with the mountains and
// valleys chosen so that the sheet folds with every panel staying flat (rigid
// folding), from flat to flat, in one smooth motion.
//
// Why the other one doesn't: there all four edges of every twist's square are
// mountains, so its four corners are the same kind of vertex. At a degree-4
// vertex the fold angles keep fixed ratios (tan of the half angles), and going
// once around a square of four identical corners multiplies them by
// (cos a / (1 - sin a))^4, which is never 1: the panels have to bend for it to
// fold at all. Feng, Peng, Ma and Chen (Rigid foldability and mountain-valley
// crease assignments of square-twist origami pattern, 2020) list the four
// kinds of square twist; the two whose corners alternate between the two kinds
// of vertex fold rigidly.
// Here each square has its two edges facing one side (left in even columns,
// right in odd ones) as mountains and the two facing the other side as valleys;
// each pleat follows its edge as before. The ratios then agree around every
// loop of the sheet (squares, pleats and the rectangles between them), which
// tools/rigid.py checks and tools/foldsim.py confirms (peak strain 0.3 % in
// PETG instead of 16 %).
//
// Variations (all checked with tools/check_all.py and tools/rigid.py):
//   twistangle = 45                         default
//   twistangle = 50                         a little more turned
//   twists = 3                              bigger twists
//   pleatwidth = 7.5, twistangle = 60       narrow pleats
//   twists = 6, sheetwidth = 200            more, smaller twists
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
    side = i % 2 == 0 ? -1 : 1,         // the square's mountain side: -x or +x
    // edge k's outward normal points at phase + 45 + 90 k = 90 k - beta
    mv = [for (k = [0:3]) cos(90 * k - beta) * side > 0 ? 1 : -1],
    nb = [for (k = [0:3]) let(d = [round(cos(90 * k)), round(sin(90 * k))])
            on_sheet(i + d[0], j + d[1]) ? center(i + d[0], j + d[1]) : undef]
  ) twist_creases(center(i, j), 4, R, phase, beta, mv, nb);

function squaretwist_creases() = [for (i = [0:twists - 1]) for (j = [0:twists - 1]) each square_twist(i, j)];

function squaretwist_holes() = [for (i = [0:twists - 1]) for (j = [0:twists - 1])
  let(turn = (i + j) % 2 == 0 ? 1 : -1) each twist_vertices(center(i, j), 4, R, -45 - turn * twistangle)];

crease_sheet([sheetwidth, sheetwidth], squaretwist_creases(), squaretwist_holes(),
             sheetthickness, creasethickness, creasewidth, holediameter, mvsides, verify);
