// Hexagon twist tessellation: hexagon twists on a triangular lattice, with a
// triangle twist in every gap. Each pleat joins a hexagon to a triangle, and
// the two always turn in opposite directions (the hexagons can't be joined
// directly: three hexagons around a gap can't all alternate).
//
// A twist only folds flat without its pleats passing through each other when
// twistangle >= 180 / n degrees (checked with tools/layers.py): 30 for the
// hexagons but 60 for the triangles. Both share every pleat, so the whole
// tessellation needs twistangle >= 60. (At 30 the creases would lie on the
// triangle grid of lib/base_grids.scad, but the triangles can't fold flat there.)
//
// Pleats that are too short for their width run into the neighbouring
// pleats (the checker reports creases ending inside the sheet): keep
// pleatlength around twice the side or more.
//
// Variations (all checked with tools/check_all.py):
//   twistangle = 60, side = 16, pleatlength = 32    default
//   side = 16, pleatlength = 36, twistangle = 70    more turned
//   sheetwidth = 150, side = 12, pleatlength = 26   smaller sheet
use <../../lib/creasesheet.scad>
use <../../lib/twists.scad>

sheetwidth = 200;
sheetthickness = 0.4;
creasethickness = 0.2;
creasewidth = 0.5;
holediameter = 3;      // 0 = no holes
mvsides = false;       // true = every groove on the outside of its fold: half of them on the glass side
verify = false;        // set by tools/verify_creases.py

side = 16;             // edge of the hexagons and triangles
twistangle = 60;       // angle between pleats and the polygons' edge normals (>= 60)
pleatlength = 32;      // from a hexagon's edge to the facing triangle's edge, along the pleat

assert(twistangle >= 60 && twistangle < 90, "twistangle must be between 60 and 90 degrees");
echo(str("pleat width ", side * cos(twistangle), " mm"));

hexR = side;                     // circumradius of the hexagon
triR = side / sqrt(3);           // circumradius of the triangle
aH = hexR * cos(30);             // apothems
aT = triR * cos(60);
// hexagon at the origin (corners at -30 + 60 k): its edge 0 faces direction 0,
// its pleat runs along twistangle; the triangle at the far end faces back
// along 180 + 2 twistangle (it turns the other way)
v0 = aH * cs_dir(0) + pleatlength * cs_dir(twistangle) - aT * cs_dir(180 + 2 * twistangle);
// lattice of hexagon centres
a1 = v0 - cs_rot(v0, 120);
a2 = cs_rot(a1, 60);
origin = [sheetwidth / 2, sheetwidth / 2];
N = ceil(sheetwidth / norm(a1)) + 2;
hexes = [for (i = [-N:N]) for (j = [-N:N]) let(c = origin + i * a1 + j * a2)
           if (cs_inside(c, [sheetwidth, sheetwidth], 2 * norm(a1) + norm(v0))) c];

// triangle k (k = 0..5) around hexagon c
function tri_center(c, k) = c + cs_rot(v0, 60 * k);
function tri_phase(k) = 2 * twistangle + 60 * k;

function hex_twist(c) = twist_creases(c, 6, hexR, -30, twistangle, 1, [for (k = [0:5]) tri_center(c, k)]);

// triangle k of hexagon c: its pleat j points to the hexagon at 120 (j - 1) around it
function tri_twist(c, k) = let(t = tri_center(c, k))
  twist_creases(t, 3, triR, tri_phase(k), -twistangle, 1, [for (j = [0:2]) t + cs_rot(c - t, 120 * (j - 1))]);

// every triangle touches 3 hexagons; triangles 0 and 1 of each hexagon cover them all once
function hextwist_creases() = [for (c = hexes) each concat(hex_twist(c), tri_twist(c, 0), tri_twist(c, 1))];

function hextwist_holes() = [for (c = hexes) each concat(
  twist_vertices(c, 6, hexR, -30),
  twist_vertices(tri_center(c, 0), 3, triR, tri_phase(0)),
  twist_vertices(tri_center(c, 1), 3, triR, tri_phase(1)))];

crease_sheet([sheetwidth, sheetwidth], hextwist_creases(), hextwist_holes(),
             sheetthickness, creasethickness, creasewidth, holediameter, mvsides, verify);
