// Clip tiles: plain polygons with one slit per side, joined by small loose clips.
// The tiles can be smaller than snap tiles, and a worn clip is replaced, not a
// tile. A model needs one clip per edge.
use <../../lib/snapjoint.scad>

sides = 3;             // 3, 4, 5 or 6; 0 = a clip
edge = 40;             // side length (mm); all tiles of a model share it
loose = 0;             // mm: wider slits, if the clips are hard to push in (try 0.2)
sheetthickness = 0.4;
creasethickness = 0.2;
creasewidth = 0.5;
verify = false;
placements = [];       // [[x, y, degrees], ...]: pieces on a print bed

module piece(echo_it) {
  if (sides == 0) snap_clip(sheetthickness, creasethickness, creasewidth, echo_it);
  else snap_piece(sj_polygon(sides, edge), [for (k = [1:sides]) "slit"], sheetthickness = sheetthickness,
                  creasethickness = creasethickness, creasewidth = creasewidth, loose = loose, verify = echo_it);
}
if (verify) piece(true); else snap_copies(placements) piece(false);
