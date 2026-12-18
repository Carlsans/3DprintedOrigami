# 3D printed origami

Origami tessellations and modular origami units printed as a thin plastic
sheet (0.4 mm) with grooves on every crease (0.5 mm wide, leaving a 0.2 mm
hinge) and pressure-release holes at the vertices where many layers meet.
Print the sheet flat, then fold along the grooves. The tessellations are in
[`patterns/`](patterns), the modular units in [`modular/`](#modular-origami).

Each pattern has its own folder in [`patterns/`](patterns) containing:

* `<name>.scad`: the OpenSCAD source. Every size and angle is a parameter.
* `<name>.stl`: the default model, ready to slice.
* `<name>-guide.pdf`: a black-and-white folding guide on one US-letter sheet,
  printed on both sides.
  * **Front:** the mountain/valley crease pattern, at actual size for the
    150 mm sheets, with what was checked.
  * **Back:** 3D views of the shape while folding, the finished folded state
    (front, back, and held against the light), and how to fold it.
* `preview.png`: the picture shown below.

The print doesn't show which way each groove folds, so fold from the guide.

## Patterns

| | | |
|:-:|:-:|:-:|
| [![](patterns/miura-ori/preview.png)](patterns/miura-ori)<br>**[Miura-ori](patterns/miura-ori)**<br>the rigid-folding map fold | [![](patterns/herringbone/preview.png)](patterns/herringbone)<br>**[Herringbone](patterns/herringbone)**<br>45° Miura-ori, 200 mm | [![](patterns/arc-miura/preview.png)](patterns/arc-miura)<br>**[Arc Miura-ori](patterns/arc-miura)**<br>curls into an arch |
| [![](patterns/zigzag-miura/preview.png)](patterns/zigzag-miura)<br>**[Zigzag Miura-ori](patterns/zigzag-miura)**<br>zigzags both ways | [![](patterns/radial-miura/preview.png)](patterns/radial-miura)<br>**[Radial Miura-ori](patterns/radial-miura)**<br>a star-shaped dome (3D) | [![](patterns/yoshimura/preview.png)](patterns/yoshimura)<br>**[Yoshimura](patterns/yoshimura)**<br>vault or buckled tube (3D) |
| [![](patterns/kresling/preview.png)](patterns/kresling)<br>**[Kresling tube](patterns/kresling)**<br>twisting collapsible cylinder (3D) | [![](patterns/waterbomb/preview.png)](patterns/waterbomb)<br>**[Waterbomb](patterns/waterbomb)**<br>the magic ball pattern | [![](patterns/hypar/preview.png)](patterns/hypar)<br>**[Hypar](patterns/hypar)**<br>pleated saddle (3D) |
| [![](patterns/triangle-twist/preview.png)](patterns/triangle-twist)<br>**[Triangle twist](patterns/triangle-twist)**<br>a single twist, to start with | [![](patterns/square-twist-tessellation/preview.png)](patterns/square-twist-tessellation)<br>**[Square twists](patterns/square-twist-tessellation)**<br>twists joined by pleats | [![](patterns/triangle-twist-tessellation/preview.png)](patterns/triangle-twist-tessellation)<br>**[Triangle twists](patterns/triangle-twist-tessellation)**<br>on a triangle tiling |
| [![](patterns/hex-twist-tessellation/preview.png)](patterns/hex-twist-tessellation)<br>**[Hexagon twists](patterns/hex-twist-tessellation)**<br>hexagons and triangles | [![](patterns/flagstone-square/preview.png)](patterns/flagstone-square)<br>**[Square flagstones](patterns/flagstone-square)**<br>shrink-rotate | [![](patterns/flagstone-hexagon/preview.png)](patterns/flagstone-hexagon)<br>**[Hexagon flagstones](patterns/flagstone-hexagon)**<br>shrink-rotate |
| [![](patterns/flagstone-octagon/preview.png)](patterns/flagstone-octagon)<br>**[Octagon flagstones](patterns/flagstone-octagon)**<br>4.8.8 tiling | [![](patterns/flagstone-dodecagon/preview.png)](patterns/flagstone-dodecagon)<br>**[Dodecagon flagstones](patterns/flagstone-dodecagon)**<br>4.6.12 tiling | |

(3D) marks patterns that make a 3D shape: their layers can't all be pressed
flat. Each `.scad` file's header lists the variations that were checked; the
exact settings are in [`tools/check_all.py`](tools/check_all.py).

## Modular origami

Units printed separately and slotted together, without glue: every unit has
tabs and pockets, and each tab slides into the pocket of another unit. Each
unit has its own folder in [`modular/`](modular) with the `.scad` source, one
STL per variant, a `-guide.pdf` and `preview.png`.
* **Front of the guide:** the unit's crease pattern and step-by-step folding
  diagrams.
* **Back of the guide:** the unit folded, part of an assembly, and every
  shape it builds with the number of units.
* **The pyramid unit's guide** has four more pages for assembly. Page 2 shows
  where the pockets are (with a cross-section), the unit bent for flat faces
  and for stars, the steps and what to check when it does not hold. Pages 3
  to 5 have assembly diagrams for every unit angle. Each has the folded unit,
  a tab going into a pocket and one face drawn to its true shape. Then one of
  its shapes is built step by step in 3D. The shapes page adds a table of
  how to bend the units for each shape.

| | | |
|:-:|:-:|:-:|
| [![](modular/sonobe/preview.png)](modular/sonobe)<br>**[Sonobe unit](modular/sonobe)**<br>the classic, folded from a square | [![](modular/pyramid-unit/preview.png)](modular/pyramid-unit)<br>**[Pyramid unit](modular/pyramid-unit)**<br>Sonobe cut to shape, any face angle | |

| Unit | Shapes (units) |
|---|---|
| Sonobe (`side` = 75 mm) | Toshie's jewel (3), cube (6), stellated octahedron (12), stellated icosahedron (30) |
| Pyramid, 120° | tetrahedron (6), octahedron (12), icosahedron (30) |
| Pyramid, 90° | cube (12), stellated octahedron (12) |
| Pyramid, 72° | dodecahedron (30) |
| Pyramid, 60° | stella octangula (12), spiked icosahedron (30) |
| Pyramid, 120°/90° | cuboctahedron (24) |
| Pyramid, 120°/72° | icosidodecahedron (60) |

The pyramid unit is the Sonobe lock with the paper the square hides inside left
out. It is two layers thick at most (the Sonobe unit is four), folds with four
creases, and its triangles can have any apex angle. With 360°/n the triangles
of n units make a flat n-sided face, so the same unit builds exact Platonic
and Archimedean solids. With smaller angles it builds spiked stars. Both
files have a `copies` parameter to print several units on one plate.

To assemble a pyramid unit shape, keep the flaps outside on every shape. Each
half of a unit's diamond has a pocket: the space between the unit and its two
flaps, which meet across the diamond. The pocket opens along that half's free
side. A tab, with the flap folded on it, slides in across that side, under
both flaps, until its tip reaches the far corner and its folded edge meets the
middle line. Seen from outside, every tab points clockwise round its face.

| Shapes | Middle line | Tabs |
|---|---|---|
| Flat faces (tetrahedron, octahedron, icosahedron, cube, dodecahedron, cuboctahedron, icosidodecahedron) | Mountain, bent to the solid's dihedral angle (70.5° to 142.6°). This is against its printed groove; the hinge bends either way. | Flat |
| Stars (stellated octahedron, stella octangula, spiked icosahedron) | Valley (81° to 141°) | Folded behind (90° or 70.5°) |

### Plates for a small bed

Each unit folder also has print plates for a 110 mm square bed:
`<file>-plate[-angle].scad`, its STL and a top view of every plate,
`<file>-plates.png`. The edge of a bed is where its size, levelling and
adhesion are least certain, so every unit stays at least 5 mm inside the
bed. The units are 3 mm apart and nested as close to the centre as they go.

| | |
|:-:|:-:|
| ![](modular/sonobe/sonobe-plates.png) | ![](modular/pyramid-unit/pyramidunit-plates.png) |

The units are smaller than the files' defaults. Each plate's unit count and
size print the most paper on the bed; between two choices within 3 % of
each other, the plate with fewer, bigger units wins.

| Unit | Shape | Units | Plate | Plates | Size |
|---|---|:-:|---|:-:|---|
| Sonobe | Toshie's jewel | 3 | `sonobe-plate` (4 of side 48 mm) | 1 | 28 mm tip to tip |
| Sonobe | Cube | 6 | `sonobe-plate` | 2 | edge 17 mm |
| Sonobe | Stellated octahedron | 12 | `sonobe-plate` | 3 | 39 mm tip to tip |
| Sonobe | Stellated icosahedron | 30 | `sonobe-plate` | 8 | 56 mm tip to tip |
| Pyramid 120° | Tetrahedron | 6 | `pyramidunit-plate-120` (4 of edge 32 mm) | 2 | edge 32 mm |
| Pyramid 120° | Octahedron | 12 | `pyramidunit-plate-120` | 3 | edge 32 mm |
| Pyramid 120° | Icosahedron | 30 | `pyramidunit-plate-120` | 8 | edge 32 mm |
| Pyramid 90° | Cube | 12 | `pyramidunit-plate-90` (6 of edge 22.5 mm) | 2 | edge 22.5 mm |
| Pyramid 90° | Stellated octahedron | 12 | `pyramidunit-plate-90` | 2 | 37 mm tip to tip |
| Pyramid 72° | Dodecahedron | 30 | `pyramidunit-plate-72` (2 of edge 30.5 mm) | 15 | edge 30.5 mm |
| Pyramid 60° | Stella octangula | 12 | `pyramidunit-plate-60` (2 of edge 32 mm) | 6 | 78 mm tip to tip |
| Pyramid 60° | Spiked icosahedron | 30 | `pyramidunit-plate-60` | 15 | 101 mm tip to tip |
| Pyramid 120°/90° | Cuboctahedron | 24 | `pyramidunit-plate-120-90` (6 of edge 23 mm) | 4 | edge 23 mm |
| Pyramid 120°/72° | Icosidodecahedron | 60 | `pyramidunit-plate-120-72` (2 of edge 38 mm) | 30 | edge 38 mm |

`python3 tools/make_plates.py --bed 120 --margin 5 --gap 3 --most 6` remakes
the plates for another bed. `--most` caps the units per plate. To fit more,
smaller units per plate (for example for the 60-unit icosidodecahedron), edit
`edge`/`side` in a plate file; a plate file lists the unit positions as
`placements`. The 110 mm plates were laid out before the
interlocking search below; rerunning the script remakes them with it.

#### Plates for a 220 mm bed

The `-plate220` files are for a 220 mm square bed. Only the middle
200 × 200 mm is used: a 10 mm margin, units 3 mm apart, up to 16 per
plate (`python3 tools/make_plates.py --bed 220 --margin 10 --most 16 --prefer more`).
The units are turned freely (never mirrored), so that they interlock: the
search (`tools/packing.py`) lays repeating patterns of turned units over the
square, then empties and refills patches of the plate to fit more. Between
sizes that print about the same paper (within 3 %), these plates take the
most units. The 120° plate was made at a fixed edge (`--only 120 --size 35`):
16 units at 35 mm, rather than 13 at 39.5 mm, so 30 icosahedron units take
2 plates. The top views are in `<file>-plates220.png`.

| Plate | Units per plate | Unit size |
|---|:-:|---|
| `sonobe-plate220` | 9 | side 64.5 mm |
| `pyramidunit-plate220-90` | 15 | edge 30.5 mm |
| `pyramidunit-plate220-72` | 16 | edge 23.5 mm |
| `pyramidunit-plate220-60` | 15 | edge 24.5 mm |
| `pyramidunit-plate220-120` | 16 | edge 35 mm |
| `pyramidunit-plate220-120-90` | 15 | edge 30.5 mm |
| `pyramidunit-plate220-120-72` | 15 | edge 27.5 mm |

## Other folders

* [`lib/`](lib): the shared OpenSCAD library.
  * `creasesheet.scad`: `crease_sheet()` turns a list of
    `[[x1, y1], [x2, y2], mv]` creases (1 = mountain, -1 = valley) into the
    printable sheet, with holes and cut-outs.
  * `twists.scad`: polygon twists with their pleats.
  * `flagstones.scad`: shrink-rotate tessellations of a tiling.
  * `base_grids.scad`: the full square and triangle grids used by the older files.
* [`accessories/`](accessories): things to print that help folding.
  * `folding-guides/`: crease guides to press paper into.
  * `scoring-knife/`: a scoring blade.
* [`archive/`](archive): the first versions, made before the library
  (`herringbones`, `waterbomb`, `triangletwist`, `triangletwisttessellation`),
  and old test prints in `archive/stl/`.
* [`tools/`](tools): the Python checkers and the guide generator (below).

## Printing

Every pattern file starts with the same parameters:

| Parameter | Default | |
|---|---|---|
| `sheetthickness` | 0.4 | total thickness |
| `creasethickness` | 0.2 | hinge left under a groove |
| `creasewidth` | 0.5 | groove width |
| `holediameter` | 2–3 | pressure-release holes at the vertices (0 = none) |
| `mvsides` | false | true = valley grooves on the bottom face, so every groove opens as it folds instead of being crushed |

Print flat, grooved face up. To change a pattern, open its `.scad` file,
change the parameters, render (F6) and export the STL. Most render in under a
minute; the octagon and dodecagon flagstones take a few minutes.

### Printing notes

* **Material: PETG.** ASA was tested and does not work: it breaks at the
  hinges instead of folding.
* **Print on a smooth surface such as glass.** Coat the glass evenly with
  hairspray (Spray Net), then dissolve the hairspray layer with a small
  amount of isopropyl alcohol. This smooths the surface and makes it sticky.
  Don't touch the glass with your fingers.
* **The first layer is paramount.** The sheet is only two layers (0.2 mm
  first layer and 0.2 mm second layer), which makes it harder to stick.
  Calibrate the Z offset very finely and make sure the bed levelling is
  adequate.
* **If part of the first layer rises up or detaches, cancel the print.**

## How the patterns are checked

```
python3 tools/check_all.py                    # every pattern and variation
python3 tools/verify_creases.py patterns/hypar/hypar.scad -D sides=6 --solve
python3 tools/layers.py patterns/waterbomb/waterbomb.scad --png folded.png
python3 tools/fold3d.py patterns/miura-ori/miuraori.scad --fold 0.5 --png 3d.png
python3 tools/make_guides.py [folder]         # rebuild the PDF guides and previews
python3 tools/make_modular_guides.py [folder] # the modular units' guides, previews and STLs
python3 tools/make_plates.py [folder]         # print plates of units for a 110 mm bed
```

OpenSCAD runs with `verify=true` and echoes the exact creases it cuts. The
tools rebuild the crease graph from that and check the following.

1. **Every vertex folds flat** (`verify_creases.py`): Kawasaki's theorem
   (alternate angles sum to 180°), Maekawa's theorem, and the
   big-little-big lemma for the file's mountain/valley assignment.
   `--solve` searches for *any* assignment that works.
2. **The whole sheet folds** (`verify_creases.py`): folding it panel by panel
   gives one consistent flat state.
3. **The layers stack** (`layers.py`): the paper doesn't have to pass through
   itself. This is the hard part of flat folding, and the reason a pattern can
   pass 1 and 2 and still be impossible to fold. The tool overlays the folded
   panels and writes the conditions every pair of overlapping layers must meet
   (two panels joined by a crease, a panel caught inside a fold, two folds
   that interleave). It then solves them with a SAT solver, the method of
   Jason Ku's *Flat-Folder*. It draws the folded result from the front, from
   the back and against the light.
4. **The 3D shape** (`fold3d.py`, `render3d.py`): a bar-and-hinge simulation
   (the model used by Origami Simulator) folds the sheet gradually and reports
   creases that fold the wrong way, panels that bend, stretching and
   self-intersections. A small software renderer draws the views in the
   guides.

5. **Modular units: the folding sequence** (`foldseq.py`): each unit's
   folding steps are simulated layer by layer, flap folds and tucks
   included. The tool checks that no paper tears and that wherever layers
   overlap they are ordered without a cycle (a cycle between layers that
   never all meet at one point is allowed: the Sonobe unit locks like a
   pinwheel). The crease pattern the sequence leaves must be exactly the
   `.scad` file's, mountains and valleys included. The same simulation
   draws the step diagrams. The assembled shapes are exact models
   (`polyhedra.py`): the units' triangles meet at the face centres or the
   pyramid tips.

### What the checks found

* **Twists need a large enough angle.** A single n-sided twist stacks only if
  its pleats leave at 180°/n or more from the edge normals. That is 60° for
  triangles, 45° for squares, 30° for hexagons and 22.5° for octagons; the
  solver confirms it as a sharp limit.
  * Triangle twists drawn on a 60° grid have 30° pleats, so they **can't fold
    flat**. This applies to `archive/triangletwist.scad` and
    `archive/triangletwisttessellation.scad`, even though every vertex passes
    Kawasaki and Maekawa.
  * The triangle twist, triangle twist tessellation and hexagon twist
    tessellation now use 60°.
  * The hexagon twist tessellation also needs pleats about twice the hexagon
    side, or neighbouring pleats collide.
* **Flagstones:** the twist angle follows from the rotation and the shrink.
  The old hexagon, octagon and dodecagon defaults didn't stack, so I changed
  them. The files now refuse settings known to fail, and their headers give
  the tested settings.
* **3D patterns.** Hypar, Kresling, Yoshimura (as a sheet) and the coarse
  radial Miura can't be pressed completely flat, as expected: they are 3D
  forms.
* **Kresling mountains and valleys.** These were swapped. In the exact open
  tube (every triangle undistorted), the horizontal creases fold in and the
  slanted ones fold out. The file now has horizontal valleys and slanted
  mountains, seen from the outside.
* **Other limits, enforced by `assert`s:**
  * Yoshimura triangles can be no taller than equilateral.
  * A hypar's central X can't fold, so its centre is cut out.
  * The radial Miura's zigzag must be deeper than the bend of its rings.
* **Modular units.**
  * **The Sonobe lock is a pinwheel.** The unit's two big triangles each tuck
    under one flap and over the other. Its layers therefore form a cycle
    round the middle, which is what holds the unit together. A check that
    wants one stacking order for the whole unit would reject it, so
    `foldseq.py` checks the order point by point.
  * **The pyramid unit's flaps have a limit.** They fold back onto the unit
    only while `apexangle + apexangle2 / 2` is at least 90° (60° when both
    angles are equal). The file refuses smaller angles. This rules out the
    small stellated dodecahedron (36°).
