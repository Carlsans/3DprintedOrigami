// Room test: three pairs like those of joint-test, all with the joint that stayed (tooth 1.3 mm, slit 0.8 mm).
// Only the room for the neighbour's tab differs: with too little it rides up on the tooth, and the joint sits askew.
// Round holes: 1, 2, 3 for 0.3, 0.5, 0.7 mm more room than the printed units have.
use <../../lib/interlock.scad>
edge = 60;
sheetthickness = 0.6;           // two layers of 0.3 mm
rooms = [0.3, 0.5, 0.7];
long = 25;                      // from the joint to the straight edge
wide = 66;
high = 33.2;

// the joint at y = 0, the hooks above. The room is 2 * stop + loose; it was 2 * 0.04 + 0.08
module piece(i) difference() {
  intersection() {
    translate([0, -edge / 2]) rotate(45) twist2_shape(4, edge, 90, sheetthickness, loose = rooms[i] - 0.08, stop = 0.12, near = 0.12, hooks = [0]);
    translate([-edge, -long]) square([2 * edge, 2 * edge]);
  }
  for (k = [0:i]) translate([-23 + 8 * k, 6 - long]) circle(d = 4, $fn = 32);
}

linear_extrude(height = sheetthickness)
  for (i = [0:2], k = [0, 1]) translate([(i - 1) * wide, (0.5 - k) * high + long / 2 - 2]) piece(i);
