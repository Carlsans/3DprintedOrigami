// Click tiles: smooth faces, no slits in sight, no loose parts.
// A side has either a wide tab, folding on a crease, or a socket for the neighbour's tab:
// two blocks that lean towards each other (a dovetail) and a ramp between them. The tab
// slides between the blocks, rides over the ramp and drops: its window catches behind it.
// No bridges and no supports: the blocks lean 45 degrees.
part = "test";          // "tile", "test" (tiles 0 and 1), "rest" (tiles 2 and 3), "tetrahedron" (all four)
tabs = 0;               // for "tile": how many of its sides have a tab
sides = 3;
edge = 60;              // 60 mm at least for triangles
dihedral = 70.53;       // angle between the faces of the model
play = 0.25;            // mm on each side of a tab; more if they are hard to push in

skin = 0.4;             // the smooth face
high = 1.2;             // the blocks and the rib, on top of it
tab = 0.8;              // thickness of a tab
crease = 0.2;           // and of its fold line
ramp = 1.2;             // the ramp's height: more than a tab, even one lifted by its play
lean = 0.2;             // its steep end leans over the tab
layer = 0.2;

half = 11.5;            // from the middle of the side to the foot of a block
wall = 3;               // the blocks: width, start and end, from the edge
front = 4.5;
back = 8.5;
latch = 8.2;            // the steep end of the ramp
wide = 5;               // half its width
tip = 11.5;             // where a tab ends
rib = 2.5;              // a rib round the back keeps the face flat

function apothem() = edge / 2 / tan(180 / sides);
// Faces meet in the plane of the crease of a tab lying on the skin of a socket. A tab's own
// crease is one skin further out, so its fold is this far outside the edge ...
fold = -skin / tan(dihedral);
// ... and this far, along the tab, from the edge of the socket's tile
start = skin / sin(dihedral);
// a socket's side reaches out until it is nearly level with the neighbour's smooth face
reach = (skin + crease / 2 + crease / 2 * cos(dihedral)) / sin(dihedral) - 0.15;

module side(k) rotate(k * 360 / sides) translate([0, -apothem()]) children();
module outline(n, grow = 0) intersection_for(k = [0:sides - 1])
  side(k) translate([-2 * edge, k < n ? 0 : -grow]) square([4 * edge, 4 * edge]);
module mirrored() { children(); mirror([1, 0, 0]) children(); }
module along(a, b) translate([0, b, 0]) rotate([90, 0, 0]) linear_extrude(height = b - a) children();
module across(w) translate([-w, 0, 0]) rotate([90, 0, 90]) linear_extrude(height = 2 * w) children();

module socket() {
  mirrored() along(front, back)
    polygon([[half, 0], [half + wall, 0], [half + wall, high], [half - high, high]]);
  across(wide) polygon([[front, 0], [latch, 0], [latch + lean, ramp], [latch - 1.2, ramp]]);
}

// drawn as it lies in a socket: y from the edge of the socket's tile, z from its skin
module tongue() difference() {
  foot = half - play;
  intersection() {
    along(-start, tip) polygon([[-foot + layer, 0], [foot - layer, 0], [foot - layer, layer], [foot - tab, tab], [-foot + tab, tab], [-foot + layer, layer]]);
    linear_extrude(height = tab) polygon([[-foot, -start], [foot, -start], [foot, back], [foot - 2.5, tip], [-foot + 2.5, tip], [-foot, back]]);
  }
  across(wide + 0.4) polygon([[front - 0.4, -1], [latch + play, -1], [latch + play, 0], [latch + play + lean * tab / ramp, tab], [latch + play + lean, 3], [front - 0.4, 3]]);
  // the fold: open enough for the tab to close to the dihedral
  across(50) polygon([[-9, crease], [0.6 - start, crease], [0.6 - start + (tab - crease) / tan(min(dihedral, 90) / 2), tab + 0.01], [-9, tab + 0.01]]);
}

// tabs on the first n sides, sockets on the others
module tile(n = 0) {
  difference() {
    linear_extrude(height = skin) outline(n, reach);
    if (n > 0) for (k = [0:n - 1]) side(k)
      translate([-half, -5, crease]) cube([2 * half, 5.5, 5]);
  }
  if (n > 0) for (k = [0:n - 1]) side(k) {
    translate([0, fold - start, 0]) mirror([0, 1, 0]) tongue();
    translate([-half + play + layer, fold - 0.01, 0]) cube([2 * (half - play - layer), 0.6 - fold, crease]);
  }
  translate([0, 0, skin - 0.01]) {
    if (n < sides) for (k = [n:sides - 1]) side(k) socket();
    linear_extrude(height = high) difference() {
      offset(delta = -rib) outline(sides);
      offset(delta = -2 * rib) outline(sides);
      if (n < sides) for (k = [n:sides - 1]) side(k) translate([-half, 0]) square([2 * half, back]);
    }
  }
}

module plate(list) for (i = [0:len(list) - 1]) translate([i % 2 * 82, -floor(i / 2) * 78, 0]) tile(list[i]);
if (part == "tile") tile(tabs);
else if (part == "test") plate([0, 1]);
else if (part == "rest") plate([2, 3]);
else if (part == "tetrahedron") plate([0, 1, 2, 3]);
