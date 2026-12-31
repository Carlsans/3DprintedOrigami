# 3D printed origami

Origami tessellations and modular origami units printed as a thin plastic
sheet (0.4 or 0.5 mm) with grooves on every crease (0.5 mm wide, leaving a 0.2
or 0.3 mm hinge) and pressure-release holes at the vertices where many layers
meet. Print the sheet flat, then fold along the grooves. The smooth, glossy side
from the glass is the side that shows; the grooves go to the back. The tessellations are in
[`patterns/`](patterns), the modular units in [`modular/`](#modular-origami).

Each pattern has its own folder in [`patterns/`](patterns) containing:

* `<name>.scad`: the OpenSCAD source. Every size and angle is a parameter.
* `<name>.stl`: the default model, ready to slice.
* `<name>-thick.stl`: the same sheet, [0.5 mm thick instead of
  0.4](#two-thicknesses). Every STL file below has one.
* `<name>-test.stl`, `-easy`, `-medium`, `-hard` (the 28 grid patterns): a small
  test piece and three [difficulty levels](#test-pieces-and-difficulty-levels),
  each with its own guide.
* `<name>-guide.pdf`: a black-and-white folding guide on one US-letter sheet,
  printed on both sides.
  * **Front:** the mountain/valley crease pattern, at actual size for the
    150 mm sheets, with what was checked.
  * **Back:** 3D views of the shape while folding, the finished folded state
    (front, back, and held against the light), and how to fold it.
* `preview.png`: the picture shown below.

The print doesn't show which way each groove folds, so fold from the guide.

### Which side shows

The front of every folded sheet is the smooth face that was printed on the glass.
You fold with the grooves towards you, so **you are looking at the back**, and
the guides draw the creases as you see them there: fold the solid lines
(mountains) away from you and the dashed lines (valleys) towards you, then turn
the sheet over. The 3D views, films and stress maps show the front.

Seen from the front every fold is the other way round. The `.scad` files and the
rest of this page name mountains and valleys from the front. (Before 23 December
2026 the grooved face was the front, so older copies of the guides have the two
swapped. The STL files are the same.)

The Sonobe and pyramid units already hid their grooves inside, so their guides
haven't changed.

### Two thicknesses

| File | Smooth layer (first) | Grooved layer | Sheet | Hinge |
|---|:-:|:-:|:-:|:-:|
| `<name>.stl` | 0.2 mm | 0.2 mm | 0.4 mm | 0.2 mm |
| `<name>-thick.stl` | 0.3 mm | 0.2 mm | 0.5 mm | 0.3 mm |

The creases are the same, so the same guide serves both. In the slicer, set the
first layer to 0.3 mm and the others to 0.2 mm for the `-thick` files. A 0.3 mm
first layer sticks more easily to the glass, and the sheet is about twice as
stiff. But its hinges resist folding up to three times more, and stretch more
as they fold: try a test piece in both before a whole sheet. If the thick hinges
crack, set `creasewidth = 0.75` in the `.scad` file. `python3 tools/make_thick.py`
makes these files from the others.

## Patterns

| | | |
|:-:|:-:|:-:|
| [![](patterns/miura-ori/preview.png)](patterns/miura-ori)<br>**[Miura-ori](patterns/miura-ori)**<br>the rigid-folding map fold | [![](patterns/herringbone/preview.png)](patterns/herringbone)<br>**[Herringbone](patterns/herringbone)**<br>45° Miura-ori, 200 mm | [![](patterns/arc-miura/preview.png)](patterns/arc-miura)<br>**[Arc Miura-ori](patterns/arc-miura)**<br>curls into an arch |
| [![](patterns/zigzag-miura/preview.png)](patterns/zigzag-miura)<br>**[Zigzag Miura-ori](patterns/zigzag-miura)**<br>zigzags both ways | [![](patterns/radial-miura/preview.png)](patterns/radial-miura)<br>**[Radial Miura-ori](patterns/radial-miura)**<br>a star-shaped dome (3D) | [![](patterns/yoshimura/preview.png)](patterns/yoshimura)<br>**[Yoshimura](patterns/yoshimura)**<br>vault or buckled tube (3D) |
| [![](patterns/kresling/preview.png)](patterns/kresling)<br>**[Kresling tube](patterns/kresling)**<br>twisting collapsible cylinder (3D) | [![](patterns/waterbomb/preview.png)](patterns/waterbomb)<br>**[Waterbomb](patterns/waterbomb)**<br>the magic ball pattern | [![](patterns/hypar/preview.png)](patterns/hypar)<br>**[Hypar](patterns/hypar)**<br>pleated saddle (3D) |
| [![](patterns/triangle-twist/preview.png)](patterns/triangle-twist)<br>**[Triangle twist](patterns/triangle-twist)**<br>a single twist, to start with | [![](patterns/square-twist-tessellation/preview.png)](patterns/square-twist-tessellation)<br>**[Square twists](patterns/square-twist-tessellation)**<br>twists joined by pleats | [![](patterns/triangle-twist-tessellation/preview.png)](patterns/triangle-twist-tessellation)<br>**[Triangle twists](patterns/triangle-twist-tessellation)**<br>on a triangle tiling |
| [![](patterns/hex-twist-tessellation/preview.png)](patterns/hex-twist-tessellation)<br>**[Hexagon twists](patterns/hex-twist-tessellation)**<br>hexagons and triangles | [![](patterns/flagstone-square/preview.png)](patterns/flagstone-square)<br>**[Square flagstones](patterns/flagstone-square)**<br>shrink-rotate | [![](patterns/flagstone-hexagon/preview.png)](patterns/flagstone-hexagon)<br>**[Hexagon flagstones](patterns/flagstone-hexagon)**<br>shrink-rotate |
| [![](patterns/flagstone-octagon/preview.png)](patterns/flagstone-octagon)<br>**[Octagon flagstones](patterns/flagstone-octagon)**<br>4.8.8 tiling | [![](patterns/flagstone-dodecagon/preview.png)](patterns/flagstone-dodecagon)<br>**[Dodecagon flagstones](patterns/flagstone-dodecagon)**<br>4.6.12 tiling | [![](patterns/resch-triangle/preview.png)](patterns/resch-triangle)<br>**[Resch triangles](patterns/resch-triangle)**<br>tiles rise, stars tuck under (3D) |
| [![](patterns/rigid-square-twist/preview.png)](patterns/rigid-square-twist)<br>**[Rigid square twists](patterns/rigid-square-twist)**<br>square twists that fold in one motion | [![](patterns/rigid-flagstone-square/preview.png)](patterns/rigid-flagstone-square)<br>**[Rigid square flagstones](patterns/rigid-flagstone-square)**<br>flagstones that fold in one motion | [![](patterns/rigid-triangle-hexagon/preview.png)](patterns/rigid-triangle-hexagon)<br>**[Rigid triangle-hexagon twists](patterns/rigid-triangle-hexagon)**<br>triangle and hexagon twists that fold in one motion |
| [![](patterns/rigid-square-triangle-hexagon/preview.png)](patterns/rigid-square-triangle-hexagon)<br>**[Rigid square, triangle and hexagon twists](patterns/rigid-square-triangle-hexagon)**<br>square and triangle twists together | [![](patterns/rigid-square-rows/preview.png)](patterns/rigid-square-rows)<br>**[Rigid square rows](patterns/rigid-square-rows)**<br>double rows of squares, 200 mm | [![](patterns/grid-triangle-twists/preview.png)](patterns/grid-triangle-twists)<br>**[Grid triangle twists](patterns/grid-triangle-twists)**<br>triangle twists only |
| [![](patterns/grid-hexagon-twists/preview.png)](patterns/grid-hexagon-twists)<br>**[Grid hexagon twists](patterns/grid-hexagon-twists)**<br>hexagon twists only | [![](patterns/grid-trihexagonal-twists/preview.png)](patterns/grid-trihexagonal-twists)<br>**[Grid triangle and hexagon twists](patterns/grid-trihexagonal-twists)**<br>3.6.3.6 tiling | [![](patterns/grid-hexagon-columns/preview.png)](patterns/grid-hexagon-columns)<br>**[Grid hexagon columns](patterns/grid-hexagon-columns)**<br>hexagon columns |
| [![](patterns/grid-hexagon-stairs/preview.png)](patterns/grid-hexagon-stairs)<br>**[Grid hexagon stairs](patterns/grid-hexagon-stairs)**<br>hexagons in steps | [![](patterns/grid-hexagon-rows/preview.png)](patterns/grid-hexagon-rows)<br>**[Grid hexagon rows](patterns/grid-hexagon-rows)**<br>rows of hexagons | [![](patterns/grid-hexagon-columns-spaced/preview.png)](patterns/grid-hexagon-columns-spaced)<br>**[Grid spaced hexagon columns](patterns/grid-hexagon-columns-spaced)**<br>spaced columns |
| [![](patterns/grid-hexagon-diagonals/preview.png)](patterns/grid-hexagon-diagonals)<br>**[Grid hexagon diagonals](patterns/grid-hexagon-diagonals)**<br>slanted chains | [![](patterns/grid-snub-hexagonal/preview.png)](patterns/grid-snub-hexagonal)<br>**[Grid snub hexagonal twists](patterns/grid-snub-hexagonal)**<br>snub hexagonal tiling | [![](patterns/grid-hexagon-zigzag/preview.png)](patterns/grid-hexagon-zigzag)<br>**[Grid hexagon zigzag](patterns/grid-hexagon-zigzag)**<br>zigzag bands |
| [![](patterns/grid-hexagon-rows-spaced/preview.png)](patterns/grid-hexagon-rows-spaced)<br>**[Grid spaced hexagon rows](patterns/grid-hexagon-rows-spaced)**<br>spaced rows | [![](patterns/grid-hexagon-rows-offset/preview.png)](patterns/grid-hexagon-rows-offset)<br>**[Grid offset hexagon rows](patterns/grid-hexagon-rows-offset)**<br>offset rows | [![](patterns/grid-hexagon-scatter/preview.png)](patterns/grid-hexagon-scatter)<br>**[Grid scattered hexagons](patterns/grid-hexagon-scatter)**<br>lone hexagons |
| [![](patterns/grid-hexagon-columns-wide/preview.png)](patterns/grid-hexagon-columns-wide)<br>**[Grid wide hexagon columns](patterns/grid-hexagon-columns-wide)**<br>wide columns | [![](patterns/grid-hexagon-chains/preview.png)](patterns/grid-hexagon-chains)<br>**[Grid hexagon chains](patterns/grid-hexagon-chains)**<br>joined chains | [![](patterns/grid-hexagon-bands/preview.png)](patterns/grid-hexagon-bands)<br>**[Grid hexagon bands](patterns/grid-hexagon-bands)**<br>broad bands |
| [![](patterns/grid-hexagon-sparse/preview.png)](patterns/grid-hexagon-sparse)<br>**[Grid sparse hexagons](patterns/grid-hexagon-sparse)**<br>hexagons far apart | [![](patterns/grid-hexagon-weave/preview.png)](patterns/grid-hexagon-weave)<br>**[Grid hexagon weave](patterns/grid-hexagon-weave)**<br>woven with triangle pairs | [![](patterns/grid-hexagon-clusters/preview.png)](patterns/grid-hexagon-clusters)<br>**[Grid hexagon clusters](patterns/grid-hexagon-clusters)**<br>clusters of three |
| [![](patterns/grid-hexagon-braid/preview.png)](patterns/grid-hexagon-braid)<br>**[Grid hexagon braid](patterns/grid-hexagon-braid)**<br>braided chains | [![](patterns/grid-hexagon-dots/preview.png)](patterns/grid-hexagon-dots)<br>**[Grid hexagon dots](patterns/grid-hexagon-dots)**<br>evenly spread | [![](patterns/grid-hexagon-rosettes/preview.png)](patterns/grid-hexagon-rosettes)<br>**[Grid hexagon rosettes](patterns/grid-hexagon-rosettes)**<br>ringed by triangles |
| [![](patterns/grid-hexagon-islands/preview.png)](patterns/grid-hexagon-islands)<br>**[Grid hexagon islands](patterns/grid-hexagon-islands)**<br>lone, with open panels | [![](patterns/grid-hexagon-ripples/preview.png)](patterns/grid-hexagon-ripples)<br>**[Grid hexagon ripples](patterns/grid-hexagon-ripples)**<br>a fine, even texture | [![](patterns/grid-hexagon-slats/preview.png)](patterns/grid-hexagon-slats)<br>**[Grid hexagon slats](patterns/grid-hexagon-slats)**<br>slanted narrow panels |
| [![](patterns/grid-hexagon-pairs/preview.png)](patterns/grid-hexagon-pairs)<br>**[Grid hexagon pairs](patterns/grid-hexagon-pairs)**<br>hexagons two by two | [![](patterns/grid-hexagon-rows-double/preview.png)](patterns/grid-hexagon-rows-double)<br>**[Grid double hexagon rows](patterns/grid-hexagon-rows-double)**<br>rows two by two | [![](patterns/grid-hexagon-rows-wide/preview.png)](patterns/grid-hexagon-rows-wide)<br>**[Grid wide hexagon rows](patterns/grid-hexagon-rows-wide)**<br>rows far apart |

(3D) marks patterns that make a 3D shape: their layers can't all be pressed
flat. The Resch triangles go further: their creases stop part-way (a crease
can carry a fourth value, the part of a full fold it ends at), so they fold
into a relief and are never pressed flat. Each `.scad` file's header lists the variations that were checked; the
exact settings are in [`tools/check_all.py`](tools/check_all.py).

### Test pieces and difficulty levels

All 28 grid patterns come in four more sizes, from the same creases. Only the
grid unit and the piece of the pattern on the sheet change:

* **Test, 80 x 80 mm, grid 10** (5 to 12 whole twists): a hexagon twist and
  the triangle twists round it. Print it first, to see whether the grooves fold
  without breaking and to learn both twists. Its creases are as large as on the
  medium sheet.
* **Easy, 200 x 200 mm, grid 14** (16 to 43 twists): few, large twists; the easy slats
  have triangle twists only, which close furthest in the simulation.
* **Medium, 200 x 200 mm, grid 10** (27 to 88 twists).
* **Hard, 200 x 200 mm, grid 7** (58 to 189 twists): many small ones.

A larger grid makes the panels bend less, because bending goes with thickness
divided by size. In the PETG simulation of all 28 patterns, in the middle of the range:

| | Peak bending | Sheet past PETG's 2.5 % | Jams at |
|:--|--:|--:|--:|
| Test | 4.7 % | 2.0 % | 60 % |
| Easy | 5.5 % | 0.8 % | 55 % |
| Medium | 6.7 % | 2.0 % | 50 % |
| Hard | 9.6 % | 4.1 % | 43 % |

Expect marks at the twists at every level, in small spots. **The gentlest to begin with:** the
test piece of [Grid hexagon pairs](patterns/grid-hexagon-pairs) (peak 2.0 %, about PETG's
limit) and the easy sheet of [Grid hexagon slats](patterns/grid-hexagon-slats) (0.2 % of the
sheet past the limit, folds to 92 %). A larger *sheet* with the same grid only adds twists.

**The whole fold is proved for 26 of the 28 patterns, at all four sizes**, for a thin
sheet that bends like paper (see [the whole fold, proved](#the-whole-fold-proved)).
The sheets are cut from the fold of one repeat. Where a tight spot stretched the sheet more
than the 1 % allowed, that fold was relaxed further; the limit stayed the same.

* Eighteen of them end folded flat. The other eight end partly closed, every crease folded the
  right way: braid and zigzag nearly flat (177° or more on average), stairs, sparse and spaced
  rows at 145° to 161°, columns, hexagon twists and spaced columns at 114° to 141°.
* **Grid hexagon bands and Grid wide hexagon columns are not proved at these sizes**: no fold of one
  repeat was found that keeps the limits, so there is nothing to cut the sheets from. Only their
  150 mm sheet is proved, another way.

In the table: whole twists on the sheet; then, from the PETG simulation, the part of the fold
where it jams, the peak bending, and how much of the sheet is strained past 2.5 % at some moment.

| Pattern | Test, 80 mm | Easy, 200 mm | Medium, 200 mm | Hard, 200 mm |
|:--|:--|:--|:--|:--|
| [Grid triangle twists](patterns/grid-triangle-twists) | 12 twists<br>32 %, 15 %, 8.7 %<br>[STL](patterns/grid-triangle-twists/gridtriangletwists-test.stl) · [guide](patterns/grid-triangle-twists/gridtriangletwists-test-guide.pdf) · [video](patterns/grid-triangle-twists/gridtriangletwists-test-proof.mp4) | 43 twists<br>32 %, 6.0 %, 5.1 %<br>[STL](patterns/grid-triangle-twists/gridtriangletwists-easy.stl) · [guide](patterns/grid-triangle-twists/gridtriangletwists-easy-guide.pdf) · [video](patterns/grid-triangle-twists/gridtriangletwists-easy-proof.mp4) | 88 twists<br>27 %, 13 %, 8.1 %<br>[STL](patterns/grid-triangle-twists/gridtriangletwists-medium.stl) · [guide](patterns/grid-triangle-twists/gridtriangletwists-medium-guide.pdf) · [proof](patterns/grid-triangle-twists/gridtriangletwists-medium-proof.json) | 189 twists<br>22 %, 8.7 %, 13.0 %<br>[STL](patterns/grid-triangle-twists/gridtriangletwists-hard.stl) · [guide](patterns/grid-triangle-twists/gridtriangletwists-hard-guide.pdf) · [proof](patterns/grid-triangle-twists/gridtriangletwists-hard-proof.json) |
| [Grid hexagon twists](patterns/grid-hexagon-twists) | 7 twists<br>32 %, 5.4 %, 13.5 %<br>[STL](patterns/grid-hexagon-twists/gridhexagontwists-test.stl) · [guide](patterns/grid-hexagon-twists/gridhexagontwists-test-guide.pdf) · [video](patterns/grid-hexagon-twists/gridhexagontwists-test-proof.mp4) | 27 twists<br>27 %, 13 %, 10.4 %<br>[STL](patterns/grid-hexagon-twists/gridhexagontwists-easy.stl) · [guide](patterns/grid-hexagon-twists/gridhexagontwists-easy-guide.pdf) · [video](patterns/grid-hexagon-twists/gridhexagontwists-easy-proof.mp4) | 55 twists<br>27 %, 29 %, 14.8 %<br>[STL](patterns/grid-hexagon-twists/gridhexagontwists-medium.stl) · [guide](patterns/grid-hexagon-twists/gridhexagontwists-medium-guide.pdf) · [proof](patterns/grid-hexagon-twists/gridhexagontwists-medium-proof.json) | 118 twists<br>15 %, 4.7 %, 8.3 %<br>[STL](patterns/grid-hexagon-twists/gridhexagontwists-hard.stl) · [guide](patterns/grid-hexagon-twists/gridhexagontwists-hard-guide.pdf) · [proof](patterns/grid-hexagon-twists/gridhexagontwists-hard-proof.json) |
| [Grid triangle and hexagon twists](patterns/grid-trihexagonal-twists) | 7 twists<br>65 %, 7.4 %, 2.2 %<br>[STL](patterns/grid-trihexagonal-twists/gridtrihexagonaltwists-test.stl) · [guide](patterns/grid-trihexagonal-twists/gridtrihexagonaltwists-test-guide.pdf) · [video](patterns/grid-trihexagonal-twists/gridtrihexagonaltwists-test-proof.mp4) | 28 twists<br>44 %, 6.2 %, 0.8 %<br>[STL](patterns/grid-trihexagonal-twists/gridtrihexagonaltwists-easy.stl) · [guide](patterns/grid-trihexagonal-twists/gridtrihexagonaltwists-easy-guide.pdf) · [video](patterns/grid-trihexagonal-twists/gridtrihexagonaltwists-easy-proof.mp4) | 58 twists<br>51 %, 3.8 %, 2.2 %<br>[STL](patterns/grid-trihexagonal-twists/gridtrihexagonaltwists-medium.stl) · [guide](patterns/grid-trihexagonal-twists/gridtrihexagonaltwists-medium-guide.pdf) · [proof](patterns/grid-trihexagonal-twists/gridtrihexagonaltwists-medium-proof.json) | 120 twists<br>39 %, 4.6 %, 3.8 %<br>[STL](patterns/grid-trihexagonal-twists/gridtrihexagonaltwists-hard.stl) · [guide](patterns/grid-trihexagonal-twists/gridtrihexagonaltwists-hard-guide.pdf) · [proof](patterns/grid-trihexagonal-twists/gridtrihexagonaltwists-hard-proof.json) |
| [Grid hexagon columns](patterns/grid-hexagon-columns) | 6 twists<br>53 %, 5.5 %, 3.6 %<br>[STL](patterns/grid-hexagon-columns/gridhexagoncolumns-test.stl) · [guide](patterns/grid-hexagon-columns/gridhexagoncolumns-test-guide.pdf) · [video](patterns/grid-hexagon-columns/gridhexagoncolumns-test-proof.mp4) | 22 twists<br>46 %, 4.3 %, 1.8 %<br>[STL](patterns/grid-hexagon-columns/gridhexagoncolumns-easy.stl) · [guide](patterns/grid-hexagon-columns/gridhexagoncolumns-easy-guide.pdf) · [video](patterns/grid-hexagon-columns/gridhexagoncolumns-easy-proof.mp4) | 42 twists<br>36 %, 5.6 %, 3.1 %<br>[STL](patterns/grid-hexagon-columns/gridhexagoncolumns-medium.stl) · [guide](patterns/grid-hexagon-columns/gridhexagoncolumns-medium-guide.pdf) · [proof](patterns/grid-hexagon-columns/gridhexagoncolumns-medium-proof.json) | 86 twists<br>34 %, 9.1 %, 5.8 %<br>[STL](patterns/grid-hexagon-columns/gridhexagoncolumns-hard.stl) · [guide](patterns/grid-hexagon-columns/gridhexagoncolumns-hard-guide.pdf) · [proof](patterns/grid-hexagon-columns/gridhexagoncolumns-hard-proof.json) |
| [Grid hexagon stairs](patterns/grid-hexagon-stairs) | 5 twists<br>70 %, 8.9 %, 5.2 %<br>[STL](patterns/grid-hexagon-stairs/gridhexagonstairs-test.stl) · [guide](patterns/grid-hexagon-stairs/gridhexagonstairs-test-guide.pdf) · [video](patterns/grid-hexagon-stairs/gridhexagonstairs-test-proof.mp4) | 20 twists<br>53 %, 39 %, 0.8 %<br>[STL](patterns/grid-hexagon-stairs/gridhexagonstairs-easy.stl) · [guide](patterns/grid-hexagon-stairs/gridhexagonstairs-easy-guide.pdf) · [video](patterns/grid-hexagon-stairs/gridhexagonstairs-easy-proof.mp4) | 35 twists<br>46 %, 17 %, 1.3 %<br>[STL](patterns/grid-hexagon-stairs/gridhexagonstairs-medium.stl) · [guide](patterns/grid-hexagon-stairs/gridhexagonstairs-medium-guide.pdf) · [proof](patterns/grid-hexagon-stairs/gridhexagonstairs-medium-proof.json) | 71 twists<br>36 %, 11 %, 3.5 %<br>[STL](patterns/grid-hexagon-stairs/gridhexagonstairs-hard.stl) · [guide](patterns/grid-hexagon-stairs/gridhexagonstairs-hard-guide.pdf) · [proof](patterns/grid-hexagon-stairs/gridhexagonstairs-hard-proof.json) |
| [Grid hexagon rows](patterns/grid-hexagon-rows) | 6 twists<br>70 %, 3.4 %, 0.7 %<br>[STL](patterns/grid-hexagon-rows/gridhexagonrows-test.stl) · [guide](patterns/grid-hexagon-rows/gridhexagonrows-test-guide.pdf) · [video](patterns/grid-hexagon-rows/gridhexagonrows-test-proof.mp4) | 21 twists<br>68 %, 4.8 %, 0.7 %<br>[STL](patterns/grid-hexagon-rows/gridhexagonrows-easy.stl) · [guide](patterns/grid-hexagon-rows/gridhexagonrows-easy-guide.pdf) · [video](patterns/grid-hexagon-rows/gridhexagonrows-easy-proof.mp4) | 42 twists<br>68 %, 4.2 %, 1.0 %<br>[STL](patterns/grid-hexagon-rows/gridhexagonrows-medium.stl) · [guide](patterns/grid-hexagon-rows/gridhexagonrows-medium-guide.pdf) · [proof](patterns/grid-hexagon-rows/gridhexagonrows-medium-proof.json) | 86 twists<br>51 %, 52 %, 4.9 %<br>[STL](patterns/grid-hexagon-rows/gridhexagonrows-hard.stl) · [guide](patterns/grid-hexagon-rows/gridhexagonrows-hard-guide.pdf) · [proof](patterns/grid-hexagon-rows/gridhexagonrows-hard-proof.json) |
| [Grid spaced hexagon columns](patterns/grid-hexagon-columns-spaced) | 8 twists<br>36 %, 6.1 %, 4.1 %<br>[STL](patterns/grid-hexagon-columns-spaced/gridhexagoncolumnsspaced-test.stl) · [guide](patterns/grid-hexagon-columns-spaced/gridhexagoncolumnsspaced-test-guide.pdf) · [video](patterns/grid-hexagon-columns-spaced/gridhexagoncolumnsspaced-test-proof.mp4) | 20 twists<br>41 %, 4.3 %, 0.9 %<br>[STL](patterns/grid-hexagon-columns-spaced/gridhexagoncolumnsspaced-easy.stl) · [guide](patterns/grid-hexagon-columns-spaced/gridhexagoncolumnsspaced-easy-guide.pdf) · [video](patterns/grid-hexagon-columns-spaced/gridhexagoncolumnsspaced-easy-proof.mp4) | 36 twists<br>39 %, 7.1 %, 2.3 %<br>[STL](patterns/grid-hexagon-columns-spaced/gridhexagoncolumnsspaced-medium.stl) · [guide](patterns/grid-hexagon-columns-spaced/gridhexagoncolumnsspaced-medium-guide.pdf) · [proof](patterns/grid-hexagon-columns-spaced/gridhexagoncolumnsspaced-medium-proof.json) | 80 twists<br>29 %, 8.0 %, 2.3 %<br>[STL](patterns/grid-hexagon-columns-spaced/gridhexagoncolumnsspaced-hard.stl) · [guide](patterns/grid-hexagon-columns-spaced/gridhexagoncolumnsspaced-hard-guide.pdf) · [proof](patterns/grid-hexagon-columns-spaced/gridhexagoncolumnsspaced-hard-proof.json) |
| [Grid hexagon diagonals](patterns/grid-hexagon-diagonals) | 5 twists<br>63 %, 4.5 %, 1.4 %<br>[STL](patterns/grid-hexagon-diagonals/gridhexagondiagonals-test.stl) · [guide](patterns/grid-hexagon-diagonals/gridhexagondiagonals-test-guide.pdf) · [video](patterns/grid-hexagon-diagonals/gridhexagondiagonals-test-proof.mp4) | 21 twists<br>61 %, 4.8 %, 0.4 %<br>[STL](patterns/grid-hexagon-diagonals/gridhexagondiagonals-easy.stl) · [guide](patterns/grid-hexagon-diagonals/gridhexagondiagonals-easy-guide.pdf) · [video](patterns/grid-hexagon-diagonals/gridhexagondiagonals-easy-proof.mp4) | 43 twists<br>61 %, 12 %, 1.8 %<br>[STL](patterns/grid-hexagon-diagonals/gridhexagondiagonals-medium.stl) · [guide](patterns/grid-hexagon-diagonals/gridhexagondiagonals-medium-guide.pdf) · [proof](patterns/grid-hexagon-diagonals/gridhexagondiagonals-medium-proof.json) | 87 twists<br>44 %, 12 %, 2.6 %<br>[STL](patterns/grid-hexagon-diagonals/gridhexagondiagonals-hard.stl) · [guide](patterns/grid-hexagon-diagonals/gridhexagondiagonals-hard-guide.pdf) · [proof](patterns/grid-hexagon-diagonals/gridhexagondiagonals-hard-proof.json) |
| [Grid snub hexagonal twists](patterns/grid-snub-hexagonal) | 7 twists<br>61 %, 3.2 %, 0.7 %<br>[STL](patterns/grid-snub-hexagonal/gridsnubhexagonal-test.stl) · [guide](patterns/grid-snub-hexagonal/gridsnubhexagonal-test-guide.pdf) · [video](patterns/grid-snub-hexagonal/gridsnubhexagonal-test-proof.mp4) | 25 twists<br>70 %, 9.5 %, 0.8 %<br>[STL](patterns/grid-snub-hexagonal/gridsnubhexagonal-easy.stl) · [guide](patterns/grid-snub-hexagonal/gridsnubhexagonal-easy-guide.pdf) · [video](patterns/grid-snub-hexagonal/gridsnubhexagonal-easy-proof.mp4) | 51 twists<br>63 %, 4.0 %, 0.7 %<br>[STL](patterns/grid-snub-hexagonal/gridsnubhexagonal-medium.stl) · [guide](patterns/grid-snub-hexagonal/gridsnubhexagonal-medium-guide.pdf) · [proof](patterns/grid-snub-hexagonal/gridsnubhexagonal-medium-proof.json) | 103 twists<br>56 %, 15 %, 2.4 %<br>[STL](patterns/grid-snub-hexagonal/gridsnubhexagonal-hard.stl) · [guide](patterns/grid-snub-hexagonal/gridsnubhexagonal-hard-guide.pdf) · [proof](patterns/grid-snub-hexagonal/gridsnubhexagonal-hard-proof.json) |
| [Grid hexagon zigzag](patterns/grid-hexagon-zigzag) | 6 twists<br>56 %, 10 %, 10.9 %<br>[STL](patterns/grid-hexagon-zigzag/gridhexagonzigzag-test.stl) · [guide](patterns/grid-hexagon-zigzag/gridhexagonzigzag-test-guide.pdf) · [video](patterns/grid-hexagon-zigzag/gridhexagonzigzag-test-proof.mp4) | 18 twists<br>39 %, 15 %, 1.3 %<br>[STL](patterns/grid-hexagon-zigzag/gridhexagonzigzag-easy.stl) · [guide](patterns/grid-hexagon-zigzag/gridhexagonzigzag-easy-guide.pdf) · [video](patterns/grid-hexagon-zigzag/gridhexagonzigzag-easy-proof.mp4) | 33 twists<br>39 %, 5.0 %, 3.5 %<br>[STL](patterns/grid-hexagon-zigzag/gridhexagonzigzag-medium.stl) · [guide](patterns/grid-hexagon-zigzag/gridhexagonzigzag-medium-guide.pdf) · [proof](patterns/grid-hexagon-zigzag/gridhexagonzigzag-medium-proof.json) | 68 twists<br>39 %, 9.1 %, 8.7 %<br>[STL](patterns/grid-hexagon-zigzag/gridhexagonzigzag-hard.stl) · [guide](patterns/grid-hexagon-zigzag/gridhexagonzigzag-hard-guide.pdf) · [proof](patterns/grid-hexagon-zigzag/gridhexagonzigzag-hard-proof.json) |
| [Grid spaced hexagon rows](patterns/grid-hexagon-rows-spaced) | 6 twists<br>61 %, 5.0 %, 3.7 %<br>[STL](patterns/grid-hexagon-rows-spaced/gridhexagonrowsspaced-test.stl) · [guide](patterns/grid-hexagon-rows-spaced/gridhexagonrowsspaced-test-guide.pdf) · [video](patterns/grid-hexagon-rows-spaced/gridhexagonrowsspaced-test-proof.mp4) | 29 twists<br>56 %, 4.9 %, 1.3 %<br>[STL](patterns/grid-hexagon-rows-spaced/gridhexagonrowsspaced-easy.stl) · [guide](patterns/grid-hexagon-rows-spaced/gridhexagonrowsspaced-easy-guide.pdf) · [video](patterns/grid-hexagon-rows-spaced/gridhexagonrowsspaced-easy-proof.mp4) | 58 twists<br>44 %, 9.8 %, 3.4 %<br>[STL](patterns/grid-hexagon-rows-spaced/gridhexagonrowsspaced-medium.stl) · [guide](patterns/grid-hexagon-rows-spaced/gridhexagonrowsspaced-medium-guide.pdf) · [proof](patterns/grid-hexagon-rows-spaced/gridhexagonrowsspaced-medium-proof.json) | 120 twists<br>41 %, 11 %, 8.7 %<br>[STL](patterns/grid-hexagon-rows-spaced/gridhexagonrowsspaced-hard.stl) · [guide](patterns/grid-hexagon-rows-spaced/gridhexagonrowsspaced-hard-guide.pdf) · [proof](patterns/grid-hexagon-rows-spaced/gridhexagonrowsspaced-hard-proof.json) |
| [Grid offset hexagon rows](patterns/grid-hexagon-rows-offset) | 6 twists<br>51 %, 4.5 %, 1.5 %<br>[STL](patterns/grid-hexagon-rows-offset/gridhexagonrowsoffset-test.stl) · [guide](patterns/grid-hexagon-rows-offset/gridhexagonrowsoffset-test-guide.pdf) · [video](patterns/grid-hexagon-rows-offset/gridhexagonrowsoffset-test-proof.mp4) | 24 twists<br>56 %, 5.0 %, 0.8 %<br>[STL](patterns/grid-hexagon-rows-offset/gridhexagonrowsoffset-easy.stl) · [guide](patterns/grid-hexagon-rows-offset/gridhexagonrowsoffset-easy-guide.pdf) · [video](patterns/grid-hexagon-rows-offset/gridhexagonrowsoffset-easy-proof.mp4) | 50 twists<br>48 %, 6.4 %, 2.8 %<br>[STL](patterns/grid-hexagon-rows-offset/gridhexagonrowsoffset-medium.stl) · [guide](patterns/grid-hexagon-rows-offset/gridhexagonrowsoffset-medium-guide.pdf) · [proof](patterns/grid-hexagon-rows-offset/gridhexagonrowsoffset-medium-proof.json) | 100 twists<br>56 %, 14 %, 5.6 %<br>[STL](patterns/grid-hexagon-rows-offset/gridhexagonrowsoffset-hard.stl) · [guide](patterns/grid-hexagon-rows-offset/gridhexagonrowsoffset-hard-guide.pdf) · [proof](patterns/grid-hexagon-rows-offset/gridhexagonrowsoffset-hard-proof.json) |
| [Grid scattered hexagons](patterns/grid-hexagon-scatter) | 7 twists<br>58 %, 2.9 %, 1.2 %<br>[STL](patterns/grid-hexagon-scatter/gridhexagonscatter-test.stl) · [guide](patterns/grid-hexagon-scatter/gridhexagonscatter-test-guide.pdf) · [video](patterns/grid-hexagon-scatter/gridhexagonscatter-test-proof.mp4) | 25 twists<br>58 %, 4.3 %, 1.1 %<br>[STL](patterns/grid-hexagon-scatter/gridhexagonscatter-easy.stl) · [guide](patterns/grid-hexagon-scatter/gridhexagonscatter-easy-guide.pdf) · [video](patterns/grid-hexagon-scatter/gridhexagonscatter-easy-proof.mp4) | 49 twists<br>56 %, 14 %, 4.8 %<br>[STL](patterns/grid-hexagon-scatter/gridhexagonscatter-medium.stl) · [guide](patterns/grid-hexagon-scatter/gridhexagonscatter-medium-guide.pdf) · [proof](patterns/grid-hexagon-scatter/gridhexagonscatter-medium-proof.json) | 100 twists<br>48 %, 14 %, 4.5 %<br>[STL](patterns/grid-hexagon-scatter/gridhexagonscatter-hard.stl) · [guide](patterns/grid-hexagon-scatter/gridhexagonscatter-hard-guide.pdf) · [proof](patterns/grid-hexagon-scatter/gridhexagonscatter-hard-proof.json) |
| [Grid wide hexagon columns](patterns/grid-hexagon-columns-wide) | 8 twists<br>48 %, 6.7 %, 2.2 %<br>[STL](patterns/grid-hexagon-columns-wide/gridhexagoncolumnswide-test.stl) · [guide](patterns/grid-hexagon-columns-wide/gridhexagoncolumnswide-test-guide.pdf) · not proved | 24 twists<br>44 %, 7.1 %, 0.7 %<br>[STL](patterns/grid-hexagon-columns-wide/gridhexagoncolumnswide-easy.stl) · [guide](patterns/grid-hexagon-columns-wide/gridhexagoncolumnswide-easy-guide.pdf) · not proved | 43 twists<br>36 %, 4.6 %, 0.7 %<br>[STL](patterns/grid-hexagon-columns-wide/gridhexagoncolumnswide-medium.stl) · [guide](patterns/grid-hexagon-columns-wide/gridhexagoncolumnswide-medium-guide.pdf) · not proved | 87 twists<br>39 %, 8.2 %, 4.4 %<br>[STL](patterns/grid-hexagon-columns-wide/gridhexagoncolumnswide-hard.stl) · [guide](patterns/grid-hexagon-columns-wide/gridhexagoncolumnswide-hard-guide.pdf) · not proved |
| [Grid hexagon chains](patterns/grid-hexagon-chains) | 6 twists<br>68 %, 7.7 %, 2.0 %<br>[STL](patterns/grid-hexagon-chains/gridhexagonchains-test.stl) · [guide](patterns/grid-hexagon-chains/gridhexagonchains-test-guide.pdf) · [video](patterns/grid-hexagon-chains/gridhexagonchains-test-proof.mp4) | 22 twists<br>56 %, 15 %, 1.6 %<br>[STL](patterns/grid-hexagon-chains/gridhexagonchains-easy.stl) · [guide](patterns/grid-hexagon-chains/gridhexagonchains-easy-guide.pdf) · [video](patterns/grid-hexagon-chains/gridhexagonchains-easy-proof.mp4) | 45 twists<br>48 %, 8.3 %, 2.5 %<br>[STL](patterns/grid-hexagon-chains/gridhexagonchains-medium.stl) · [guide](patterns/grid-hexagon-chains/gridhexagonchains-medium-guide.pdf) · [proof](patterns/grid-hexagon-chains/gridhexagonchains-medium-proof.json) | 93 twists<br>41 %, 9.5 %, 4.5 %<br>[STL](patterns/grid-hexagon-chains/gridhexagonchains-hard.stl) · [guide](patterns/grid-hexagon-chains/gridhexagonchains-hard-guide.pdf) · [proof](patterns/grid-hexagon-chains/gridhexagonchains-hard-proof.json) |
| [Grid hexagon bands](patterns/grid-hexagon-bands) | 7 twists<br>36 %, 3.2 %, 2.0 %<br>[STL](patterns/grid-hexagon-bands/gridhexagonbands-test.stl) · [guide](patterns/grid-hexagon-bands/gridhexagonbands-test-guide.pdf) · not proved | 16 twists<br>51 %, 3.9 %, 0.8 %<br>[STL](patterns/grid-hexagon-bands/gridhexagonbands-easy.stl) · [guide](patterns/grid-hexagon-bands/gridhexagonbands-easy-guide.pdf) · not proved | 27 twists<br>41 %, 10 %, 2.4 %<br>[STL](patterns/grid-hexagon-bands/gridhexagonbands-medium.stl) · [guide](patterns/grid-hexagon-bands/gridhexagonbands-medium-guide.pdf) · not proved | 58 twists<br>39 %, 11 %, 6.6 %<br>[STL](patterns/grid-hexagon-bands/gridhexagonbands-hard.stl) · [guide](patterns/grid-hexagon-bands/gridhexagonbands-hard-guide.pdf) · not proved |
| [Grid sparse hexagons](patterns/grid-hexagon-sparse) | 6 twists<br>44 %, 12 %, 2.8 %<br>[STL](patterns/grid-hexagon-sparse/gridhexagonsparse-test.stl) · [guide](patterns/grid-hexagon-sparse/gridhexagonsparse-test-guide.pdf) · [video](patterns/grid-hexagon-sparse/gridhexagonsparse-test-proof.mp4) | 27 twists<br>44 %, 11 %, 2.2 %<br>[STL](patterns/grid-hexagon-sparse/gridhexagonsparse-easy.stl) · [guide](patterns/grid-hexagon-sparse/gridhexagonsparse-easy-guide.pdf) · [video](patterns/grid-hexagon-sparse/gridhexagonsparse-easy-proof.mp4) | 51 twists<br>39 %, 7.3 %, 3.1 %<br>[STL](patterns/grid-hexagon-sparse/gridhexagonsparse-medium.stl) · [guide](patterns/grid-hexagon-sparse/gridhexagonsparse-medium-guide.pdf) · [proof](patterns/grid-hexagon-sparse/gridhexagonsparse-medium-proof.json) | 107 twists<br>34 %, 9.5 %, 7.6 %<br>[STL](patterns/grid-hexagon-sparse/gridhexagonsparse-hard.stl) · [guide](patterns/grid-hexagon-sparse/gridhexagonsparse-hard-guide.pdf) · [proof](patterns/grid-hexagon-sparse/gridhexagonsparse-hard-proof.json) |
| [Grid hexagon weave](patterns/grid-hexagon-weave) | 5 twists<br>56 %, 7.8 %, 2.0 %<br>[STL](patterns/grid-hexagon-weave/gridhexagonweave-test.stl) · [guide](patterns/grid-hexagon-weave/gridhexagonweave-test-guide.pdf) · [video](patterns/grid-hexagon-weave/gridhexagonweave-test-proof.mp4) | 17 twists<br>51 %, 23 %, 2.4 %<br>[STL](patterns/grid-hexagon-weave/gridhexagonweave-easy.stl) · [guide](patterns/grid-hexagon-weave/gridhexagonweave-easy-guide.pdf) · [video](patterns/grid-hexagon-weave/gridhexagonweave-easy-proof.mp4) | 32 twists<br>48 %, 19 %, 3.8 %<br>[STL](patterns/grid-hexagon-weave/gridhexagonweave-medium.stl) · [guide](patterns/grid-hexagon-weave/gridhexagonweave-medium-guide.pdf) · [proof](patterns/grid-hexagon-weave/gridhexagonweave-medium-proof.json) | 68 twists<br>41 %, 11 %, 5.5 %<br>[STL](patterns/grid-hexagon-weave/gridhexagonweave-hard.stl) · [guide](patterns/grid-hexagon-weave/gridhexagonweave-hard-guide.pdf) · [proof](patterns/grid-hexagon-weave/gridhexagonweave-hard-proof.json) |
| [Grid hexagon clusters](patterns/grid-hexagon-clusters) | 5 twists<br>70 %, 4.7 %, 2.2 %<br>[STL](patterns/grid-hexagon-clusters/gridhexagonclusters-test.stl) · [guide](patterns/grid-hexagon-clusters/gridhexagonclusters-test-guide.pdf) · [video](patterns/grid-hexagon-clusters/gridhexagonclusters-test-proof.mp4) | 18 twists<br>39 %, 11 %, 0.7 %<br>[STL](patterns/grid-hexagon-clusters/gridhexagonclusters-easy.stl) · [guide](patterns/grid-hexagon-clusters/gridhexagonclusters-easy-guide.pdf) · [video](patterns/grid-hexagon-clusters/gridhexagonclusters-easy-proof.mp4) | 32 twists<br>63 %, 6.2 %, 2.2 %<br>[STL](patterns/grid-hexagon-clusters/gridhexagonclusters-medium.stl) · [guide](patterns/grid-hexagon-clusters/gridhexagonclusters-medium-guide.pdf) · [proof](patterns/grid-hexagon-clusters/gridhexagonclusters-medium-proof.json) | 72 twists<br>46 %, 14 %, 2.6 %<br>[STL](patterns/grid-hexagon-clusters/gridhexagonclusters-hard.stl) · [guide](patterns/grid-hexagon-clusters/gridhexagonclusters-hard-guide.pdf) · [proof](patterns/grid-hexagon-clusters/gridhexagonclusters-hard-proof.json) |
| [Grid hexagon braid](patterns/grid-hexagon-braid) | 5 twists<br>61 %, 24 %, 2.9 %<br>[STL](patterns/grid-hexagon-braid/gridhexagonbraid-test.stl) · [guide](patterns/grid-hexagon-braid/gridhexagonbraid-test-guide.pdf) · [video](patterns/grid-hexagon-braid/gridhexagonbraid-test-proof.mp4) | 20 twists<br>41 %, 14 %, 0.8 %<br>[STL](patterns/grid-hexagon-braid/gridhexagonbraid-easy.stl) · [guide](patterns/grid-hexagon-braid/gridhexagonbraid-easy-guide.pdf) · [video](patterns/grid-hexagon-braid/gridhexagonbraid-easy-proof.mp4) | 36 twists<br>36 %, 6.9 %, 1.8 %<br>[STL](patterns/grid-hexagon-braid/gridhexagonbraid-medium.stl) · [guide](patterns/grid-hexagon-braid/gridhexagonbraid-medium-guide.pdf) · [proof](patterns/grid-hexagon-braid/gridhexagonbraid-medium-proof.json) | 71 twists<br>34 %, 16 %, 3.7 %<br>[STL](patterns/grid-hexagon-braid/gridhexagonbraid-hard.stl) · [guide](patterns/grid-hexagon-braid/gridhexagonbraid-hard-guide.pdf) · [proof](patterns/grid-hexagon-braid/gridhexagonbraid-hard-proof.json) |
| [Grid hexagon dots](patterns/grid-hexagon-dots) | 7 twists<br>53 %, 3.7 %, 1.2 %<br>[STL](patterns/grid-hexagon-dots/gridhexagondots-test.stl) · [guide](patterns/grid-hexagon-dots/gridhexagondots-test-guide.pdf) · [video](patterns/grid-hexagon-dots/gridhexagondots-test-proof.mp4) | 23 twists<br>63 %, 2.9 %, 0.4 %<br>[STL](patterns/grid-hexagon-dots/gridhexagondots-easy.stl) · [guide](patterns/grid-hexagon-dots/gridhexagondots-easy-guide.pdf) · [video](patterns/grid-hexagon-dots/gridhexagondots-easy-proof.mp4) | 46 twists<br>53 %, 4.1 %, 0.9 %<br>[STL](patterns/grid-hexagon-dots/gridhexagondots-medium.stl) · [guide](patterns/grid-hexagon-dots/gridhexagondots-medium-guide.pdf) · [proof](patterns/grid-hexagon-dots/gridhexagondots-medium-proof.json) | 95 twists<br>51 %, 14 %, 2.6 %<br>[STL](patterns/grid-hexagon-dots/gridhexagondots-hard.stl) · [guide](patterns/grid-hexagon-dots/gridhexagondots-hard-guide.pdf) · [proof](patterns/grid-hexagon-dots/gridhexagondots-hard-proof.json) |
| [Grid hexagon rosettes](patterns/grid-hexagon-rosettes) | 7 twists<br>82 %, 4.0 %, 1.3 %<br>[STL](patterns/grid-hexagon-rosettes/gridhexagonrosettes-test.stl) · [guide](patterns/grid-hexagon-rosettes/gridhexagonrosettes-test-guide.pdf) · [video](patterns/grid-hexagon-rosettes/gridhexagonrosettes-test-proof.mp4) | 29 twists<br>53 %, 9.6 %, 0.4 %<br>[STL](patterns/grid-hexagon-rosettes/gridhexagonrosettes-easy.stl) · [guide](patterns/grid-hexagon-rosettes/gridhexagonrosettes-easy-guide.pdf) · [video](patterns/grid-hexagon-rosettes/gridhexagonrosettes-easy-proof.mp4) | 58 twists<br>63 %, 4.8 %, 0.6 %<br>[STL](patterns/grid-hexagon-rosettes/gridhexagonrosettes-medium.stl) · [guide](patterns/grid-hexagon-rosettes/gridhexagonrosettes-medium-guide.pdf) · [proof](patterns/grid-hexagon-rosettes/gridhexagonrosettes-medium-proof.json) | 107 twists<br>56 %, 8.4 %, 2.4 %<br>[STL](patterns/grid-hexagon-rosettes/gridhexagonrosettes-hard.stl) · [guide](patterns/grid-hexagon-rosettes/gridhexagonrosettes-hard-guide.pdf) · [proof](patterns/grid-hexagon-rosettes/gridhexagonrosettes-hard-proof.json) |
| [Grid hexagon islands](patterns/grid-hexagon-islands) | 7 twists<br>58 %, 3.6 %, 0.4 %<br>[STL](patterns/grid-hexagon-islands/gridhexagonislands-test.stl) · [guide](patterns/grid-hexagon-islands/gridhexagonislands-test-guide.pdf) · [video](patterns/grid-hexagon-islands/gridhexagonislands-test-proof.mp4) | 25 twists<br>61 %, 3.5 %, 0.7 %<br>[STL](patterns/grid-hexagon-islands/gridhexagonislands-easy.stl) · [guide](patterns/grid-hexagon-islands/gridhexagonislands-easy-guide.pdf) · [video](patterns/grid-hexagon-islands/gridhexagonislands-easy-proof.mp4) | 44 twists<br>61 %, 5.5 %, 0.9 %<br>[STL](patterns/grid-hexagon-islands/gridhexagonislands-medium.stl) · [guide](patterns/grid-hexagon-islands/gridhexagonislands-medium-guide.pdf) · [proof](patterns/grid-hexagon-islands/gridhexagonislands-medium-proof.json) | 93 twists<br>51 %, 7.1 %, 2.2 %<br>[STL](patterns/grid-hexagon-islands/gridhexagonislands-hard.stl) · [guide](patterns/grid-hexagon-islands/gridhexagonislands-hard-guide.pdf) · [proof](patterns/grid-hexagon-islands/gridhexagonislands-hard-proof.json) |
| [Grid hexagon ripples](patterns/grid-hexagon-ripples) | 6 twists<br>75 %, 3.7 %, 0.7 %<br>[STL](patterns/grid-hexagon-ripples/gridhexagonripples-test.stl) · [guide](patterns/grid-hexagon-ripples/gridhexagonripples-test-guide.pdf) · [video](patterns/grid-hexagon-ripples/gridhexagonripples-test-proof.mp4) | 28 twists<br>63 %, 3.4 %, 0.2 %<br>[STL](patterns/grid-hexagon-ripples/gridhexagonripples-easy.stl) · [guide](patterns/grid-hexagon-ripples/gridhexagonripples-easy-guide.pdf) · [video](patterns/grid-hexagon-ripples/gridhexagonripples-easy-proof.mp4) | 55 twists<br>56 %, 13 %, 0.9 %<br>[STL](patterns/grid-hexagon-ripples/gridhexagonripples-medium.stl) · [guide](patterns/grid-hexagon-ripples/gridhexagonripples-medium-guide.pdf) · [proof](patterns/grid-hexagon-ripples/gridhexagonripples-medium-proof.json) | 112 twists<br>65 %, 7.9 %, 1.9 %<br>[STL](patterns/grid-hexagon-ripples/gridhexagonripples-hard.stl) · [guide](patterns/grid-hexagon-ripples/gridhexagonripples-hard-guide.pdf) · [proof](patterns/grid-hexagon-ripples/gridhexagonripples-hard-proof.json) |
| [Grid hexagon slats](patterns/grid-hexagon-slats) | 5 twists<br>58 %, 4.7 %, 1.9 %<br>[STL](patterns/grid-hexagon-slats/gridhexagonslats-test.stl) · [guide](patterns/grid-hexagon-slats/gridhexagonslats-test-guide.pdf) · [video](patterns/grid-hexagon-slats/gridhexagonslats-test-proof.mp4) | 24 twists<br>92 %, 3.2 %, 0.2 %<br>[STL](patterns/grid-hexagon-slats/gridhexagonslats-easy.stl) · [guide](patterns/grid-hexagon-slats/gridhexagonslats-easy-guide.pdf) · [video](patterns/grid-hexagon-slats/gridhexagonslats-easy-proof.mp4) | 48 twists<br>58 %, 5.7 %, 0.3 %<br>[STL](patterns/grid-hexagon-slats/gridhexagonslats-medium.stl) · [guide](patterns/grid-hexagon-slats/gridhexagonslats-medium-guide.pdf) · [proof](patterns/grid-hexagon-slats/gridhexagonslats-medium-proof.json) | 99 twists<br>56 %, 7.6 %, 1.0 %<br>[STL](patterns/grid-hexagon-slats/gridhexagonslats-hard.stl) · [guide](patterns/grid-hexagon-slats/gridhexagonslats-hard-guide.pdf) · [proof](patterns/grid-hexagon-slats/gridhexagonslats-hard-proof.json) |
| [Grid hexagon pairs](patterns/grid-hexagon-pairs) | 7 twists<br>75 %, 2.0 %, 0.2 %<br>[STL](patterns/grid-hexagon-pairs/gridhexagonpairs-test.stl) · [guide](patterns/grid-hexagon-pairs/gridhexagonpairs-test-guide.pdf) · [video](patterns/grid-hexagon-pairs/gridhexagonpairs-test-proof.mp4) | 24 twists<br>61 %, 4.0 %, 0.4 %<br>[STL](patterns/grid-hexagon-pairs/gridhexagonpairs-easy.stl) · [guide](patterns/grid-hexagon-pairs/gridhexagonpairs-easy-guide.pdf) · [video](patterns/grid-hexagon-pairs/gridhexagonpairs-easy-proof.mp4) | 45 twists<br>61 %, 4.1 %, 0.9 %<br>[STL](patterns/grid-hexagon-pairs/gridhexagonpairs-medium.stl) · [guide](patterns/grid-hexagon-pairs/gridhexagonpairs-medium-guide.pdf) · [proof](patterns/grid-hexagon-pairs/gridhexagonpairs-medium-proof.json) | 80 twists<br>51 %, 9.6 %, 1.9 %<br>[STL](patterns/grid-hexagon-pairs/gridhexagonpairs-hard.stl) · [guide](patterns/grid-hexagon-pairs/gridhexagonpairs-hard-guide.pdf) · [proof](patterns/grid-hexagon-pairs/gridhexagonpairs-hard-proof.json) |
| [Grid double hexagon rows](patterns/grid-hexagon-rows-double) | 6 twists<br>68 %, 4.2 %, 0.5 %<br>[STL](patterns/grid-hexagon-rows-double/gridhexagonrowsdouble-test.stl) · [guide](patterns/grid-hexagon-rows-double/gridhexagonrowsdouble-test-guide.pdf) · [video](patterns/grid-hexagon-rows-double/gridhexagonrowsdouble-test-proof.mp4) | 24 twists<br>65 %, 7.0 %, 0.8 %<br>[STL](patterns/grid-hexagon-rows-double/gridhexagonrowsdouble-easy.stl) · [guide](patterns/grid-hexagon-rows-double/gridhexagonrowsdouble-easy-guide.pdf) · [video](patterns/grid-hexagon-rows-double/gridhexagonrowsdouble-easy-proof.mp4) | 42 twists<br>65 %, 4.7 %, 0.7 %<br>[STL](patterns/grid-hexagon-rows-double/gridhexagonrowsdouble-medium.stl) · [guide](patterns/grid-hexagon-rows-double/gridhexagonrowsdouble-medium-guide.pdf) · [proof](patterns/grid-hexagon-rows-double/gridhexagonrowsdouble-medium-proof.json) | 85 twists<br>56 %, 22 %, 6.3 %<br>[STL](patterns/grid-hexagon-rows-double/gridhexagonrowsdouble-hard.stl) · [guide](patterns/grid-hexagon-rows-double/gridhexagonrowsdouble-hard-guide.pdf) · [proof](patterns/grid-hexagon-rows-double/gridhexagonrowsdouble-hard-proof.json) |
| [Grid wide hexagon rows](patterns/grid-hexagon-rows-wide) | 9 twists<br>65 %, 4.2 %, 1.3 %<br>[STL](patterns/grid-hexagon-rows-wide/gridhexagonrowswide-test.stl) · [guide](patterns/grid-hexagon-rows-wide/gridhexagonrowswide-test-guide.pdf) · [video](patterns/grid-hexagon-rows-wide/gridhexagonrowswide-test-proof.mp4) | 34 twists<br>68 %, 2.8 %, 0.2 %<br>[STL](patterns/grid-hexagon-rows-wide/gridhexagonrowswide-easy.stl) · [guide](patterns/grid-hexagon-rows-wide/gridhexagonrowswide-easy-guide.pdf) · [video](patterns/grid-hexagon-rows-wide/gridhexagonrowswide-easy-proof.mp4) | 64 twists<br>56 %, 12 %, 1.7 %<br>[STL](patterns/grid-hexagon-rows-wide/gridhexagonrowswide-medium.stl) · [guide](patterns/grid-hexagon-rows-wide/gridhexagonrowswide-medium-guide.pdf) · [proof](patterns/grid-hexagon-rows-wide/gridhexagonrowswide-medium-proof.json) | 130 twists<br>58 %, 7.5 %, 3.2 %<br>[STL](patterns/grid-hexagon-rows-wide/gridhexagonrowswide-hard.stl) · [guide](patterns/grid-hexagon-rows-wide/gridhexagonrowswide-hard-guide.pdf) · [proof](patterns/grid-hexagon-rows-wide/gridhexagonrowswide-hard-proof.json) |

```
python3 tools/levels.py slats --list                 # the OpenSCAD settings of each level
python3 tools/levels.py slats --level test           # make its STL file again
```

## Modular origami

**Start with the [snap pieces](#snap-pieces).** The Sonobe and pyramid units
below are paper designs: printed in PETG they are hard to slot together and
come apart again. Two designs are confirmed in print: the triangle snap tiles,
and the tetrahedron of [twist tiles](#twist-tiles), flat tiles without any folds.

### Snap pieces

| | |
|---|---|
| [![](modular/snap-tiles/preview.png)](modular/snap-tiles) | **[Snap tiles](modular/snap-tiles)** (`edge` = 50 mm)<br>Triangle, square, pentagon and hexagon. Every side is the same, so any tile fits any other at any angle. |
| [![](modular/twist-tiles/preview.png)](modular/twist-tiles) | **[Twist tiles](#twist-tiles)** (`edge` = 60 mm)<br>Flat tiles without folds, 0.6 mm thick, that lock with a twist. The tetrahedron works in print; the cube is on the [next test plate](modular/next-print). Each solid has its own tiles. |
| [![](modular/fold-units/proof/fold12-stage3.png)](modular/fold-units) | **[Folded twist units](#folded-twist-units)** (`edge` = 60 mm)<br>One square with a crease, like a Sonobe unit, with the lock of the twist tiles. One drawing for every model. The star of 12 units holds in the simulator; not printed yet. |
| [![](modular/click-tiles/tetrahedron.png)](modular/click-tiles) | **[Click tiles](modular/click-tiles)** (`edge` = 60 mm)<br>**On hold, don't print:** the last tile can't be guided in, and the lock is unproven. |
| [![](modular/covered-tiles/preview.png)](modular/covered-tiles) | **[Covered tiles](modular/covered-tiles)**<br>**Failed in print, don't use:** the tiles don't line up and the covers don't hold. |
| [![](modular/snap-pyramids/preview.png)](modular/snap-pyramids) | **[Snap pyramids](modular/snap-pyramids)** (`edge` = 50 mm)<br>A pyramid on 3, 4 or 5 sides, folded from one piece. It replaces a snap tile on any face, to make stars. |
| [![](modular/clip-tiles/preview.png)](modular/clip-tiles) | **[Clip tiles](modular/clip-tiles)** (`edge` = 40 mm)<br>Smaller tiles joined by loose clips, one per edge. They hold far less than the snap tiles: for small models only. Not printed yet. A worn clip is easy to replace. |

The triangle snap tiles have been printed: they go together well and stay in
place. The other snap pieces use the same joint, but have only been simulated.

**Print the test first:** `modular/snap-tiles/snaptiles-test.stl`, two strips
with one joint. If the tongue is hard to push in, set `loose=0.2` in the
`.scad` files. If it falls out, the slits are printing too wide.

![](modular/snap-tiles/joint.png)

To assemble:
1. The smooth face is the outside, the grooves are inside. Hold a piece with the
   grooves towards you: fold every tongue towards you, and the ridges of the
   pyramids too. Do every piece the same way round, or their tongues won't meet
   the slits.
2. Hold a tongue at a right angle to the other tile and push it through the
   slit **from outside**, over the tile's edge. Bow it a little between two
   fingers to start it.
3. Lay the two tiles down to their angle. The head is now caught inside.
4. Each side has two tongues, one from each tile. Do both.

Everything is pushed in from outside, so the last tile closes like the first.
To take a model apart, bow the head again and slide it back out.

#### Twist tiles

[![](modular/twist-tiles/preview.png)](modular/twist-tiles)

Flat polygons, 0.6 mm thick, without folds, tabs, glue or loose parts. Every side has a
hook with a slit. A tile is held over its place, turned a little to the left, pressed down
and twisted to the right like a jar lid: all its sides catch at once and click. The last
tile goes in from outside, exactly like the others.

**The tetrahedron is confirmed in print** (24 December 2026, PETG, 60 mm edges): three were
printed with different fits, all three work fine. The best had every line 0.05 mm further in,
and that is now the setting (`fit = -0.05`).

* **Next: a cube**, on the [next test plate](#next-test-plate), in that fit. Simulated, not printed yet.
* **Another printer?** Find your fit first with
  [`twisttiles-first-print.stl`](modular/twist-tiles/twisttiles-first-print.stl), the three tetrahedra
  on one plate, and its [guide](modular/twist-tiles/first-print.pdf).

What the [simulator](#simulating-whole-modular-models) says, for 60 mm edges:

| Solid | Last tile goes in by hand | Finished model, no friction | Passes |
|---|---|---|:-:|
| Cube, `fit = -0.05`, wider slit mouth | 2 N to press, 8 N on each hook; 11 N if the plastic is rough | edges within 0.44 to 0.49 mm; comes back after 5 N on a tile, any way | yes |
| Tetrahedron, `fit = -0.05` | 5 N, 5 N | within 0.75 mm, over the limit of 0.5; **works fine in print** | no |
| Tetrahedron, as drawn | 5 N, 5 N | within 0.25 to 0.51 mm: one knock of four misses the 0.5 mm limit; comes back after 5 N; works fine in print | just |
| Dodecahedron, `fit = -0.05` | 4 N, 12 N: too hard | within 0.59 mm, 3.3 mm of room to move | no |
| Dodecahedron, as drawn | 1 N, 4 N | within 0.35 mm, but a tile has 2 mm of room to move in its slits (limit 1.5) | no |
| Octahedron, icosahedron, cuboctahedron, icosidodecahedron | mostly | a knock leaves tiles 1 to 3 mm out of true | no |

On the octahedron neighbouring tiles can turn a little against each other, like gears, and
none of the tooth heights tried cures that. All four solids with more than three tiles at a
corner fail; so far this shape suits the cube and the tetrahedron.

Films: [tetrahedron](modular/twist-tiles/proof/tetrahedron.mp4), [cube](modular/twist-tiles/proof/cube.mp4).
Every test, failures included: [results](modular/twist-tiles/proof/results.md).

The simulator is right that all three fits go together, but stricter than the hand about how true
the finished model sits: [the comparison](modular/twist-tiles/proof/results.md#against-the-print).
Its limit stays. Slits too narrow are worse than too wide: in the cube, slits 0.1 mm narrower make the last tile too hard
to turn (12 N on each hook), 0.1 mm wider ones leave gaps of 1.2 mm.

**Corrected:** I first called an earlier cube ready to print. It wasn't: a finer simulation showed 15 N on each
hook. The sheet was pinched at the mouth of the slit, so the mouth is wider now and the tooth higher. The forces
of the dodecahedron and the other solids come from the older, coarser runs and may be too low.
The sizes differ per solid: see `next-print.scad` for the cube, `twisttiles.scad` for the tetrahedron. `angle` in the `.scad` is the angle between two faces.

#### Folded twist units

[![](modular/fold-units/proof/fold12-stage3.png)](modular/fold-units)

Meant for the solids the flat tiles can't do. One square, folded once from corner to corner like a Sonobe unit, with
the twist lock of the tiles on its four sides, **two hooks on each**. One unit stands on every edge of a solid, and
three wings make a pyramid on every triangle. **The wings always meet at a right angle**, so
[one drawing](modular/fold-units/foldunit.scad) fits every model; only the number of units and the fold differ.

**Version 2** has the joint that stayed in the [joint test](#joint-test): tooth 1.3 mm, slit 0.8 mm. **Printed on 2026-12-25: the star of 12 goes
together, but it is stiff, sits a little askew at the joints and comes apart when pressed from the side.** Why, and what to do: [room test](#room-test). The first
version (tooth and slit 0.7 mm) was printed on 2026-12-24: 3 units went together but didn't stay, and even 2 came apart.

| Units | Model | Wings, as you fold them | Simulated |
|:-:|---|---|---|
| 3 | double pyramid | 110°, a ridge | not yet with version 2 (the first one just missed, 0.52 mm open) |
| 6 | cube | flat, not folded | not yet |
| 12 | star on an octahedron, 139 mm | 141°, a valley | holds, and can be closed by hand, but it is stiff: see below |
| 30 | star on an icosahedron, 198 mm | 112°, a valley | the last unit doesn't go in; the [smaller unit](#icosahedron-of-30-small-units) **works in print** |

What the simulator says about the star of 12, version 2:

* **Units stay together while you build:** two or three of them hold when a corner is pushed with 8 N. The third goes in with 6 N to press and 5 N on a hook.
* **The finished star holds:** after 5 N on one unit, any of six ways, its edges come back to 0.3 to 0.8 mm. Knocked and let go without any
  friction, it settles to 0.34 mm.
* **The last unit is stiff:** 8 to 10 N on a hook, and 7 to 10 N to squeeze a side in. The limit is 10 N. Cup the star in one hand, thumb and fingers
  on two units across the gap from each other. Twist the last unit until those two sides click, **then stop**, and squeeze in the other two one by one.
  Twisting on, or holding only the far side of the star, pulls its neighbours apart.
* **How true it closes depends on your slits.** 0.1 mm tighter than drawn: passes from three starting positions. 0.05 mm tighter: passes from one of two.
  As drawn: the edges close to 0.44 mm, but corners end up 0.55 mm out of place and the limit is 0.5. In the joint test the printed slits came out
  tighter than drawn; by how much isn't known.
* **Why two hooks:** one hook in the middle of a side is a pivot. With one, the star stayed 2 to 6 mm open after the same pushes.
* **What it costs:** the corners are cut off to let the hooks swing in, so the points of the star are open, about 2 cm across.

Every test, failures included: [results](modular/fold-units/proof/results.md). Film: [the last unit and the finished star](modular/fold-units/proof/v2.mp4),
the last unit with slits 0.1 mm tighter than drawn, the finished star as drawn
([first version](modular/fold-units/proof/fold12.mp4)).

**To print:** [`star-v2-1-try-3.stl`](modular/next-print/star-v2-1-try-3.stl) first, 3 units, 7 g. Only if they click and hold:
[`star-v2-2-other-9.stl`](modular/next-print/star-v2-2-other-9.stl). [Guide](modular/next-print/star.pdf).

#### Joint test

[![](modular/joint-test/joint-test.png)](modular/joint-test/joint-test.pdf)

**[`joint-test.stl`](modular/joint-test/joint-test.stl)**: 9 pairs of flat pieces on one plate, 191 x 196 mm, 17 g, 2 layers of 0.3 mm. Every pair is one joint of the
folded unit, with a higher tooth (round holes: 1.0, 1.3 or 1.6 mm) and a tighter or wider slit (square holes: 0.6, 0.7 or 0.8 mm). Find the pair that goes in by
hand and then stays: [guide](modular/joint-test/joint-test.pdf). In the simulator all nine hold when a corner is pushed with 8 N, and need 2 to 5 N on a hook.
`tools/modshake.py` does the pushing: any corner, any way, without friction.

Printed on 2026-12-25 (PETG, 2 layers of 0.3 mm):

| | Slit 0.6 mm | Slit 0.7 mm | Slit 0.8 mm |
|---|:-:|:-:|:-:|
| **Tooth 1.0 mm** | doesn't go together reliably | doesn't go together reliably | works, not ideal |
| **Tooth 1.3 mm** | works, not ideal | doesn't go together reliably | **best** |
| **Tooth 1.6 mm** | doesn't go together reliably | doesn't go together reliably | works |

So the printed slits come out tighter than drawn: only the widest worked with every tooth. An even wider one wasn't tried.

#### Icosahedron of 30 small units

**Printed and built, 2026-12-28: "the icosahedron works well with the 0.6 mm thick module".** The first ball of 30 that works in print.

**To print**, 2 layers of 0.3 mm. All plates have the same units, only packed differently:

| Plate | Size | Between units | Slicer |
|---|---|---|---|
| **[`icosa-plate-12.stl`](modular/icosahedron/icosa-plate-12.stl)**, 20 g | 201.5 x 201.5 mm | 1 mm | set the solid infill to **0°**: the creases lie near 45°, and lines along a crease make it weak |
| [`icosa-plate-11.stl`](modular/icosahedron/icosa-plate-11.stl), 18 g | 200 x 200 mm | 1.5 mm | as usual (45°) |
| [`icosa-plate-9.stl`](modular/icosahedron/icosa-plate-9.stl), 15 g | 192 x 193 mm | 5 mm | as usual (45°) |

**The fit, printed on 2026-12-25 (PETG):** units drawn 0.08 mm thinner all round ([first 3](modular/icosahedron/icosa-try-3.stl)) fit into each other but need some force; 0.18 mm
thinner ([one round hole](modular/icosahedron/icosa-try-3b.stl)) is a little loose. The plates have 0.08. All 30 make a star on an icosahedron, about 165 mm across. The [unit](modular/icosahedron/icosa-unit.scad) has sides of 50 mm, hooks of 3.5 mm, and the
tooth and slit that stayed in the joint test. It doesn't fit the units of the star of 12.

**How to assemble it: [guide](modular/icosahedron/icosahedron.pdf)**, with a map of all 30 units in building order (5, 5, 10, 5, 5).

[![](modular/icosahedron/icosahedron-2.png)](modular/icosahedron/icosahedron.pdf)

Fold every unit towards its smooth side until the wings stand at about 112°. Hold it a little towards its two tips, turn it about 20° to the left, press it down, and keep
pressing while you twist it to the right. Keep twisting until every side clicks. Only the last
unit is different: cup the ball in one hand, stop twisting when two sides click, and squeeze in the other two one at a time.

Two rules build the ball: **three units meet at every point, five at every hollow.** It ends with 20 points and 12 hollows. Half built it is loose, so hold it.

What the simulator says so far:

* **The first 3 units go together and hold.** The second and third go in with 7 to 8 N to press and 2 to 6 N on a hook, and click home by twisting alone. Three together
  hold when a corner is pushed with 8 N. The same with lines 0.05 and 0.08 mm thinner.
* **The last unit goes in** with its four neighbours held still: 0.09 mm open, at most 10 N (the limit), bending 1.9 %. It also goes into a loose ball of 29, cupped in
  one hand: 0.35 mm open, 10 N, bending 1.3 %. Both with lines exactly as drawn.
* **The finished ball just misses:** its edges close to 0.39 mm, but a corner ends up 0.55 mm out of place and the limit is 0.5.
* **Lines that really print 0.08 mm thinner make the ball looser:** its edges then rest 0.74 mm open and corners 1.07 mm out of place. The last unit still clicks into a
  loose ball, with only 6 N on a hook, but settles 0.61 mm open; at 0.04 mm thinner it takes 8 N and settles 0.51 mm open, corners 0.76 mm out of place. Only lines exactly as
  drawn pass every limit. The printer's fat lines should bring it back towards the first figures; the printed units needed some force, so they aren't that thin.
* **A looser unit helps as the last one:** with lines 0.03 mm too fat the last unit jams, but one drawn 0.1 mm thinner goes in there, 0.39 mm open at 10 N
  (neighbours held still).
* **The line width of the printer matters:** if the lines come out 0.03 mm fatter than meant, the last unit jams. If they come out 0.05 mm thinner, a pair opens at 8 N in one
  of two tests. At 0.18 mm thinner a hook needs only 1 N and three units still hold 8 N, but up to 1.8 mm open, and a pair opens in one of two tests.
* **Why the unit is new:** the wings of 30 units are folded more steeply than those of 12, and with the old unit two sides land on top of the neighbours' hooks. The new one
  has a deeper way in on two sides.
* **Flat triangles were tried too,** 20 of them with two hooks a side. The last one goes in with 3 N on a hook, but a pair opens at 4 to 8 N and the ball ends up 1 to 2 mm out of
  true: at 138° the slits have to be more than twice as wide as the sheet.

#### Harder models from the same unit

[![](modular/fold-units/proof/harder.png)](modular/fold-units/proof/results.md)

Every shape made only of equal triangles can be built from these units, one on every edge. New here: **two kinds of fold in one model** (steep ones orange). Not printed yet.

| Units | Model | Folds | Simulated so far (lines 0.04 mm thinner) | Guide |
|:-:|---|---|---|---|
| 36 | cube with a pyramid on every side, 17 cm | 24 at 141°, 12 at 51° | steep unit goes in (6 N on a hook), three units hold 8 N, last unit goes in with its neighbours held (10 N, the limit) | [cube-36](modular/harder/cube-36.pdf) |
| 48 | big octahedron, 20 cm | 24 at 141°, 24 at 70° | the same: 6 N, hold, 9 N | [octahedron-48](modular/harder/octahedron-48.pdf) |
| 90 | dodecahedron with a pyramid on every side, 25 cm | 60 at 112°, 30 at 59° | the same: 6 N, hold, 9 N | [dodecahedron-90](modular/harder/dodecahedron-90.pdf) |
| 120 | big icosahedron, 28 cm | 60 at 112°, 60 at 70° | 6 N, 9 N; three units not pushed | [icosahedron-120](modular/harder/icosahedron-120.pdf) |

A steep unit has to go in while only one of its halves has neighbours: turn that half in its own plane. All four have an order that never needs more, in rounds of 4 or 5 equal
units; the guides show every round. The 48 and the 120 also have one round where every unit catches all four sides at once. The bigger models are
softer than the ball of 30.

Whole models of 36, 48 and 90, simulated: nothing comes apart when a unit is pushed with 5 N, but **none sits true**: corners rest 1.1 to 1.4 mm out of place (limit 0.5; the ball
of 30, which works in print: 0.8), and after a push 2.4 to 3.5 mm (ball: 1.3). The last unit clicks in on all sides in the 36 and the 48 (8 to 9 N on a hook). **In the 90 it
failed** (42 N): stop twisting as soon as it gets stiff, and squeeze the sides in. That way hasn't been simulated on the 90 yet, and no whole 120. Start with steps 1 and 2 of the 36.

#### Room test

**[`room-test.stl`](modular/joint-test/room-test.stl)**: 3 pairs like those of the joint test, 191 x 63 mm, 6 g. In the printed star the neighbour's tab has
only 0.16 mm of room between its stop and the tooth. If every line comes out 0.1 mm fat, it doesn't fit: it rides up on the tooth. These pairs have
more room: 1 round hole 0.3 mm more, 2 holes 0.5 mm, 3 holes 0.7 mm. Tooth and slit are the best ones of the joint test.

What the simulator says about two units, with the lines printed fat (without friction; at most 0.5 mm open is home):

| | 0.05 mm fat | 0.1 mm fat |
|---|---|---|
| As printed | 0.42 mm open, holds 8 N | **4.5 mm open, comes apart at 4 N** |
| 0.3 mm more room | 0.37 mm, holds 8 N | 0.29 mm, holds 8 N, bends 2.8 % on the way in (limit 2.5) |
| 0.5 mm more room | 0.59 mm, holds 8 N | 0.30 mm, holds 8 N |
| 0.7 mm more room | 0.88 mm, holds 8 N | 0.56 mm, holds 8 N |

#### Next test plate

**[`next-print.stl`](modular/next-print/next-print.stl)**: one plate, 200 x 200 mm, 24 g, 2 layers of 0.3 mm, with the 6 tiles
of the cube and 3 folded units. The [guide](modular/next-print/next-print.pdf) has a page for each. These 3 units are the
[first kind](modular/fold-units/foldunit-one-hook.scad), with one hook on a side: right for the double pyramid
([film](modular/fold-units/proof/one-hook/fold3.mp4)), too weak for the star. The two kinds don't fit each other.

#### Click tiles (on hold, don't print)

**Never printed, and unlikely to work:** the last tile's three stiff tabs would have to
click in blind, and nothing shows that the lock holds. Print snap tiles or twist tiles instead.

Smooth tiles without loose parts. Each side has either a wide tab, folding on a
crease, or a socket at the back: two leaning blocks and a ramp. The tab slides between
the blocks, rides over the ramp and drops: its window catches behind the ramp. The tab
has 0.25 mm of play on each side, so the blocks line the tiles up. Everything prints
flat, without bridges or supports (the blocks lean 45°).

1. Print [`clicktiles-test.stl`](modular/click-tiles/clicktiles-test.stl) first: tiles 0
   and 1 of the tetrahedron. If the tab is hard to push in, set `play = 0.35` in
   `clicktiles.scad`; if it is sloppy, `0.15`.
2. If they line up and hold, print
   [`clicktiles-rest.stl`](modular/click-tiles/clicktiles-rest.stl), tiles 2 and 3.
   `clicktiles-tetrahedron.stl` has all four, with 60 mm sides.
3. Fold the tabs towards the guides. Join tiles 0 and 1, then push tile 2 (two tabs)
   straight in, and tile 3 (three tabs) last.

![](modular/click-tiles/tetrahedron.png)

Only the fit of the parts was checked, on the computer; the print has to tell how well it holds.
The tetrahedron is the only model so far. A closed model is not meant to come apart.

#### Covered tiles (failed in print, don't use)

**Printed as a tetrahedron, this design did not work:** the tiles slide along each
other and don't line up, the covers sit crooked, and their tongues are too weak to be
pushed into a closed model. The holding figures for it below assumed stiff tiles
and were wrong in practice. Use snap tiles instead.

On snap tiles the tongues and slits are visible. Covered tiles hide them: the
model is built from tiles as above, then every face gets a smooth cover that
snaps on **from outside**, so the last face is no harder than the first.

![](modular/covered-tiles/joint.png)

1. Print `coveredtiles-test.stl` first: two strips to join, and a cover for one.
2. Build the whole model from the tiles (`coveredtiles-triangle`, `-square`,
   `-pentagon`, `-hexagon`). Every side has one tongue and two slits. The
   neighbour's tongue goes into the slit **farther from this side's own
   tongue**; the slit in the middle stays free for the cover.
3. Fold a cover's tongues all the way under it, towards the grooves, crease
   them hard and let them open again to about 60°.
4. Lay the cover on its tile, smooth face up, and turn it until its tongues
   stand over the free slits. Set them in one side at a time, then press each
   edge down until it clicks. In the simulation each tongue needs under 1 N.

**Example: a tetrahedron on one plate.** Print
[`coveredtiles-tetrahedron.stl`](modular/covered-tiles/coveredtiles-tetrahedron.stl)
(4 tiles and 4 covers, 70 mm sides, on a 220 mm bed). At 70 mm the two slits of a
side are 7 mm apart instead of 2 mm, so its edges are less likely to tear than
those of the 60 mm tiles.

![](modular/covered-tiles/tetrahedron.png)

A cover can lift by 1.3 to 1.8 mm before its tongues catch; then each holds about
13 N. At the model's edges a narrow groove stays open between the covers.
The covers only fit covered tiles: the 50 mm snap tiles have no slit for them.
A model takes twice the plastic of plain snap tiles.

| Model | Pieces |
|---|---|
| Tetrahedron, octahedron, icosahedron | 4, 8, 20 triangles |
| Cube | 6 squares |
| Dodecahedron | 12 pentagons |
| Cuboctahedron | 8 triangles, 6 squares |
| Truncated tetrahedron | 4 triangles, 4 hexagons |
| Truncated octahedron | 6 squares, 8 hexagons |
| Icosidodecahedron | 20 triangles, 12 pentagons |
| Truncated icosahedron (football) | 12 pentagons, 20 hexagons |
| Stars | the same solid, with a pyramid of as many sides in place of any tile |

The first four rows went through the holding test below, and so did the stars
on the tetrahedron, cube, octahedron and dodecahedron. The others are
expected to hold the same way. Clip tiles need one clip per edge: 6 for a tetrahedron, 12 for a cube or
an octahedron, 30 for a dodecahedron.

Plates for a 220 mm bed (the middle 200 × 200 mm is used), one kind of piece
each: `<file>-plate220-<piece>.stl`. Single pieces are `<file>-<piece>.stl`.

| Plate | Pieces |
|---|:-:|
| `snaptiles-plate220-triangle`, `-square`, `-pentagon`, `-hexagon` | 15, 9, 4, 2 |
| `coveredtiles-plate220-triangle`, `-square`, `-pentagon`, `-hexagon` | 11, 5, 3, 1 |
| `coveredtiles-plate220-triangle-cover`, `-square-cover`, `-pentagon-cover`, `-hexagon-cover` | 12, 4, 3, 1 |
| `snappyramids-plate220-3`, `-4`, `-5` | 6, 4, 4 |
| `cliptiles-plate220-triangle`, `-square`, `-pentagon`, `-hexagon` | 38, 16, 8, 5 |
| `cliptiles-plate220-clip` | 110 |

### Simulating whole modular models

```
python3 tools/modsim.py --selftest                      # textbook cases: is the simulator right?
python3 tools/modproof.py tetrahedron --out last        # the last tile: goes in, holds, comes out
python3 tools/modproof.py tetrahedron --have 1 --out second     # an earlier step: 1 neighbour is there
python3 tools/modproof.py tetrahedron --whole --out whole       # the finished model, knocked, pulled, twisted
python3 tools/modcheck.py last whole                    # checks the results without the simulator
python3 tools/modcheck.py --break whole                 # must turn down spoilt models
python3 tools/modfilm.py film.mp4 second last whole     # what it looked like
```

`modsim.py` moves several printed pieces at once: they bend, touch, rub and keep their
thickness. `modproof.py` asks what matters for a model:

* **Can it be put together?** Every step, the last piece included, with fingers on the
  outside only: at most 10 N of pressing, 10 N on a hook, nothing bent for good.
* **Does each piece sit?** Every tile gets a knock of 1 N in any direction and is let go
  **without friction**. It passes if no edge gapes and no corner is out of place by 0.5 mm.
* **Is it stable?** One tile is pulled, pushed, slid and twisted with 5 N and must come back.

`modcheck.py` works out the shapes' side of it again, without the simulator: distances, bending,
gaps, and how far a stiff tile could move in the slits. It doesn't check the forces. The simulator
agrees with the four modular designs that were printed. Snap tiles sit true (0.2 mm out of place
at rest, 0.2 to 0.6 mm after pushes of 5 N) and covered tiles don't line up (0.7 mm at rest, 0.7 to
1.1 mm after the same pushes). Pyramid units open by themselves, and twist tiles go together by hand
in all three fits. The difference is clear at rest and smaller after sideways pushes. The hand moves in half degrees near home: whole degrees
stepped over the hardest moment and gave forces that were too low.

Still open: the numbers for the plastic (stiffness, friction, springback) are guesses until
the [calibration sheet](modular/calibration) has been printed and measured.

### Does it stay in place?

**Older checks, don't rely on them.** They take the tiles as perfectly stiff and never ask
whether the last piece can go in: they passed the covered tiles, which failed in print.

```
python3 tools/jointtest.py --save        # one joint: does it go in, does it come out?
python3 tools/jointtest.py --cover       # the joint between a cover and its tile
python3 tools/holds.py                   # whole models, every design
python3 tools/holds.py snap-tiles cube   # one model
```

`jointtest.py` pushes a tongue through its slit and pulls it back out in six
directions, with bending plastic of the real thickness, and with the slit
printed 0.3 mm too tight and too loose. There is no friction in it: what
holds, holds by its shape. The joint goes in with 0.5 to 3.7 N. Depending on
the direction and the slit, it carries 7 to 35 N before anything bends for good. It comes
out at about 21 N at the least, if the plastic stayed elastic up to there. (Run again on
24 December 2026 with the corrected bending stiffness.) The joint of the `-thick` files goes
in with 1.1 to 6.0 N and carries at least 11 N; whole models hold about 1.6 times as much.

`holds.py` takes a whole model and asks three things: is there room for the
folds and the tongues; does anything hold the panels against folded PETG
pushing back open; and how hard can one piece be pulled out, pushed in or
lifted by a corner. A design passes if it carries 5 N **without friction**.

| Design | Weakest load, by shape alone | Stays |
|---|---|:-:|
| Snap tiles (6 solids) | 57 N (icosahedron) to 141 N (dodecahedron) | yes |
| Covered tiles (the same 6 solids) | 56 N (icosahedron) to 140 N (dodecahedron) on the tiles; covers: 13 N per tongue | **no: failed in print** |
| Snap pyramids (4 stars) | 32 N (octahedron) to 70 N (cube) | yes |
| Clip tiles (the same 6 solids; never printed) | 6.6 N (icosahedron) to 14 N (tetrahedron) | yes, just |
| The snap tiles with plain tabs (a control) | 0 N | no |
| Pyramid unit (3 solids) | 0 N, opens by itself | no |

It agrees with the printed pyramid units, and gives two reasons for them.
The pocket's fold goes round two more layers, which needs a hinge about
2.2 mm wide where 0.5 mm is printed. And nothing presses the flaps shut:
PETG folds push open. In the simulated cube, folds that stay
where they are put, like paper's, would hold about 14 N with some friction.

What it doesn't know: panels are taken as stiff, while a real 0.4 mm tile
bends, so read the large forces as "far more than needed". Only the
triangle snap tiles have been checked in print so far.

### Sonobe and pyramid units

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
    `[[x1, y1], [x2, y2], mv]` creases (1 = mountain, -1 = valley, seen from the
    smooth front) into the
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
| `sheetthickness` | 0.4 | total thickness (0.5 in the `-thick` files) |
| `creasethickness` | 0.2 | hinge left under a groove (0.3 in the `-thick` files) |
| `creasewidth` | 0.5 | groove width |
| `holediameter` | 2–3 | pressure-release holes at the vertices (0 = none) |
| `mvsides` | false | true = each groove on the outside of its fold, so it opens instead of being crushed; half the grooves are then on the smooth side that shows |

Print flat, grooved face up (`-thick` files: first layer 0.3 mm). To change a pattern, open its `.scad` file,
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
python3 tools/make_snap_parts.py [folder]     # the snap pieces' STLs and plates (220 mm bed)
python3 tools/make_snap_preview.py            # their previews
python3 tools/make_thick.py [part of a path]   # the 0.3 + 0.2 mm version of the STL files
python3 tools/modproof.py cube --whole --out cube   # does a modular model sit, hold and go together?
python3 tools/holds.py [design] [solid]       # the older check, with stiff tiles
python3 tools/foldsim.py --all                # fold every pattern: video and stress map
python3 tools/rigid.py patterns/rigid-square-twist/rigidsquaretwist.scad   # folds rigidly?
python3 tools/rigid.py patterns/flagstone-square/flagstonesquare.scad --search --period 60 60
python3 tools/rigidify.py 3.6.3.6 --want 40      # twist tessellations of a tiling that fold rigidly
python3 tools/rigidify.py 3.6.3.6 --want 40 --pick 0 --scad patterns/rigid-triangle-hexagon/rigidtrianglehexagon.scad
python3 tools/rigidify.py --shift patterns/rigid-triangle-hexagon/rigidtrianglehexagon.scad --cellsize 42
```

OpenSCAD runs with `verify=true` and echoes the exact creases it cuts. The
tools rebuild the crease graph from that and check the following.

1. **Every vertex folds flat** (`verify_creases.py`): Kawasaki's theorem
   (alternate angles sum to 180°), Maekawa's theorem, and the
   big-little-big lemma for the file's mountain/valley assignment.
   `--solve` searches for *any* assignment that works.
2. **The whole sheet folds** (`verify_creases.py`): folding it panel by panel
   gives one consistent flat state. Patterns whose creases stop part-way (the
   Resch triangles) aren't meant to fold flat: for them only the structure is
   checked (no loose crease ends), and steps 1 to 3 are skipped.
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

5. **Folding it in PETG** (`foldsim.py`): the printed sheet as an elastic
   body, with the file's own thicknesses. The panels are 0.4 mm plates that
   resist stretching and bending at PETG's stiffness, the creases are hinges,
   and layers touch but can't pass through each other. The fold progress is
   raised step by step from flat, and at each step the sheet takes its shape
   of least elastic energy, like a slow fold by hand. The tool measures the
   strain at the surface of every panel (bending and stretch) and compares it
   with PETG's elastic limit of about 2.5 %. Above that limit a panel keeps
   a kink. The tool writes a video of the fold (`<name>-fold.mp4`, coloured
   by strain, with the hot spots mapped on the flat sheet) and a summary
   picture (`<name>-stress.png`: the hardest moment, the most bending and
   stretch each spot gets, and the curves). If the sheet runs into itself or
   its creases lock, the fold stops there (it jams). A second fold, with
   contact switched off, tells whether the creases would allow the motion at
   all. The solver is compiled (`foldcore.cpp`, built on first use; it needs
   g++ and SuiteSparse, plus ffmpeg for the videos).

6. **Rigid folding** (`rigid.py`): whether the sheet can fold with every
   panel flat, in one motion from flat to flat. At a flat-foldable vertex of
   four creases the tangents of the half fold angles keep fixed ratios for
   the whole fold, set by the angles between the creases. The sheet folds
   rigidly exactly when those ratios agree around every loop of creases,
   which the tool checks in a moment. (A sheet with a hole, like the hypar
   or the radial Miura, has one more loop to close, round the hole, and is
   left to `foldsim.py`.) `--search` lists every mountain/valley assignment
   that folds flat at each vertex *and* rigidly; that is how the rigid square
   twist and flagstone patterns were found. Changing the mountains and
   valleys isn't always enough: `rigidify.py` moves the crease vertices as
   well (see [Tessellations that fold](#tessellations-that-fold)).
7. **Modular units: the folding sequence** (`foldseq.py`): each unit's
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

### Folding them in PETG

`python3 tools/foldsim.py --all` folds every pattern in PETG, at the
default sizes (0.4 mm panels, 0.2 mm creases), as one smooth motion from
flat. Where the strain goes above about 2.5 % a panel takes a kink. The peak is one
spot, often a sliver of a panel at the cut edge; "sheet past 2.5 %" tells how much of the
sheet is concerned. Strains under 1 % are noise from the model, not from the pattern. The
"without contact" column is the peak strain if the layers could pass through each
other: it says whether the creases allow the motion at all.

(Every figure here was worked out again on 24 December 2026. Before, the bending read two to
three times too high: a mistake in `tools/foldsim.py`, found by testing it against a sagging strip.)

| Pattern | Smooth fold from flat | Peak bending | Peak stretch | Sheet past 2.5 % | Without contact | |
|:--|:--|--:|--:|--:|:--|:--|
| Miura-ori | folds in one motion, panels flat | 0.2 % | 0.0 % | 0 |  | [video](patterns/miura-ori/miuraori-fold.mp4) · [stress map](patterns/miura-ori/miuraori-stress.png) |
| Herringbone | folds in one motion, panels flat | 0.1 % | 0.0 % | 0 |  | [video](patterns/herringbone/herringbone-fold.mp4) · [stress map](patterns/herringbone/herringbone-stress.png) |
| Arc Miura-ori | folds in one motion, panels flat | 0.2 % | 0.1 % | 0 |  | [video](patterns/arc-miura/arcmiura-fold.mp4) · [stress map](patterns/arc-miura/arcmiura-stress.png) |
| Zigzag Miura-ori | folds in one motion, panels flat | 0.7 % | 0.2 % | 0 |  | [video](patterns/zigzag-miura/zigzagmiura-fold.mp4) · [stress map](patterns/zigzag-miura/zigzagmiura-stress.png) |
| Rigid square twists | folds in one motion, panels flat | 0.2 % | 0.1 % | 0 |  | [video](patterns/rigid-square-twist/rigidsquaretwist-fold.mp4) · [stress map](patterns/rigid-square-twist/rigidsquaretwist-stress.png) |
| Rigid square flagstones | folds in one motion, panels flat | 0.2 % | 0.1 % | 0 |  | [video](patterns/rigid-flagstone-square/rigidflagstonesquare-fold.mp4) · [stress map](patterns/rigid-flagstone-square/rigidflagstonesquare-stress.png) |
| Rigid triangle-hexagon twists | folds in one motion, panels flat | 0.7 % | 0.2 % | 0 |  | [video](patterns/rigid-triangle-hexagon/rigidtrianglehexagon-fold.mp4) · [stress map](patterns/rigid-triangle-hexagon/rigidtrianglehexagon-stress.png) |
| Rigid square, triangle and hexagon twists | folds in one motion, panels flat | 0.7 % | 0.3 % | 0 |  | [video](patterns/rigid-square-triangle-hexagon/rigidsquaretrianglehexagon-fold.mp4) · [stress map](patterns/rigid-square-triangle-hexagon/rigidsquaretrianglehexagon-stress.png) |
| Rigid square rows | folds in one motion, but bends a spot past the limit | 8.0 % | 0.4 % | 0.02 % |  | [video](patterns/rigid-square-rows/rigidsquarerows-fold.mp4) · [stress map](patterns/rigid-square-rows/rigidsquarerows-stress.png) |
| Resch triangles (3D) | folds in one motion, panels flat | 0.6 % | 0.6 % | 0 |  | [video](patterns/resch-triangle/reschtriangle-fold.mp4) · [stress map](patterns/resch-triangle/reschtriangle-stress.png) |
| Waterbomb | jams at 17 %: rolls into a tube that closes on itself | 0.1 % | 0.0 % | 0 | under 1 % | [video](patterns/waterbomb/waterbomb-fold.mp4) · [stress map](patterns/waterbomb/waterbomb-stress.png) |
| Yoshimura | jams at 22 %: rolls up and closes on itself | 0.1 % | 0.1 % | 0 | under 1 % | [video](patterns/yoshimura/yoshimura-fold.mp4) · [stress map](patterns/yoshimura/yoshimura-stress.png) |
| Radial Miura-ori | jams at 90 % | 18 % | 2.2 % | 4.5 % | jams too | [video](patterns/radial-miura/radialmiura-fold.mp4) · [stress map](patterns/radial-miura/radialmiura-stress.png) |
| Hypar | jams at 58 % | 1.5 % | 1.6 % | 0.4 % | 8.3 % | [video](patterns/hypar/hypar-fold.mp4) · [stress map](patterns/hypar/hypar-stress.png) |
| Kresling tube | jams at 21 % | 3.7 % | 1.6 % | 3.2 % | jams too | [video](patterns/kresling/kresling-fold.mp4) · [stress map](patterns/kresling/kresling-stress.png) |
| Triangle twist | jams at 58 % | 0.7 % | 0.1 % | 0 | under 1 % | [video](patterns/triangle-twist/triangletwist-fold.mp4) · [stress map](patterns/triangle-twist/triangletwist-stress.png) |
| Square twists | jams at 29 % | 3.9 % | 0.9 % | 0.3 % | 10 % | [video](patterns/square-twist-tessellation/squaretwisttessellation-fold.mp4) · [stress map](patterns/square-twist-tessellation/squaretwisttessellation-stress.png) |
| Triangle twists | jams at 15 % | 6.8 % | 1.0 % | 0.6 % | 37 % | [video](patterns/triangle-twist-tessellation/triangletwisttessellation-fold.mp4) · [stress map](patterns/triangle-twist-tessellation/triangletwisttessellation-stress.png) |
| Hexagon twists | jams at 36 % | 7.4 % | 6.7 % | 0.9 % | 18 % | [video](patterns/hex-twist-tessellation/hextwisttessellation-fold.mp4) · [stress map](patterns/hex-twist-tessellation/hextwisttessellation-stress.png) |
| Square flagstones | jams at 53 % | 3.3 % | 1.4 % | 7.2 % | 4.6 % | [video](patterns/flagstone-square/flagstonesquare-fold.mp4) · [stress map](patterns/flagstone-square/flagstonesquare-stress.png) |
| Hexagon flagstones | jams at 29 % | 24 % | 6.5 % | 9.3 % | jams too | [video](patterns/flagstone-hexagon/flagstonehexagon-fold.mp4) · [stress map](patterns/flagstone-hexagon/flagstonehexagon-stress.png) |
| Octagon flagstones | jams at 73 % | 8.8 % | 11 % | 1.9 % | 11 % | [video](patterns/flagstone-octagon/flagstoneoctagon-fold.mp4) · [stress map](patterns/flagstone-octagon/flagstoneoctagon-stress.png) |
| Dodecagon flagstones | jams at 63 % | 12 % | 3.1 % | 1.9 % | 12 % | [video](patterns/flagstone-dodecagon/flagstonedodecagon-fold.mp4) · [stress map](patterns/flagstone-dodecagon/flagstonedodecagon-stress.png) |
| Grid triangle twists | jams at 27 % | 9.6 % | 3.4 % | 12.9 % | 15 % | [video](patterns/grid-triangle-twists/gridtriangletwists-fold.mp4) · [stress map](patterns/grid-triangle-twists/gridtriangletwists-stress.png) |
| Grid hexagon twists | jams at 22 % | 7.0 % | 1.9 % | 14.9 % | jams too | [video](patterns/grid-hexagon-twists/gridhexagontwists-fold.mp4) · [stress map](patterns/grid-hexagon-twists/gridhexagontwists-stress.png) |
| Grid triangle and hexagon twists | jams at 44 % | 5.0 % | 5.3 % | 2.4 % | 5.6 % | [video](patterns/grid-trihexagonal-twists/gridtrihexagonaltwists-fold.mp4) · [stress map](patterns/grid-trihexagonal-twists/gridtrihexagonaltwists-stress.png) |
| Grid hexagon columns | jams at 32 % | 5.5 % | 5.0 % | 4.6 % | 10 % | [video](patterns/grid-hexagon-columns/gridhexagoncolumns-fold.mp4) · [stress map](patterns/grid-hexagon-columns/gridhexagoncolumns-stress.png) |
| Grid hexagon stairs | jams at 34 % | 15 % | 7.0 % | 3.1 % | 23 % | [video](patterns/grid-hexagon-stairs/gridhexagonstairs-fold.mp4) · [stress map](patterns/grid-hexagon-stairs/gridhexagonstairs-stress.png) |
| Grid hexagon rows | jams at 36 % | 8.1 % | 2.1 % | 1.8 % | 8.9 % | [video](patterns/grid-hexagon-rows/gridhexagonrows-fold.mp4) · [stress map](patterns/grid-hexagon-rows/gridhexagonrows-stress.png) |
| Grid spaced hexagon columns | jams at 34 % | 6.4 % | 5.7 % | 3.8 % | 19 % | [video](patterns/grid-hexagon-columns-spaced/gridhexagoncolumnsspaced-fold.mp4) · [stress map](patterns/grid-hexagon-columns-spaced/gridhexagoncolumnsspaced-stress.png) |
| Grid hexagon diagonals | jams at 41 % | 8.5 % | 5.9 % | 2.5 % | 13 % | [video](patterns/grid-hexagon-diagonals/gridhexagondiagonals-fold.mp4) · [stress map](patterns/grid-hexagon-diagonals/gridhexagondiagonals-stress.png) |
| Grid snub hexagonal twists | jams at 70 % | 7.2 % | 3.0 % | 2.7 % | 7.5 % | [video](patterns/grid-snub-hexagonal/gridsnubhexagonal-fold.mp4) · [stress map](patterns/grid-snub-hexagonal/gridsnubhexagonal-stress.png) |
| Grid hexagon zigzag | jams at 27 % | 13 % | 3.2 % | 3.5 % | 18 % | [video](patterns/grid-hexagon-zigzag/gridhexagonzigzag-fold.mp4) · [stress map](patterns/grid-hexagon-zigzag/gridhexagonzigzag-stress.png) |
| Grid spaced hexagon rows | jams at 48 % | 10 % | 3.2 % | 9.3 % | 14 % | [video](patterns/grid-hexagon-rows-spaced/gridhexagonrowsspaced-fold.mp4) · [stress map](patterns/grid-hexagon-rows-spaced/gridhexagonrowsspaced-stress.png) |
| Grid offset hexagon rows | jams at 53 % | 10.0 % | 7.2 % | 6.9 % | 8.5 % | [video](patterns/grid-hexagon-rows-offset/gridhexagonrowsoffset-fold.mp4) · [stress map](patterns/grid-hexagon-rows-offset/gridhexagonrowsoffset-stress.png) |
| Grid scattered hexagons | jams at 56 % | 20 % | 27 % | 7.7 % | 15 % | [video](patterns/grid-hexagon-scatter/gridhexagonscatter-fold.mp4) · [stress map](patterns/grid-hexagon-scatter/gridhexagonscatter-stress.png) |
| Grid wide hexagon columns | jams at 29 % | 7.7 % | 2.5 % | 2.4 % | 17 % | [video](patterns/grid-hexagon-columns-wide/gridhexagoncolumnswide-fold.mp4) · [stress map](patterns/grid-hexagon-columns-wide/gridhexagoncolumnswide-stress.png) |
| Grid hexagon chains | jams at 41 % | 17 % | 5.8 % | 3.9 % | 25 % | [video](patterns/grid-hexagon-chains/gridhexagonchains-fold.mp4) · [stress map](patterns/grid-hexagon-chains/gridhexagonchains-stress.png) |
| Grid hexagon bands | jams at 39 % | 6.8 % | 3.1 % | 4.1 % | 9.8 % | [video](patterns/grid-hexagon-bands/gridhexagonbands-fold.mp4) · [stress map](patterns/grid-hexagon-bands/gridhexagonbands-stress.png) |
| Grid sparse hexagons | jams at 29 % | 11 % | 4.6 % | 8.5 % | 20 % | [video](patterns/grid-hexagon-sparse/gridhexagonsparse-fold.mp4) · [stress map](patterns/grid-hexagon-sparse/gridhexagonsparse-stress.png) |
| Grid hexagon weave | jams at 44 % | 14 % | 3.9 % | 5.4 % | 25 % | [video](patterns/grid-hexagon-weave/gridhexagonweave-fold.mp4) · [stress map](patterns/grid-hexagon-weave/gridhexagonweave-stress.png) |
| Grid hexagon clusters | jams at 39 % | 8.6 % | 6.0 % | 2.9 % | 14 % | [video](patterns/grid-hexagon-clusters/gridhexagonclusters-fold.mp4) · [stress map](patterns/grid-hexagon-clusters/gridhexagonclusters-stress.png) |
| Grid hexagon braid | jams at 32 % | 9.6 % | 4.3 % | 3.2 % | 11 % | [video](patterns/grid-hexagon-braid/gridhexagonbraid-fold.mp4) · [stress map](patterns/grid-hexagon-braid/gridhexagonbraid-stress.png) |
| Grid hexagon dots | jams at 58 % | 20 % | 5.4 % | 2.6 % | 21 % | [video](patterns/grid-hexagon-dots/gridhexagondots-fold.mp4) · [stress map](patterns/grid-hexagon-dots/gridhexagondots-stress.png) |
| Grid hexagon rosettes | jams at 61 % | 6.3 % | 4.1 % | 1.9 % | 6.5 % | [video](patterns/grid-hexagon-rosettes/gridhexagonrosettes-fold.mp4) · [stress map](patterns/grid-hexagon-rosettes/gridhexagonrosettes-stress.png) |
| Grid hexagon islands | jams at 61 % | 9.7 % | 2.5 % | 2.2 % | 9.9 % | [video](patterns/grid-hexagon-islands/gridhexagonislands-fold.mp4) · [stress map](patterns/grid-hexagon-islands/gridhexagonislands-stress.png) |
| Grid hexagon ripples | jams at 56 % | 7.1 % | 3.3 % | 1.9 % | 11 % | [video](patterns/grid-hexagon-ripples/gridhexagonripples-fold.mp4) · [stress map](patterns/grid-hexagon-ripples/gridhexagonripples-stress.png) |
| Grid hexagon slats | jams at 58 % | 9.4 % | 4.4 % | 1.7 % | 9.5 % | [video](patterns/grid-hexagon-slats/gridhexagonslats-fold.mp4) · [stress map](patterns/grid-hexagon-slats/gridhexagonslats-stress.png) |
| Grid hexagon pairs | jams at 53 % | 5.5 % | 10 % | 1.7 % | 6.0 % | [video](patterns/grid-hexagon-pairs/gridhexagonpairs-fold.mp4) · [stress map](patterns/grid-hexagon-pairs/gridhexagonpairs-stress.png) |
| Grid double hexagon rows | jams at 56 % | 7.8 % | 5.2 % | 2.2 % | 11 % | [video](patterns/grid-hexagon-rows-double/gridhexagonrowsdouble-fold.mp4) · [stress map](patterns/grid-hexagon-rows-double/gridhexagonrowsdouble-stress.png) |
| Grid wide hexagon rows | jams at 61 % | 6.3 % | 4.0 % | 3.1 % | 6.5 % | [video](patterns/grid-hexagon-rows-wide/gridhexagonrowswide-fold.mp4) · [stress map](patterns/grid-hexagon-rows-wide/gridhexagonrowswide-stress.png) |

* **The Miura family, the five rigid tessellations and the Resch triangles
  fold cleanly.** The panels stay flat (the ten at the top of the table), but for one
  corner tip of the rigid square rows: 8 % there, on 0.02 % of the sheet.
  These are the patterns that fold well in print.
* **Every twist and flagstone pattern needs its panels to bend** well past
  PETG's elastic limit, 3 to 24 % at the hot spots (the corners round each
  twist, dark on the maps), before the sheet jams against itself. The grid
  twists reach 5 to 20 %, in the narrow pleat strips and small panels
  round each twist. These spots are small: 0.3 to 9 % of the sheet, 13 and 15 %
  in the grid triangle and grid hexagon twists. (The single triangle twist jams with its panels still flat.) Folded all
  at once, the sheet domes up. Collapsed by hand one twist at a time, the
  layers slide where the model jams them, but the panels still have to kink
  where the maps are dark. Expect permanent marks there and stiff, snapping
  folds. This doesn't contradict the flat-folding checks above: the folded
  state exists, but getting there isn't a rigid motion.
* **Mountains and valleys decide it.** In the square twists and square
  flagstones every edge of a twist is the same kind, so its four corners are
  the same kind of vertex, and the fold-angle ratios multiplied round the
  twist never come back to 1 (`rigid.py`: off by a factor 34 and 15). The
  same crease lines with a different assignment fold rigidly. Each square
  of the rigid square twists has two mountain edges facing one side and two
  valleys facing the other. Every tile of the rigid flagstones has its top
  and left creases mountains and its bottom and right creases valleys.
  Feng, Peng, Ma and Chen (2020) found that two of the four kinds of single
  square twist fold rigidly; `rigid.py --search` found the assignments that
  keep a whole tessellation of them rigid.
* **Some can't be fixed that way.** For the triangle twist, the triangle and
  hexagon twist tessellations and the hexagon, octagon and dodecagon
  flagstones, `rigid.py --search` runs through every assignment that folds
  flat and finds none that folds rigidly: their geometry has to change, not
  just their mountains and valleys. All of them contain twists with three
  corners (three tiles meet at every vertex of the hexagon, octagon and
  dodecagon tilings), and round a regular twist each corner multiplies the
  ratio by the same factor or its inverse: three of them can't cancel out.
  Moving the vertices so that the corners differ fixes the triangle and
  hexagon twists, but not the hexagon, octagon and dodecagon flagstones: see
  [Tessellations that fold](#tessellations-that-fold).
* **The waterbomb and Yoshimura creases are fine.** Folded all at once, the
  sheet rolls into a tube and closes on itself. Fold them a row at a time,
  pressing each one flat.
* **The Kresling tube and the radial Miura** need panel
  bending, as expected for these 3D forms: the radial Miura up to 18 %, on 4.5 % of the sheet.
  The hypar only just reaches the limit before it jams. The Kresling's collapse is a snap
  through bent panels.
* **Limits of the model.** The hinges are ideal lines; a real 0.5 mm crease
  strip gives a little, so the real strains are somewhat lower. A bend that
  concentrates in one spot reads higher on a finer mesh. The motion found is
  one way to fold, not every way.

### The whole fold, proved

Can the grid twist patterns (`grid-*`) be folded at all, from the flat sheet to
their folded shape? `tools/foldproof.py` looks for a complete folding motion and
checks it from scratch. A pattern is listed here only if its motion passes:

- it starts from the exact flat sheet;
- every crease ends clearly folded the way it is drawn, mountain or valley (at
  least 20°), and every twist has turned the right way, by at least a quarter of
  its whole turn. Whether it closes completely (every piece of every crease at
  170° or more: "flat") is in the table, but isn't required;
- no shape on the way crosses itself, and every step between two shapes is
  certified free of collisions by continuous detection;
- the sheet hardly stretches: 99 % of it under 1 %, no triangle over 3 %.

The folding is the one used by hand: every fold depends on the others, so all of
them are shaped nearly together, and then closed, the sides a little ahead.

A tessellation repeats, so one repeat is enough. `tools/foldcell.py` folds a
single cell with its neighbours as exact copies, following the order the crease
angles suggest (nothing is random; making creases wait too strictly blocks some
folds, so it also tries with less waiting), then cuts the real sheet out of it and puts
that sheet through the same checks. A sheet of any size cut from the same cell
folds too. The base folds were proved first, one by one and joined two by two
(`tools/foldblocks.py`).

What decides is which creases are mountains and which are valleys. A hexagon
twist with six equal sides jams early in these patterns; on the same lines, some
arrangements with three mountain and three valley sides fold all the way. No
simple rule was found that tells which ones, so `tools/foldcell.py --arrange`
folds one repeat briefly with each candidate, and goes on from the ones that
get furthest. These patterns were given an arrangement found that way: Grid hexagon braid, Grid hexagon chains, Grid hexagon clusters, Grid hexagon columns, Grid hexagon diagonals, Grid hexagon rows, Grid offset hexagon rows, Grid spaced hexagon rows, Grid scattered hexagons, Grid sparse hexagons, Grid hexagon stairs, Grid hexagon weave, Grid hexagon zigzag, Grid snub hexagonal twists, Grid triangle and hexagon twists.
Their grooves are all on one side of the print, so those STL files are the same
as before; only the guides changed. Eight patterns were made this way from the
start: Grid hexagon dots, Grid hexagon islands, Grid hexagon pairs, Grid hexagon ripples, Grid hexagon rosettes, Grid double hexagon rows, Grid wide hexagon rows, Grid hexagon slats.

All 28 are proved at their default size:

| Pattern | Steps checked | Stretch, 99 % of the sheet | Worst triangle | Creases end at (mean / least) | Ends | Found | |
|---|---|---|---|---|---|---|---|
| Grid hexagon bands | 485 | 0.9 % | 2.1 % | 180° / 178° | flat | opened, reversed | [video](patterns/grid-hexagon-bands/gridhexagonbands-proof.mp4) · [report](patterns/grid-hexagon-bands/gridhexagonbands-proof.json) |
| Grid hexagon braid | 96 | 0.8 % | 2.0 % | 177° / 170° | partly closed | one repeat, forwards | [video](patterns/grid-hexagon-braid/gridhexagonbraid-proof.mp4) · [report](patterns/grid-hexagon-braid/gridhexagonbraid-proof.json) |
| Grid hexagon chains | 106 | 0.6 % | 1.1 % | 178° / 172° | flat | one repeat, forwards | [video](patterns/grid-hexagon-chains/gridhexagonchains-proof.mp4) · [report](patterns/grid-hexagon-chains/gridhexagonchains-proof.json) |
| Grid hexagon clusters | 122 | 1.0 % | 1.7 % | 178° / 172° | flat | one repeat, forwards | [video](patterns/grid-hexagon-clusters/gridhexagonclusters-proof.mp4) · [report](patterns/grid-hexagon-clusters/gridhexagonclusters-proof.json) |
| Grid hexagon columns | 68 | 0.9 % | 1.2 % | 142° / 96° | partly closed | one repeat, forwards | [video](patterns/grid-hexagon-columns/gridhexagoncolumns-proof.mp4) · [report](patterns/grid-hexagon-columns/gridhexagoncolumns-proof.json) |
| Grid spaced hexagon columns | 405 | 0.5 % | 2.5 % | 180° / 179° | flat | opened, reversed | [video](patterns/grid-hexagon-columns-spaced/gridhexagoncolumnsspaced-proof.mp4) · [report](patterns/grid-hexagon-columns-spaced/gridhexagoncolumnsspaced-proof.json) |
| Grid wide hexagon columns | 462 | 0.6 % | 2.5 % | 180° / 179° | flat | opened, reversed | [video](patterns/grid-hexagon-columns-wide/gridhexagoncolumnswide-proof.mp4) · [report](patterns/grid-hexagon-columns-wide/gridhexagoncolumnswide-proof.json) |
| Grid hexagon diagonals | 112 | 0.6 % | 1.1 % | 178° / 172° | flat | one repeat, forwards | [video](patterns/grid-hexagon-diagonals/gridhexagondiagonals-proof.mp4) · [report](patterns/grid-hexagon-diagonals/gridhexagondiagonals-proof.json) |
| Grid hexagon dots | 93 | 0.6 % | 0.7 % | 179° / 176° | flat | one repeat, forwards | [video](patterns/grid-hexagon-dots/gridhexagondots-proof.mp4) · [report](patterns/grid-hexagon-dots/gridhexagondots-proof.json) |
| Grid hexagon islands | 90 | 0.5 % | 0.9 % | 179° / 175° | flat | one repeat, forwards | [video](patterns/grid-hexagon-islands/gridhexagonislands-proof.mp4) · [report](patterns/grid-hexagon-islands/gridhexagonislands-proof.json) |
| Grid hexagon pairs | 117 | 0.4 % | 1.0 % | 178° / 174° | flat | one repeat, forwards | [video](patterns/grid-hexagon-pairs/gridhexagonpairs-proof.mp4) · [report](patterns/grid-hexagon-pairs/gridhexagonpairs-proof.json) |
| Grid hexagon ripples | 115 | 0.7 % | 1.3 % | 179° / 172° | flat | one repeat, forwards | [video](patterns/grid-hexagon-ripples/gridhexagonripples-proof.mp4) · [report](patterns/grid-hexagon-ripples/gridhexagonripples-proof.json) |
| Grid hexagon rosettes | 102 | 0.6 % | 1.2 % | 179° / 176° | flat | one repeat, forwards | [video](patterns/grid-hexagon-rosettes/gridhexagonrosettes-proof.mp4) · [report](patterns/grid-hexagon-rosettes/gridhexagonrosettes-proof.json) |
| Grid hexagon rows | 99 | 0.5 % | 0.6 % | 178° / 172° | flat | one repeat, forwards | [video](patterns/grid-hexagon-rows/gridhexagonrows-proof.mp4) · [report](patterns/grid-hexagon-rows/gridhexagonrows-proof.json) |
| Grid double hexagon rows | 113 | 0.6 % | 0.9 % | 179° / 173° | flat | one repeat, forwards | [video](patterns/grid-hexagon-rows-double/gridhexagonrowsdouble-proof.mp4) · [report](patterns/grid-hexagon-rows-double/gridhexagonrowsdouble-proof.json) |
| Grid offset hexagon rows | 111 | 0.8 % | 2.3 % | 178° / 172° | flat | one repeat, forwards | [video](patterns/grid-hexagon-rows-offset/gridhexagonrowsoffset-proof.mp4) · [report](patterns/grid-hexagon-rows-offset/gridhexagonrowsoffset-proof.json) |
| Grid spaced hexagon rows | 77 | 0.7 % | 1.7 % | 159° / 107° | partly closed | one repeat, forwards | [video](patterns/grid-hexagon-rows-spaced/gridhexagonrowsspaced-proof.mp4) · [report](patterns/grid-hexagon-rows-spaced/gridhexagonrowsspaced-proof.json) |
| Grid wide hexagon rows | 105 | 0.4 % | 0.7 % | 179° / 173° | flat | one repeat, forwards | [video](patterns/grid-hexagon-rows-wide/gridhexagonrowswide-proof.mp4) · [report](patterns/grid-hexagon-rows-wide/gridhexagonrowswide-proof.json) |
| Grid scattered hexagons | 103 | 0.7 % | 1.8 % | 179° / 172° | flat | one repeat, forwards | [video](patterns/grid-hexagon-scatter/gridhexagonscatter-proof.mp4) · [report](patterns/grid-hexagon-scatter/gridhexagonscatter-proof.json) |
| Grid hexagon slats | 113 | 1.0 % | 1.5 % | 179° / 172° | flat | one repeat, forwards | [video](patterns/grid-hexagon-slats/gridhexagonslats-proof.mp4) · [report](patterns/grid-hexagon-slats/gridhexagonslats-proof.json) |
| Grid sparse hexagons | 60 | 0.8 % | 2.1 % | 147° / 96° | partly closed | one repeat, forwards | [video](patterns/grid-hexagon-sparse/gridhexagonsparse-proof.mp4) · [report](patterns/grid-hexagon-sparse/gridhexagonsparse-proof.json) |
| Grid hexagon stairs | 94 | 0.8 % | 1.9 % | 151° / 110° | partly closed | one repeat, forwards | [video](patterns/grid-hexagon-stairs/gridhexagonstairs-proof.mp4) · [report](patterns/grid-hexagon-stairs/gridhexagonstairs-proof.json) |
| Grid hexagon twists | 375 | 0.8 % | 2.0 % | 179° / 178° | flat | opened, reversed | [video](patterns/grid-hexagon-twists/gridhexagontwists-proof.mp4) · [report](patterns/grid-hexagon-twists/gridhexagontwists-proof.json) |
| Grid hexagon weave | 112 | 0.7 % | 2.0 % | 178° / 174° | flat | one repeat, forwards | [video](patterns/grid-hexagon-weave/gridhexagonweave-proof.mp4) · [report](patterns/grid-hexagon-weave/gridhexagonweave-proof.json) |
| Grid hexagon zigzag | 104 | 0.8 % | 1.9 % | 177° / 168° | partly closed | one repeat, forwards | [video](patterns/grid-hexagon-zigzag/gridhexagonzigzag-proof.mp4) · [report](patterns/grid-hexagon-zigzag/gridhexagonzigzag-proof.json) |
| Grid snub hexagonal twists | 116 | 0.5 % | 0.5 % | 179° / 172° | flat | one repeat, forwards | [video](patterns/grid-snub-hexagonal/gridsnubhexagonal-proof.mp4) · [report](patterns/grid-snub-hexagonal/gridsnubhexagonal-proof.json) |
| Grid triangle twists | 29 | 0.6 % | 0.6 % | 176° / 172° | flat | one repeat, forwards | [video](patterns/grid-triangle-twists/gridtriangletwists-proof.mp4) · [report](patterns/grid-triangle-twists/gridtriangletwists-proof.json) |
| Grid triangle and hexagon twists | 76 | 0.6 % | 0.6 % | 178° / 172° | flat | one repeat, forwards | [video](patterns/grid-trihexagonal-twists/gridtrihexagonaltwists-proof.mp4) · [report](patterns/grid-trihexagonal-twists/gridtrihexagonaltwists-proof.json) |

"Opened, reversed": the motion was found by opening the folded stack, and is
played in reverse; a motion that doesn't cross or stretch the sheet doesn't in
reverse either. The sheet is a thin one whose panels bend between the creases, as paper does. It
doesn't show that 0.4 mm PETG panels take that bending; the table above does,
where all these patterns jam if every crease is driven at once.

To watch the searches fold in real time, start them with
`FOLDLIVE=/dev/shm/foldlive` and open `tools/foldlive.py`: one window, a live 3D
picture of every running job.

## Tessellations that fold

The five rigid tessellations fold from flat to flat in one motion with every
panel flat; `rigid.py` and `foldsim.py` confirm it on the sheets as printed.
The rigid triangle-hexagon, square-triangle-hexagon and square-row patterns
weren't drawn: [`tools/rigidify.py`](tools/rigidify.py) computed them. It
starts from a tiling and makes every tile a twist: the tile shrinks and
turns in place, with a pleat along each side and a small panel at every
vertex of the tiling. Every crease vertex then has four creases. The tool
moves those vertices until three rules hold.

1. **Every vertex folds flat**: opposite angles add up to 180° (Kawasaki).
2. **Mountains and valleys match.** At each vertex three creases are of one
   kind and the fourth is the other kind. That odd crease sits next to the
   vertex's smallest angle (big-little-big). A crease is the same kind at
   both of its ends. Chained round a panel, these force every panel to have
   an even number of corners where one of its sides is that vertex's odd
   crease.
3. **The fold rates balance.** While a four-crease vertex folds, the two
   creases that line up fold faster than the other two, by a fixed factor
   μ = |cos((a+b)/2) / cos((a−b)/2)|, where a and b are the angles on either
   side of a slow crease. (Exactly: tan(slow/2) = μ·tan(fast/2), for the
   whole fold.) Going round a panel, each corner multiplies the fold rate by
   μ or by 1/μ. The sheet folds rigidly when the product comes back to 1
   round every panel. This is what `rigid.py` checks.

**Which tilings can work is decided before any geometry.** Whether a corner
multiplies by μ or by 1/μ depends only on which pair of creases folds fast
at that vertex. In logarithms the panels give one linear system, W·y = 0,
with y = ±log μ at each vertex and the sign saying which pair is fast. The
possible choices are the sign patterns of its solutions (the null space of
W). For each one, rule 2 says where the odd crease of every vertex must go,
and that has to agree with the vertex's angles. Only then are the vertices
moved, by a damped Gauss-Newton solver, until rules 1 and 3 hold exactly.
These are the results, with cells of 1×1, 2×1, 1×2 and 2×2 repeats:

| Tiling | Twists | Result |
|:--|:--|:--|
| 4.4.4.4 | squares | folds rigidly (as in the rigid square twists) |
| 3.6.3.6 | triangles and hexagons | folds rigidly: [rigid triangle-hexagon twists](patterns/rigid-triangle-hexagon) |
| 3.4.4.6 + 3.6.3.6 (a row of squares between strips of triangles and hexagons) | squares, triangles, hexagons | folds rigidly: [rigid square, triangle and hexagon twists](patterns/rigid-square-triangle-hexagon) |
| the same with two rows of squares (+ 4.4.4.4) | squares, triangles, hexagons | folds rigidly: [rigid square rows](patterns/rigid-square-rows) |
| the same with two strips of triangles and hexagons | squares, triangles, hexagons | folds rigidly (40 versions found, not made into a pattern) |
| 3.3.3.3.3.3, 6.6.6 | triangles; hexagons | no choice passes rules 2 and 3 together |
| 3.3.3.4.4, 3.3.4.3.4 (elongated triangular, snub square) | squares and triangles | no choice passes |
| 3.4.6.4 | triangles, squares, hexagons | no choice passes |
| 4.6.12, 3.12.12 | dodecagons with squares and hexagons, or with triangles | no choice passes |
| 4.8.8 | octagons and squares | passes the counting, with octagons and squares turned opposite ways, but the solver found no geometry |

"No choice passes" holds for the starting shapes the search tries: all tiles
turned the same way, or each kind of tile turned its own way, at a few turns
and shrinks. It isn't a proof that no such tessellation exists.

* **Squares and triangles mix through hexagons.** Every tiling that works
  has four tiles at every vertex, so the panels at the vertices have four
  sides. That isn't enough on its own, as 3.4.6.4 shows. The usual
  square-and-triangle tilings have five tiles at a vertex, and none of them
  works. The working tilings mix squares and triangles in rows, with
  hexagons between them.
* **Triangle twists need non-parallel pleats.** No triangle twist whose
  pleats run parallel folds rigidly ([Evans, Lang, Magleby and Howell,
  2015](https://doi.org/10.1098/rsos.150067)). Numerically, the mismatch
  round the triangle shrinks as it gets more obtuse but never reaches 0. In
  the patterns above the pleats aren't parallel, as in the generalized
  triangle twists of [Feng et al. (2018)](https://nrl.northumbria.ac.uk/id/eprint/43913/).
* **Rigid on paper isn't enough: even out the fold rates.** Each tiling has
  a family of rigid versions; the square-row cell has 9 free ratios. In some
  versions a crease must fold 16 times faster than another. Printed and
  folded all together, such a sheet bends its panels instead. `rigidify.py` slides along the family to bring
  the fastest and slowest creases within a factor of about 2 to 3. It keeps
  every angle at 30° or more (25° for the square rows) and lists the most
  even versions first. At their default sizes all three patterns then fold
  in `foldsim.py` with under 1 % strain, but for one corner tip of the square rows
  (8 % on 0.02 % of the sheet). Other sizes can strain more, where the sheet's edge
  leaves a thin sliver.
* **Keep the sheet's edges clear of the vertices.** Where the edge cuts a
  crease less than about 1 mm from another one, the sliver jams the
  simulation and prints badly. `rigidify.py --shift` picks where the sheet
  sits over the pattern. Each file's header gives the shift for every size
  that was checked.

The rules come from [Feng, Peng, Ma and Chen
(2020)](https://arxiv.org/pdf/2003.12921) (fold-angle multipliers round the
square twist), [Evans et al. (2015)](https://doi.org/10.1098/rsos.150067)
(the product round every panel) and [Tachi
(2013)](https://www.tsg.ne.jp/TT/cg/FreeformOrigamiTessellationsTachi2013ASME.pdf)
(moving the vertices of a tessellation while keeping it flat-foldable).

## Twist tessellations on a triangle grid

The twenty-eight `grid-` patterns are folded the way Sara Adams teaches in her
"Origami Tessellation Basics" videos ([happyfolding.com](https://www.happyfolding.com)):
pre-crease a triangle grid, then fold pleats and twists along it. The
building blocks are the two twists of her hexagon twist and triangle twist
videos. [`tools/gridtwist.py`](tools/gridtwist.py) computed every pattern.

* **A pleat** is two neighbouring grid lines, a mountain and a valley,
  folded together. The strip between them is one grid spacing wide (0.87
  of the grid unit) and runs along the grid.
* **A hexagon twist** is where three pleats cross. The hexagon in the
  middle has sides of one grid unit, on the grid lines, and the six pleat
  lines leave its corners. Folded, the hexagon turns and lies on top.
* **A triangle twist** is where three pleats meet. In the video's closed
  version the triangle is squashed flat: its sides join grid points √3
  apart, off the grid lines. A triangle twist whose sides are grid lines
  doesn't fold flat (`layers.py`).

**From a tiling to a tessellation.** Take a tiling by triangles and
hexagons that meet edge to edge. Every hexagon becomes a hexagon twist,
every triangle a triangle twist, every edge a pleat joining two twists, and
every vertex a flat panel between the pleats. Such a tiling is fixed by
where its hexagons are: points of a triangular lattice, no two of them
neighbours, since a hexagon is the six triangles round its centre. Every
such periodic set with at most 9 lattice points per repeat gives 23
different tilings. They range from all triangles (3⁶) and all hexagons
(6³) through the uniform 3.6.3.6 and snub hexagonal (3⁴.6) tilings to
tilings with three or four kinds of vertex. With 10 to 13 points there are 65
more.

**Where the twists go.** The twists keep their sizes. Each one's centre
and corners must land on grid points, and both lines of each pleat must run
along the grid from a corner of one twist to a corner of the next. That
gives one linear equation per pleat, in the twists' positions, the repeat
and the pleat lengths. `gridtwist.py` solves it exactly (in fractions),
with every pleat a whole number of grid units long, from 1 to 5. It keeps
the solutions whose creases don't cross: the shortest pleats first, then
the smallest repeat. Each crease vertex is then a twist's corner with four
creases, and Kawasaki's theorem holds by itself (angles of 60° and 120°).
Mountains and valleys are solved vertex by vertex (big-little-big,
Maekawa), with every pleat one mountain and one valley. The tool picks
the assignment that folds the most twists alike.

| Pattern | Tiling (vertices) | Twists per repeat | Pleat lengths (grid units) |
|:--|:--|:--|:--|
| [Grid triangle twists](patterns/grid-triangle-twists) | 3⁶ | 2 triangles | 1 |
| [Grid hexagon twists](patterns/grid-hexagon-twists) | 6³ | 1 hexagon | 1 |
| [Grid triangle and hexagon twists](patterns/grid-trihexagonal-twists) | 3.6.3.6 | 1 hexagon, 2 triangles | 1 |
| [Grid hexagon columns](patterns/grid-hexagon-columns) | 3.3.6.6, 3.6.3.6 | 1 hexagon, 2 triangles | 1, 2, 3 |
| [Grid hexagon stairs](patterns/grid-hexagon-stairs) | 3.3.6.6, 3⁴.6 | 1 hexagon, 4 triangles | 1, 2, 3, 4 |
| [Grid hexagon rows](patterns/grid-hexagon-rows) | 3⁴.6, 3.6.3.6 | 1 hexagon, 6 triangles | 1, 2, 3 |
| [Grid spaced hexagon columns](patterns/grid-hexagon-columns-spaced) | 3⁴.6, 3.3.6.6, 3⁶ | 1 hexagon, 6 triangles | 1, 2, 3, 4 |
| [Grid hexagon diagonals](patterns/grid-hexagon-diagonals) | 3.3.6.6, 3⁴.6, 3⁶ | 1 hexagon, 8 triangles | 1, 2, 3, 4 |
| [Grid snub hexagonal twists](patterns/grid-snub-hexagonal) | 3⁴.6 | 1 hexagon, 8 triangles | 1, 2 |
| [Grid hexagon zigzag](patterns/grid-hexagon-zigzag) | 6³, 3.3.6.6, 3.6.3.6 | 2 hexagons, 2 triangles | 1, 2, 3 |
| [Grid spaced hexagon rows](patterns/grid-hexagon-rows-spaced) | 3⁴.6, 3⁶, 3.6.3.6 | 1 hexagon, 10 triangles | 1, 2, 3, 4 |
| [Grid offset hexagon rows](patterns/grid-hexagon-rows-offset) | 3⁴.6, 3⁶, 3.6.3.6 | 1 hexagon, 10 triangles | 1, 2, 3, 4 |
| [Grid scattered hexagons](patterns/grid-hexagon-scatter) | 3⁴.6, 3⁶ | 1 hexagon, 10 triangles | 1, 2, 3, 4 |
| [Grid wide hexagon columns](patterns/grid-hexagon-columns-wide) | 3⁶, 3⁴.6, 3.3.6.6 | 1 hexagon, 10 triangles | 1, 2, 3, 4 |
| [Grid hexagon chains](patterns/grid-hexagon-chains) | 3.6.3.6, 3.3.6.6 | 2 hexagons, 4 triangles | 1, 2, 3 |
| [Grid hexagon bands](patterns/grid-hexagon-bands) | 6³, 3.3.6.6, 3⁴.6 | 2 hexagons, 4 triangles | 1, 2, 3, 4 |
| [Grid sparse hexagons](patterns/grid-hexagon-sparse) | 3⁴.6, 3⁶ | 1 hexagon, 12 triangles | 1, 2, 3 |
| [Grid hexagon weave](patterns/grid-hexagon-weave) | 3.3.6.6, 3⁴.6, 3.6.3.6 | 2 hexagons, 6 triangles | 1, 2, 3, 4, 5 |
| [Grid hexagon clusters](patterns/grid-hexagon-clusters) | 6³, 3.3.6.6, 3⁴.6, 3⁶ | 2 hexagons, 6 triangles | 1, 2, 3, 4 |
| [Grid hexagon braid](patterns/grid-hexagon-braid) | 3.3.6.6, 3⁴.6, 3.6.3.6 | 2 hexagons, 6 triangles | 1, 2, 3, 4 |
| [Grid hexagon dots](patterns/grid-hexagon-dots) | 3⁴.6, 3⁶ | 1 hexagon, 12 triangles | 1, 2, 3 |
| [Grid hexagon rosettes](patterns/grid-hexagon-rosettes) | 3⁴.6, 3⁶ | 1 hexagon, 14 triangles | 1, 2, 3 |
| [Grid hexagon islands](patterns/grid-hexagon-islands) | 3⁴.6, 3⁶ | 1 hexagon, 18 triangles | 1, 2, 3, 4 |
| [Grid hexagon ripples](patterns/grid-hexagon-ripples) | 3⁴.6, 3⁶ | 1 hexagon, 20 triangles | 1, 2 |
| [Grid hexagon slats](patterns/grid-hexagon-slats) | 3.3.6.6, 3⁴.6, 3⁶ | 1 hexagon, 20 triangles | 1, 2, 3, 4 |
| [Grid hexagon pairs](patterns/grid-hexagon-pairs) | 3⁴.6, 3.3.6.6, 3⁶ | 2 hexagons, 14 triangles | 1, 2, 3, 4 |
| [Grid double hexagon rows](patterns/grid-hexagon-rows-double) | 3.3.6.6, 3.6.3.6, 3⁴.6, 3⁶ | 2 hexagons, 12 triangles | 1, 2, 3, 4 |
| [Grid wide hexagon rows](patterns/grid-hexagon-rows-wide) | 3⁴.6, 3⁶, 3.6.3.6 | 1 hexagon, 18 triangles | 1, 2, 3 |

All twenty-eight fold flat and their layers stack (`check_all.py`, at three sizes
each: the default, `grid = 6` and a 200 mm sheet). What the search found:

* **Hexagon and triangle twists must turn the same way.** `--chi` sets how
  each twist turns: the angle between a pleat and the side of the twist it
  leaves (hexagon 60° or 120°, triangle 30° or 150°). In a tiling with both
  kinds, only 60°/30° and its mirror image 120°/150° give pleats of 5 grid
  units or less. Tilings of one kind only work both ways.
* **One tiling has no solution.** Two hexagons and six triangles per repeat
  (vertices 3.3.6.6 and 3⁶, periods (3,0) and (0,3)) gives inconsistent
  equations for every turn of the twists, even with pleats up to 8 grid
  units. The other 22 tilings each give at least one pattern: twenty were made
  first, and `grid-hexagon-dots` is one of the two left.
* **Larger repeats were tried by folding them.** The last eight patterns come
  from 68 tilings with 9 to 13 points per repeat. Six have no pleat lengths that
  work. For the rest, `foldcell.py` looked for mountains and valleys that fold:
  52 passed the whole-sheet proof above, 2 failed, and 8 ran out of time and
  stay open. These eight are the ones, among those that look different, that
  get furthest or bend least in the PETG simulation (they still jam).
* **Hexagon twists alone can't be plain twists.** In a single hexagon
  twist all six sides of the hexagon fold the same way. With hexagon twists
  only (6³), the search finds no assignment that keeps that: next-door
  twists would have to be opposite (mountain sides against valley sides),
  and three twists meet round every point. Each hexagon of
  `grid-hexagon-twists` has three sides mountain and the next three
  valley instead, and still folds flat.
* **Keep the sheet's corners off the grid.** On a grid, a crease can pass
  exactly through a corner of the sheet and leave a sliver of zero width,
  which neither prints nor folds. `gridtwist.py --shift` moves the sheet
  over the pattern until every edge and corner is clear (about 1 mm or
  more). The shift for each checked size is in the file's header.

```
python3 tools/gridtwist.py 2,0 0,2 0,0 --chi 60,30        # 3.6.3.6: list solutions
python3 tools/gridtwist.py 2,0 0,2 0,0 --chi 60,30 --pick 0 --mv 1 --scad patterns/grid-trihexagonal-twists/gridtrihexagonaltwists.scad
python3 tools/gridtwist.py --shift patterns/grid-trihexagonal-twists/gridtrihexagonaltwists.scad --grid 8
```

**They don't fold in one motion.** Like the other twist tessellations,
these need their panels to bend while each twist turns (`foldsim.py`, in
the PETG table above). Fold them as the videos do: one twist at a time,
from the middle out, re-folding the pleats as you go. Paper gives where
0.4 mm PETG panels kink, so expect marks at the twists' corners and stiff
folds. For a tessellation that folds in one motion, see
[Tessellations that fold](#tessellations-that-fold).
