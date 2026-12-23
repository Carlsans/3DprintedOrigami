// The snap joint of the modular tiles: a tongue with a head a little wider than
// the curved slit it goes through. The head bows to pass, springs flat behind the
// slit and is then too wide to come back. The sizes are those tested by
// tools/jointtest.py (tools/joint.json): change them there first.
//
// Pieces are printed with their OUTSIDE up. Tongues are pushed in from outside,
// so the last piece of a closed model goes in like the first.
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
function sj_slit(loose = 0) = let(
    c = sj_slit_length(), R = (c * c / 4 + sj_sag * sj_sag) / (2 * sj_sag),
    a = asin(c / 2 / R), g = sj_gap / 2 + loose / 2, n = 24, da = (loose / 2) / R * 180 / PI,
    arc = function(r, k) let(t = (a + da) * (2 * k / n - 1)) [r * sin(t), sj_rim + R - r * cos(t)])
  concat([for (k = [0:n]) arc(R + g, k)], [for (k = [n:-1:0]) arc(R - g, k)]);

// the tongue, its fold line on y = 0, pointing to +y
function sj_tongue() = let(k = sj_neck / 2, h = sj_head / 2, t = sj_tip / 2, l = sj_necklen, s = sj_shoulder)
  [[k, -1], [k, l], [h, l + s], [h, l + s + 0.8], [t, l + sj_headlen], [-t, l + sj_headlen],
   [-h, l + s + 0.8], [-h, l + s], [-k, l], [-k, -1]];

function sj_reach() = sj_necklen + sj_headlen;

function sj_place(q, p, u) = p + q[0] * u + q[1] * [-u[1], u[0]];

// A piece: P its fold-line outline (counter-clockwise, seen from outside);
// sides[i] is what side P[i] - P[i + 1] carries:
//   "snap"  a tongue on its first half and a slit on its second half
//   "slit"  one slit in the middle (for clips)
//   "edge"  nothing
// creases: [p, q] fold lines inside the piece; holes: relief holes
module snap_piece(P, sides, creases = [], holes = [], sheetthickness = 0.4, creasethickness = 0.2,
                  creasewidth = 0.5, holediameter = 1.5, loose = 0, verify = false) {
  n = len(P);
  U = [for (i = [0:n - 1]) let(d = P[(i + 1) % n] - P[i]) d / norm(d)];
  L = [for (i = [0:n - 1]) norm(P[(i + 1) % n] - P[i])];
  hinges = [for (i = [0:n - 1]) if (sides[i] == "snap")
    [P[i] + U[i] * (L[i] / 4 - sj_neck / 2), P[i] + U[i] * (L[i] / 4 + sj_neck / 2)]];
  for (i = [0:n - 1]) if (sides[i] == "snap")
    assert(L[i] / 2 >= sj_head + 1, "side too short for a tongue and a slit");

  if (verify) {
    out = [for (i = [0:n - 1]) each concat([P[i]], sides[i] != "snap" ? [] :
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
        for (i = [0:n - 1]) if (sides[i] == "snap") {
          offset(r = 0.4) offset(delta = -0.4)
            polygon([for (q = sj_tongue()) sj_place(q, P[i] + U[i] * L[i] / 4, -U[i])]);
        }
      }
      for (i = [0:n - 1]) if (sides[i] == "snap" || sides[i] == "slit")
        polygon([for (q = sj_slit(loose)) sj_place(q, P[i] + U[i] * L[i] * (sides[i] == "snap" ? 3 / 4 : 1 / 2), U[i])]);
      cs_holes(holes, holediameter);
    }
  }
  linear_extrude(height = creasethickness) face();
  translate([0, 0, creasethickness]) linear_extrude(height = sheetthickness - creasethickness)
    difference() { face(); cs_grooves(concat(creases, hinges), creasewidth); }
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
