// Pleated hypar and its relatives: concentric polygons alternating mountain /
// valley, joined by radial creases through their corners. Folded loosely the
// square version twists into the famous hyperbolic-paraboloid saddle.
//
// The usual X in the middle can't fold flat (all four of its creases would
// have to be the same kind, which Maekawa's theorem forbids), so the innermost
// polygon is cut out instead, like a big pressure-release hole.
// sides must be even (an odd polygon leaves its radials unmatched).
//
// Variations (all checked with tools/check_all.py):
//   sides = 4, rings = 8    classic square hypar (default)
//   sides = 6               hexagonal rosette
//   sides = 8, rings = 10   octagonal rosette
//   rings = 12              finer pleats
use <../../lib/creasesheet.scad>

sheetwidth = 150;
sheetthickness = 0.4;
creasethickness = 0.2;
creasewidth = 0.5;
holediameter = 2;      // 0 = no holes
mvsides = false;       // true = every groove on the outside of its fold: half of them on the glass side
verify = false;        // set by tools/verify_creases.py

sides = 4;             // 4, 6 or 8
rings = 8;             // polygons from the centre to the sheet edge (the first is cut out)

assert(sides % 2 == 0 && sides >= 4, "sides must be even (4, 6, 8...)");
centre = [sheetwidth / 2, sheetwidth / 2];
phase = 180 / sides + (sides % 4 == 0 ? 0 : 90 - 180 / sides);   // flat side towards the sheet edges
step = sheetwidth / 2 / cos(180 / sides) / rings;                  // ring k has circumradius k * step
function corner(k, i) = centre + k * step * cs_dir(phase + 360 * i / sides);
function ring_mv(k) = k % 2 == 0 ? 1 : -1;

hypar_creases = concat(
  // rings 2 .. rings-1 (ring 1 is the cut-out, ring `rings` touches the sheet edge)
  [for (k = [2:rings - 1]) for (i = [0:sides - 1]) [corner(k, i), corner(k, i + 1), ring_mv(k)]],
  // radials: between rings k and k+1 a radial has the kind of ring k; the last
  // ones run out to the sheet edge
  [for (k = [1:rings - 1]) for (i = [0:sides - 1])
    [corner(k, i), k == rings - 1 ? corner(4 * rings, i) : corner(k + 1, i), ring_mv(k)]]
);

crease_sheet([sheetwidth, sheetwidth], hypar_creases,
             [for (k = [2:rings - 1]) for (i = [0:sides - 1]) corner(k, i)],
             sheetthickness, creasethickness, creasewidth, holediameter, mvsides, verify,
             cutouts = [[for (i = [0:sides - 1]) corner(1, i)]]);
