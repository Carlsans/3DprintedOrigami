// Flat pieces that hold each other without folds, glue or pockets.
//
// Twist tiles: a polygon with one petal on every side. The petal crosses the neighbour's
// plane along the edge of the solid. Half of its foot is a neck, fixed to the tile; the
// other half is cut free by a slit. The neighbour is the same the other way round, so
// each neck stands in the other tile's slit.
//
// To put a tile in: lay it over its place, turned, press it down and twist it home, all
// sides at once. Seen from the tile, a neighbour's neck then moves on an arc round the
// middle of the tile. The tile is cut back along that arc (x^2 / 2r), so nothing is in
// the way until the end, where the neck climbs over a low tooth: a click, and the lock.
//
// One side, its middle at 0 on the x axis, the tile below, the petal above:
//
//        ___________________
//       |       petal       |
//       |        ________  /    lead: a corner cut off, a funnel for the neck
//       |  neck |___slit_\/
//   ____|               ____                      ______
//                      |tooth\__                 |
//             tile              \___  arc        |
//                                   \____________|
//                                       way in
//
// Joints in the middle of the sides alone leave the tiles of an octahedron or icosahedron
// free to turn (3 to a tile are too few), so every side also has an ear near one corner: the
// neighbour's edge leans against it. It stands where the neighbour's edge comes from inside
// when that tile is twisted home, so it is never in the way.
//
// Two sheets that cross at an angle need a wider slit than their thickness, the wider the
// further the angle is from 90 degrees: tw_need(). The slit, the tooth, the way in and the
// sides of the tile all follow from it, so one drawing serves every solid.
//
// The sizes are tested by tools/modproof.py: change them there first.

tw_neck = 3;         // width of the neck, and length of the slit
tw_petal = 2.6;      // width of the petal beyond the slit
tw_play = 0.1;       // the slit is this much wider than the sheets need, at its closed end
tw_flare = 0.2;      // and this much wider still at its mouth
tw_lead = 1;         // the corner cut off the petal at the mouth of the slit
tw_bite = 0.7;       // how far the tooth stands in the neighbour's way; 0: no tooth
tw_ramp = 3;         // length of the tooth
tw_loose = 0.08;     // play between the neighbour's neck and the tooth behind it
tw_stop = 0.04;      // play between the two necks, each side of the middle
tw_room = 4;         // the way in is this much longer than the neighbour's petal
tw_ear = 4;          // width of the ear; 0: none
tw_out = 0;          // how much nearer to the corner it stands than halfway from the way in
tw_up = 1.5;         // how far it stands out over the neighbour's sheet
tw_near = 0.04;      // the sides stay this much further inside the edges than the sheets need
tw_round = 1;
tw_blunt = 0;        // cut off every corner, so that thin points can't slip past each other

function tw_polygon(n, edge) = let(r = edge / 2 / sin(180 / n)) [for (k = [0:n - 1]) r * [cos(360 * k / n), sin(360 * k / n)]];

// how much of a line across it a sheet t thick takes when it is met at this angle
function tw_need(t, angle) = t * (1 + abs(cos(angle))) / sin(angle);

// a rhombus with its crease along the x axis; tip: the angle at the two corners beside it, degrees; 90: a square
function tw_rhombus(edge, tip) = let(a = edge * sin(tip / 2), b = edge * cos(tip / 2)) [[a, 0], [0, b], [-a, 0], [0, -b]];

// at the point of the side nearest to the middle of the piece: the middle of the side, but not of a rhombus
module tw_side(P, i) let(a = P[i], b = P[(i + 1) % len(P)], d = b - a)
  translate(a - d * (a * d) / (d * d)) rotate(atan2(d[1], d[0])) mirror([0, 1]) children();

module twist_shape(n, edge, angle, t = 0.6, neck = tw_neck, petal = tw_petal, play = tw_play, flare = tw_flare, lead = tw_lead,
                   bite = tw_bite, ramp = tw_ramp, loose = tw_loose, stop = tw_stop, room = tw_room, ear = tw_ear, up = tw_up, near = tw_near, round = tw_round, out = tw_out, blunt = tw_blunt) {
  P = tw_polygon(n, edge);
  r = edge / 2 / tan(180 / n);                              // from the middle of the tile to its sides
  need = tw_need(t, angle);
  gap = need + play;
  inset = need / 2 + near;                                  // the sides stay this far inside the edges of the solid
  top = gap / 2 + petal;                                    // how far the petal stands out
  deep = angle > 90 ? 0.6 - top * cos(angle) : 0;           // the neighbour's petal leans in over the way in
  a = neck + loose;                                         // the tooth stands here
  tail = bite > 0 ? a + ramp : a;
  end = 3 * neck + room;
  lock = bite - need / 2;                                   // top of the tooth over the edge line
  function arc(x) = -gap / 2 - (x > 0 ? x * x / 2 / r : 0);
  function cut(x) = arc(x) - deep * max(0, min(1, x - tail));
  difference() {
    offset(delta = -inset) polygon(P);
    if (blunt > 0) for (k = [0:n - 1]) rotate(360 * k / n) translate([edge / 2 / sin(180 / n) - blunt, -edge]) square([2 * edge, 2 * edge]);
    for (i = [0:n - 1]) tw_side(P, i)
      polygon(concat([[-stop, 3], [-stop, arc(0)]], [for (k = [1:24]) let(x = end * k / 24) [x, cut(x)]], [[end, 3]]));
  }
  for (i = [0:n - 1]) tw_side(P, i) {
    translate([-neck, -inset - 1]) square([neck - stop, inset + 1 + gap]);
    difference() {
      offset(r = round) offset(delta = -round) translate([-neck, -gap / 2 - 2 * round]) square([2 * neck, gap / 2 + top + 2 * round]);
      polygon([[-stop, -9], [-stop, gap / 2], [neck - lead, gap / 2 + flare], [neck + 1, gap / 2 + flare + lead + 1], [neck + 1, -9]]);
      translate([-3 * neck, -9]) square([9 * neck, 9 - inset]);
    }
    if (ear > 0) offset(r = 0.6) offset(delta = -0.6) translate([(end + edge / 2) / 2 + out - ear / 2, -inset - 2]) square([ear, inset + 2 + need / 2 + up]);
    if (bite > 0) polygon([[a, arc(a) - 0.5], [a, lock], [a + 0.8, lock], [a + ramp, arc(a + ramp)], [a + ramp, arc(a + ramp) - 0.5]]);
  }
}

// The same with two hooks on every side, spread mm left and right of its middle: one hook
// alone is a pivot, two can't turn. The neighbour's necks still come in on circles round the
// middle of the tile, but not level any more: from below into the right hook (the tile is cut
// away under it), from above into the left one (its petal is higher at the mouth). turn: how far
// the tile is twisted when it is pressed down, degrees. deep: how much lower the way in is while
// the tile is still turned, for folded units: their wings can't turn as freely as flat tiles.
// hooks: only on these sides, such as [0]; without it on all. tip: a rhombus instead of a polygon;
// shift: its hooks stand this much further from the tips. deep and spare may be a pair: one
// for the first and third side, one for the second and fourth.
tw_spread = 14;
tw_turn = 20;
tw_deep = 2.5;
tw2_bite = 1.3;      // the pair that went in by hand and stayed, of the nine printed with modular/joint-test;
tw2_play = 0.2;      // with 0.7 and 0.1 two units came apart

module twist2_shape(n, edge, angle, t = 0.6, neck = 4, petal = tw_petal, play = tw2_play, flare = 0.5, lead = 1.5, bite = tw2_bite, ramp = tw_ramp,
                    loose = tw_loose, stop = tw_stop, near = tw_near, round = tw_round, spread = tw_spread, turn = tw_turn,
                    spare = 0.5, deep = tw_deep, hooks = undef, tip = undef, shift = 0) {
  P = is_undef(tip) ? tw_polygon(n, edge) : tw_rhombus(edge, tip);
  r = is_undef(tip) ? edge / 2 / tan(180 / n) : edge / 2 * sin(tip);
  need = tw_need(t, angle);
  gap = need + play;
  inset = need / 2 + near;
  function left(i) = (i % 2 == 0 ? -shift : shift) - spread;           // where the two hooks of a side stand
  function right(i) = left(i) + 2 * spread;
  function ring(x, q) = sqrt(max(0, r * r + q * q - x * x)) - r;       // height at x of the circle through (q, 0)
  function at(q, w) = [q * cos(w) + r * sin(w), r * cos(w) - q * sin(w) - r];
  lock = bite - need / 2;
  function under(i) = is_list(deep) ? deep[i % 2] : deep;
  function beside(i) = is_list(spare) ? spare[i % 2] : spare;
  function lower(w, i) = under(i) * max(0, min(1, (w - 6) / 6));      // nothing while the hooks are in their slits
  module sweep(i, a, b, from, to, up) for (k = [0:7]) hull() for (w = [from + (to - from) * k / 8, from + (to - from) * (k + 1) / 8])
    translate([0, -r]) rotate(-w) translate([a, r - gap / 2 - lower(w, i)]) square([b - a, up]);
  difference() {
    offset(delta = -inset) polygon(P);
    for (i = [0:n - 1]) let(s = right(i), room = beside(i), far = at(s + neck + room, turn + 2)) tw_side(P, i) {
      sweep(i, s - stop, s + neck + room, 0, turn + 2, 20);                // the right neck of the neighbour, all the way
      sweep(i, s - neck - room, s + neck + room, turn - 4, turn + 2, 20); // and its petal, while the tile is pressed down
      translate([left(i) - stop, -gap / 2]) square([neck + ramp, 5]);
      translate([far[0] - 1, far[1] - gap / 2 - under(i)]) square([edge, edge]);     // what is left of the corner
    }
  }
  for (i = is_undef(hooks) ? [0:n - 1] : hooks) tw_side(P, i) {
    for (m = [-1, 1]) let(p = m < 0 ? left(i) : right(i), rise = m < 0 ? ring(p + neck, p) : 0) {
      translate([p - neck, -inset - 1]) square([neck - stop, inset + 1 + gap]);
      difference() {
        offset(r = round) offset(delta = -round) translate([p - neck, -gap / 2 - 2 * round]) square([2 * neck, gap / 2 + rise + petal + gap / 2 + 2 * round]);
        polygon(concat([[p - stop, -9], [p - stop, gap / 2]], [for (k = [0:6]) let(x = p + (neck - lead) * k / 6) [x, gap / 2 + (m < 0 ? ring(x, p) : 0) + flare * k / 6]],
                       [[p + neck + 1, gap / 2 + rise + flare + lead + 1], [p + neck + 1, -9]]));
        translate([p - 3 * neck, -9]) square([9 * neck, 9 - inset]);
      }
    }
    if (bite > 0) let(a = left(i) + neck + loose) polygon([[a, -gap / 2 - 0.5], [a, lock], [a + 0.8, lock], [a + ramp, -gap / 2], [a + ramp, -gap / 2 - 0.5]]);
  }
}
