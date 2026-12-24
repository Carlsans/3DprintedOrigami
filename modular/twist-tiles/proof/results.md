# Twist tiles: every simulated test

Made by `tools/modproof.py`, each one checked by `tools/modcheck.py`. Edges 60 mm, 0.6 mm sheets, PETG as assumed in
`tools/modsim.py` (stiffness 2000 MPa, friction 0.2) unless the name says otherwise. 
Printed so far: the three tetrahedra (fits 0, -0.05 and -0.1), 24 December 2026.

`fit=-0.025` means every line 0.025 mm further in: slits 0.05 mm wider. `bite` is the height of the tooth.

## Against the print

Three tetrahedra were printed (`twisttiles-first-print.stl`). **All three work fine; the one with `fit=-0.05` is the best.**

| Fit | Last tile goes in, simulated | Edges gape in the hand (friction 0.2), simulated | Without friction | In print |
|---|---|--:|--:|---|
| 0 | yes: 4.8 N to press, 4.9 N on each hook | 0.41 to 0.42 mm | 0.25 to 0.51 mm | good |
| -0.05 | yes: 4.7 N to press, 4.5 N on each hook | 0.64 to 0.70 mm | 0.75 mm | **the best** |
| -0.1 | yes: 4.2 N to press, 3.2 N on each hook | 1.00 to 1.30 mm | 1.58 mm | good |

The simulator is right about the assembly. About the finished model it is stricter than the hand: the two looser ones miss its 0.5 mm
limit, and still work fine. Either their gaps don't matter, or the slits come out narrower than drawn; the gaps were not measured.
The limit stays as it is.

## The cube of the next plate

`next-print.stl`: `fit=-0.05 neck=3.5 flare=0.4 lead=2 bite=0.75`. The hand turns in steps of half a degree near home.

### Finished

| Test | Edges gape (mm) | Corners off (mm) | Comes back after 5 N | Passes | Checker |
|---|--:|--:|:-:|:-:|---|
| knock 1, then all six pushes | 0.44 | 0.30 | 6 of 6 | yes | ok |
| knock 2 | 0.45 | 0.35 |  | yes | ok |
| knock 3 | 0.49 | 0.41 |  | yes | ok |
| slits 0.1 mm narrower (`fit=0`) | 0.16 | 0.13 |  | yes | ok |
| slits 0.1 mm wider (`fit=-0.1`) | 1.16 | 0.79 |  | **no** | turned down: sits, wobble |

### Putting a tile in

| Test | Press (N) | Each hook (N) | Bending (%) | Edges gape after letting go (mm) | Goes home by hand | Checker (shapes, not forces) |
|---|--:|--:|--:|--:|:-:|---|
| tile with 1 side | 4.6 | 1.8 | 1.4 | 0.40 | yes | ok |
| 2 sides | 6.3 | 3.3 | 1.6 | 0.34 | yes | ok |
| 3 sides | 4.8 | 5.4 | 1.6 | 0.32 | yes | ok |
| **last tile, 4 sides** | 1.6 | 7.9 | 1.8 | 0.34 | yes | ok |
| the others settled by themselves first | 1.6 | 7.9 | 1.8 | 0.40 | yes | ok |
| finer mesh | 3.3 | 7.1 | 1.4 | 0.35 | yes | ok |
| coarser mesh | 1.9 | 7.8 | 1.3 | 0.32 | yes | ok |
| friction 0.15 | 1.8 | 5.9 | 1.6 | 0.33 | yes | ok |
| friction 0.3 | 1.6 | 10.7 | 1.7 | 0.37 | **no** | ok |
| slits 0.1 mm narrower | 2.5 | 12.0 | 2.1 | 0.14 | **no** | ok |
| slits 0.1 mm wider | 2.1 | 3.2 | 0.9 | 0.37 | yes | ok |

### Why not the first cube

The first drawing of the cube (`bite` 0.45 or 0.6, all else as the tetrahedron) was called ready too early. In steps of a whole degree the hand
jumped over the hardest moment; in half degrees the last tile takes:

| Sizes | Each hook (N), three meshes | Comes back after a 5 N twist |
|---|---|:-:|
| `bite=0.45` | 7.6 / 7.6 / 8.4 | **no** |
| `bite=0.6` | 15.2 / 15.4 / 15.3 | yes |
| tetrahedron, as printed | 5.4 / 5.2 / 5.1 | |

The sheet gets pinched between the tooth and the mouth of the slit just before home. A wider mouth takes the force away, and a higher
tooth then gives the hold back: that is the cube above. All tables below this line are from the older runs in whole degrees: **their forces
on the hooks can be too low by half**, their shapes are right.

## The finished model

Every tile gets a knock of 1 N any way and is let go without friction. It passes if no edge gapes and no corner is out of
place by 0.5 mm. Then one tile is pulled, pushed, slid, twisted both ways and lifted by a corner with 5 N.
The checker also asks how far a stiff tile's corner could go in the slits, whatever pushes it: 1.5 mm at most.

| Solid | Test | Sizes | Edges gape (mm) | Corners off (mm) | Comes back after 5 N | Passes | Checker |
|---|---|---|--:|--:|:-:|:-:|---|
| tetrahedron | whole | as drawn | 0.42 | 0.25 | 6 of 6 | yes | ok |
| tetrahedron | whole-finemesh | as drawn | 0.47 | 0.30 |  | yes | ok |
| tetrahedron | whole-fit-0.05 | fit=-0.05 | 0.75 | 0.46 | 5 of 6 | **no** | turned down: sits, wobble |
| tetrahedron | whole-fit-0.1 | fit=-0.1 | 1.58 | 0.99 | 1 of 6 | **no** | turned down: sits, wobble |
| tetrahedron | whole-knock2 | as drawn | 0.51 | 0.29 |  | **no** | turned down: sits |
| tetrahedron | whole-knock3 | as drawn | 0.25 | 0.25 |  | yes | ok |
| tetrahedron | whole-knock4 | as drawn | 0.36 | 0.28 |  | yes | ok |
| tetrahedron | whole-loose0.05 | fit=-0.025 | 0.62 | 0.36 |  | **no** | turned down: sits, wobble |
| tetrahedron | whole-loose0.1 | fit=-0.05 | 0.75 | 0.46 |  | **no** | turned down: sits, wobble |
| tetrahedron | whole-loose0.15 | fit=-0.075 | 1.48 | 0.86 |  | **no** | turned down: sits, wobble |
| tetrahedron | whole-soft | as drawn | 0.46 | 0.30 |  | yes | ok |
| tetrahedron | whole-stiff | as drawn | 0.46 | 0.30 |  | yes | ok |
| tetrahedron | whole-tight0.05 | fit=0.025 | 0.26 | 0.16 |  | yes | ok |
| cube | whole | bite=0.45 | 0.12 | 0.09 | 6 of 6 | yes | ok |
| cube | whole-finemesh | bite=0.45 | 0.13 | 0.09 |  | yes | ok |
| cube | whole-fit-0.05 | bite=0.45 fit=-0.05 | 0.43 | 0.32 | 4 of 6 | yes | ok |
| cube | whole-knock2 | bite=0.45 | 0.12 | 0.08 |  | yes | ok |
| cube | whole-knock2-fit-0.05 | bite=0.45 fit=-0.05 | 0.36 | 0.26 |  | yes | ok |
| cube | whole-knock3 | bite=0.45 | 0.14 | 0.12 |  | yes | ok |
| cube | whole-knock3-fit-0.05 | bite=0.45 fit=-0.05 | 0.39 | 0.35 |  | yes | ok |
| cube | whole-knock4 | bite=0.45 | 0.10 | 0.09 |  | yes | ok |
| cube | whole-loose0.05 | bite=0.45 fit=-0.025 | 0.28 | 0.20 |  | yes | ok |
| cube | whole-loose0.1 | bite=0.45 fit=-0.05 | 0.43 | 0.32 |  | yes | ok |
| cube | whole-loose0.15 | bite=0.45 fit=-0.075 | 0.61 | 0.42 |  | **no** | turned down: sits, wobble |
| cube | whole-soft | bite=0.45 | 0.12 | 0.09 |  | yes | ok |
| cube | whole-stiff | bite=0.45 | 0.12 | 0.09 |  | yes | ok |
| cube | whole-tight0.05 | bite=0.45 fit=0.025 | 0.11 | 0.08 |  | yes | ok |
| dodecahedron | whole | bite=0.6 | 0.35 | 0.35 |  | **no** | turned down: wobble |
| dodecahedron | whole-fit-0.05 | bite=0.6 fit=-0.05 | 0.57 | 0.55 |  | **no** | turned down: sits, wobble |
| dodecahedron | whole-knock2 | bite=0.6 | 0.32 | 0.33 |  | **no** | turned down: wobble |
| dodecahedron | whole-knock2-fit-0.05 | bite=0.6 fit=-0.05 | 0.59 | 0.61 |  | **no** | turned down: sits, wobble |
| octahedron | whole | bite=0.5 | 3.57 | 2.64 | 0 of 6 | **no** | turned down: sits, wobble |
| octahedron | whole-bite0.6-knock1 | bite=0.6 | 0.66 | 0.50 |  | **no** | turned down: sits, wobble |
| octahedron | whole-bite0.6-knock2 | bite=0.6 | 3.18 | 2.26 |  | **no** | turned down: sits, wobble |
| octahedron | whole-bite0.6-knock3 | bite=0.6 | 0.71 | 0.60 |  | **no** | turned down: sits, wobble |
| octahedron | whole-bite0.65-knock1 | bite=0.65 | 0.65 | 0.44 |  | **no** | turned down: sits, wobble |
| octahedron | whole-bite0.65-knock2 | bite=0.65 | 3.20 | 2.29 |  | **no** | turned down: sits, wobble |
| octahedron | whole-bite0.65-knock3 | bite=0.65 | 0.74 | 0.58 |  | **no** | turned down: sits, wobble |
| octahedron | whole-knock2 | bite=0.5 | 3.18 | 2.27 |  | **no** | turned down: sits, wobble |
| octahedron | whole-knock3 | bite=0.5 | 0.78 | 0.69 |  | **no** | turned down: sits, wobble |
| octahedron | whole-tight0.05 | bite=0.5 fit=0.025 | 3.47 | 2.89 |  | **no** | turned down: sits, wobble |
| icosahedron | whole | bite=0.9 | 2.82 | 2.57 |  | **no** | turned down: sits, wobble |
| cuboctahedron | whole | bite=0.6 | 2.88 | 1.72 |  | **no** | turned down: sits, wobble |
| icosidodecahedron | whole | bite=0.6 | 1.01 | 1.73 |  | **no** | turned down: sits, wobble |

## Putting a tile in

By hand: at most 10 N of pressing, 10 N on each of two hooks, 2.5 % of bending. *Holds* is the twist, without friction, at which
the tooth lets go again.

| Solid | Test | Sizes | Press (N) | Each hook (N) | Bending (%) | Edges gape (mm) | Holds (N mm) | Goes home by hand | Checker (shapes, not forces) |
|---|---|---|--:|--:|--:|--:|--:|:-:|---|
| tetrahedron | last | as drawn | 4.8 | 4.9 | 2.0 | 0.20 | 129 | yes | ok |
| tetrahedron | last-fit-0.05 | fit=-0.05 | 4.7 | 4.5 | 2.3 | 0.31 | 78 | yes | ok |
| tetrahedron | last-fit-0.1 | fit=-0.1 | 4.2 | 3.2 | 2.2 | 0.48 | 51 | yes | ok |
| tetrahedron | last-loose0.05 | fit=-0.025 | 4.9 | 4.4 | 2.1 | 0.27 | 120 | yes | ok |
| tetrahedron | last-loose0.15 | fit=-0.075 | 4.3 | 4.0 | 2.4 | 0.37 | 69 | yes | ok |
| tetrahedron | last-soft-slippery | as drawn | 3.7 | 5.3 | 1.9 | 0.20 | 101 | yes | ok |
| tetrahedron | last-stiff-rough | as drawn | 6.1 | 10.0 | 2.1 | 0.23 | 145 | **no** | ok |
| tetrahedron | last-tight0.05 | fit=0.025 | 4.4 | 5.7 | 2.8 | 0.26 | 122 | **no** | ok |
| tetrahedron | tile2 | as drawn | 4.9 | 2.0 | 1.8 | 0.33 | 116 | yes | ok |
| tetrahedron | tile3 | as drawn | 6.7 | 3.3 | 2.0 | 0.29 | 123 | yes | ok |
| cube | last | bite=0.45 | 3.8 | 9.4 | 2.0 | 0.09 | 130 | yes | ok |
| cube | last-fit-0.05 | bite=0.45 fit=-0.05 | 2.4 | 5.0 | 1.4 | 0.26 | 86 | yes | ok |
| cube | last-loose0.05 | bite=0.45 fit=-0.025 | 3.4 | 6.7 | 1.8 | 0.16 | 83 | yes | ok |
| cube | last-loose0.15 | bite=0.45 fit=-0.075 | 5.1 | 13.1 | 1.2 | 0.37 | 70 | **no** | ok |
| cube | last-soft-slippery | bite=0.45 | 3.9 | 4.6 | 2.0 | 0.10 | 98 | yes | ok |
| cube | last-stiff-rough | bite=0.45 | 4.3 | 20.1 | 2.2 | 0.10 | 186 | **no** | ok |
| cube | last-tight0.05 | bite=0.45 fit=0.025 | 3.7 | 16.7 | 3.4 | 0.18 | 232 | **no** | turned down: flat |
| cube | tile, 1 side | bite=0.45 | 5.9 | 2.1 | 1.6 | 0.29 | 141 | yes | ok |
| cube | tile, 2 sides | bite=0.45 | 8.1 | 4.4 | 1.8 | 0.15 | 131 | yes | ok |
| cube | tile, 3 sides | bite=0.45 | 5.4 | 6.3 | 2.1 | 0.14 | 134 | yes | ok |
| cube | tile-1sides-fit-0.05 | bite=0.45 fit=-0.05 | 4.8 | 1.4 | 1.1 | 0.34 | 75 | yes | ok |
| cube | tile-2sides-fit-0.05 | bite=0.45 fit=-0.05 | 6.5 | 2.8 | 1.3 | 0.33 | 53 | yes | ok |
| cube | tile-3sides-fit-0.05 | bite=0.45 fit=-0.05 | 4.6 | 4.3 | 1.4 | 0.31 | 56 | yes | ok |
| dodecahedron | last | bite=0.6 | 1.4 | 4.0 | 0.8 | 0.25 | 108 | yes | ok |
| dodecahedron | last-fit-0.05 | bite=0.6 fit=-0.05 | 3.7 | 12.3 | 0.6 | 0.56 |  | **no** | turned down: sits |
| dodecahedron | tile-1sides | bite=0.6 | 5.3 | 0.9 | 0.7 | 0.67 |  | **no** | turned down: sits |
| dodecahedron | tile-1sides-fit-0.05 | bite=0.6 fit=-0.05 | 4.2 | 0.4 | 0.4 | 0.62 |  | **no** | turned down: sits |
| dodecahedron | tile-2sides | bite=0.6 | 8.0 | 2.1 | 0.8 | 0.42 | 70 | yes | ok |
| dodecahedron | tile-2sides-fit-0.05 | bite=0.6 fit=-0.05 | 5.4 | 0.9 | 0.5 | 0.55 |  | **no** | turned down: sits |
| dodecahedron | tile-3sides | bite=0.6 | 6.7 | 2.3 | 0.8 | 0.44 | 115 | yes | ok |
| dodecahedron | tile-3sides-fit-0.05 | bite=0.6 fit=-0.05 | 4.9 | 2.4 | 0.4 | 0.56 |  | **no** | turned down: sits |
| dodecahedron | tile-4sides | bite=0.6 | 3.1 | 3.9 | 0.8 | 0.28 | 132 | yes | ok |
| dodecahedron | tile-4sides-fit-0.05 | bite=0.6 fit=-0.05 | 4.2 | 6.2 | 0.5 | 0.56 |  | **no** | turned down: sits |
| octahedron | last-bite0.4 | bite=0.4 | 3.9 | 1.4 | 0.8 | 0.34 | 22 | yes | ok |
| octahedron | last-bite0.5 | bite=0.5 | 4.4 | 3.3 | 1.2 | 0.35 | 42 | yes | ok |
| octahedron | last-bite0.6 | bite=0.6 | 4.9 | 6.8 | 1.7 | 0.35 | 67 | yes | ok |
| octahedron | last-bite0.65 | bite=0.65 | 5.4 | 8.7 | 2.0 | 0.37 | 87 | yes | ok |
| icosahedron | last-bite0.9 | bite=0.9 | 4.3 | 5.5 | 1.8 | 0.53 |  | **no** | turned down: sits |
| icosahedron | last-bite1.1 | bite=1.1 | 5.3 | 7.2 | 2.0 | 0.53 |  | **no** | turned down: sits |
| icosahedron | last-tight | bite=0.9 fit=0.02 | 4.2 | 5.5 | 1.7 | 0.49 | 34 | yes | ok |
| cuboctahedron | last | bite=0.6 | 4.5 | 2.4 | 0.8 | 0.43 | 30 | yes | ok |
| icosidodecahedron | last | bite=0.6 | 0.4 | 1.9 | 0.5 | 0.26 | 32 | yes | ok |
