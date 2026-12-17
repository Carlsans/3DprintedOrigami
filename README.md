# 3D printed origami

OpenSCAD models of origami tessellations, printed as a thin plastic sheet
(0.4 mm) with half-depth grooves (0.2 mm hinge, 0.5 mm wide) on every crease,
and pressure-release holes at the vertices where many layers meet. Print it
flat, then fold along the grooves.

Every pattern built on `creasesheet.scad` is **checked by a script** that
proves it can fold flat (see [Verification](#verification)), and the
`crease_patterns/` folder has a mountain/valley diagram for each one to fold
from, since the print itself doesn't show which way each crease goes.

## Patterns

Red = mountain, blue dashed = valley, seen from the printed face. On the right
of each diagram: the computed flat-folded state (x-ray view).

| File | Pattern | Variations (all verified) |
|---|---|---|
| `miuraori.scad` | Miura-ori: folds rigidly, panels stay flat while folding | zigzag angle, rows, columns |
| `zigzagmiura.scad` | Miura-ori whose straight lines zigzag too; folds into a sheared block | row and column zigzag angles |
| `arcmiura.scad` | Miura-ori with a zigzag angle graded row by row; curls into an arch | start/end angle |
| `radialmiura.scad` | Miura-ori bent round a centre: radial spokes, zigzag rings | spokes, ring growth, zigzag depth |
| `yoshimura.scad` | Diamond pattern; curls into a vault, or a buckled tube | rows, columns |
| `kresling.scad` | Kresling tube pattern (twisting collapsible cylinder) | sides, storeys, twist |
| `hypar.scad` | Pleated hypar (square) and hexagonal/octagonal rosettes | polygon, number of rings |
| `squaretwisttessellation.scad` | Square twists along grid pleats, alternating direction | twist angle, count, pleat width |
| `triangletwistspread.scad` | Triangle twists on a triangle tiling (exact version of `triangletwisttessellation.scad`) | twist angle (≥ 30°), twist size |
| `hextwisttessellation.scad` | Hexagon + triangle twists, on the same grid as `triangulargrid()` | pleat length, grid steps |
| `flagstonesquare.scad` | Square flagstones, square twists (shrink-rotate) | rotation, shrink, rectangles |
| `flagstonehexagon.scad` | Hexagon flagstones, triangle twists | rotation, shrink |
| `flagstoneoctagon.scad` | Octagon + square flagstones (4.8.8 tiling) | rotation, shrink |
| `flagstonedodecagon.scad` | Dodecagon + hexagon + square flagstones (4.6.12 tiling) | rotation, shrink |

The exact settings of every checked variation are listed in
`tools/check_all.py`, with their diagrams in `crease_patterns/variations/`.

| | | |
|---|---|---|
| ![](crease_patterns/miuraori.png) | ![](crease_patterns/zigzagmiura.png) | ![](crease_patterns/arcmiura.png) |
| ![](crease_patterns/radialmiura.png) | ![](crease_patterns/yoshimura.png) | ![](crease_patterns/kresling.png) |
| ![](crease_patterns/hypar.png) | ![](crease_patterns/squaretwisttessellation.png) | ![](crease_patterns/triangletwistspread.png) |
| ![](crease_patterns/hextwisttessellation.png) | ![](crease_patterns/flagstonesquare.png) | ![](crease_patterns/flagstonehexagon.png) |
| ![](crease_patterns/flagstoneoctagon.png) | ![](crease_patterns/flagstonedodecagon.png) | |

Older files, made before the shared library (full grid plus extra creases):
`herringbones.scad`, `waterbomb.scad`, `triangletwist.scad`,
`triangletwisttessellation.scad`. Tools: `guides.scad` (crease guides to press
paper into), `bladev1.scad` (scoring knife). Printed STLs are in `stl/`.

## Printing settings

Every pattern file starts with the same parameters:

| Parameter | Default | |
|---|---|---|
| `sheetthickness` | 0.4 | total thickness |
| `creasethickness` | 0.2 | hinge left under a groove |
| `creasewidth` | 0.5 | groove width |
| `holediameter` | 2–3 | pressure-release holes at the vertices (0 = none) |
| `mvsides` | false | true = valley grooves on the bottom face, so every groove is on the outside of its fold and opens instead of being crushed |

Render with F6 and export STL. Most render in under a minute; the flagstone
octagon and dodecagon take a few minutes.

## Verification

```
python3 tools/check_all.py                 # every pattern and variation, redraws the diagrams
python3 tools/verify_creases.py hypar.scad -D sides=6 --solve --png out.png
```

OpenSCAD runs with `verify=true` and echoes the exact creases it cuts. The
script rebuilds the crease graph (splitting at every crossing) and checks:

* every interior vertex has even degree and satisfies **Kawasaki's theorem**
  (alternate angles sum to 180°);
* the file's mountain/valley assignment folds flat at every vertex
  (**Maekawa** and the **big-little-big lemma**, via the crimp test);
* folding the whole sheet face by face gives one consistent **flat-folded
  state** (this also covers sheets with cut-outs);
* `--solve`: an independent search for *any* valid mountain/valley
  assignment; "NO" proves a pattern can't fold flat at all;
* physical limits: narrowest panel, holes overlapping or missing a vertex.

What it can't prove is that the layers stack without passing through each
other (NP-hard in general). The classic patterns are known to work; for the
newer variants, a fold will tell.

Some limits it found, now enforced by `assert`s in the files:

* Triangle twists need a twist angle of at least 30°: below that, no
  mountain/valley assignment exists.
* Yoshimura's diagonals must be at most 60° from horizontal.
* A hypar's central X can't fold flat, so its centre is cut out.
* The radial Miura's zigzag must be deeper than the rings' own bend.

## Library

* `creasesheet.scad`: `crease_sheet(size, creases, holes, ..., cutouts)` turns a
  list of `[[x1, y1], [x2, y2], mv]` creases into the printable sheet;
  `crease_pattern_2d()` draws it.
* `twists.scad`: a regular-polygon twist with pleats running to its neighbours.
* `flagstones.scad`: shrink-rotate flagstone tessellations from a tiling.
* `base_grids.scad`: the full square and triangle grids used by the older files.
