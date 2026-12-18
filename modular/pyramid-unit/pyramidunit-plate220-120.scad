// Plate for a 220 mm square bed: 16 units (apexangle=120, edge=35), kept 10 mm
// inside the bed and 3 mm apart, as close to the centre as they go (every
// part within 117.0 mm of it). Made by tools/make_plates.py; the bed's corner is at [0, 0].
include <pyramidunit.scad>
apexangle = 120;
edge = 35;
placements = [[130.05, 129.85, 4.0], [89.95, 90.05, 4.0], [132.91, 88.95, 4.0], [87.09, 130.95, 4.0], [127.19, 170.75, 4.0], [92.81, 49.15, 4.0], [46.98, 91.16, 4.0], [173.02, 128.74, 4.0], [135.77, 48.05, 4.0], [84.23, 171.85, 4.0], [44.12, 132.06, 4.0], [175.88, 87.84, 4.0], [170.15, 169.64, 4.0], [49.85, 50.26, 4.0], [178.74, 46.94, 4.0], [41.26, 172.96, 4.0]];
