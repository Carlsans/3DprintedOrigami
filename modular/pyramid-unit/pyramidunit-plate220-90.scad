// Plate for a 220 mm square bed: 15 units (apexangle=90, edge=30.5), kept 10 mm
// inside the bed and 3 mm apart, as close to the centre as they go (every
// part within 127.6 mm of it). Made by tools/make_plates.py; the bed's corner is at [0, 0].
include <pyramidunit.scad>
apexangle = 90;
edge = 30.5;
placements = [[40.51, 46.00, 0.0], [75.26, 46.00, 0.0], [110.00, 46.00, 0.0], [144.74, 46.00, 0.0], [179.49, 46.00, 0.0], [40.51, 110.00, 0.0], [75.26, 110.00, 0.0], [110.00, 110.00, 0.0], [144.74, 110.00, 0.0], [179.49, 110.00, 0.0], [40.51, 174.00, 0.0], [75.26, 174.00, 0.0], [110.00, 174.00, 0.0], [144.74, 174.00, 0.0], [179.49, 174.00, 0.0]];
