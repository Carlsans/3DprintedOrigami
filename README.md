# 3D printed origami

Origami tessellations printed as a thin plastic sheet (0.4 mm) with grooves
on every crease (0.5 mm wide, leaving a 0.2 mm hinge) and pressure-release
holes at the vertices where many layers meet. Print the sheet flat, then fold
along the grooves.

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

## How the patterns are checked

```
python3 tools/check_all.py                    # every pattern and variation
python3 tools/verify_creases.py patterns/hypar/hypar.scad -D sides=6 --solve
python3 tools/layers.py patterns/waterbomb/waterbomb.scad --png folded.png
python3 tools/fold3d.py patterns/miura-ori/miuraori.scad --fold 0.5 --png 3d.png
python3 tools/make_guides.py [folder]         # rebuild the PDF guides and previews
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
