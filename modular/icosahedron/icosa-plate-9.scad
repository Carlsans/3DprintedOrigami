// A full plate: 9 units of the icosahedron, the same as the first 3 (icosa-try-3): 0.08 mm thinner all round.
// Printed three times it gives the other 27.
use <icosa-unit.scad>
pitch = 66;
for (i = [-1:1], j = [-1:1]) translate([i * pitch, j * pitch, 0]) icosa_unit(fit = -0.08);
