// Example: everything for one tetrahedron on one plate, 4 tiles and 4 covers.
// 70 mm sides: the slits are farther apart than on the 60 mm tiles, so the tiles
// are stiffer. See tetrahedron.png for the assembly.
use <../../lib/snapjoint.scad>

edge = 70;
loose = 0;             // mm: wider slits, if the tongues are hard to push in (try 0.2)
grow = 0.4;            // the covers reach a little farther here: a tetrahedron's edges are sharp
sheetthickness = 0.4;
creasethickness = 0.2;
part = "plate";        // or "tile", "cover"
verify = false;
tiles = [[89.46, 146.19, 66.3], [182.91, 176.47, 48.6], [38.47, 50.12, 114.3], [144.03, 138.88, 115.5]];            // [x, y, degrees] on the bed, its corner at [0, 0]
covers = [[182.44, 81.35, 168.4], [37.99, 173.83, 3.7], [86.2, 85.23, 38.7], [142.65, 43.93, 90.7]];

module tile() snap_piece(sj_polygon(3, edge), ["both", "both", "both"], sheetthickness = sheetthickness,
                         creasethickness = creasethickness, loose = loose, verify = verify);
module lid() snap_cover(sj_polygon(3, edge), grow, sheetthickness, creasethickness, verify = verify);

if (part == "tile") tile();
else if (part == "cover") lid();
else {
  snap_copies(tiles) tile();
  snap_copies(covers) lid();
}
