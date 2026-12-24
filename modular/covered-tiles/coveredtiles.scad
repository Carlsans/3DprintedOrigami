// Covered tiles: snap tiles whose joints don't show. Every face is two pieces: a
// tile, joined to its neighbours exactly like the snap tiles, and a smooth cover
// that snaps onto it from outside and hides the tongues and slits. The cover's own
// tongues fold underneath it.
use <../../lib/snapjoint.scad>

sides = 3;             // 3, 4, 5 or 6; 0 = the test: a tile strip and its cover
cover = false;         // false = the tile, true = its cover
edge = 60;             // side length (mm), 60 at least; all pieces of a model share it
loose = 0;             // mm: wider slits, if the test is hard to push in (try 0.2)
// How far the cover reaches past its tile's fold line. Covers lie on top, so there is
// some room between them at the model's edges: these sizes fit every regular solid.
// A flat surface needs -0.15.
grow = sides == 3 ? 0.13 : sides == 6 ? 0.1 : 0.2;
sheetthickness = 0.4;
creasethickness = 0.2;
verify = false;
placements = [];       // [[x, y, degrees], ...]: pieces on a print bed

module piece(echo_it) {
  if (sides == 0) {
    // two strips joined along their long side like two tiles, and a cover for one of them
    strip = [[0, 0], [edge, 0], [edge, 18], [0, 18]];
    for (y = [0, 34]) translate([0, y])
      snap_piece(strip, ["both", "edge", "edge", "edge"], sheetthickness = sheetthickness, creasethickness = creasethickness, loose = loose);
    translate([0, 68]) snap_strip_cover();
  }
  else if (cover) snap_cover(sj_polygon(sides, edge), grow, sheetthickness, creasethickness, verify = echo_it);
  else snap_piece(sj_polygon(sides, edge), [for (k = [1:sides]) "both"], sheetthickness = sheetthickness,
                  creasethickness = creasethickness, loose = loose, verify = echo_it);
}
module snap_strip_cover() intersection() {          // one side of a cover, 18 mm deep
  translate([edge / 2, edge / 2]) rotate(-135) snap_cover(sj_polygon(4, edge), 0.2, sheetthickness, creasethickness);
  translate([-1, -12, -1]) cube([edge + 2, 30, 9]);
}
if (verify) piece(true); else snap_copies(placements) piece(false);
