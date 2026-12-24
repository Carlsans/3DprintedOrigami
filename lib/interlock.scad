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
// the way, except a tooth just before the end: a click, and the lock.
//
// One side, its middle at 0 on the x axis, the tile below, the petal above:
//
//        ___________________
//       |       petal       |
//       |        ___________|
//       |  neck |___slit____
//   ____|       .       |\_____                 (the neighbour's neck stands in the slit)
//            tile       tooth   \___  arc
//                                   \_____/‾‾‾‾
//
// The sizes are tested by tools/modproof.py: change them there first.

tw_neck = 3;         // width of the neck, and length of the slit
tw_petal = 4;        // how far the petal stands out
tw_gap = 0.7;        // the slit, at its closed end
tw_flare = 0.4;      // and this much wider at its mouth, so that the neck finds it
tw_lock = 0.3;       // top of the tooth over the edge line: the neck must climb over it; below -1: none
tw_ramp = 2.5;       // length of the tooth
tw_deep = 0;         // the way in is this much deeper than the arc behind the tooth: on solids
                     // with wide angles the neighbour's petal leans in, petal x -cos(angle)
tw_play = 2;         // the way in is this much longer than the neighbour's petal
tw_stop = 0.05;      // play between the two necks, each side of the middle
tw_loose = 0.2;      // play between a neck and the tooth behind it
tw_inset = 0.6;      // the tile's sides stay this far inside the edges of the solid
tw_round = 1;

function tw_polygon(n, edge) = let(r = edge / 2 / sin(180 / n)) [for (k = [0:n - 1]) r * [cos(360 * k / n), sin(360 * k / n)]];

module tw_side(P, i) let(a = P[i], b = P[(i + 1) % len(P)], d = b - a)
  translate((a + b) / 2) rotate(atan2(d[1], d[0])) mirror([0, 1]) children();

module twist_shape(n, edge, neck = tw_neck, petal = tw_petal, gap = tw_gap, flare = tw_flare, lock = tw_lock, ramp = tw_ramp, deep = tw_deep,
                   play = tw_play, stop = tw_stop, loose = tw_loose, inset = tw_inset, round = tw_round) {
  P = tw_polygon(n, edge);
  r = edge / 2 / tan(180 / n);                              // from the middle of the tile to its sides
  a = neck + loose;                                         // the tooth stands here
  tail = lock > -1 ? a + ramp : a;
  end = tail + 2 * neck + play;
  function arc(x) = -gap / 2 - (x > 0 ? x * x / 2 / r : 0);
  function cut(x) = arc(x) - deep * max(0, min(1, (x - tail) / max(deep, 0.01)));
  difference() {
    offset(delta = -inset) polygon(P);
    for (i = [0:n - 1]) tw_side(P, i)
      polygon(concat([[-stop, 3], [-stop, arc(0)]], [for (k = [1:24]) let(x = end * k / 24) [x, cut(x)]], [[end, 3]]));
  }
  for (i = [0:n - 1]) tw_side(P, i) {
    translate([-neck, -inset - 1]) square([neck - stop, inset + 1 + gap]);
    difference() {
      offset(r = round) offset(delta = -round) translate([-neck, -gap / 2 - 2 * round]) square([2 * neck, petal + gap / 2 + 2 * round]);
      polygon([[-stop, -9], [-stop, gap / 2], [neck + 1, gap / 2 + flare * (neck + 1) / neck], [neck + 1, -9]]);
      translate([-3 * neck, -9]) square([9 * neck, 9 - inset]);
    }
    if (lock > -1) polygon([[a, arc(a) - 0.5], [a, lock], [a + 0.8, lock], [a + ramp, arc(a + ramp)], [a + ramp, arc(a + ramp) - 0.5]]);
  }
}
