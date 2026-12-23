// Snap tiles: polygons that snap together along any side. Every side carries the
// same tongue and slit, so any tile fits any other, at any angle: one set of
// tiles builds every solid whose faces are regular polygons.
use <../../lib/snapjoint.scad>

sides = 3;             // 3, 4, 5 or 6; 0 = the test pair: two strips with one joint
edge = 50;             // side length (mm), 31 at least; all tiles of a model share it
loose = 0;             // mm: wider slits, if the test pair is hard to push in (try 0.2)
sheetthickness = 0.4;
creasethickness = 0.2;
creasewidth = 0.5;
verify = false;
placements = [];       // [[x, y, degrees], ...]: pieces on a print bed

module piece(echo_it) {
  if (sides == 0)
    for (y = [0, 34]) translate([0, y])
      snap_piece([[0, 0], [edge, 0], [edge, 18], [0, 18]], ["snap", "edge", "edge", "edge"],
                 sheetthickness = sheetthickness, creasethickness = creasethickness, creasewidth = creasewidth, loose = loose);
  else
    snap_piece(sj_polygon(sides, edge), [for (k = [1:sides]) "snap"], sheetthickness = sheetthickness,
               creasethickness = creasethickness, creasewidth = creasewidth, loose = loose, verify = echo_it);
}
if (verify) piece(true); else snap_copies(placements) piece(false);
