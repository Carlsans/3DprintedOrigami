# Folded twist units: every simulated test

Made by `tools/modproof.py`, each one checked by `tools/modcheck.py`. Edges 60 mm, 0.6 mm sheets, PETG as assumed in
`tools/modsim.py` (stiffness 2000 MPa, friction 0.2) unless the test says otherwise. **Printed 2026-12-24: the units go together but don't
stay, and even two come apart.** These tests don't ask that; `tools/modshake.py` does: a pair opens at 4 to 8 N on a corner. The limits are those of the
[twist tiles](../../twist-tiles/proof/results.md): at most 10 N of pressing, 10 N on each of two hooks, 2.5 % of bending;
no edge gaping and no corner off by 0.5 mm, without friction; back within 1 mm after a push of 5 N.

The unit is [`foldunit.scad`](../foldunit.scad), with **two hooks on every side**. Its corners are cut off, so gaps are measured where the full corner
would be, carried along by the sheet beside it. That usually makes them larger than on the plastic itself.

# Version 2: tooth 1.3 mm, slit 0.8 mm

The joint that stayed in the printed joint test. Version 1, below, has a tooth and a slit of 0.7 mm. The printed slits came out tighter than drawn, so
the tests were also done with slits of 0.75 and 0.7 mm.

| Finished star, after 5 N | pull | push | slide | twist | twist back | lift a corner | At rest |
|---|--:|--:|--:|--:|--:|--:|--:|
| slit 0.8 mm: edges gape (mm) | 0.40 | 0.45 | 0.77 | 0.39 | 0.39 | 0.33 | 0.34 |
| slit 0.7 mm | 0.25 | 0.35 | 0.64 | 0.23 | 0.22 | 0.21 | 0.20 |

**The last unit into the loose star of 11**, which is knocked first (a start is one way of knocking it). The other hand cups the star and holds two units
across the gap from each other. Twisted until those two sides click, then the other two squeezed in one by one:

| Slit (mm) | Start | Twist (N on a hook) | Squeeze (N) | Edges gape (mm) | Corners off (mm) | Passes |
|---|:-:|--:|--:|--:|--:|---|
| 0.7 | 1 | 8.6 | 9 | 0.35 | 0.40 | yes |
| 0.7 | 2 | 9.6 | 10 | 0.35 | 0.41 | yes |
| 0.7 | 3 | 9.6 | 8 | 0.35 | 0.41 | yes |
| 0.75 | 1 | 8.2 | 7 | 0.43 | 0.49 | yes |
| 0.75 | 2 | 10.1 | 8 | 0.43 | 0.51 | **no**, both just over |
| 0.8, as drawn | 1 | 8.3 | 8 | 0.44 | 0.55 | **no**: corners |
| 0.8 | 2 | 9.6 | 8 | 0.44 | 0.55 | **no**: corners |
| 0.8 | 3 | 9.5 | 7 | 0.44 | 0.55 | **no**: corners |

Files: `v2-last` is slit 0.7, start 1. `v2-whole` is the finished star with slit 0.8, `v2-whole-tight` with 0.7.

What failed on the way there:

| Way of closing it | Result |
|---|---|
| star held only on its far side, twisted all the way | 12 to 20 N on a hook, and the neighbours are pulled apart (0.8 to 3.2 mm), also when the last unit has a lower tooth or none |
| the same, but twisting stopped at 7 N, then all sides squeezed | sides jump out: 3 to 22 mm in 4 of 5 runs; the fifth has its corners 0.55 mm off |
| cupped, but twisted on after the click | 16 to 44 N against the stop |
| last unit with a tooth of 0.7 mm, cupped, slit 0.8 mm | easier, 5 to 7 N to twist, but its corners are at the limit too (0.50 mm) |
| tooth 1.0 mm on all, slit 0.8 mm | 9 to 10 N; edges 0.44 to 0.51 mm, corners 0.55 to 0.58 mm |

Two and three units on their own: they hold 8 N on random corners (three and two sets of pushes). The third unit goes in with 6.2 N to press, 5.4 N on
a hook, and its edges close to 0.28 mm.

# Version 1: tooth 0.7 mm, slit 0.7 mm

## Twelve units: a star on an octahedron

139 mm across, wings at 141°. The unit is turned 19° to the left before it goes down, unless the test says otherwise.

### The finished model

| Test | Edges gape (mm) | Corners off (mm) | Comes back after 5 N | Passes | Checker |
|---|--:|--:|:-:|:-:|---|
| knock 1, then all six pushes | 0.19 | 0.20 | 6 of 6 | yes | ok |

| One unit, 5 N | Edges gape while pushed (mm) | After letting go (mm) | Back within 1 mm | Had stopped moving |
|---|--:|--:|:-:|:-:|
| pull | 1.3 | 0.25 | yes | yes |
| push | 1.4 | 0.35 | yes | yes |
| slide | 2.5 | 0.65 | yes | yes |
| twist | 2.8 | 0.23 | yes | yes |
| twist back | 2.2 | 0.22 | yes | yes |
| lift a corner | 1.7 | 0.20 | yes | yes |

### Putting a unit in

With all 11 others there: they are knocked, settle without friction and are then held only on the side away from the gap, as in
your other hand. They give way and turn along, so the last unit is twisted until it is home against its neighbours, not to a fixed angle.

| Test | Press (N) | Each hook (N) | Bending (%) | Edges gape after letting go (mm) | Goes home by hand | Checker (shapes, not forces) |
|---|--:|--:|--:|--:|:-:|---|
| **last unit, knock 1**, then 2 sides squeezed with up to 4 N | 6.6 | 5.3 | 1.5 | 0.36 | yes | ok |
| **last unit, knock 2**, then 3 sides squeezed with up to 3 N | 6.6 | 5.8 | 1.5 | 0.35 | yes | ok |

Twisting alone isn't enough here: the loose neighbours slide along, and only 1 or 2 of the 4 sides click (edges 1.1 and 1.5 mm open after
letting go). Each of the others then snaps in when finger and thumb push its two units past each other. The force counted is the largest of all.

With only the neighbours of the new unit there, each held:

| Test | Press (N) | Each hook (N) | Bending (%) | Edges gape after letting go (mm) | Goes home by hand | Checker (shapes, not forces) |
|---|--:|--:|--:|--:|:-:|---|
| second unit: 1 side | 6.6 | 1.1 | 2.3 | 0.33 | yes | turned down: sits |
| 2 sides, at one tip | 6.6 | 1.9 | 2.1 | 0.17 | yes | turned down: sits |
| 2 sides, at one end of the crease | 6.6 | 1.9 | 2.1 | 0.38 | yes | turned down: sits |
| 3 sides | 6.6 | 3.2 | 2.0 | 0.31 | yes | turned down: sits |
| last unit, 4 sides | 6.6 | 3.9 | 1.9 | 0.17 | yes | turned down: sits |
| the same, finer mesh | 6.5 | 3.9 | 1.9 | 0.17 | yes | turned down: sits |
| coarser mesh | 5.8 | 4.2 | 1.9 | 0.16 | yes | turned down: sits |
| friction 0.3 | 6.6 | 4.9 | 1.9 | 0.16 | yes | turned down: sits |
| turned only 17° | 5.9 | 3.9 | 1.7 | 0.17 | yes | turned down: sits |
| turned 21° | 7.2 | 3.8 | 2.0 | 0.16 | yes | turned down: sits |

The checker turns these down because it also asks for every corner in its final place, and a part of a star can't do that: all joints are
shut, but the units still swing on them, 1 to 2.5 mm at the corners. **A half-built star has to be held.** The last unit makes it stiff.

## Do two units hold each other? Higher teeth

`tools/modshake.py`: one unit is held, the other pushed 6 times on random corners, any way, without friction. It fails if the joint stays open.
Closing the star: the last unit against its 4 neighbours, all held, and against all 11 others, loose, with a twist and then a squeeze side by side.

| Tooth (mm) | 4 N, three sets of pushes | 8 N, three sets | Last unit, 4 sides at once (N on a hook) | Last unit into the loose star |
|---|:-:|:-:|--:|---|
| 0.7, as printed | holds in 2 of 3 | opens in all | 3.9 | 5.3 N to twist, squeezed with 2 to 4 N, 0.36 mm open: passes |
| 1.0 | holds | holds | 9.7 | 9.8 N to twist, squeezed with 4 to 5 N, 0.42 mm open: just passes |
| 1.3 | holds | holds | 14.6 | 19.6 N to twist, squeezed with 6 to 8 N, 1.12 mm open: **fails** |
| 1.6 | holds (one set) | holds (one set) | | not tested |

With slits 0.2 mm wider than drawn, the tooth of 0.7 mm opens at 2 N; 1.0 to 1.6 mm still hold 4 N (one set of pushes).

## Three units: a double pyramid

Wings at 110°, folded the other way. The first unit, below, sits a little truer in this one model.

### The finished model

| Test | Edges gape (mm) | Corners off (mm) | Comes back after 5 N | Passes | Checker |
|---|--:|--:|:-:|:-:|---|
| knock 1, then all six pushes | 0.15 | 0.09 | 6 of 6 | yes | ok |

### Putting a unit in

| Test | Press (N) | Each hook (N) | Bending (%) | Edges gape after letting go (mm) | Goes home by hand | Checker (shapes, not forces) |
|---|--:|--:|--:|--:|:-:|---|
| second unit | 5.7 | 2.1 | 1.9 | 0.58 | **no** | turned down: sits |
| last unit | 5.7 | 4.3 | 1.8 | 0.52 | **no** | turned down: sits |
| finer mesh | 5.9 | 4.3 | 1.9 | 0.54 | **no** | turned down: sits |
| coarser mesh | 5.3 | 4.3 | 2.1 | 0.57 | **no** | turned down: sits |
| friction 0.3 | 5.7 | 5.3 | 1.8 | 0.52 | **no** | turned down: sits |

## The first unit, with one hook on a side

This is the unit on `next-print.stl`: [`foldunit-one-hook.scad`](../foldunit-one-hook.scad), results in `one-hook/`. It passes as a double pyramid, not as the star.

### Three units: a double pyramid

*Crease resting at* is the angle a folded unit keeps when nobody holds it, against the 109.5° it needs.

#### The finished model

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

#### Putting a unit in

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

### Twelve units: a star on an octahedron

139 mm across. The units fold the other way here, towards the smooth face, to 141°. **It goes together and sits true, but it doesn't hold.**

#### The finished model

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

The single hook in the middle of a side is a pivot. The small ears beside it stop the neighbour one way only, so the wings turn about
the hooks the other way, and friction leaves them there. In some of the pushes corners also slipped past the ears, and in the twist one
hook let go. Smaller units (46 mm: still 1.7 mm open after a pull) and thicker sheets (0.9 mm: 0.65 mm open at rest) don't cure that; a second hook does.

#### Putting a unit in

The last unit with its four neighbours; the seven others are left out.

| Test | Press (N) | Each hook (N) | Bending (%) | Edges gape after letting go (mm) | Goes home by hand | Checker (shapes, not forces) |
|---|--:|--:|--:|--:|:-:|---|
| **last unit, creases right** | 6.7 | 7.3 | 2.2 | 0.24 | yes | ok |

### What was tried before

Only the last of these is the unit in `foldunit-one-hook.scad`. Sizes as in the `.scad`; what isn't named had the value of that day. *Closing* and *opening*: the crease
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

## Icosahedron of 30 small units (2026-12-25)

[The unit](../../icosahedron/icosa-unit.scad): sides 50 mm, hook 3.5 mm, tooth 1.3, slit play 0.2, deeper way in on the second and fourth side. Printed on 2026-12-25: 3 units drawn 0.08 mm thinner fit into each other but need some force; 0.18 mm thinner is a little loose. The full plates have 0.08. **2026-12-28: the whole ball of 30 is built and "works well".**
"Line width" is how much every line comes out fatter (+) or thinner (-) than drawn, all round.

| Test | Line width, mm | Result |
|---|--:|---|
| Last unit, four neighbours held still, sides squeezed in one by one | 0 | in: 0.09 mm open, 10.0 N on a hook, bending 1.9 % (separate checker: OK) |
| same | -0.05 | in: 0.27 mm open, 9.0 N, 1.9 % |
| same | -0.10 | in: 0.12 mm open, 6.6 N, 1.9 % |
| same | +0.03 | **not in**: 9.3 mm open |
| same, 0.3 mm more room for the tab | +0.08 | **not in**: 8.1 mm open |
| Two units, a corner pushed with 8 N, 6 times, two runs | 0 | hold, at most 0.64 mm open after |
| same | -0.05 | **one of two opens** |
| same | -0.10 | **one of two opens** |
| same | +0.03 | hold, 0.64 mm |
| Three units, same push, two runs | 0 | hold, 0.70 mm |
| same | -0.05 | hold, 0.96 mm |
| same | -0.08 | hold, 1.16 mm |
| Second unit goes in | 0 / -0.05 / -0.08 | in: 0.21 / 0.14 / 0.17 mm open, 7.4 to 7.8 N to press, 3.4 / 2.7 / 2.1 N on a hook, bending at most 2.2 % |
| Third unit goes in | 0 / -0.05 / -0.08 | in: 0.29 / 0.21 / 0.21 mm open, 7.4 to 7.8 N to press, 5.8 / 4.6 / 3.5 N on a hook, bending at most 2.4 % |
| Three units, same push, two runs | -0.14 | hold, 1.50 mm |
| same | -0.18 | hold, 1.78 mm |
| Two units, same push, two runs | -0.18 | **one of two opens** (the other 1.14 mm) |
| Second / third unit goes in | -0.18 | in: 0.17 / 0.17 mm open, 7.4 N to press, 0.9 / 1.0 N on a hook, bending 2.0 % |
| A unit with three neighbours goes in | 0 / -0.08 | in: 0.20 / 0.17 mm open, 7.4 N to press, 10.0 / 6.1 N on a hook, bending 1.8 / 1.9 %. As drawn, sides had to be squeezed in; at -0.08 twisting alone does it |
| **Last unit into a loose ball of 29**, cupped in one hand, two sides click, the other two squeezed in | 0 | in: 0.35 mm open, corners 0.47 mm out (checker: OK), 7.4 N to press, 10.0 N on a hook, bending 1.3 % |
| Finished ball, knocked with 1 N on every unit, let go without friction | 0 | **just not true**: edges 0.39 mm, corners 0.55 mm out (limit 0.5) |
| Finished ball, one unit pushed with 5 N, six ways (pull, push, slide, lift a corner, twist, twist back) | 0 | comes back every time, to 0.42 to 0.54 mm; the two twists hadn't quite come to rest |
| Last unit, four neighbours held still, sides squeezed in one by one | -0.08 | in: 0.29 mm open, 7.7 N on a hook, bending 1.9 % |
| same, but the last unit is drawn 0.1 mm thinner than the others | others +0.03, last -0.07 | in: 0.39 mm open, 10.0 N on a hook, bending 1.9 % (with an equal last unit: not in) |
| Finished ball, knocked with 1 N on every unit, let go without friction | -0.08 | **not true**: edges 0.74 mm, corners 1.07 mm out (limit 0.5) |
| Finished ball, one unit pushed with 5 N, three ways | -0.08 | pull and push come back to 0.76 and 0.86 mm; after a twist it stays 1.09 mm open: **just over the limit** (1.0) |
| Last unit into a loose ball of 29, cupped in one hand | -0.08 | all four sides click, 8.5 N to press, 6.0 N on a hook, bending 1.4 %, but it doesn't sit true: edges 0.61 mm, corners 1.06 mm out: **over the limit** (0.5; checker: turned down) |
| Last unit into a loose ball of 29, cupped in one hand | -0.04 | all four sides click, 7.9 N to press, 8.0 N on a hook, bending 1.3 %, but it doesn't sit true: edges 0.51 mm, corners 0.76 mm out: **over the limit** (0.5; separate checker: turned down) |
| same, but the last unit is drawn 0.1 mm thinner than the others | others -0.04, last -0.14 | all four sides click, 7.4 N to press, 6.0 N on a hook, bending 1.3 %, edges 0.49 mm but corners 0.80 mm out: **over the limit** (checker: turned down) |
| Finished ball, knocked with 1 N on every unit, let go without friction | -0.04 | **not true**: edges 0.58 mm, corners 0.79 mm out |
| Finished ball, one unit pushed with 5 N, three ways | -0.04 | comes back: pull 0.56, push 0.61, twist 0.81 mm (still moving a little) |
| 54 mm unit, last one into a loose ball of 29 | 0 | **not in**: two sides stay 0.6 and 1.0 mm short, 2.5 mm open after |

Not done: the loose ball with other starting positions, and with fatter lines.

## Harder models from the same unit (2026-12-28)

Unit of the icosahedron, lines 0.04 mm thinner. Shapes screened first: equal triangles, no wings crossing, and stiff as a frame of hinged triangles (smallest singular value; ball of 30: 0.77,
star of 12: 1.00). Dropped: octahedron cut into 3 (108 units), 8 soft ways.

| Model | Stiffness | Steep unit goes in, one half joined | Three units, 8 N, two runs | Last unit, four neighbours held, sides squeezed in |
|---|--:|---|---|---|
| 36, raised cube | 0.29 | 2.8 N to press, 6.0 N on a hook, 0.40 mm | hold, 0.95 mm | 4.9 N, 10.0 N, 1.3 % bending, 0.20 mm |
| 48, big octahedron | 0.30 | 2.8 N, 6.0 N, 0.38 mm | hold, 0.90 mm | 4.9 N, 9.0 N, 1.3 %, 0.26 mm |
| 90, raised dodecahedron | 0.21 | 2.8 N, 6.0 N, 0.39 mm | hold, 0.99 mm | 7.9 N, 8.9 N, 1.9 %, 0.20 mm |
| 120, big icosahedron | 0.21 | 2.8 N, 6.0 N, 0.38 mm | not run | 7.9 N, 9.0 N, 1.9 %, 0.16 mm |

A steep unit turned about the middle of its fold instead of in the plane of the joining half doesn't go in (16 to 23 N, 5 mm open, or it can't even be laid on).
A steep unit with one side: 3.5 N to press, 3.0 N on a hook, 0.37 mm open. A flat unit with three sides: 4.9 N, 9.0 N, 0.37 mm (141°) and 7.9 N, 9.0 N, 0.33 mm (112°).

### Whole models (2026-12-30)

Lines 0.04 mm thinner, creases without spring, no friction. Limits: at rest 0.5 mm at edges and corners; after a push 1.0 mm at the edges.

| | Ball of 30 | 36 | 48 | 90 |
|---|---|---|---|---|
| Knocked with 1 N on every unit, let go: edges / corners | 0.58 / 0.79 mm | 0.63 / 1.12 | 0.62 / 1.41 | 0.68 / 1.40 |
| **Sits true?** | **no** | **no** | **no** | **no** |
| One unit pushed with 5 N, let go: worst edges | 0.81 mm | 0.92 | 0.82 | 0.96 |
| the same, worst corners | 1.31 mm | 3.15 | 2.43 | 3.54 |
| while pushed, worst corners | 6.6 mm | 9.5 | 12.0 | 21.9 |
| Pushes tried | pull, push, twist | pull, push, slide, twist | push, twist | push, twist |
| Last unit into the loose model, cupped: on a hook | 8 N | 8 N | 9 N | **42 N** |
| edges / corners afterwards | 0.51 / 0.76 mm | 0.51 / 1.09 | 0.63 / 1.49 | **4.82 / 3.84** |
| **Last unit home?** | **no**, all sides click | **no**, all sides click | **no**, all sides click | **no**, forced |

Nothing came apart when pushed. The edges come back within the limit, the corners stay further out than those of the ball of 30, which works in print.
The last unit of the 90 failed because the hand went on twisting: the two held sides only clicked 6.5 degrees past home. To be repeated with a hand that stops when it gets stiff.

The separate checker (`modcheck.py`) didn't know these models until 2026-12-30, so the tables above rested on the simulator alone. It now agrees with every single
join (11 of 11: edges at most 0.40 mm, corners 0.30 mm), turns down the two that failed, and notices all six spoilt copies. Whole model of 48: turned down, sits (as above) and
wobble 1.75 mm (limit 1.5). Edges and corners of the other whole models are from its measuring part; its full run on them isn't finished. For three units alone it can't
say much: their free wings swing.

Not done: a whole model of 120; the 36 with lines 0.08 mm thinner.
