// A packed plate: 11 units of the icosahedron, the same as the first 3 (icosa-try-3): 0.08 mm thinner all round.
// 200 x 200 mm, 1.5 mm between units. The creases lie near 0 or 90 degrees (one is 20 off): usual slicer settings.
use <icosa-unit.scad>
at = [   // x, y, turn
  [-70.666, 20.355, 182.40],
  [70.307, 69.374, 184.75],
  [-6.165, 18.680, 90.78],
  [69.605, 12.742, 190.85],
  [-4.205, -70.375, 90.78],
  [14.365, 68.127, 250.00],
  [-69.581, -70.395, 90.87],
  [27.516, -25.854, 90.78],
  [70.166, -67.771, 185.73],
  [-44.173, 69.353, 272.40],
  [-37.886, -25.842, 90.78]
];
for (p = at) translate([p[0], p[1], 0]) rotate(p[2]) icosa_unit(fit = -0.08);
