// Plate for a 110 mm square bed: 2 units (apexangle=120, apexangle2=72, edge=38), kept 5 mm
// inside the bed and 3 mm apart, as close to the centre as they go (every
// part within 58.0 mm of it). Made by tools/make_plates.py; the bed's corner is at [0, 0].
include <pyramidunit.scad>
apexangle = 120;
apexangle2 = 72;
edge = 38;
placements = [[37.00, 54.67, 24.0], [73.00, 55.33, 204.0]];
