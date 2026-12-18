// Plate for a 220 mm square bed: 9 units (side=64.5), kept 10 mm
// inside the bed and 3 mm apart, as close to the centre as they go (every
// part within 141.1 mm of it). Made by tools/make_plates.py; the bed's corner is at [0, 0].
include <sonobe.scad>
side = 64.5;
placements = [[42.50, 42.50, 0.0], [110.00, 42.50, 0.0], [177.50, 42.50, 0.0], [42.50, 110.00, 0.0], [110.00, 110.00, 0.0], [177.50, 110.00, 0.0], [42.50, 177.50, 0.0], [110.00, 177.50, 0.0], [177.50, 177.50, 0.0]];
