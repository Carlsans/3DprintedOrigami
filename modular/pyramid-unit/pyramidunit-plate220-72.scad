// Plate for a 220 mm square bed: 16 units (apexangle=72, edge=23.5), kept 10 mm
// inside the bed and 3 mm apart, as close to the centre as they go (every
// part within 123.8 mm of it). Made by tools/make_plates.py; the bed's corner is at [0, 0].
include <pyramidunit.scad>
apexangle = 72;
edge = 23.5;
placements = [[133.21, 90.04, 74.0], [86.79, 129.96, 74.0], [133.97, 133.48, 74.0], [86.03, 86.52, 74.0], [132.45, 46.61, 74.0], [87.55, 173.39, 74.0], [85.27, 43.08, 74.0], [134.73, 176.92, 74.0], [180.40, 93.56, 74.0], [39.60, 126.44, 74.0], [181.15, 137.00, 74.0], [38.85, 83.00, 74.0], [179.64, 50.13, 74.0], [40.36, 169.87, 74.0], [181.91, 180.44, 74.0], [38.09, 39.56, 74.0]];
