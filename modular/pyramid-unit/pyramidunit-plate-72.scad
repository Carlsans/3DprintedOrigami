// Plate for a 110 mm square bed: 2 units (apexangle=72, edge=30.5), kept 5 mm
// inside the bed and 3 mm apart, as close to the centre as they go (every
// part within 53.5 mm of it). Made by tools/make_plates.py; the bed's corner is at [0, 0].
include <pyramidunit.scad>
apexangle = 72;
edge = 30.5;
placements = [[76.21, 45.85, 9.0], [33.79, 64.15, 9.0]];
