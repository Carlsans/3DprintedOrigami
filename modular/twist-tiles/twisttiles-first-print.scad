// First test print: three tetrahedra, 4 triangles each, on one plate (200 x 200 mm).
// The rows differ only in fit. One hole: as drawn. Two: every line 0.05 mm further in.
// Three: 0.1 mm. Build one row at a time and see which one fits your printer.
use <../../lib/interlock.scad>
edge = 60;
angle = 70.53;
sheetthickness = 0.6;
fits = [0, -0.05, -0.1];
pitch = 39;
high = 61;
r = edge / 2 / sin(60);

module tile(row) difference() {
  offset(delta = fits[row]) twist_shape(3, edge, angle, sheetthickness);
  for (k = [0:row]) translate([(k - row / 2) * 8, 0]) circle(d = 4, $fn = 32);
}

linear_extrude(height = sheetthickness)
  for (row = [0:2], k = [0:3])
    translate([(k - 1.5) * pitch, (row - 1) * high + (k % 2 == 0 ? -1 : 1) * r / 4])
      rotate(k % 2 == 0 ? 90 : -90) tile(row);
