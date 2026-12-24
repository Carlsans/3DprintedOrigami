// Pyramid unit: a Sonobe unit cut to its outline, for any face angle.
// Like the Sonobe unit, each unit lies along one edge of a polyhedron: its two
// middle triangles are the parts of the two faces next to that edge, a flap on
// each side makes a pocket, and the tab at each end slides into the pocket of
// the next unit round the same face. The apex angle of the middle triangles
// sets the shape:
//   apexangle = 360 / n            flat n-gon faces (120: triangles, 90: squares,
//                                  72: pentagons) -> the five Platonic solids
//   smaller angles                 a pyramid on every face (spiked stars)
//   apexangle2 != apexangle        two kinds of face, e.g. 120 and 90: the
//                                  cuboctahedron; 120 and 72: the icosidodecahedron
// Printing the outline instead of a square leaves out the paper the classic
// unit hides inside, so the unit has two layers at most and folds with four
// creases. The flaps fold back onto the unit only while
// apexangle + apexangle2 / 2 >= 90 (and the other way round): 60 at least
// when both are equal.
use <../../lib/creasesheet.scad>

apexangle = 90;        // degrees: 120, 90, 72 or 60 for the shapes in the guide
apexangle2 = 0;        // the other face's angle, 0 = same as apexangle
edge = 40;             // polyhedron edge length (mm)
sheetthickness = 0.4;
creasethickness = 0.2;
creasewidth = 0.5;
holediameter = 1.5;    // holes where creases meet inside the sheet (apexangle 60 only)
mvsides = false;       // true = valley grooves printed on the bottom face
verify = false;        // set by tools/verify_creases.py
copies = 1;            // print several units side by side
placements = [];       // [[x, y, degrees], ...]: units placed on a print bed, each turned
                       // about its centre (set by the *-plate.scad files); [] = copies
gap = 3;               // between copies (mm)
margin = 1;            // around the outline

a1 = apexangle;                     // left face (the tab at the bottom)
a2 = apexangle2 > 0 ? apexangle2 : apexangle;
e = edge;
assert(a1 < 180 && a2 < 180, "apex angles must be under 180 degrees");
assert(a1 + a2 / 2 >= 90 - 1e-9 && a2 + a1 / 2 >= 90 - 1e-9,
       "apex angles too small: a flap would fold across its own unit");
h1 = (e / 2) / tan(a1 / 2);         // apex to edge
h2 = (e / 2) / tan(a2 / 2);
B = [0, 0];
D = [0, e];
M1 = [-h1, e / 2];                  // apex of the left face part (a face centre or pyramid tip)
M2 = [h2, e / 2];
A = e * [-sin(a1), -cos(a1)];       // tab tips: D mirrored in B-M1, B mirrored in D-M2
C = [0, e] + e * [sin(a2), cos(a2)];

function refl(p, q, x) = let(d = (q - p) / norm(q - p), v = x - p)
  p + 2 * (v * d) * d - v;
// flaps: the quad A B M2 M1 mirrored in A-B, and C D M1 M2 mirrored in C-D
M1b = refl(A, B, M1);  M2b = refl(A, B, M2);
M2t = refl(C, D, M2);  M1t = refl(C, D, M1);
O = [0, e / 2];
Ob = refl(A, B, O);    Ot = refl(C, D, O);
straightb = abs(a1 + a2 / 2 - 90) < 1e-6;   // A, B, M2 in line: the hinge runs on to M2
straightt = abs(a2 + a1 / 2 - 90) < 1e-6;   // C, D, M1 in line

outline0 = concat(
  straightb ? [A, M1b, M2] : [A, M1b, M2b, B, M2],
  straightt ? [C, M2t, M1] : [C, M2t, M1t, D, M1]);
xs = [for (p = outline0) p[0]];
ys = [for (p = outline0) p[1]];
shift = [margin - min(xs), margin - min(ys)];
W = max(xs) - min(xs) + 2 * margin;
H = max(ys) - min(ys) + 2 * margin;
function S(p) = p + shift;
outline = [for (p = outline0) S(p)];

// [from, to, mv]; mv = 1 mountain, -1 valley seen from the printed face
function pyramid_creases() = [
  // flaps
  [S(A), S(straightb ? M2 : B), -1],
  [S(C), S(straightt ? M1 : D), -1],
  // the polyhedron edge (base layer, then the two flaps)
  [S(B), S(D), -1],
  [S(B), S(Ob), 1],
  [S(D), S(Ot), 1],
  // tabs
  [S(B), S(M1), 1],
  [S(B), S(M1b), -1],
  [S(D), S(M2), 1],
  [S(D), S(M2t), -1]
];

function pyramid_holes() = concat(straightb ? [S(B)] : [], straightt ? [S(D)] : []);

// the paper outside the outline, as two cut-outs (above and below a line
// through the leftmost and rightmost corners), so the usual tools can read it
function idx_min(v) = [for (i = [0:len(v) - 1]) if (v[i] == min(v)) i][0];
function idx_max(v) = [for (i = [0:len(v) - 1]) if (v[i] == max(v)) i][0];
iL = idx_min([for (p = outline) p[0]]);
iR = idx_max([for (p = outline) p[0]]);
n = len(outline);
function chain(i, j) = i == j ? [outline[j]] : concat([outline[i]], chain((i + 1) % n, j));
L = outline[iL];
R = outline[iR];
upper = concat([[0, L[1]], [0, H], [W, H], [W, R[1]]], chain(iR, iL));
lower = concat([[W, R[1]], [W, 0], [0, 0], [0, L[1]]], chain(iL, iR));

if (verify) {
  echo(str("CP_PARAM;apexangle;", cs_num(a1)));
  echo(str("CP_PARAM;apexangle2;", cs_num(a2)));
  echo(str("CP_PARAM;edge;", cs_num(e)));
  echo(str("CP_PARAM;ox;", cs_num(shift[0])));
  echo(str("CP_PARAM;oy;", cs_num(shift[1])));
  echo(str("CP_OUTLINE", cs_join([for (p = outline) str(";", cs_num(p[0]), ";", cs_num(p[1]))])));
}

module unit_sheet(echo_it)
  crease_sheet([W, H], pyramid_creases(), pyramid_holes(),
                 sheetthickness, creasethickness, creasewidth, holediameter, mvsides,
                 echo_it, cutouts = [upper, lower], front = "grooves");

if (len(placements) == 0)
  for (k = [0:copies - 1])
    translate([k * (W + gap), 0, 0]) unit_sheet(verify && k == 0);
else
  for (k = [0:len(placements) - 1])
    translate([placements[k][0], placements[k][1], 0]) rotate(placements[k][2])
      translate([-W / 2, -H / 2, 0]) unit_sheet(verify && k == 0);
