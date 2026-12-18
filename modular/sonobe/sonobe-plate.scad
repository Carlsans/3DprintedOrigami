// Plate for a 110 mm square bed: 4 units (side=48), kept 5 mm
// inside the bed and 3 mm apart, as close to the centre as they go (every
// part within 70.0 mm of it). Made by tools/make_plates.py; the bed's corner is at [0, 0].
include <sonobe.scad>
side = 48;
placements = [[29.50, 29.50, 0.0], [80.50, 29.50, 0.0], [29.50, 80.50, 0.0], [80.50, 80.50, 0.0]];
