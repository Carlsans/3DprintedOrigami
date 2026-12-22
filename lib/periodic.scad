// periodic.scad
// A crease pattern repeated on a lattice: one cell of crease vertices and the
// creases between them (some of them reach into the neighbouring cells), tiled
// over the sheet. crease_sheet() then clips it to the sheet.
// Used by the rigid twist tessellations, whose cells are computed by
// tools/rigidify.py (their vertex positions are what makes them fold rigidly,
// so they are data, not formulas).
//
// cell = [A, B, points, creases]
//   A, B     the lattice vectors (the cell is repeated at i * A + j * B)
//   points   the crease vertices of one cell
//   creases  [i, j, si, sj, mv]: from points[i] to points[j] + si * A + sj * B,
//            mv = 1 mountain, -1 valley
// Everything is scaled by `scale` (mm) and moved by `origin`.
use <creasesheet.scad>

// lattice coordinates of p: p = u * A + v * B
function pc_coords(A, B, p) = let(d = A[0] * B[1] - A[1] * B[0])
  [(p[0] * B[1] - p[1] * B[0]) / d, (A[0] * p[1] - A[1] * p[0]) / d];

// the cells to repeat for the sheet [0, size.x] x [0, size.y], with a margin
function pc_range(cell, scale, size, origin) = let(
    A = scale * cell[0], B = scale * cell[1],
    uv = [for (c = [[0, 0], [size[0], 0], [0, size[1]], size]) pc_coords(A, B, c - origin)])
  [floor(min([for (t = uv) t[0]])) - 2, ceil(max([for (t = uv) t[0]])) + 2,
   floor(min([for (t = uv) t[1]])) - 2, ceil(max([for (t = uv) t[1]])) + 2];

function periodic_creases(cell, scale, size, origin = [0, 0]) = let(
    A = scale * cell[0], B = scale * cell[1], P = cell[2],
    r = pc_range(cell, scale, size, origin))
  [for (i = [r[0]:r[1]]) for (j = [r[2]:r[3]]) let(o = origin + i * A + j * B)
     for (e = cell[3]) let(p = o + scale * P[e[0]], q = o + scale * P[e[1]] + e[2] * A + e[3] * B)
       if (cs_inside(p, size, norm(q - p)) || cs_inside(q, size, norm(q - p))) [p, q, e[4]]];

// the crease vertices at least `margin` inside the sheet (for the holes)
function periodic_points(cell, scale, size, origin = [0, 0], margin = 0) = let(
    A = scale * cell[0], B = scale * cell[1], r = pc_range(cell, scale, size, origin))
  [for (i = [r[0]:r[1]]) for (j = [r[2]:r[3]]) for (p = cell[2])
     let(q = origin + i * A + j * B + scale * p) if (cs_inside(q, size, -margin)) q];
