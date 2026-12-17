// flagstones.scad
// Flagstone twist tessellations, built with the shrink-rotate method: start
// from a tiling of regular polygons (all with the same edge length L), shrink
// every tile by `shrink` and turn it by `rotation` about its own centre.
//   * the shrunk tiles stay flat and face up (the "flagstones"),
//   * every edge of the tiling becomes a pleat (a parallelogram between the two
//     shrunk copies of that edge),
//   * every vertex of the tiling becomes a twist (a polygon joining the copies
//     of that vertex in the tiles around it).
// Every twist corner then has sectors theta, psi, 180 - theta, 180 - psi
// (theta = the tile's corner angle, psi = the pleat's corner angle), so
// Kawasaki's theorem holds for any shrink and rotation.
//
// Mountain/valley: the vertices of the tiling must split into two alternating
// classes (+1/-1), which only happens when every tile has an even number of
// sides: 4.4.4.4, 6.6.6, 4.8.8 and 4.6.12 are the regular-polygon tilings that
// allow it. At each twist corner the smallest of the four sectors decides
// (big-little-big lemma):
//   * pleat corner (a pleat angle is smallest): the tile edge on the acute
//     pleat's side is opposite to the twist edge next to it, the other tile
//     edge equals the other twist edge;
//   * sharp corner (the twist's own angle is smallest, e.g. at octagons and
//     dodecagons): the two twist edges there must be opposite, and the tile's
//     two edges are equal.
// Twist edges may also change kind at a pleat corner, and around each twist
// they must change an even number of times. So each tiling names the tiles
// whose corners "flip": every sharp corner, plus one more corner when a twist
// would otherwise have an odd number. A twist edge between two flipping
// corners takes the vertex's class, any other twist edge the opposite class.
//
use <creasesheet.scad>

function fs_R(n, L) = L / (2 * sin(180 / n));
function fs_apothem(n, L) = L / (2 * tan(180 / n));
function fs_move(p, c, s, a) = c + s * cs_rot(p - c, a);
function fs_angle(u, v) = acos(max(-1, min(1, (u * v) / (norm(u) * norm(v)))));
function fs_mod2(i) = ((i % 2) + 2) % 2;

// Regular n-gon tile with edge L, vertex 0 at angle `phase`;
// nbsides[k] = number of sides of the regular tile across edge k;
// flipsides = the polygons (by number of sides) whose corners flip.
function fs_regular_tile(c, n, L, phase, parity, nbsides, flipsides = []) = let(
    verts = [for (k = [0:n - 1]) c + fs_R(n, L) * cs_dir(phase + 360 * k / n)]
  ) [c, verts, parity,
     [for (k = [0:n - 1]) let(m = (verts[k] + verts[(k + 1) % n]) / 2)
        m + (m - c) / norm(m - c) * fs_apothem(nbsides[k], L)],
     len(search(n, flipsides)) > 0,
     [for (k = [0:n - 1]) len(search(nbsides[k], flipsides)) > 0]];

// Rectangle w x h centred on c (its neighbours are the same rectangle mirrored).
function fs_rect_tile(c, w, h, parity) = let(
    verts = [c + [w, h] / 2, c + [-w, h] / 2, c + [-w, -h] / 2, c + [w, -h] / 2]
  ) [c, verts, parity, [c + [0, h], c - [w, 0], c - [0, h], c + [w, 0]],
     false, [false, false, false, false]];

// Is the twist corner at V (in a tile with corner angle t) sharp, given the
// pleat corner angle psi there?
function fs_sharp(t, psi) = 180 - t < min(psi, 180 - psi);

// For each edge V->W of the tile: the shrunk copy of the edge (one line of a
// pleat) and the twist edge at V joining this tile's copy of V to the copy in
// the neighbouring tile across the edge.
function flagstone_tile_creases(t, s, a) = let(c = t[0], n = len(t[1])) [
  for (k = [0:n - 1]) let(
      U = t[1][(k + n - 1) % n],
      V = t[1][k],
      W = t[1][(k + 1) % n],
      corner = fs_angle(W - V, U - V),
      VA = fs_move(V, c, s, a),
      WA = fs_move(W, c, s, a),
      VB = fs_move(V, t[3][k], s, a),
      cls = (t[2] + k) % 2 == 0 ? 1 : -1,
      psi = fs_angle(WA - VA, VB - VA),
      twist = t[4] && t[5][k] ? cls : -cls,
      edge = fs_sharp(corner, psi) ? (t[2] % 2 == 0 ? 1 : -1) : psi < 90 ? -twist : twist
    ) each [[VA, WA, edge], [VA, VB, twist]]
];

// Twist angle of the twists (angle between a pleat and the twist edge's
// normal) for rotation a and shrink s; the same for every regular tiling:
// cos = (cos a - s) / sqrt(1 - 2 s cos a + s^2). A single n-gon twist only
// folds flat without its layers passing through each other when this is at
// least 180 / n degrees; square and octagon flagstones follow the square
// twist's 45 exactly.
function fs_twist_angle(a, s) = acos((cos(a) - s) / sqrt(1 - 2 * s * cos(a) + s * s));

function flagstone_creases(tiles, s, a) = [for (t = tiles) each flagstone_tile_creases(t, s, a)];

// twist corners: where the pressure-release holes go
function flagstone_holes(tiles, s, a) = [for (t = tiles) for (v = t[1]) fs_move(v, t[0], s, a)];
