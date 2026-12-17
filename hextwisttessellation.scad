// Hexagon twist tessellation: hexagon twists on a triangular lattice, with a
// triangle twist in every gap. Each pleat joins a hexagon to a triangle, and
// the two always turn in opposite directions (the hexagons can't be joined
// directly: three hexagons around a gap can't all alternate).
//
// Every crease lies on the triangular grid of triangulargrid() in
// base_grids.scad (pleatwidth = line spacing, sheet centre = a grid vertex),
// so it can also be folded on the triangle guide.
use <creasesheet.scad>
use <twists.scad>

sheetwidth = 200;
sheetthickness = 0.4;
creasethickness = 0.2;
creasewidth = 0.5;
holediameter = 3;      // 0 = no holes
mvsides = false;       // true = valley grooves printed on the bottom face
verify = false;        // set by tools/verify_creases.py

steps = 3;                                   // same meaning as in triangulargrid()
pleatwidth = sheetwidth / pow(2, steps + 1); // spacing between parallel grid lines
pleatlength = 2;                             // 2, 3, 4...: longer pleats spread the twists apart

assert(pleatlength >= 2, "pleatlength 1 makes the triangles overlap the hexagons");

side = pleatwidth * 2 / sqrt(3);             // grid triangle side
hexR = side;                                 // hexagon: the 6 grid triangles around a vertex
triR = side / sqrt(3);                       // triangle: one grid triangle
gap = (2 * pleatlength + 1) * side / 2;      // hexagon centre to triangle centre, along the pleat

// hexagon centre -> first triangle centre (the -pleatwidth/3 sideways shift lines up the pleats)
v0 = gap * cs_dir(30) - pleatwidth / 3 * cs_dir(120);
// lattice of hexagon centres
a1 = v0 - cs_rot(v0, 120);
a2 = cs_rot(a1, 60);
origin = [sheetwidth / 2, sheetwidth / 2];
N = ceil(sheetwidth / norm(a1)) + 2;
hexes = [for (i = [-N:N]) for (j = [-N:N]) let(c = origin + i * a1 + j * a2)
           if (cs_inside(c, [sheetwidth, sheetwidth], 2 * norm(a1))) c];

// triangle k (k = 0..5) around hexagon c, at direction 30 + 60 k
function tri_center(c, k) = c + cs_rot(v0, 60 * k);
function tri_phase(k) = 60 + 60 * k;

function hex_twist(c) = twist_creases(c, 6, hexR, -30, 30, 1, [for (k = [0:5]) tri_center(c, k)]);

// triangle k of hexagon c: its pleat j points to the hexagon at 120 (j - 1) around it
function tri_twist(c, k) = let(t = tri_center(c, k))
  twist_creases(t, 3, triR, tri_phase(k), -30, 1, [for (j = [0:2]) t + cs_rot(c - t, 120 * (j - 1))]);

// every triangle touches 3 hexagons; triangles 0 and 1 of each hexagon cover them all once
function hextwist_creases() = [for (c = hexes) each concat(hex_twist(c), tri_twist(c, 0), tri_twist(c, 1))];

function hextwist_holes() = [for (c = hexes) each concat(
  twist_vertices(c, 6, hexR, -30),
  twist_vertices(tri_center(c, 0), 3, triR, tri_phase(0)),
  twist_vertices(tri_center(c, 1), 3, triR, tri_phase(1)))];

crease_sheet([sheetwidth, sheetwidth], hextwist_creases(), hextwist_holes(),
             sheetthickness, creasethickness, creasewidth, holediameter, mvsides, verify);
