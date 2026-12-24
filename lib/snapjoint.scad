// The snap joint of the modular tiles: a tongue with a head a little wider than
// the curved slit it goes through. The head bows to pass, springs flat behind the
// slit and is then too wide to come back. The sizes are those tested by
// tools/jointtest.py (tools/joint.json): change them there first.
//
// The OUTSIDE of a model is the smooth face, printed on the glass; the grooves are
// inside. Tongues are pushed in from outside, so the last piece of a closed model
// goes in like the first. (Turned over, every piece is the mirror image of the
// drawing, so the tongues still meet the slits: turn all of them the same way.)
use <creasesheet.scad>

function sj_slit_length() = 14;
sj_sag = 2;        // the slit's middle is this much nearer to the edge than its ends
sj_rim = 3;        // from the fold line to the slit's middle
sj_gap = 1.4;      // the slit's width
sj_neck = 7;
sj_head = 14.2;
sj_necklen = 4;
sj_headlen = 4;
sj_tip = 6.3;
sj_shoulder = 1;
sj_inset = 0.3;    // tiles stop this far from the fold line: room for the tongue between them

// loose > 0: a wider, longer slit, for a printer that prints slits tight
function sj_slit(loose = 0, rim = sj_rim) = let(
    c = sj_slit_length(), R = (c * c / 4 + sj_sag * sj_sag) / (2 * sj_sag),
    a = asin(c / 2 / R), g = sj_gap / 2 + loose / 2, n = 24, da = (loose / 2) / R * 180 / PI,
    arc = function(r, k) let(t = (a + da) * (2 * k / n - 1)) [r * sin(t), rim + R - r * cos(t)])
  concat([for (k = [0:n]) arc(R + g, k)], [for (k = [n:-1:0]) arc(R - g, k)]);

// the tongue, its fold line on y = 0, pointing to +y
function sj_tongue() = let(k = sj_neck / 2, h = sj_head / 2, t = sj_tip / 2, l = sj_necklen, s = sj_shoulder)
  [[k, -1], [k, l], [h, l + s], [h, l + s + 0.8], [t, l + sj_headlen], [-t, l + sj_headlen],
   [-h, l + s + 0.8], [-h, l + s], [-k, l], [-k, -1]];

function sj_reach() = sj_necklen + sj_headlen;

function sj_place(q, p, u) = p + q[0] * u + q[1] * [-u[1], u[0]];

// A piece: P its fold-line outline (counter-clockwise, seen from the grooves);
// sides[i] is what side P[i] - P[i + 1] carries:
//   "snap"  a tongue on its first half and a slit on its second half
//   "slit"  one slit in the middle (for clips)
//   "edge"  nothing
//   "both"  as "snap", with one more slit between the two, for a cover
// creases: [p, q] fold lines inside the piece; holes: relief holes
function sj_snaps(s) = s == "snap" || s == "both";
module snap_piece(P, sides, creases = [], holes = [], sheetthickness = 0.4, creasethickness = 0.2,
                  creasewidth = 0.5, holediameter = 1.5, loose = 0, verify = false) {
  n = len(P);
  U = [for (i = [0:n - 1]) let(d = P[(i + 1) % n] - P[i]) d / norm(d)];
  L = [for (i = [0:n - 1]) norm(P[(i + 1) % n] - P[i])];
  hinges = [for (i = [0:n - 1]) if (sj_snaps(sides[i]))
    [P[i] + U[i] * (L[i] / 4 - sj_neck / 2), P[i] + U[i] * (L[i] / 4 + sj_neck / 2)]];
  for (i = [0:n - 1]) if (sj_snaps(sides[i]))
    assert(L[i] / 2 >= sj_head + 1, "side too short for a tongue and a slit");
  for (i = [0:n - 1]) if (sides[i] == "both")
    assert(L[i] > 59.99, "side too short for a tongue and two slits: 60 mm at least");

  if (verify) {
    out = [for (i = [0:n - 1]) each concat([P[i]], !sj_snaps(sides[i]) ? [] :
      [for (q = [[sj_neck / 2, 0], [sj_neck / 2, sj_necklen], [sj_head / 2, sj_necklen + sj_shoulder],
                 [sj_head / 2, sj_necklen + sj_shoulder + 0.8], [sj_tip / 2, sj_reach()], [-sj_tip / 2, sj_reach()],
                 [-sj_head / 2, sj_necklen + sj_shoulder + 0.8], [-sj_head / 2, sj_necklen + sj_shoulder],
                 [-sj_neck / 2, sj_necklen], [-sj_neck / 2, 0]])
        sj_place(q, P[i] + U[i] * L[i] / 4, -U[i])])];
    x0 = min([for (p = out) p[0]]); y0 = min([for (p = out) p[1]]);
    cs_echo([max([for (p = out) p[0]]) - x0, max([for (p = out) p[1]]) - y0], [], [], creasewidth, holediameter,
            [], sheetthickness, creasethickness);
    echo(str("CP_PARAM;ox;", cs_num(x0)));
    echo(str("CP_PARAM;oy;", cs_num(y0)));
    echo(str("CP_OUTLINE", cs_join([for (p = out) str(";", cs_num(p[0] - x0), ";", cs_num(p[1] - y0))])));
  }

  module face() {
    difference() {
      union() {
        offset(delta = -sj_inset) polygon(P);
        for (i = [0:n - 1]) if (sj_snaps(sides[i])) {
          offset(r = 0.4) offset(delta = -0.4)
            polygon([for (q = sj_tongue()) sj_place(q, P[i] + U[i] * L[i] / 4, -U[i])]);
        }
      }
      for (i = [0:n - 1]) if (sj_snaps(sides[i]) || sides[i] == "slit")
        polygon([for (q = sj_slit(loose)) sj_place(q, P[i] + U[i] * L[i] * (sj_snaps(sides[i]) ? 3 / 4 : 1 / 2), U[i])]);
      for (i = [0:n - 1]) if (sides[i] == "both")
        polygon([for (q = sj_slit(loose + sj_cover_loose, sj_cover_rim)) sj_place(q, P[i] + U[i] * sj_cover_at(L[i]), U[i])]);
      cs_holes(holes, holediameter);
    }
  }
  linear_extrude(height = creasethickness) face();
  translate([0, 0, creasethickness]) linear_extrude(height = sheetthickness - creasethickness)
    difference() { face(); cs_grooves(concat(creases, hinges), creasewidth); }
}

// where a cover's tongues are, from the start of a side
// (tools/jointtest.py --cover). Its slits are nearer to the edge and its necks shorter
// than between tiles, so that it can't lift far before its tongues hold it.
sj_cover_loose = 0.4;    // its slits are wider and longer by this
sj_cover_rim = 2;
sj_cover_necklen = 2.4;
sj_cover_hinge = 2.4;    // its tongues hang on this much of their neck, so that their folds don't push it off
function sj_cover_at(L) = L / 4 + 13;

// The smooth cover of a piece with sides "both": the same outline, grown by grow; its
// tongues fold underneath it, nearly all the way round, and go through the extra slits.
module snap_cover(P, grow = 0, sheetthickness = 0.4, creasethickness = 0.2, creasewidth = 1.1, verify = false) {
  n = len(P);
  U = [for (i = [0:n - 1]) let(d = P[(i + 1) % n] - P[i]) d / norm(d)];
  M = [for (i = [0:n - 1]) P[i] + U[i] * sj_cover_at(norm(P[(i + 1) % n] - P[i]))];
  more = grow + sj_cover_necklen - sj_necklen;
  h = sj_cover_hinge / 2; k = sj_neck / 2; y = grow + creasewidth / 2 + 0.3;       // narrow across the fold
  tongue = concat([[h, -1], [h, y], [k, y + 0.6]], [for (q = sj_tongue()) if (q[1] > 0) q + [0, more]], [[-k, y + 0.6], [-h, y], [-h, -1]]);
  T = [for (i = [0:n - 1]) [for (q = tongue) sj_place(q, M[i], -U[i])]];
  at = function(x) [for (i = [0:n - 1]) let(e = [U[i][1], -U[i][0]]) [M[i] - U[i] * sj_neck / 2 + e * x, M[i] + U[i] * sj_neck / 2 + e * x]];
  if (verify) {
    c = cos(180 / n);
    out = [for (i = [0:n - 1]) each concat([P[i] * (1 + grow / (norm(P[i]) * c))],
      [for (k = [len(T[i]) - 2:-1:1]) T[i][k]])];
    x0 = min([for (p = out) p[0]]); y0 = min([for (p = out) p[1]]);
    cs_echo([max([for (p = out) p[0]]) - x0, max([for (p = out) p[1]]) - y0], [], [], creasewidth, 0, [], sheetthickness, creasethickness);
    echo(str("CP_PARAM;ox;", cs_num(x0)));
    echo(str("CP_PARAM;oy;", cs_num(y0)));
    echo(str("CP_OUTLINE", cs_join([for (p = out) str(";", cs_num(p[0] - x0), ";", cs_num(p[1] - y0))])));
  }
  module face() {
    offset(delta = grow) polygon(P);
    for (q = T) offset(r = 0.4) offset(delta = -0.4) polygon(q);
  }
  linear_extrude(height = creasethickness) face();
  translate([0, 0, creasethickness]) linear_extrude(height = sheetthickness - creasethickness)
    difference() { face(); cs_grooves(at(grow), creasewidth); }
}

// A clip: two tongues back to back, folding along the middle.
module snap_clip(sheetthickness = 0.4, creasethickness = 0.2, creasewidth = 0.5, verify = false) {
  half = [for (q = sj_tongue()) if (q[1] > 0) q];
  out = concat(half, [for (q = half) -q]);
  if (verify) {
    cs_echo([sj_head, 2 * sj_reach()], [], [], creasewidth, 0, [], sheetthickness, creasethickness);
    echo(str("CP_PARAM;ox;", cs_num(-sj_head / 2)));
    echo(str("CP_PARAM;oy;", cs_num(-sj_reach())));
    echo(str("CP_OUTLINE", cs_join([for (p = out) str(";", cs_num(p[0] + sj_head / 2), ";", cs_num(p[1] + sj_reach()))])));
  }
  module face() offset(r = 0.4) offset(delta = -0.4) polygon(out);
  linear_extrude(height = creasethickness) face();
  translate([0, 0, creasethickness]) linear_extrude(height = sheetthickness - creasethickness)
    difference() { face(); cs_grooves([[[-sj_neck / 2, 0], [sj_neck / 2, 0]]], creasewidth); }
}

function sj_polygon(n, edge) = let(r = edge / 2 / sin(180 / n)) [for (k = [0:n - 1]) r * [cos(360 * k / n), sin(360 * k / n)]];

// one piece, or a plate of them: placements [[x, y, degrees], ...]
module snap_copies(placements) {
  if (len(placements) == 0) children();
  else for (p = placements) translate([p[0], p[1], 0]) rotate(p[2]) children();
}
