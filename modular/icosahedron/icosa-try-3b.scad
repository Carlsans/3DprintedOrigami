// Second try of the first 3 units: 0.18 mm thinner all round. The first plate (icosa-try-3, 0.08 mm) went together but needed some force.
// One round hole tells these units from the first ones.
use <icosa-unit.scad>
pitch = 66;
for (i = [-1:1]) translate([i * pitch, 0, 0]) icosa_unit(fit = -0.18, marks = 1);
