// Snap pyramids: a pyramid without its base, folded from one piece and closed by
// one snap joint. Its base sides carry the same joint as the snap tiles: put a
// pyramid instead of a tile on any face to turn a solid into a star.
use <../../lib/snapjoint.scad>

sides = 4;             // of the base: 3, 4 or 5
apexangle = 60;        // of each triangle at the tip: 60 = equilateral; smaller = a taller spike
edge = 50;             // base side (mm), the same as the tiles'
loose = 0;             // mm: wider slits, if the test pair is hard to push in (try 0.2)
sheetthickness = 0.4;
creasethickness = 0.2;
creasewidth = 0.5;
verify = false;
placements = [];       // [[x, y, degrees], ...]: pieces on a print bed

assert(sides * apexangle < 330, "too flat: lower apexangle");
leg = edge / 2 / sin(apexangle / 2);
base = [for (k = [0:sides]) leg * [cos(k * apexangle), sin(k * apexangle)]];

module piece(echo_it)
  snap_piece(concat([[0, 0]], base), [for (k = [0:sides + 1]) "snap"],
             creases = [for (k = [1:sides - 1]) [[0, 0], base[k]]], holes = [[0, 0]],
             sheetthickness = sheetthickness, creasethickness = creasethickness, creasewidth = creasewidth,
             loose = loose, verify = echo_it);
if (verify) piece(true); else snap_copies(placements) piece(false);
