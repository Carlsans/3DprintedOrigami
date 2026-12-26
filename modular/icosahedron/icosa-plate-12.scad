// A packed plate: 12 units of the icosahedron, the same as the first 3 (icosa-try-3): 0.08 mm thinner all round.
// 201.5 x 201.5 mm, at least 1 mm between units. All creases lie near 45 degrees: set the solid infill to 0 degrees in the slicer,
// so that the lines cross the creases as they do on the first plates.
use <icosa-unit.scad>
at = [   // x, y, turn
  [15.458, 27.747, 52.54],
  [-71.869, -25.678, 313.54],
  [71.540, -71.638, 309.02],
  [-43.875, 23.737, 52.34],
  [-13.353, -20.470, 313.04],
  [42.984, -26.269, 231.03],
  [-14.638, 72.104, 131.57],
  [-46.288, -71.944, 132.43],
  [72.113, 20.980, 41.58],
  [-70.363, 70.122, 301.65],
  [51.184, 70.345, 119.13],
  [12.028, -72.106, 311.56]
];
for (p = at) translate([p[0], p[1], 0]) rotate(p[2]) icosa_unit(fit = -0.08);
