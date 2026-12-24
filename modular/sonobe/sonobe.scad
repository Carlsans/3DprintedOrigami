// Sonobe unit (Mitsunobu Sonobe, 1960s): the classic modular origami unit,
// folded from a square. Each unit is a parallelogram with a pocket on each
// face and a tab at each end; tabs slide into the pockets of other units.
//   3 units  : Toshie's jewel (a triangular bipyramid of cube corners)
//   6 units  : cube
//   12 units : stellated octahedron (a cube corner on each face of an octahedron)
//   30 units : stellated icosahedron
// The crease pattern below is the one tools/foldseq.py reads off the folding
// sequence (tools/modular_info.py), including the folds made while
// assembling: tools/check_all.py checks the two agree.
use <../../lib/creasesheet.scad>

side = 75;             // the square (mm); the unit's middle square is side * 0.354
sheetthickness = 0.4;
creasethickness = 0.2;
creasewidth = 0.5;
holediameter = 1.5;    // holes at the four inner vertices, 0 = none
mvsides = false;       // true = valley grooves printed on the bottom face
verify = false;        // set by tools/verify_creases.py
copies = 1;            // print several units side by side
placements = [];       // [[x, y, degrees], ...]: units placed on a print bed, each turned
                       // about its centre (set by the *-plate.scad files); [] = copies
gap = 4;               // between copies (mm)

u = side / 4;
function P(x, y) = [x * u, y * u];

// [from, to, mv], mv = 1 mountain, -1 valley, seen from the printed face
// (the printed face ends up inside the unit; the flaps show outside)
function sonobe_creases() = [
  // cupboard folds: the edges meet at the middle line
  [P(0, 1), P(4, 1), -1],
  [P(0, 3), P(4, 3), -1],
  // small corners, folded over the flaps
  [P(0, 1), P(1, 0), 1],
  [P(3, 4), P(4, 3), 1],
  // the long diagonals: the big triangles tucked under the flaps, and the tabs
  [P(0, 1), P(3, 4), -1],
  [P(1, 0), P(4, 3), -1],
  // tab creases (folded while assembling)
  [P(0, 3), P(1, 2), -1],
  [P(1, 2), P(3, 0), 1],
  [P(1, 4), P(3, 2), 1],
  [P(3, 2), P(4, 1), -1],
  [P(0, 3), P(1, 4), 1],
  [P(3, 0), P(4, 1), 1],
  // middle crease of the square (the edge between two cube corners)
  [P(2, 0), P(2, 1), 1],
  [P(2, 1), P(2, 3), -1],
  [P(2, 3), P(2, 4), 1]
];

if (verify) echo(str("CP_PARAM;side;", cs_num(side)));

function sonobe_holes() = [P(2, 1), P(2, 3), P(1, 2), P(3, 2)];

module unit_sheet(echo_it)
  crease_sheet([side, side], sonobe_creases(), sonobe_holes(),
                 sheetthickness, creasethickness, creasewidth, holediameter, mvsides,
                 echo_it, front = "grooves");

if (len(placements) == 0)
  for (k = [0:copies - 1])
    translate([k * (side + gap), 0, 0]) unit_sheet(verify && k == 0);
else
  for (k = [0:len(placements) - 1])
    translate([placements[k][0], placements[k][1], 0]) rotate(placements[k][2])
      translate([-side / 2, -side / 2, 0]) unit_sheet(verify && k == 0);
