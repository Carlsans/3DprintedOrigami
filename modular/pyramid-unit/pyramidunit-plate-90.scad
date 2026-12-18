// Plate for a 110 mm square bed: 6 units (apexangle=90, edge=22.5), kept 5 mm
// inside the bed and 3 mm apart, as close to the centre as they go (every
// part within 60.6 mm of it). Made by tools/make_plates.py; the bed's corner is at [0, 0].
include <pyramidunit.scad>
apexangle = 90;
edge = 22.5;
placements = [[28.26, 31.00, 0.0], [28.26, 79.00, 0.0], [55.00, 31.00, 0.0], [55.00, 79.00, 0.0], [81.74, 31.00, 0.0], [81.74, 79.00, 0.0]];
