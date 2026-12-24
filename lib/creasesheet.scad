// creasesheet.scad
// Shared helpers that turn a crease pattern (a list of line segments) into a
// printable sheet: same concept as the other files in this folder, a thin sheet
// with half-depth grooves on the crease lines and pressure-release holes at the
// vertices where many layers meet.
//
// A crease is [[x1, y1], [x2, y2], mv]
//   mv =  1 : mountain fold, seen from the front of the folded sheet
//   mv = -1 : valley fold, seen from the front
//   mv =  0 : not assigned
// The front, the side meant to be shown, is the smooth face printed on the glass.
// Holding the sheet with its grooves towards you, you see the back: there a
// mountain (1) is folded as a valley, and a valley (-1) as a mountain. The
// guides draw the creases that way.
// The sheet spans [0, size.x] x [0, size.y]. Creases may run past the edges:
// they are clipped to the sheet.
//
// A crease may carry a fourth value, [[x1, y1], [x2, y2], mv, fold]: the part of
// a full 180 degree fold it ends at, for patterns that are meant to stay 3D
// instead of being pressed flat (0.5 = folded to 90 degrees; default 1).
// tools/verify_creases.py then doesn't ask the sheet to fold flat, and
// tools/foldsim.py folds it to that shape.
//
// The mountain/valley values are not needed to print the sheet (by default every
// groove is cut from the top, like the other files). They are used by
// tools/verify_creases.py to prove the pattern folds flat, and by mvsides=true.

// ---- vector helpers
function cs_dir(a) = [cos(a), sin(a)];
function cs_rot(v, a) = [v[0] * cos(a) - v[1] * sin(a), v[0] * sin(a) + v[1] * cos(a)];

// Clip one crease to the rectangle [0, size.x] x [0, size.y] (Liang-Barsky).
// Returns [] when nothing of it is on the sheet.
function cs_clip(c, size) = let(
    p = c[0],
    d = c[1] - c[0],
    P = [-d[0], d[0], -d[1], d[1]],
    Q = [p[0], size[0] - p[0], p[1], size[1] - p[1]],
    t0 = max(concat([0], [for (i = [0:3]) if (P[i] < 0) Q[i] / P[i]])),
    t1 = min(concat([1], [for (i = [0:3]) if (P[i] > 0) Q[i] / P[i]])),
    outside = len([for (i = [0:3]) if (P[i] == 0 && Q[i] < 0) 1]) > 0
  ) (outside || (t1 - t0) * norm(d) < 1e-6) ? [] : concat([p + t0 * d, p + t1 * d], [for (i = [2:len(c) - 1]) c[i]]);

function cs_clip_all(creases, size) =
  [for (c = creases) let(k = cs_clip(c, size)) if (len(k) >= 3) k];

function cs_inside(p, size, margin = 0) =
  p[0] >= -margin && p[0] <= size[0] + margin && p[1] >= -margin && p[1] <= size[1] + margin;

// Full-precision number for the verifier (str() alone keeps only 6 digits):
// integer part, then two 6-digit groups of decimals.
function cs_num(x) = let(f = floor(x), a = floor((x - f) * 1e6), b = round(((x - f) * 1e6 - a) * 1e6))
  str(f, ":", a, ":", b);

function cs_join(list, i = 0) = i >= len(list) ? "" : str(list[i], cs_join(list, i + 1));

module cs_echo(size, creases, holes, creasewidth, holediameter, cutouts = [],
               sheetthickness = 0.4, creasethickness = 0.2) {
  echo(str("CP_SHEET;", cs_num(size[0]), ";", cs_num(size[1]), ";",
           cs_num(creasewidth), ";", cs_num(holediameter), ";",
           cs_num(sheetthickness), ";", cs_num(creasethickness)));
  for (c = creases)
    echo(str("CP_CREASE;", cs_num(c[0][0]), ";", cs_num(c[0][1]), ";",
             cs_num(c[1][0]), ";", cs_num(c[1][1]), ";", c[2]));
  for (c = creases) if (len(c) > 3 && c[3] != 1)        // 3D patterns: where the crease stops
    echo(str("CP_FOLD;", cs_num(c[0][0]), ";", cs_num(c[0][1]), ";",
             cs_num(c[1][0]), ";", cs_num(c[1][1]), ";", cs_num(c[3])));
  for (h = holes)
    echo(str("CP_HOLE;", cs_num(h[0]), ";", cs_num(h[1])));
  for (c = cutouts)
    echo(str("CP_CUT", cs_join([for (p = c) str(";", cs_num(p[0]), ";", cs_num(p[1]))])));
}

// One groove in 2D: a strip of width w, extended by w/2 past each end so that
// grooves meeting at a vertex leave no uncut wedge.
module cs_groove(c, w)
  let(d = c[1] - c[0], t = d / norm(d) * w / 2, n = [-t[1], t[0]])
    polygon([c[0] - t - n, c[1] + t - n, c[1] + t + n, c[0] - t + n]);

module cs_grooves(creases, w) {
  for (c = creases) cs_groove(c, w);
}

module cs_holes(holes, d) {
  if (d > 0) for (h = holes) translate(h) circle(d = d, $fn = 24);
}

// The printable sheet.
//   sheetthickness  : total thickness
//   creasethickness : material left under a top groove (the hinge)
//   creasewidth     : groove width
//   holes           : points that get a pressure-release hole of holediameter
//   mvsides         : false = every groove on top (like the other files);
//                     true  = each groove on the outside of its fold: the front's
//                     valleys on top, its mountains on the bottom (the glass
//                     side, which is then no longer smooth), so it opens up
//                     instead of being crushed. Bottom grooves are
//                     creasethickness deep and leave a hinge of
//                     sheetthickness - creasethickness.
//   verify          : echo the pattern for tools/verify_creases.py
//   cutouts         : polygons cut out of the sheet (their edges are free paper edges)
//   front           : the face the mountains and valleys are seen from: "glass"
//                     (the smooth bottom), or "grooves" (the printed top) for the
//                     modular units, which hide that face inside as they fold
module crease_sheet(size, creases, holes = [], sheetthickness = 0.4, creasethickness = 0.2,
                    creasewidth = 0.5, holediameter = 3, mvsides = false, verify = false,
                    cutouts = [], front = "glass") {
  cc = cs_clip_all(creases, size);
  hh = [for (h = holes) if (cs_inside(h, size)) h];
  if (verify) cs_echo(size, cc, hh, creasewidth, holediameter, cutouts, sheetthickness, creasethickness);

  up = front == "glass" ? -1 : 1;          // the front's folds whose outside is the printed top
  top = [for (c = cc) if (!mvsides || up * c[2] >= 0) c];
  bottom = [for (c = cc) if (mvsides && up * c[2] < 0) c];

  // lower layer: the hinge under the top grooves
  linear_extrude(height = creasethickness)
    difference() {
      square(size);
      cs_grooves(bottom, creasewidth);
      cs_holes(hh, holediameter);
      for (c = cutouts) polygon(c);
    }
  // upper layer: the grooves are the gaps in it
  translate([0, 0, creasethickness])
    linear_extrude(height = sheetthickness - creasethickness)
      difference() {
        square(size);
        cs_grooves(top, creasewidth);
        cs_holes(hh, holediameter);
        for (c = cutouts) polygon(c);
      }
}

// 2D drawing of the pattern, handy for checking it on screen:
// mountains red, valleys blue, unassigned grey.
module crease_pattern_2d(size, creases, linewidth = 0.4) {
  cc = cs_clip_all(creases, size);
  color("black") difference() { square(size); offset(delta = -linewidth) square(size); }
  for (c = cc)
    color(c[2] > 0 ? "red" : c[2] < 0 ? "blue" : "grey") cs_groove(c, linewidth);
}
