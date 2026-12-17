// Octagon flagstone tessellation (shrink-rotate of the truncated square tiling
// 4.8.8): octagon and square flagstones with a right-triangle twist at every
// vertex of the tiling.
//
// Variations (all checked with tools/check_all.py):
//   rotation = 15, shrink = 0.6     default
//   rotation = 8,  shrink = 0.8     big flagstones, thin pleats
//   rotation = 25, shrink = 0.5
use <creasesheet.scad>
use <flagstones.scad>

sheetwidth = 150;
sheetthickness = 0.4;
creasethickness = 0.2;
creasewidth = 0.5;
holediameter = 2;      // 0 = no holes
mvsides = false;       // true = valley grooves printed on the bottom face
verify = false;        // set by tools/verify_creases.py

edge = 12;             // edge length of the octagons and squares
rotation = 15;         // turn of each flagstone (degrees)
shrink = 0.6;          // flagstone size / tile size

L = edge;
P = L * (1 + sqrt(2));                      // octagon to octagon
N = ceil(sheetwidth / P) + 1;
off = [sheetwidth / 2, sheetwidth / 2];
// edges facing 45/135/225/315 degrees touch squares, the others octagons.
// Vertex classes: octagons (i + j + 1) % 2, squares (i + j) % 2 (worked out by
// walking the tiling's edges).
tiling = concat(
  [for (i = [-N:N]) for (j = [-N:N])
    fs_regular_tile(off + [i, j] * P, 8, L, 22.5, fs_mod2(i + j + 1), [4, 8, 4, 8, 4, 8, 4, 8], [8])],
  [for (i = [-N:N]) for (j = [-N:N])
    fs_regular_tile(off + [i + 0.5, j + 0.5] * P, 4, L, 0, fs_mod2(i + j), [8, 8, 8, 8], [8])]
);
tiles = [for (t = tiling) if (cs_inside(t[0], [sheetwidth, sheetwidth], 3 * L)) t];

crease_sheet([sheetwidth, sheetwidth], flagstone_creases(tiles, shrink, rotation),
             flagstone_holes(tiles, shrink, rotation),
             sheetthickness, creasethickness, creasewidth, holediameter, mvsides, verify);
