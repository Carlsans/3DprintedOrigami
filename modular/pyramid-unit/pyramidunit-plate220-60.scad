// Plate for a 220 mm square bed: 15 units (apexangle=60, edge=24.5), kept 10 mm
// inside the bed and 3 mm apart, as close to the centre as they go (every
// part within 140.5 mm of it). Made by tools/make_plates.py; the bed's corner is at [0, 0].
include <pyramidunit.scad>
apexangle = 60;
edge = 24.5;
placements = [[191.00, 177.50, 30.0], [191.00, 110.00, 30.0], [191.00, 42.50, 30.0], [150.50, 177.50, 30.0], [150.50, 110.00, 30.0], [150.50, 42.50, 30.0], [110.00, 177.50, 30.0], [110.00, 110.00, 30.0], [110.00, 42.50, 30.0], [69.50, 177.50, 30.0], [69.50, 110.00, 30.0], [69.50, 42.50, 30.0], [29.00, 177.50, 30.0], [29.00, 110.00, 30.0], [29.00, 42.50, 30.0]];
