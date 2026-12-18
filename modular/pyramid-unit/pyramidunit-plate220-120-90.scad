// Plate for a 220 mm square bed: 15 units (apexangle=120, apexangle2=90, edge=30.5), kept 10 mm
// inside the bed and 3 mm apart, as close to the centre as they go (every
// part within 138.2 mm of it). Made by tools/make_plates.py; the bed's corner is at [0, 0].
include <pyramidunit.scad>
apexangle = 120;
apexangle2 = 90;
edge = 30.5;
placements = [[166.99, 175.50, 224.0], [142.40, 164.03, 44.0], [98.19, 176.71, 224.0], [73.60, 165.23, 44.0], [29.39, 177.91, 224.0], [182.59, 101.01, 44.0], [138.38, 113.69, 224.0], [113.80, 102.21, 44.0], [69.59, 114.89, 224.0], [45.00, 103.41, 44.0], [178.58, 50.67, 224.0], [153.99, 39.19, 44.0], [109.78, 51.87, 224.0], [85.19, 40.40, 44.0], [40.97, 53.06, 224.0]];
