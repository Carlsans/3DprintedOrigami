// Plate for a 220 mm square bed: 15 units (apexangle=90, edge=30), kept 10 mm
// inside the bed and 3 mm apart, as close to the centre as they go (every
// part within 125.6 mm of it). Made by tools/make_plates.py; the bed's corner is at [0, 0].
include <pyramidunit.scad>
apexangle = 90;
edge = 30;
placements = [[41.51, 47.00, 0.0], [41.51, 110.00, 0.0], [41.51, 173.00, 0.0], [75.76, 47.00, 0.0], [75.76, 110.00, 0.0], [75.76, 173.00, 0.0], [110.00, 47.00, 0.0], [110.00, 110.00, 0.0], [110.00, 173.00, 0.0], [144.24, 47.00, 0.0], [144.24, 110.00, 0.0], [144.24, 173.00, 0.0], [178.49, 47.00, 0.0], [178.49, 110.00, 0.0], [178.49, 173.00, 0.0]];
