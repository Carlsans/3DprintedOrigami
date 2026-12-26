// The first 3 units of the icosahedron on one plate. Drawn 0.08 mm thinner all round, for lines that print fat.
// Folded, they click together round one point: a pyramid.
use <icosa-unit.scad>
pitch = 66;
for (i = [-1:1]) translate([i * pitch, 0, 0]) icosa_unit(fit = -0.08);
