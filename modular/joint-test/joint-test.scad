// Joint test, 3 x 3: nine pairs of flat pieces, each with one side of the folded unit (two hooks).
// Round holes: height of the tooth that clicks. Square holes: width of the slit.
// The two pieces of a pair are the same. Find the pair that clicks in by hand and then stays.
use <../../lib/interlock.scad>
edge = 60;
sheetthickness = 0.6;           // two layers of 0.3 mm
teeth = [1.0, 1.3, 1.6];        // 1, 2, 3 round holes. The units that came apart: 0.7
plays = [0, 0.1, 0.2];          // 1, 2, 3 square holes: the slit is wider than the sheet by this much. The units: 0.1
long = 25;                      // from the joint to the straight edge
wide = 66;
high = 33.2;

// the joint at y = 0, the hooks above
module piece(i, j) difference() {
  intersection() {
    translate([0, -edge / 2]) rotate(45) twist2_shape(4, edge, 90, sheetthickness, bite = teeth[i], play = plays[j], hooks = [0]);
    translate([-edge, -long]) square([2 * edge, 2 * edge]);
  }
  for (k = [0:i]) translate([-23 + 8 * k, 6 - long]) circle(d = 4, $fn = 32);
  for (k = [0:j]) translate([23 - 8 * k, 6 - long]) square(4, center = true);
}

linear_extrude(height = sheetthickness)
  for (i = [0:2], j = [0:2], k = [0, 1])
    translate([(j - 1) * wide, (2.5 - 2 * i - k) * high + long / 2 - 2]) piece(i, j);
