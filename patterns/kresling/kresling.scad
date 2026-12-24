// Kresling pattern: horizontal creases plus two families of slanted creases,
// all straight lines across the sheet, making a lattice of scalene triangles.
// Rolled into a tube (join the left and right edges, which line up exactly)
// it makes the twisting, collapsible Kresling cylinder; shift = panel / 2
// gives the Yoshimura pattern.
// Three straight lines through every vertex make opposite angles equal, so
// Kawasaki always holds. Mountain/valley is the tube's own: in the deployed
// tube (computed exactly by tools/fold3d.py, every triangle undistorted) the
// horizontal creases bend inwards and both slanted families outwards, so the
// horizontals are valleys and the slanted creases mountains, seen from the
// front (the smooth face), which is outside. By the big-little-big lemma that needs the
// angle between the two slanted families not to be the smallest (asserted).
// A flat sheet can't be pressed completely flat (its rows would wrap around
// themselves); it is meant to be a tube.
//
// Variations (all checked with tools/check_all.py):
//   sides = 6, shift = 0.25 * panel     default
//   sides = 8, rows = 6                 slimmer tube
//   shift = 0.1 * panel                 strong twist
use <../../lib/creasesheet.scad>

sheetthickness = 0.4;
creasethickness = 0.2;
creasewidth = 0.5;
holediameter = 2;      // 0 = no holes
mvsides = false;       // true = every groove on the outside of its fold: half of them on the glass side
verify = false;        // set by tools/verify_creases.py

sides = 6;             // panels around the tube
panel = 25;            // width of a panel (the tube's polygon side)
rows = 5;              // storeys of the tube
rowheight = 20;        // height of a storey on the flat sheet
shift = 0.25 * panel;  // sideways shift of each storey (panel / 2 = Yoshimura)

sheetwidth = sides * panel;
sheetheight = rows * rowheight;
dA = [shift, rowheight];            // first slanted family
dB = [shift - panel, rowheight];    // second slanted family
tA = atan2(dA[1], dA[0]);
tB = atan2(dB[1], dB[0]);
s1 = tA; s2 = tB - tA; s3 = 180 - tB;           // the three corner angles at every vertex
assert(s2 > min(s1, s3) + 1e-9,
       "the two slanted creases meet at the smallest angle: use a smaller shift or taller rows");
function fam_mv(f) = f == 0 ? -1 : 1;   // 0 horizontal (valley), 1 and 2 slanted (mountain)
echo(str("Kresling corner angles ", s1, ", ", s2, ", ", s3));
if (verify) {   // for tools/fold3d.py, which builds the tube
  echo(str("CP_PARAM;sides;", cs_num(sides)));
  echo(str("CP_PARAM;panel;", cs_num(panel)));
  echo(str("CP_PARAM;shift;", cs_num(shift)));
  echo(str("CP_PARAM;rowheight;", cs_num(rowheight)));
}

function point(i, j) = [i * panel + j * shift, j * rowheight];
first = -ceil(rows * abs(shift) / panel) - 2;

kresling_creases = concat(
  [for (j = [1:rows - 1]) [[0, j * rowheight], [sheetwidth, j * rowheight], fam_mv(0)]],
  [for (j = [0:rows - 1]) for (i = [first:sides + 2]) each [
    [point(i, j), point(i, j) + dA, fam_mv(1)],
    [point(i, j), point(i, j) + dB, fam_mv(2)]]]
);

crease_sheet([sheetwidth, sheetheight], kresling_creases,
             [for (j = [1:rows - 1]) for (i = [first:sides + 2]) let(p = point(i, j))
                if (p[0] > 1e-6 && p[0] < sheetwidth - 1e-6) p],
             sheetthickness, creasethickness, creasewidth, holediameter, mvsides, verify);
