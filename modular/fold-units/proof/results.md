# Folded twist units: every simulated test

Made by `tools/modproof.py`, each one checked by `tools/modcheck.py`. Edges 60 mm, 0.6 mm sheets, PETG as assumed in
`tools/modsim.py` (stiffness 2000 MPa, friction 0.2) unless the test says otherwise. **Not printed yet.** The limits are those of the
[twist tiles](../../twist-tiles/proof/results.md): at most 10 N of pressing, 10 N on each of two hooks, 2.5 % of bending;
no edge gaping and no corner off by 0.5 mm, without friction.

## Three units: a double pyramid

*Crease resting at* is the angle a folded unit keeps when nobody holds it, against the 109.5° it needs.

### The finished model

| Test | Edges gape (mm) | Corners off (mm) | Comes back after 5 N | Passes | Checker |
|---|--:|--:|:-:|:-:|---|
| creases right, knock 1, then all six pushes | 0.16 | 0.10 | 6 of 6 | yes | ok |
| creases right, knock 2 | 0.12 | 0.08 |  | yes | ok |
| creases right, knock 3 | 0.20 | 0.12 |  | yes | ok |
| resting 3° too open | 0.31 | 0.25 |  | yes | ok |
| 6° too open | 0.34 | 0.29 |  | yes | ok |
| 11° too open | 0.39 | 0.37 |  | yes | ok |
| 3° too closed | 0.62 | 0.36 |  | **no** | turned down: sits |
| 6° too closed | 1.05 | 0.60 |  | **no** | turned down: sits |

### Putting a unit in

The two units that are there first settle by themselves, without friction, as they would on the table; then one hand holds them as they lie.

| Test | Press (N) | Each hook (N) | Bending (%) | Edges gape after letting go (mm) | Goes home by hand | Checker (shapes, not forces) |
|---|--:|--:|--:|--:|:-:|---|
| second unit, creases right | 6.0 | 3.1 | 2.2 | 0.86 | **no** | turned down: sits |
| **last unit, creases right** | 6.2 | 6.7 | 2.2 | 0.21 | yes | ok |
| the same, finer mesh | 6.3 | 6.7 | 2.1 | 0.20 | yes | ok |
| the same, coarser mesh | 5.7 | 6.8 | 2.2 | 0.20 | yes | ok |
| friction 0.15 | 6.2 | 7.6 | 2.1 | 0.21 | yes | ok |
| friction 0.3 | 6.2 | 9.9 | 2.3 | 0.21 | yes | ok |
| resting 3° too open | 6.2 | 8.6 | 2.4 | 0.39 | yes | ok |
| 6° too open | 6.7 | 22.6 | 2.5 | 0.40 | **no** | ok |
| 3° too closed | 6.2 | 7.3 | 2.0 | 0.12 | yes | ok |
| 6° too closed | 6.2 | 17.9 | 2.3 | 0.55 | **no** | turned down: sits |
| 11° too open, but the two others held in shape | 6.2 | 6.8 | 2.1 | 0.40 | yes | not run |

After the second unit the two joints are shut, but nothing keeps the two units from swinging on them: the pair has to be held.
That is why it is turned down. The third unit closes the ring.

## Twelve units: a star on an octahedron

139 mm across. The units fold the other way here, towards the smooth face, to 141°. **It goes together and sits true, but it doesn't hold**, so it
is not on the plate.

### The finished model

| Test | Edges gape (mm) | Corners off (mm) | Comes back after 5 N | Passes | Checker |
|---|--:|--:|:-:|:-:|---|
| creases right, knock 1, then all six pushes | 0.27 | 0.30 | 1 of 6 | **no** | ok |
| knock 2 | 0.25 | 0.30 |  | yes | ok |
| knock 3 | 0.20 | 0.24 |  | yes | ok |

| One unit, 5 N | Edges gape while pushed (mm) | After letting go (mm) | Back within 1 mm | Had stopped moving |
|---|--:|--:|:-:|:-:|
| pull | 3.5 | 1.9 | **no** | yes |
| push | 11.9 | 6.5 | **no** | no |
| slide | 8.3 | 4.4 | **no** | yes |
| twist | 10.1 | 4.8 | **no** | no |
| twist back | 7.8 | 0.7 | yes | no |
| lift a corner | 18.5 | 2.2 | **no** | yes |

The hooks hold: apart from one that let go in the twist, they stay within 0.3 mm. What stays open are the corners of the wings: they
spring past the small ears beside them and rest on the wrong side. That is the next thing to change in the drawing.

### Putting a unit in

The last unit with its four neighbours; the seven others are left out.

| Test | Press (N) | Each hook (N) | Bending (%) | Edges gape after letting go (mm) | Goes home by hand | Checker (shapes, not forces) |
|---|--:|--:|--:|--:|:-:|---|
| **last unit, creases right** | 6.7 | 7.3 | 2.2 | 0.24 | yes | ok |

## What was tried before

Only the last of these is the unit in `foldunit.scad`. Sizes as in the `.scad`; what isn't named had the value of that day. *Closing* and *opening*: the crease
rests past, or short of, the angle it needs by 11°.

| Model | Unit | Test | Edges gape (mm) | Passes |
|---|---|---|--:|:-:|
| 3 units | the tile's hooks and ears, `fit` -0.05 | finished, opening | 0.69 | **no** |
| 3 units | the tile's hooks and ears, `fit` -0.05 | last unit, 5.2 N to press, 6.1 N on each hook | 0.69 | **no** |
| 12 units | the tile's hooks and ears, `fit` -0.05 | finished, opening | 2.29 | **no** |
| 12 units | the tile's hooks and ears, `fit` -0.05 | last unit, 6.5 N to press, 5.6 N on each hook | 0.72 | **no** |
| 30 units | the tile's hooks and ears, `fit` -0.05 | finished, creases right | 0.47 | **no** |
| 3 units | mouth 0.35 wider, ears 3 mm high near the corner | finished | 0.32 | yes |
| 3 units | mouth 0.35 wider, ears 3 mm high near the corner | last unit, 5.5 N to press, 7.1 N on each hook | 5.45 | **no** |
| 3 units | mouth 0.5 wider, tooth 0.7 | finished | 0.39 | yes |
| 3 units | mouth 0.5 wider, tooth 0.7 | last unit, 5.5 N to press, 7.7 N on each hook | 0.38 | yes |
| 3 units | mouth 0.5 wider, tooth 0.7 | last unit, coarser mesh, 5.1 N to press, 7.8 N on each hook | 2.56 | **no** |
| 12 units | mouth 0.5 wider, tooth 0.7 | last unit, 6.7 N to press, 24.1 N on each hook | 0.83 | **no** |
| 3 units | the same, corners cut off | last unit, 4.5 N to press, 7.0 N on each hook | 0.51 | **no** |
| 3 units | the same, corners cut off | last unit, finer mesh, 5.2 N to press, 7.1 N on each hook | 5.14 | **no** |
| 3 units | ears lower on the side, `neck` 4 | last unit, 4.9 N to press, 6.8 N on each hook | 0.43 | yes |
| 3 units | ears lower on the side, `neck` 4 | last unit, finer mesh, 4.9 N to press, 6.8 N on each hook | 0.45 | **no** |
| 3 units | ears lower on the side, `neck` 4; the pair not held in shape | last unit, opening, 7.0 N to press, 36.7 N on each hook | 3.63 | **no** |
| 12 units | ears lower on the side, `neck` 4 | finished, 6° too closed | 4.96 | **no** |
| 3 units | the crease with three slots | last unit, finer mesh, 6.3 N to press, 6.7 N on each hook | 0.40 | yes |
