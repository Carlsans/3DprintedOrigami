// A folded unit in the manner of a Sonobe unit: a square twist tile with a crease from
// corner to corner. In every model made of these the two sheets of a joint meet at 90
// degrees, whatever the solid, so one drawing fits them all. Only the fold differs.
// With tip above 90 it is a rhombus: lower pyramids, a flatter fold, and one angle for each solid.
//
// The crease is a dashed line: slots, and between them bridges of the first layer only.
// It takes far less force than a full crease to fold, and springs back as much less.
use <interlock.scad>

// Smooth side down.
module folded_unit(edge = 60, t = 0.6, layer = 0.3, groove = 0.8, slots = 3, bridge = 5, ends = 13, tip = 90) {
  linear_extrude(height = layer) difference() {
    children();
    crease_slots(edge, groove, slots, bridge, ends, tip);
  }
  translate([0, 0, layer / 2]) linear_extrude(height = t - layer / 2) difference() {
    children();
    square([2 * edge, groove], center = true);
  }
}

// ends: the crease stops this far from the corners of the square
module crease_slots(edge, groove, slots, bridge, ends, tip = 90) {
  long = 2 * edge * sin(tip / 2) - 1 - 2 * ends;                                // the crease, about
  pitch = (long - bridge) / max(1, slots);
  if (slots > 0) for (k = [0:slots - 1]) translate([(k - (slots - 1) / 2) * pitch, 0]) square([pitch - bridge, groove], center = true);
}
