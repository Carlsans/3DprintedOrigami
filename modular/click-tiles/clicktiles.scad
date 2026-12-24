// Click tiles: smooth faces, no tabs and no slits in sight.
// On the back of a tile, every side has two blocks that lean towards each other (a
// dovetail) and a ramp between them. A wide hinge clip slides between the blocks of two
// neighbours, rides over the ramp and drops: its window catches behind the ramp.
// No bridges and no supports: the blocks lean 45 degrees. Nothing is thinner than
// 2.5 mm across, apart from the fold line.
part = "test";          // "tile", "clip", "test" (2 triangles, 1 clip), "tetrahedron" (a plate)
sides = 3;
edge = 60;              // 60 mm at least for triangles
dihedral = 70.53;       // angle between the faces of the model
play = 0.25;            // mm on each side of the clip; more if the clips are hard to push in

skin = 0.4;             // the smooth face
high = 1.2;             // the blocks and the rib, on top of it
clip = 0.8;             // thickness of a clip
crease = 0.2;           // and of its fold line
bump = 0.8;             // the ramp's height
layer = 0.2;

half = 11.5;            // from the middle of the side to the foot of a block
wall = 3;               // the blocks: width, start and end, from the edge
front = 4.5;
back = 8.5;
latch = 8.2;            // the steep end of the ramp
wide = 3.5;             // half its width
tip = 11.5;             // length of a clip on each side of its fold
rib = 2.5;              // a rib round the back keeps the face flat

function apothem() = edge / 2 / tan(180 / sides);
module outline() rotate(180 / sides - 90) circle(r = edge / 2 / sin(180 / sides), $fn = sides);
// child drawn for one side, that side on y = 0 and the tile above it
module each_side() for (k = [0:sides - 1]) rotate(k * 360 / sides) translate([0, -apothem()]) children();
module mirrored() { children(); mirror([1, 0, 0]) children(); }
// a profile [[x, z], ...] drawn out from y = a to y = b
module along(a, b) translate([0, b, 0]) rotate([90, 0, 0]) linear_extrude(height = b - a) children();

module tile() {
  reach = function(z) max(0, (skin + crease / 2 - z) / tan(dihedral / 2) - 0.1);   // the seam's mitre
  for (z = [0:layer:skin - 0.01]) translate([0, 0, z]) linear_extrude(height = layer)
    offset(delta = reach(z + layer)) outline();
  translate([0, 0, skin - 0.01]) {
    each_side() {
      mirrored() along(front, back)
        polygon([[half, 0], [half + wall, 0], [half + wall, high], [half - high, high]]);
      translate([-wide, 0, 0]) rotate([90, 0, 90]) linear_extrude(height = 2 * wide)
        polygon([[front, 0], [latch, 0], [latch, bump], [latch - 1.2, bump]]);
    }
    linear_extrude(height = high) difference() {
      offset(delta = -rib) outline();
      offset(delta = -2 * rib) outline();
      each_side() translate([-half, 0]) square([2 * half, back]);
    }
  }
}

module half_clip() difference() {
  foot = half - play;
  intersection() {
    along(0, tip) polygon([[-foot + layer, 0], [foot - layer, 0], [foot - layer, layer], [foot - clip, clip], [-foot + clip, clip], [-foot + layer, layer]]);
    linear_extrude(height = clip) polygon([[-foot, 0], [foot, 0], [foot, back], [foot - 2.5, tip], [-foot + 2.5, tip], [-foot, back]]);
  }
  translate([-wide - 0.4, front - 0.4, -1]) cube([2 * wide + 0.8, latch + play - front + 0.4, 5]);
  // the fold: open enough at the top for the two halves to close to the dihedral
  along0 = 0.6; top = along0 + (clip - crease) / tan(min(dihedral, 90) / 2);
  translate([-50, 0, 0]) rotate([90, 0, 90]) linear_extrude(height = 100)
    polygon([[-1, crease], [along0, crease], [top, clip + 0.01], [-1, clip + 0.01]]);
}
module clip() { half_clip(); mirror([0, 1, 0]) half_clip(); }

if (part == "tile") tile();
else if (part == "clip") clip();
else if (part == "test") {
  tile(); translate([edge / 2 + 5, 17.4]) rotate(60) tile();
  translate([18, -32]) clip();
} else if (part == "tetrahedron") {
  for (k = [0:3]) translate([k * (edge / 2 + 5), k % 2 * 17.4]) rotate(k % 2 * 60) tile();
  for (k = [0:5]) translate([k % 3 * 32 + 20, -33 - 27 * floor(k / 3)]) clip();
}
