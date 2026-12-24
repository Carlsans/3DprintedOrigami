// Click tiles: smooth faces, no tabs and no slits in sight.
// Every side of a tile has the same guide on its back: two flat tunnels with a wall
// between them. A hinge clip slides into the guides of two neighbours and clicks in
// both, like the buckle of a strap. The walls of the guides set the position, so the
// tiles line up. Tiles and clips print flat, without supports: the tunnels' roofs are
// bridges of 10 mm.
part = "test";          // "tile", "clip", "test" (2 triangles, 1 clip), "tetrahedron" (a plate)
sides = 3;
edge = 60;              // 60 mm at least for triangles, 40 for the others
dihedral = 70.53;       // angle between the faces of the model; 180 fits every model, with wider seams
play = 0.25;            // mm on each side of the clip; more if the clips are hard to push in

skin = 0.4;             // the smooth face
tunnel = 1.0;           // free height for the clip
roof = 0.4;
clip = 0.6;             // thickness of a clip
crease = 0.2;           // and of its fold line
creasewidth = 1.2;

front = 2.5;            // from the edge of the tile to the guide
back = 8;               // and to the end of its walls, where the clip hooks
mid = 1.5;              // half the middle wall
half = 11.5;            // from the middle of the side to the outer walls
wall = 3;
arm = 1.4;              // the springy arms of a clip
hook = 0.8;             // how far they catch behind the walls
slant = 0.3;            // the hooks lean back, so that pulling closes them
$fn = 32;

function apothem() = edge / 2 / tan(180 / sides);
module outline() rotate(180 / sides) circle(r = edge / 2 / sin(180 / sides), $fn = sides);
// child drawn for one side, that side on y = 0 and the tile above it
module each_side() for (k = [0:sides - 1]) rotate(k * 360 / sides) translate([0, -apothem()]) children();
module mirrored() { children(); mirror([1, 0]) children(); }

module walls() {
  translate([-mid, front]) square([2 * mid, back - front]);
  mirrored() polygon([[half, front], [half + wall, front], [half + wall, back - slant], [half, back]]);
}
module tile() {
  reach = function(z) max(0, (skin + 0.1 - z) / tan(dihedral / 2) - 0.1);   // the seam's mitre, one step a layer
  for (z = [0, skin / 2]) translate([0, 0, z]) linear_extrude(height = skin / 2)
    offset(delta = reach(z + skin / 2)) align() outline();
  translate([0, 0, skin - 0.01]) linear_extrude(height = tunnel + 0.01) {
    each_side() walls();
    difference() {                                   // a rib round the back keeps the face flat
      offset(delta = -front) align() outline();
      offset(delta = -front - 1.6) align() outline();
      each_side() translate([-half, 0]) square([2 * half, back]);
    }
  }
  translate([0, 0, skin + tunnel - 0.01]) linear_extrude(height = roof + 0.01) each_side()
    polygon([[-half - wall, front], [half + wall, front], [half + wall, back - slant - 0.5], [-half - wall, back - slant - 0.5]]);
}
// turn the outline so that a side lies at the bottom
module align() rotate(-90) children();

module half_clip() {
  out = half - play; in = out - arm; slot = in - hook - 0.5; y = back + play;
  mirrored() {
    polygon([[mid + play, 0], [slot, 0], [slot, 9.5], [slot - 1.5, 11], [mid + play + 1.2, 11], [mid + play, 9.8]]);
    polygon([[in, 0], [out, 0], [out, y + 0.03], [half + hook, y - slant * hook / wall], [half + hook, y + 0.5], [in + 0.5, 11], [in, 11]]);
  }
  translate([-out, 0]) square([2 * out, 1.4]);
}
module clip() difference() {
  linear_extrude(height = clip) offset(r = 0.2) offset(delta = -0.2) { half_clip(); mirror([0, 1]) half_clip(); }
  translate([-50, -creasewidth / 2, crease]) cube([100, creasewidth, 5]);
}

if (part == "tile") tile();
else if (part == "clip") clip();
else if (part == "test") {
  tile(); translate([edge / 2 + 5, 17.4]) rotate(60) tile();
  translate([18, -32]) clip();
} else if (part == "tetrahedron") {
  for (k = [0:3]) translate([k * (edge / 2 + 5), k % 2 * 17.4]) rotate(k % 2 * 60) tile();
  for (k = [0:5]) translate([k % 3 * 32 + 20, -33 - 27 * floor(k / 3)]) clip();
}
