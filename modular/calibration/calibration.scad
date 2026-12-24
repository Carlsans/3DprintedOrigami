// Calibration sheet: how stiff, how slippery and how springy is YOUR printed plastic?
// Print it like any other sheet, then follow calibration.pdf. The answers go into
// tools/petg.json, where the simulator of the modular designs (tools/modsim.py) reads them.
//
// A     a plain strip, 130 x 12 mm: stiffness (how far it sags). It is also the "sheet"
//       to push into the slits of B
// B     a comb of slits, 0.5 to 1.2 mm wide from the cut corner on: real slit widths
// C, C  two strips to fold in the middle, narrow groove (cut corner) and wide: springback
// D, D  two strips joined by snap tongues, each with a hole for a string: pull force
// Friction is measured with two pieces you already have (the covers that didn't work).
use <../../lib/snapjoint.scad>

sheetthickness = 0.4;
creasethickness = 0.2;
slits = [0.5, 0.6, 0.7, 0.8, 0.9, 1.0, 1.1, 1.2];
$fn = 32;

module cut_corner(s) polygon([[0, 0], [s, 0], [0, s]]);

module fold_strip(groove, mark) {
  linear_extrude(height = creasethickness) difference() { square([60, 12]); if (mark) cut_corner(5); }
  translate([0, 0, creasethickness]) linear_extrude(height = sheetthickness - creasethickness) difference() {
    square([60, 12]);
    translate([30 - groove / 2, -1]) square([groove, 14]);
    if (mark) cut_corner(5);
  }
}

module comb() linear_extrude(height = sheetthickness) difference() {
  square([24, 7 * len(slits) + 5]);
  cut_corner(5);
  for (k = [0:len(slits) - 1]) translate([5, 6 + 7 * k - slits[k] / 2]) square([14, slits[k]]);
}

module pull_strip() snap_piece([[0, 0], [50, 0], [50, 26], [0, 26]], ["snap", "edge", "edge", "edge"],
                               holes = [[25, 18]], holediameter = 6, sheetthickness = sheetthickness, creasethickness = creasethickness);

linear_extrude(height = sheetthickness) square([130, 12]);           // A
translate([0, 16]) fold_strip(0.5, true);                            // C narrow
translate([64, 16]) fold_strip(1.2, false);                          // C wide
translate([0, 41]) pull_strip();                                     // D
translate([54, 41]) pull_strip();                                    // D
translate([108, 32]) comb();                                         // B
