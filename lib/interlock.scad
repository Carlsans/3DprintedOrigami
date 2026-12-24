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
// the way until home. There are two tiles, alike but for what locks them:
//
//   plain   a low tooth at the end of the arc: a click, enough while you build
//   key     a wide flap over the whole way in. The neighbours' petals come up under the
//           flaps and lift them; at home they slide out from under them, and every flap
//           drops flat behind a neck. The way in bends the flaps out of the sheet, which
//           is easy; the way out would have to push them sideways in the sheet, which
//           isn't. (Narrow flaps buckle: 3 x 10 mm gave way at 2 N.)
//
// Keys go in last, and never side by side: a tile can't pass a flap that is in place
// already. Every plain tile needs one key beside it.
//
// One side of a key, its middle at 0 on the x axis, the tile below, the petal above. The
// neighbour's neck stands in the slit:
//
//        ___________________  ________________
//       |       petal       ||                |
//       |        ___________||                |
//       |  neck |___slit____ |                |
//   ____|                   ||      flap      | |_________
//                           ||                | |
//             tile          ||                | |
//                                             | |
//
// The sizes are tested by tools/modproof.py: change them there first.

tw_neck = 3;         // width of the neck, and length of the slit
tw_petal = 3;        // how far the petal stands out
tw_gap = 0.8;        // the slit, at its closed end
tw_flare = 0.4;      // and this much wider at its mouth, so that the neck finds it
tw_lead = 1;         // the corner cut off the petal at the mouth of the slit: it leads the neck in
tw_lock = 0.35;      // plain: top of the tooth over the edge line; below -1: no tooth
tw_ramp = 3;         // length of the tooth
tw_flap = 0;         // key: length of the flap beside the neck; 0: a plain tile
tw_slant = 3;        // and this much longer at its other side, where the petals come up
tw_wide = 7;         // its width
tw_tip = 1.5;        // how far it reaches past the edge of the solid: the petal of a neighbour
                     // that leans out must still come up under it
tw_slot = 0.6;       // the cuts beside it
tw_deep = 0;         // the way in is this much deeper than the arc: on solids with wide
                     // angles the neighbour's petal leans in, petal x -cos(angle)
tw_play = 4;         // the way in is this much longer than the neighbour's petal
tw_stop = 0.05;      // play between the two necks, each side of the middle
tw_loose = 0.15;     // play between a neck and the flap behind it
tw_taper = 0;        // the neck is this much wider at its foot than at its top, half of it each
                     // way (tried: it wedges the flap, but pushes the tiles of an octahedron askew)
tw_easy = 0.05;      // the tooth of a plain tile stands this much further away
tw_inset = 0.4;      // the tile's sides stay this far inside the edges of the solid: the sheets need
                     // 0.3 (0.5 on an icosahedron), and what is more than that lets tiles turn
tw_round = 1;

function tw_polygon(n, edge) = let(r = edge / 2 / sin(180 / n)) [for (k = [0:n - 1]) r * [cos(360 * k / n), sin(360 * k / n)]];

module tw_side(P, i) let(a = P[i], b = P[(i + 1) % len(P)], d = b - a)
  translate((a + b) / 2) rotate(atan2(d[1], d[0])) mirror([0, 1]) children();

module twist_shape(n, edge, neck = tw_neck, petal = tw_petal, gap = tw_gap, flare = tw_flare, lead = tw_lead, lock = tw_lock, ramp = tw_ramp,
                   flap = tw_flap, slant = tw_slant, wide = tw_wide, tip = tw_tip, slot = tw_slot, deep = tw_deep, play = tw_play,
                   stop = tw_stop, loose = tw_loose, taper = tw_taper, easy = tw_easy, inset = tw_inset, round = tw_round) {
  P = tw_polygon(n, edge);
  r = edge / 2 / tan(180 / n);                              // from the middle of the tile to its sides
  key = flap > 0;
  a = neck + loose + (key ? 0 : easy);                      // the tooth or the flap stands here
  tooth = !key && lock > -1;
  tail = tooth ? a + ramp : a;
  end = key ? a + wide + slot : 3 * neck + play;
  function arc(x) = -gap / 2 - (x > 0 ? x * x / 2 / r : 0);
  function cut(x) = arc(x) - deep * max(0, min(1, x - tail));
  difference() {
    offset(delta = -inset) polygon(P);
    for (i = [0:n - 1]) tw_side(P, i) {
      polygon(concat([[-stop, 3], [-stop, arc(0)]], [for (k = [1:24]) let(x = (key ? a : end) * k / 24) [x, key ? arc(x) : cut(x)]], [[key ? a : end, 3]]));
      if (key) polygon([[a - slot, 3], [a - slot, -flap], [a, -flap], [a + wide, -flap - slant], [end, -flap - slant], [end, 3]]);
    }
  }
  for (i = [0:n - 1]) tw_side(P, i) {
    foot = neck + taper / 2;
    top = neck - taper / 2;
    polygon([[-foot, -inset - 1], [-stop, -inset - 1], [-stop, gap], [-foot + taper * gap / petal, gap], [-foot, 0]]);
    difference() {
      offset(r = round) offset(delta = -round) polygon([[-foot, -gap / 2 - 2 * round], [-foot, 0], [-top, petal], [neck, petal], [neck, -gap / 2 - 2 * round]]);
      polygon([[-stop, -9], [-stop, gap / 2], [neck - lead, gap / 2 + flare * (neck - lead) / neck], [neck + 1, gap / 2 + flare + lead + 1], [neck + 1, -9]]);
      translate([-3 * neck, -9]) square([9 * neck, 9 - inset]);
    }
    if (tooth) polygon([[a, arc(a) - 0.5], [a, lock], [a + 0.8, lock], [a + ramp, arc(a + ramp)], [a + ramp, arc(a + ramp) - 0.5]]);
    if (key) {
      polygon([[a, -flap - 0.1], [a + wide, -flap - slant - 0.1], [a + wide, 0], [a, 0]]);
      offset(r = 0.5) offset(delta = -0.5) translate([a, -3]) square([wide, 3 + tip]);
    }
  }
}
