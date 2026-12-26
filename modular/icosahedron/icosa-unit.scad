// Folded unit for an icosahedron: 30 of these make a star on an icosahedron, about 165 mm across.
// Smaller than the units of the star of 12, and the hooks are 3.5 mm instead of 4. The two kinds don't fit each other.
// The tooth (1.3 mm) and the slit (0.8 mm) are the pair that stayed in the printed joint test.
use <../../lib/interlock.scad>
use <../../lib/foldedunit.scad>
edge = 50;
fit = 0;                   // every line moves outwards by this, mm. Lines that print fat need less than 0: icosa-try-3 has -0.08
marks = 0;                 // round holes, to tell units apart

module icosa_unit(edge = 50, fit = 0, marks = 0) difference() {
  folded_unit(edge, 0.6, 0.3, 0.8, 3, 5, 12)
    offset(delta = fit) twist2_shape(4, edge, 90, 0.6, 3.5, 2.6, 0.2, 0.5, 1.2, 1.3, 3, spread = 11, turn = 21,
                                     spare = [0.5, 1], deep = [2.5, 4], shift = -0.5);   // on two sides the way in is deeper: the last unit needs it there
  for (k = [0:1:marks - 1]) translate([(k - (marks - 1) / 2) * 6, 11, -1]) cylinder(d = 3, h = 3, $fn = 32);
}

icosa_unit(edge, fit, marks);
