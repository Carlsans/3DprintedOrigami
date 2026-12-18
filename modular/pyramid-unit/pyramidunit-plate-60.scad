// Plate for a 110 mm square bed: 2 units (apexangle=60, edge=32), kept 5 mm
// inside the bed and 3 mm apart, as close to the centre as they go (every
// part within 64.6 mm of it). Made by tools/make_plates.py; the bed's corner is at [0, 0].
include <pyramidunit.scad>
apexangle = 60;
edge = 32;
placements = [[80.48, 54.11, 28.0], [29.52, 55.89, 28.0]];
