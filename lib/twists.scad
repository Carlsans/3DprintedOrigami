// twists.scad
// A generic twist fold, used by the twist tessellations.
//
// A twist is a regular n-gon (circumradius R, first vertex at angle `phase`)
// whose edges are all folded the same way (mv), plus one pleat per edge: two
// parallel creases leaving the edge's two corners at `twistangle` from the
// edge's outward normal. Every corner is then a degree-4 vertex whose sectors
// are 360/n, 90 - twistangle, 180 - 360/n and 90 + twistangle, so Kawasaki's
// theorem holds for any n and any twistangle in (-90, 90).
//
// Pleat width = edge length * cos(twistangle) = 2 R sin(180/n) cos(twistangle).
// The sign of twistangle sets the turning direction. Twists joined by a pleat
// must turn in opposite directions, which is why the tessellations alternate them.
//
// mv is one value for every edge, or a list (mv[k] for edge k, from vertex k to
// vertex k + 1): the pleat of an edge follows that edge's kind.
//
// neighbours[k] is the centre of the twist that the pleat of edge k runs into.
// The pleat stops on the perpendicular bisector between the two centres, where
// the neighbour's own pleat meets it. undef = the pleat runs off the sheet.

use <creasesheet.scad>

function twist_vertex(center, n, R, phase, k) = center + R * cs_dir(phase + 360 * k / n);

function twist_vertices(center, n, R, phase) = [for (k = [0:n - 1]) twist_vertex(center, n, R, phase, k)];

// distance along the ray p + t u to the perpendicular bisector of c1 -> c2
function twist_ray_to_bisector(p, u, c1, c2) = let(nn = c2 - c1, m = (c1 + c2) / 2) ((m - p) * nn) / (u * nn);

function twist_creases(center, n, R, phase, twistangle, mv, neighbours, far = 1000) = [
  for (k = [0:n - 1]) let(
      a = twist_vertex(center, n, R, phase, k),
      b = twist_vertex(center, n, R, phase, k + 1),
      u = cs_dir(phase + 360 * (k + 0.5) / n + twistangle),
      nb = neighbours[k],
      ta = is_undef(nb) ? far : twist_ray_to_bisector(a, u, center, nb),
      tb = is_undef(nb) ? far : twist_ray_to_bisector(b, u, center, nb),
      // the pleat line on the narrow side of the corner is the odd one out
      // (Maekawa: 3 of one kind, 1 of the other at each corner)
      m = is_list(mv) ? mv[k] : mv,
      ma = twistangle > 0 ? -m : m
    ) each [[a, b, m], [a, a + ta * u, ma], [b, b + tb * u, -ma]]
];
