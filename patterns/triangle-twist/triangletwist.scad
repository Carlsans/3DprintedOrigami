// Single triangle twist: the idea of archive/triangletwist.scad on the shared
// library, with only the creases that fold. A central triangle turns while
// three pleats run out to the edges of the sheet: a good first twist to fold.
//
// A twist only folds flat without its pleats passing through each other when
// twistangle >= 180 / n degrees, 60 for a triangle (checked with
// tools/layers.py). At 30 degrees, where the creases would lie on a 60 degree
// grid (like archive/triangletwist.scad), every folded panel covers the central
// triangle and the layers would have to circle round through each other.
//
// Variations (all checked with tools/check_all.py):
//   side = 30, twistangle = 60    default
//   twistangle = 70               more turned, narrower pleats
//   side = 45                     bigger twist
use <../../lib/creasesheet.scad>
use <../../lib/twists.scad>

sheetwidth = 150;
sheetthickness = 0.4;
creasethickness = 0.2;
creasewidth = 0.5;
holediameter = 3;      // 0 = no holes
mvsides = false;       // true = every groove on the outside of its fold: half of them on the glass side
verify = false;        // set by tools/verify_creases.py

side = 30;             // side of the central triangle
twistangle = 60;       // angle between the pleats and the triangle's edge normals (>= 60)

assert(twistangle >= 60 && twistangle < 90, "twistangle must be between 60 and 90 degrees");
echo(str("pleat width ", side * cos(twistangle), " mm"));

centre = [sheetwidth / 2, sheetwidth / 2];
R = side / sqrt(3);
phase = 90;            // a corner pointing up

crease_sheet([sheetwidth, sheetwidth],
             twist_creases(centre, 3, R, phase, twistangle, 1, [undef, undef, undef]),
             twist_vertices(centre, 3, R, phase),
             sheetthickness, creasethickness, creasewidth, holediameter, mvsides, verify);
