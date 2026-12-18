// Plate for a 110 mm square bed: 6 units (apexangle=120, apexangle2=90, edge=23), kept 5 mm
// inside the bed and 3 mm apart, as close to the centre as they go (every
// part within 56.7 mm of it). Made by tools/make_plates.py; the bed's corner is at [0, 0].
include <pyramidunit.scad>
apexangle = 120;
apexangle2 = 90;
edge = 23;
placements = [[78.66, 36.16, 226.0], [84.77, 74.78, 46.0], [50.29, 83.37, 226.0], [59.71, 26.63, 46.0], [25.23, 35.22, 226.0], [31.34, 73.84, 46.0]];
