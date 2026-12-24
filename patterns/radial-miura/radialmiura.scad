// Radial Miura-ori: a Miura-ori bent round a centre. The straight creases are
// radial lines and the zigzags are rings. Each corner is mirror-symmetric
// about its radial line, which keeps Kawasaki's theorem exact. The rings grow
// geometrically, so every panel is a scaled copy of the one inside it.
// The centre, where all the radials would meet, is cut out.
//
// For the Miura mountain/valley pattern to work, the zigzag must beat the
// rings' own bending: amplitude > 2 tan^2(180 / spokes) (asserted below).
//
// Variations (all checked with tools/check_all.py):
//   spokes = 16, growth = 1.35, amplitude = 0.15   default
//   spokes = 24, growth = 1.25                     finer
//   spokes = 12, growth = 1.5, amplitude = 0.25    coarse, deep zigzag
use <../../lib/creasesheet.scad>

sheetwidth = 150;
sheetthickness = 0.4;
creasethickness = 0.2;
creasewidth = 0.5;
holediameter = 2;      // 0 = no holes
mvsides = false;       // true = every groove on the outside of its fold: half of them on the glass side
verify = false;        // set by tools/verify_creases.py

spokes = 16;           // number of radial lines (even)
innerradius = 18;      // radius of the cut-out (first ring)
growth = 1.35;         // each ring is this much bigger than the previous one
amplitude = 0.15;      // zigzag depth / ring radius

assert(spokes % 2 == 0, "spokes must be even");
assert(amplitude > 2 * pow(tan(180 / spokes), 2), "amplitude too small: the rings would bend more than they zigzag");
assert(growth * (1 - amplitude / 2) > 1 + amplitude / 2, "growth too small: neighbouring zigzag rings overlap");

centre = [sheetwidth / 2, sheetwidth / 2];
rings = ceil(ln(sheetwidth / sqrt(2) / innerradius) / ln(growth));   // enough to reach the corners
function radius(j) = innerradius * pow(growth, j - 1);
function point(i, j) = centre + radius(j) * (1 + (i % 2 == 0 ? -amplitude : amplitude) / 2)
                                 * cs_dir(360 * i / spokes);
function ring_mv(j) = j % 2 == 0 ? 1 : -1;
// radial piece leaving ring j outwards (same rule as Miura-ori's straight lines)
function radial_mv(i, j) = (i % 2 == 0 ? -1 : 1) * ring_mv(j);

radial_creases = concat(
  [for (j = [2:rings]) for (i = [0:spokes - 1]) [point(i, j), point(i + 1, j), ring_mv(j)]],
  [for (j = [1:rings]) for (i = [0:spokes - 1])
    [point(i, j), j == rings ? centre + sheetwidth * cs_dir(360 * i / spokes) : point(i, j + 1), radial_mv(i, j)]]
);

crease_sheet([sheetwidth, sheetwidth], radial_creases,
             [for (j = [2:rings]) for (i = [0:spokes - 1]) point(i, j)],
             sheetthickness, creasethickness, creasewidth, holediameter, mvsides, verify,
             cutouts = [[for (i = [0:spokes - 1]) point(i, 1)]]);
