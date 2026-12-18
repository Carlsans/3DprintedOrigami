// Plate for a 220 mm square bed: 15 units (apexangle=120, apexangle2=72, edge=27.5), kept 10 mm
// inside the bed and 3 mm apart, as close to the centre as they go (every
// part within 126.7 mm of it). Made by tools/make_plates.py; the bed's corner is at [0, 0].
include <pyramidunit.scad>
apexangle = 120;
apexangle2 = 72;
edge = 27.5;
placements = [[154.22, 47.04, 44.0], [181.51, 53.84, 224.0], [155.30, 108.97, 44.0], [182.59, 115.77, 224.0], [156.38, 170.90, 44.0], [183.67, 177.70, 224.0], [82.51, 42.10, 44.0], [109.80, 48.90, 224.0], [83.59, 104.03, 44.0], [110.88, 110.83, 224.0], [84.67, 165.95, 44.0], [111.96, 172.76, 224.0], [38.09, 43.96, 224.0], [39.17, 105.89, 224.0], [40.25, 167.82, 224.0]];
