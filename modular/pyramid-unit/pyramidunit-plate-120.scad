// Plate for a 110 mm square bed: 4 units (apexangle=120, edge=32), kept 5 mm
// inside the bed and 3 mm apart, as close to the centre as they go (every
// part within 63.1 mm of it). Made by tools/make_plates.py; the bed's corner is at [0, 0].
include <pyramidunit.scad>
apexangle = 120;
edge = 32;
placements = [[69.72, 29.50, 60.0], [29.77, 29.50, 60.0], [80.23, 80.50, 60.0], [40.28, 80.49, 60.0]];
