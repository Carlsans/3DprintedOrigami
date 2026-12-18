// Plate for a 220 mm square bed: 12 units (apexangle=120, edge=38.5), kept 10 mm
// inside the bed and 3 mm apart, as close to the centre as they go (every
// part within 133.5 mm of it). Made by tools/make_plates.py; the bed's corner is at [0, 0].
include <pyramidunit.scad>
apexangle = 120;
edge = 38.5;
placements = [[182.23, 169.46, 59.0], [134.77, 170.28, 59.0], [87.34, 171.11, 59.0], [39.89, 171.94, 59.0], [181.16, 108.71, 59.0], [133.71, 109.55, 59.0], [86.28, 110.37, 59.0], [38.83, 111.20, 59.0], [180.11, 47.98, 59.0], [132.66, 48.81, 59.0], [85.22, 49.63, 59.0], [37.77, 50.46, 59.0]];
