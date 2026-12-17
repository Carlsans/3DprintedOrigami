// Triangle twist spread tessellation: one triangle twist on every triangle of
// a triangular tiling, joined by straight pleats. Up and down triangles turn in
// opposite directions: each down twist is the mirror image of its up neighbour
// across their shared edge, so the pleats of the two meet exactly.
// This is the exact-crease version of the idea in triangletwisttessellation.scad
// (only the creases that fold are printed, no full grid).
//
// Variations (all checked with tools/check_all.py):
//   twistangle = 30, twistside = 0.35 * tileside   default
//   twistangle = 37.5                               a bit more turned
//
// twistangle must be at least 30: below that, the twist triangle's own 60
// degree corner is the smallest angle at each corner, so its three edges would
// have to alternate mountain/valley, which a triangle can't do (the checker's
// solver confirms no assignment exists).
//   twistangle = 45, twistside = 0.3 * tileside     stronger twist
//   tileside = 40, sheetwidth = 200                 bigger sheet
use <creasesheet.scad>
use <twists.scad>

sheetwidth = 150;
sheetthickness = 0.4;
creasethickness = 0.2;
creasewidth = 0.5;
holediameter = 2.5;    // 0 = no holes
mvsides = false;       // true = valley grooves printed on the bottom face
verify = false;        // set by tools/verify_creases.py

tileside = 30;                 // side of the triangles of the underlying tiling
twistside = 0.35 * tileside;   // side of each twist's central triangle
twistangle = 30;               // angle between pleats and the twist's edge normals

assert(twistangle >= 30 && twistangle < 90, "twistangle must be between 30 and 90 degrees");

h = tileside * sqrt(3) / 2;    // tile height
step = 2 * h / 3;              // tile centre to neighbouring tile centre
R = twistside / sqrt(3);
echo(str("pleat width ", twistside * cos(twistangle), " mm"));

// up tile: pleats leave along 30, 150, 270 degrees; down tile: along 90, 210, 330
function up_twist(c) = twist_creases(c, 3, R, 90 - twistangle, twistangle, 1,
                                     [for (k = [0:2]) c + step * cs_dir(150 + 120 * k)]);
function down_twist(c) = twist_creases(c, 3, R, 30 + twistangle, -twistangle, 1,
                                       [for (k = [0:2]) c + step * cs_dir(90 + 120 * k)]);

rows = ceil(sheetwidth / h) + 2;
cols = ceil(sheetwidth / tileside) + 2;
function up_centre(i, j) = [(i + j / 2 + 0.5) * tileside, j * h + h / 3];
function down_centre(i, j) = [(i + j / 2 + 1) * tileside, j * h + 2 * h / 3];
size = [sheetwidth, sheetwidth];
cells = [for (j = [-1:rows]) for (i = [-rows:cols]) [i, j]];
ups = [for (c = cells) let(p = up_centre(c[0], c[1])) if (cs_inside(p, size, 2 * h)) p];
downs = [for (c = cells) let(p = down_centre(c[0], c[1])) if (cs_inside(p, size, 2 * h)) p];

creases = concat([for (c = ups) each up_twist(c)], [for (c = downs) each down_twist(c)]);
holes = concat([for (c = ups) each twist_vertices(c, 3, R, 90 - twistangle)],
               [for (c = downs) each twist_vertices(c, 3, R, 30 + twistangle)]);

crease_sheet(size, creases, holes,
             sheetthickness, creasethickness, creasewidth, holediameter, mvsides, verify);
