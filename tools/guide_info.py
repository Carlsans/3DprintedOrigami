"""Text and view settings for the folding guides (tools/make_guides.py).

Each entry: the pattern's folder in patterns/, and
  title, tagline, about    : what it is
  steps                    : how to fold it (after the common pre-creasing step)
  tips                     : extra notes
  kind                     : "flat" (folds flat: the guide shows the finished
                             front, back and backlit views) or "3d"
  folds                    : the three small 3D views: fold amounts (0..1) of
                             the simulation, or "stack" / "stack-back" for the
                             folded-flat state built from the layer order
  hero                     : (fold, azimuth, elevation[, caption]) of the big views
  row                      : optional (fold, azimuth, elevation, caption) of the
                             three small views, instead of folds
  table                    : gravity on a table while folding (keeps flat
                             tessellations flat in the simulation)
  tube                     : "kresling" = start from the exact rolled-up tube
"""

PRECREASE = ("Pre-crease every line, one at a time, with the grooved face towards you (it becomes the back): "
             "fold mountains (solid lines) away from you and valleys (dashed lines) towards you, "
             "all the way, then open them again. Run a fingernail or a bone folder along each fold.")

COMMON_TIPS = [
    "Dashed folds close their groove. mvsides = true prints those grooves on the glass side, so every "
    "groove opens as it folds, but the front is then no longer smooth.",
    "Holes at the vertices relieve the plastic where many layers meet; holediameter = 0 removes them.",
]

FLAT_TWIST_TIPS = [
    "Fold the twists from the middle of the sheet outwards; each twist locks the pleats around it.",
    "Held against a window, the layers show the pattern (the backlit view above).",
]

GRID_STEPS = [
    "Fold every pleat: two neighbouring parallel lines, one mountain and one valley, folded "
    "together so the strip between them lies flat against the sheet.",
    "Collapse the twists one at a time, from the middle outwards. Where three pleats cross, "
    "push them round until the small hexagon turns and lies flat (the hexagon twist). Where "
    "three pleats meet, let them swirl round the meeting point and squash it into the small "
    "triangle (the triangle twist).",
    "Work outwards twist by twist, re-folding the pleats as you go, until the whole sheet "
    "lies flat; then press it.",
]

GRID_TIPS = [
    "Practise the two twists first on paper: Sara Adams' videos \"Origami Tessellation Basics: "
    "Hexagon Twist\" and \"Triangle Twist\" (happyfolding.com) fold exactly these.",
    "These twists don't fold all at once: each one needs the panels round it to give a little "
    "while it turns, so collapse them one by one (tools/foldsim.py).",
    "grid scales the pattern; shift moves the sheet's edges over it (tools/gridtwist.py --shift).",
]

# tools/levels.py: tagline, about, steps (None: the pattern's own)
LEVEL_INFO = {
    "test": ("Test piece, 80 x 80 mm: try it before a whole sheet",
             "A small piece of {title}: {twists}. Its creases are as large as on the medium sheet (grid 10). Use it "
             "to test the print (do the grooves fold without breaking, does the sheet come off the bed "
             "clean?) and to learn both twists. The twists cut by the edge fold too: their pleats just run off the sheet.",
             ["Fold every pleat: two neighbouring parallel lines, one mountain and one valley, folded "
              "together so the strip between them lies flat against the sheet. Then open them halfway.",
              "Start with a hexagon twist near the middle: push its three pleats round, all the same "
              "way, until the small hexagon turns.",
              "Bring the triangle twists round it along, each one a little at a time: every twist "
              "depends on its neighbours. Then close from the sides and press flat.",
              "If a groove cracks or tears, change the print settings before printing a whole sheet."]),
    "easy": ("Easy: few large twists on a 200 x 200 mm sheet",
             "{title} with a large grid (14 mm): {twists}. The creases are the same as at the other "
             "levels, only larger: easier to handle, and the panels bend half as much as at grid 7.", None),
    "medium": ("Medium: a 200 x 200 mm sheet",
               "{title} at grid 10 mm: {twists}. The creases are as large as on the test piece.", None),
    "hard": ("Hard: many small twists on a 200 x 200 mm sheet",
             "{title} at grid 7 mm: {twists}. The twists are small and the panels bend the "
             "most: fold the easy or medium sheet first.", None),
}

GUIDES = {
    "miura-ori": dict(
        title="Miura-ori",
        tagline="The classic rigid-folding map fold",
        about="Straight creases one way, zigzag creases the other: every panel is a parallelogram. "
              "The whole sheet opens and closes in one motion, with the panels staying flat, "
              "which makes it ideal for printed sheets. Pull two opposite corners apart to open it, "
              "push them together to close it.",
        steps=["Fold the zigzag rows as accordion pleats (alternating valley and mountain).",
               "Holding the pleated strip, push the straight creases in: each zigzag corner "
               "flips the straight crease segment next to it the other way.",
               "Squeeze from two opposite corners: the sheet collapses into a compact block."],
        tips=["Change zigzagangle (0 = plain grid, 35 = steep) and the number of rows and columns."],
        kind="flat", folds=[0.25, 0.5, 0.8], hero=[(0.5, -60, 35), ("stack", -60, 35)],
    ),
    "herringbone": dict(
        title="Herringbone",
        tagline="A 45 degree Miura-ori on a 200 mm sheet",
        about="Vertical pleats crossed by rows of chevrons: a Miura-ori whose zigzag is at 45 degrees, "
              "the library version of the original herringbones.scad. It folds flat rigidly and "
              "springs back open, and the chevron rows give it a woven look.",
        steps=["Fold the vertical pleats first, as an accordion.",
               "Pinch the stack and reverse-fold the chevrons row by row, starting at one end.",
               "Close it into a compact block; open it by pulling two opposite corners."],
        tips=["chevronangle = 30 gives shallower chevrons; folds sets the number of pleats."],
        kind="flat", folds=[0.25, 0.5, 0.8], hero=[(0.5, -60, 35), ("stack", -60, 35)],
    ),
    "arc-miura": dict(
        title="Arc Miura-ori",
        tagline="A Miura-ori that curls as it folds",
        about="The zigzag angle grows from row to row (10 to 35 degrees by default). Rows with steep "
              "zigzags shrink more than shallow ones, so the sheet bends into an arch while it "
              "folds, and still closes flat.",
        steps=["Fold the zigzag rows as accordion pleats.",
               "Reverse the straight crease segments one column at a time.",
               "Squeeze gently: the sheet arches as it closes."],
        tips=["Swap angle1 and angle2 to arch the other way; a bigger difference curls more."],
        kind="flat", folds=[0.25, 0.5, 0.8], row=[(0.25, -60, 35), (0.5, -60, 35), (0.8, -60, 35)],
        hero=[(0.6, 10, 15), ("stack", -60, 35)],
    ),
    "zigzag-miura": dict(
        title="Zigzag Miura-ori",
        tagline="A Miura-ori zigzagging both ways",
        about="Both families of creases zigzag, so every panel is a skewed quadrilateral. It still "
              "folds flat in one motion, and the folded block leans sideways.",
        steps=["Fold the row zigzags as accordion pleats.",
               "Reverse the column zigzags one column at a time.",
               "Squeeze from two opposite corners."],
        tips=["rowangle and columnangle set the two zigzags; keep their sum under 90 degrees."],
        kind="flat", folds=[0.25, 0.5, 0.8], hero=[(0.5, -60, 35), ("stack", -60, 35)],
    ),
    "radial-miura": dict(
        title="Radial Miura-ori",
        tagline="A Miura-ori wrapped around a centre",
        about="Radial creases cross zigzag rings that grow outwards; the centre is cut out. Folding "
              "it draws the sheet into a star-shaped dome. It is a 3D form, not meant to be pressed flat "
              "(coarser versions provably can't be).",
        steps=["Fold the rings as concentric zigzag pleats, starting from the cut-out.",
               "Reverse the radial segments between the rings.",
               "Push the rim inwards evenly all around: the sheet rises into a star dome."],
        tips=["spokes, growth and amplitude change the star; the file checks the zigzag is deep enough."],
        kind="3d", folds=[0.2, 0.35, 0.5], hero=[(0.35, -60, 35), (0.5, 0, 15)],
    ),
    "yoshimura": dict(
        title="Yoshimura pattern",
        tagline="Diamond buckling: a vault, or a collapsible tube",
        about="Rows of triangles: horizontal mountains and diagonal valleys. Folded as a sheet it "
              "curls into a barrel vault; rolled into a tube (tape the left and right edges together) "
              "it is the diamond pattern of a buckled drink can and collapses flat.",
        steps=["Fold all horizontal mountains, then all diagonal valleys.",
               "Push neighbouring diamonds in together: the sheet curls into a vault.",
               "For a tube, tape the side edges edge to edge and collapse it ring by ring."],
        tips=["Triangles can't be taller than equilateral (the file asserts it)."],
        kind="3d", folds=[0.06, 0.12, 0.18], hero=[(0.12, -60, 35), (0.18, 0, 10)],
    ),
    "kresling": dict(
        title="Kresling tube",
        tagline="The twisting, collapsible cylinder",
        about="Horizontal mountains and two families of slanted valleys make a lattice of triangles. "
              "Taped into a tube, it is the Kresling cylinder: twist the ends and it collapses while "
              "rotating, then springs back. The open tube is computed exactly; collapsing it needs the "
              "triangles to flex a little, which is why it snaps between open and closed.",
        steps=["Fold all creases on the flat sheet (horizontals mountain, slanted lines valley).",
               "Roll the sheet into a tube, smooth (glass) face outside, and tape the left and right "
               "edges together edge to edge (they line up exactly).",
               "Hold both ends and twist while pushing them together: each storey collapses into a "
               "ring of triangles. Twist the other way to open it."],
        tips=["shift sets the twist (panel / 2 gives the Yoshimura pattern); sides sets the polygon."],
        kind="3d", tube="kresling", folds=[0.0],
        row=[(0.0, -60, 8, "open tube, side"), (0.0, -60, 40, "open tube, from above"),
             (0.0, -90, 89, "looking down the tube")],
        hero=[(0.0, -60, 25, "the open tube: every triangle keeps its printed shape"),
              (0.0, 30, 50, "the open tube, from the other side")],
    ),
    "waterbomb": dict(
        title="Waterbomb tessellation",
        tagline="Rows of waterbomb bases: the magic ball pattern",
        about="Horizontal valleys and 45 degree mountains meet at waterbomb bases, with every other "
              "row shifted by half a base. Folded, the sheet puffs into a bumpy surface and rolls "
              "itself into a tube; the whole sheet also collapses flat into a small stack.",
        steps=["Fold all horizontal valleys, then all diagonal mountains.",
               "Collapse one waterbomb base (a six-crease star) at a time along a row, "
               "then the next row; the sheet curls into a tube as you go.",
               "Keep collapsing to close it into a flat stack."],
        tips=["cells sets the size of the bases."],
        kind="flat", folds=[0.04, 0.08, 0.12], hero=[(0.12, -60, 35), ("stack", -60, 40, "collapsed flat")],
    ),
    "hypar": dict(
        title="Hypar",
        tagline="The pleated hyperbolic paraboloid",
        about="Concentric squares alternating valley and mountain, joined along the diagonals. "
              "Folded loosely it twists into a saddle. The central X can't fold (Maekawa's "
              "theorem), so the middle square is cut out. It is a 3D form: the layer check shows "
              "it can't be pressed flat.",
        steps=["Fold the concentric squares as pleats, from the outside in.",
               "Fold the diagonals, which change from valley to mountain at every ring.",
               "Collapse all the pleats together, gently: the square pops into a saddle."],
        tips=["sides = 6 or 8 gives hexagonal or octagonal rosettes; rings sets the pleats."],
        kind="3d", folds=[0.25, 0.5, 0.75], hero=[(0.6, -60, 30), (0.6, 0, 8)],
    ),
    "triangle-twist": dict(
        title="Triangle twist",
        tagline="A single twist: the first one to fold",
        about="A central triangle turns while three pleats run out to the edges of the sheet. "
              "The pleats leave the triangle at 60 degrees from its edge normals: the checker found "
              "that a triangle twist with less (the 30 degrees of a 60 degree grid) can't fold "
              "flat without the paper passing through itself.",
        steps=["Fold the three pleats (one valley and one mountain each).",
               "Fold the triangle's edges, then push the pleats round the triangle in the same "
               "direction: the triangle turns and the pleats lie flat under it."],
        tips=["side sets the triangle; twistangle (60 or more) the turn."],
        kind="flat", folds=["stack"], row=[("stack", -60, 40, "folded flat"),
                                           ("stack", 30, 55, "folded flat, another side"),
                                           ("stack-back", -60, 40, "folded flat, turned over")],
        hero=[("stack", -60, 40)],
    ),
    "square-twist-tessellation": dict(
        title="Square twist tessellation",
        tagline="Square twists joined by pleats on a grid",
        about="A checkerboard of square twists joined by straight pleats; neighbouring twists turn "
              "in opposite directions. With the default 45 degree twist every crease lies on a "
              "square grid. Square twists need 45 degrees or more: the checker found the folded "
              "layers would cross below that.",
        steps=["Fold all pleats (pairs of parallel lines) across the whole sheet.",
               "Fold the edges of every twist square.",
               "Collapse the twists one by one, from the centre outwards, turning each the "
               "opposite way to its neighbours."],
        tips=["twistangle (45 or more), twists and pleatwidth change the pattern."] + FLAT_TWIST_TIPS[1:],
        kind="flat", table=20, folds=[0.15, 0.3, "stack"], hero=[("stack", -60, 40)],
    ),
    "rigid-square-twist": dict(
        title="Rigid square twists",
        tagline="Square twist tessellation that folds in one motion",
        about="The creases of the square twist tessellation, with the valleys and mountains "
              "rearranged so that the whole sheet folds with every panel staying flat: pull two "
              "opposite edges and every twist turns at once, all the way to flat. Each square has "
              "two valley edges facing one side and two mountain edges facing the other; the usual "
              "all-valley squares can only fold by bending their panels (tools/rigid.py, "
              "tools/foldsim.py: 0.3 % peak strain here, 16 % there).",
        steps=["Fold all pleats (pairs of parallel lines) across the whole sheet.",
               "Fold the edges of every square: two valleys and two mountains each.",
               "Hold two opposite edges and push them slowly together: every twist turns at the "
               "same time. Keep going until the sheet lies flat, then press it."],
        tips=["twistangle (45 or more), twists and pleatwidth change the pattern; every variation "
              "stays rigid.",
              "It also unfolds in one motion: pull two opposite corners apart."],
        kind="flat", folds=[0.25, 0.5, "stack"], hero=[(0.5, -60, 35)],
    ),
    "triangle-twist-tessellation": dict(
        title="Triangle twist tessellation",
        tagline="A triangle twist on every triangle of a tiling",
        about="Up and down triangle twists alternate, joined by straight pleats. Folded, the front "
              "shows three-armed shapes and the back a field of hexagons. This replaces the "
              "original triangletwisttessellation.scad: triangle twists need their pleats at 60 "
              "degrees, and on a 60 degree grid they are at 30.",
        steps=["Fold all pleats across the sheet.",
               "Fold the edges of the small triangles.",
               "Collapse the twists one by one from the centre, up and down triangles turning "
               "opposite ways."],
        tips=["twistside and tileside set the size; twistangle 60 or more."] + FLAT_TWIST_TIPS[1:],
        kind="flat", table=20, folds=[0.15, 0.3, "stack"], hero=[("stack", -60, 40)],
    ),
    "hex-twist-tessellation": dict(
        title="Hexagon twist tessellation",
        tagline="Hexagon twists with triangle twists in the gaps",
        about="Hexagon twists on a triangular lattice, each joined to six triangle twists by "
              "pleats. Because every pleat is shared with a triangle, the whole pattern uses the "
              "triangle's 60 degree twist (the checker found 30 degrees can't fold flat).",
        steps=["Fold all pleats.",
               "Fold the edges of the hexagons and triangles.",
               "Collapse the hexagons first, then the triangles around them, from the centre "
               "outwards."],
        tips=["Keep pleatlength around twice the side or more, or neighbouring pleats collide."]
        + FLAT_TWIST_TIPS[1:],
        kind="flat", table=20, folds=[0.15, 0.3, "stack"], hero=[("stack", -60, 40)],
    ),
    "grid-triangle-twists": dict(
        title="Grid triangle twists",
        tagline="Triangle twists only, the Happy Folding way",
        about="Triangle twists only, the Happy Folding way. A Happy Folding style twist "
              "tessellation on a triangle grid: 2 triangle twists per repeat, joined by "
              "pleats one grid spacing wide and 1 grid unit long. The tiling behind it has "
              "vertices 3.3.3.3.3.3. tools/gridtwist.py computed it; it folds flat and its "
              "layers stack (tools/check_all.py).",
        steps=GRID_STEPS,
        tips=GRID_TIPS + FLAT_TWIST_TIPS[1:],
        kind="flat", table=20, folds=[0.15, 0.3, "stack"], hero=[("stack", -60, 40)],
    ),
    "grid-hexagon-twists": dict(
        title="Grid hexagon twists",
        tagline="Hexagon twists side by side",
        about="Hexagon twists side by side. A Happy Folding style twist tessellation on a "
              "triangle grid: 1 hexagon twist per repeat, joined by pleats one grid spacing "
              "wide and 1 grid unit long. The tiling behind it has vertices 6.6.6. "
              "tools/gridtwist.py computed it; it folds flat and its layers stack "
              "(tools/check_all.py).",
        steps=GRID_STEPS,
        tips=GRID_TIPS + FLAT_TWIST_TIPS[1:],
        kind="flat", table=20, folds=[0.15, 0.3, "stack"], hero=[("stack", -60, 40)],
    ),
    "grid-trihexagonal-twists": dict(
        title="Grid triangle and hexagon twists",
        tagline="Every hexagon twist ringed by triangle twists",
        about="Every hexagon twist ringed by triangle twists. A Happy Folding style twist "
              "tessellation on a triangle grid: 1 hexagon twist and 2 triangle twists per "
              "repeat, joined by pleats one grid spacing wide and 1 grid unit long. The "
              "tiling behind it has vertices 3.6.3.6. tools/gridtwist.py computed it; it "
              "folds flat and its layers stack (tools/check_all.py).",
        steps=GRID_STEPS,
        tips=GRID_TIPS + FLAT_TWIST_TIPS[1:],
        kind="flat", table=20, folds=[0.15, 0.3, "stack"], hero=[("stack", -60, 40)],
    ),
    "grid-hexagon-columns": dict(
        title="Grid hexagon columns",
        tagline="Columns of hexagon twists, touching at the corners",
        about="Columns of hexagon twists, touching at the corners. A Happy Folding style "
              "twist tessellation on a triangle grid: 1 hexagon twist and 2 triangle twists "
              "per repeat, joined by pleats one grid spacing wide and 1, 2, 3 grid units "
              "long. The tiling behind it has vertices 3.3.6.6, 3.6.3.6. tools/gridtwist.py "
              "computed it; it folds flat and its layers stack (tools/check_all.py).",
        steps=GRID_STEPS,
        tips=GRID_TIPS + FLAT_TWIST_TIPS[1:],
        kind="flat", table=20, folds=[0.15, 0.3, "stack"], hero=[("stack", -60, 40)],
    ),
    "grid-hexagon-stairs": dict(
        title="Grid hexagon stairs",
        tagline="Hexagon twists climbing in steps",
        about="Hexagon twists climbing in steps. A Happy Folding style twist tessellation on "
              "a triangle grid: 1 hexagon twist and 4 triangle twists per repeat, joined by "
              "pleats one grid spacing wide and 1, 2, 3, 4 grid units long. The tiling behind "
              "it has vertices 3.3.6.6, 3.3.3.3.6. tools/gridtwist.py computed it; it folds "
              "flat and its layers stack (tools/check_all.py).",
        steps=GRID_STEPS,
        tips=GRID_TIPS + FLAT_TWIST_TIPS[1:],
        kind="flat", table=20, folds=[0.15, 0.3, "stack"], hero=[("stack", -60, 40)],
    ),
    "grid-hexagon-rows": dict(
        title="Grid hexagon rows",
        tagline="Rows of hexagon twists between rows of triangle twists",
        about="Rows of hexagon twists between rows of triangle twists. A Happy Folding style "
              "twist tessellation on a triangle grid: 1 hexagon twist and 6 triangle twists "
              "per repeat, joined by pleats one grid spacing wide and 1, 2, 3 grid units "
              "long. The tiling behind it has vertices 3.3.3.3.6, 3.6.3.6. tools/gridtwist.py "
              "computed it; it folds flat and its layers stack (tools/check_all.py).",
        steps=GRID_STEPS,
        tips=GRID_TIPS + FLAT_TWIST_TIPS[1:],
        kind="flat", table=20, folds=[0.15, 0.3, "stack"], hero=[("stack", -60, 40)],
    ),
    "grid-hexagon-columns-spaced": dict(
        title="Grid spaced hexagon columns",
        tagline="Hexagon columns with triangle twists between",
        about="Hexagon columns with triangle twists between. A Happy Folding style twist "
              "tessellation on a triangle grid: 1 hexagon twist and 6 triangle twists per "
              "repeat, joined by pleats one grid spacing wide and 1, 2, 3, 4 grid units long. "
              "The tiling behind it has vertices 3.3.3.3.6, 3.3.6.6, 3.3.3.3.3.3. "
              "tools/gridtwist.py computed it; it folds flat and its layers stack "
              "(tools/check_all.py).",
        steps=GRID_STEPS,
        tips=GRID_TIPS + FLAT_TWIST_TIPS[1:],
        kind="flat", table=20, folds=[0.15, 0.3, "stack"], hero=[("stack", -60, 40)],
    ),
    "grid-hexagon-diagonals": dict(
        title="Grid hexagon diagonals",
        tagline="Slanted chains of hexagon twists",
        about="Slanted chains of hexagon twists. A Happy Folding style twist tessellation on "
              "a triangle grid: 1 hexagon twist and 8 triangle twists per repeat, joined by "
              "pleats one grid spacing wide and 1, 2, 3, 4 grid units long. The tiling behind "
              "it has vertices 3.3.6.6, 3.3.3.3.6, 3.3.3.3.3.3. tools/gridtwist.py computed "
              "it; it folds flat and its layers stack (tools/check_all.py).",
        steps=GRID_STEPS,
        tips=GRID_TIPS + FLAT_TWIST_TIPS[1:],
        kind="flat", table=20, folds=[0.15, 0.3, "stack"], hero=[("stack", -60, 40)],
    ),
    "grid-snub-hexagonal": dict(
        title="Grid snub hexagonal twists",
        tagline="One hexagon twist among eight triangle twists",
        about="One hexagon twist among eight triangle twists. A Happy Folding style twist "
              "tessellation on a triangle grid: 1 hexagon twist and 8 triangle twists per "
              "repeat, joined by pleats one grid spacing wide and 1, 2 grid units long. The "
              "tiling behind it has vertices 3.3.3.3.6. tools/gridtwist.py computed it; it "
              "folds flat and its layers stack (tools/check_all.py).",
        steps=GRID_STEPS,
        tips=GRID_TIPS + FLAT_TWIST_TIPS[1:],
        kind="flat", table=20, folds=[0.15, 0.3, "stack"], hero=[("stack", -60, 40)],
    ),
    "grid-hexagon-zigzag": dict(
        title="Grid hexagon zigzag",
        tagline="Zigzag bands of hexagon twists",
        about="Zigzag bands of hexagon twists. A Happy Folding style twist tessellation on a "
              "triangle grid: 2 hexagon twists and 2 triangle twists per repeat, joined by "
              "pleats one grid spacing wide and 1, 2, 3 grid units long. The tiling behind it "
              "has vertices 6.6.6, 3.3.6.6, 3.6.3.6. tools/gridtwist.py computed it; it folds "
              "flat and its layers stack (tools/check_all.py).",
        steps=GRID_STEPS,
        tips=GRID_TIPS + FLAT_TWIST_TIPS[1:],
        kind="flat", table=20, folds=[0.15, 0.3, "stack"], hero=[("stack", -60, 40)],
    ),
    "grid-hexagon-rows-spaced": dict(
        title="Grid spaced hexagon rows",
        tagline="Hexagon rows with two rows of triangle twists between",
        about="Hexagon rows with two rows of triangle twists between. A Happy Folding style "
              "twist tessellation on a triangle grid: 1 hexagon twist and 10 triangle twists "
              "per repeat, joined by pleats one grid spacing wide and 1, 2, 3, 4 grid units "
              "long. The tiling behind it has vertices 3.3.3.3.6, 3.3.3.3.3.3, 3.6.3.6. "
              "tools/gridtwist.py computed it; it folds flat and its layers stack "
              "(tools/check_all.py).",
        steps=GRID_STEPS,
        tips=GRID_TIPS + FLAT_TWIST_TIPS[1:],
        kind="flat", table=20, folds=[0.15, 0.3, "stack"], hero=[("stack", -60, 40)],
    ),
    "grid-hexagon-rows-offset": dict(
        title="Grid offset hexagon rows",
        tagline="Spaced hexagon rows, every other one shifted",
        about="Spaced hexagon rows, every other one shifted. A Happy Folding style twist "
              "tessellation on a triangle grid: 1 hexagon twist and 10 triangle twists per "
              "repeat, joined by pleats one grid spacing wide and 1, 2, 3, 4 grid units long. "
              "The tiling behind it has vertices 3.3.3.3.6, 3.3.3.3.3.3, 3.6.3.6. "
              "tools/gridtwist.py computed it; it folds flat and its layers stack "
              "(tools/check_all.py).",
        steps=GRID_STEPS,
        tips=GRID_TIPS + FLAT_TWIST_TIPS[1:],
        kind="flat", table=20, folds=[0.15, 0.3, "stack"], hero=[("stack", -60, 40)],
    ),
    "grid-hexagon-scatter": dict(
        title="Grid scattered hexagons",
        tagline="Lone hexagon twists in a field of triangle twists",
        about="Lone hexagon twists in a field of triangle twists. A Happy Folding style twist "
              "tessellation on a triangle grid: 1 hexagon twist and 10 triangle twists per "
              "repeat, joined by pleats one grid spacing wide and 1, 2, 3, 4 grid units long. "
              "The tiling behind it has vertices 3.3.3.3.6, 3.3.3.3.3.3. tools/gridtwist.py "
              "computed it; it folds flat and its layers stack (tools/check_all.py).",
        steps=GRID_STEPS,
        tips=GRID_TIPS + FLAT_TWIST_TIPS[1:],
        kind="flat", table=20, folds=[0.15, 0.3, "stack"], hero=[("stack", -60, 40)],
    ),
    "grid-hexagon-columns-wide": dict(
        title="Grid wide hexagon columns",
        tagline="Hexagon columns far apart",
        about="Hexagon columns far apart. A Happy Folding style twist tessellation on a "
              "triangle grid: 1 hexagon twist and 10 triangle twists per repeat, joined by "
              "pleats one grid spacing wide and 1, 2, 3, 4 grid units long. The tiling behind "
              "it has vertices 3.3.3.3.3.3, 3.3.3.3.6, 3.3.6.6. tools/gridtwist.py computed "
              "it; it folds flat and its layers stack (tools/check_all.py).",
        steps=GRID_STEPS,
        tips=GRID_TIPS + FLAT_TWIST_TIPS[1:],
        kind="flat", table=20, folds=[0.15, 0.3, "stack"], hero=[("stack", -60, 40)],
    ),
    "grid-hexagon-chains": dict(
        title="Grid hexagon chains",
        tagline="Chains of hexagon twists joined edge to edge",
        about="Chains of hexagon twists joined edge to edge. A Happy Folding style twist "
              "tessellation on a triangle grid: 2 hexagon twists and 4 triangle twists per "
              "repeat, joined by pleats one grid spacing wide and 1, 2, 3 grid units long. "
              "The tiling behind it has vertices 3.6.3.6, 3.3.6.6. tools/gridtwist.py "
              "computed it; it folds flat and its layers stack (tools/check_all.py).",
        steps=GRID_STEPS,
        tips=GRID_TIPS + FLAT_TWIST_TIPS[1:],
        kind="flat", table=20, folds=[0.15, 0.3, "stack"], hero=[("stack", -60, 40)],
    ),
    "grid-hexagon-bands": dict(
        title="Grid hexagon bands",
        tagline="Broad bands of hexagon twists",
        about="Broad bands of hexagon twists. A Happy Folding style twist tessellation on a "
              "triangle grid: 2 hexagon twists and 4 triangle twists per repeat, joined by "
              "pleats one grid spacing wide and 1, 2, 3, 4 grid units long. The tiling behind "
              "it has vertices 6.6.6, 3.3.6.6, 3.3.3.3.6. tools/gridtwist.py computed it; it "
              "folds flat and its layers stack (tools/check_all.py).",
        steps=GRID_STEPS,
        tips=GRID_TIPS + FLAT_TWIST_TIPS[1:],
        kind="flat", table=20, folds=[0.15, 0.3, "stack"], hero=[("stack", -60, 40)],
    ),
    "grid-hexagon-sparse": dict(
        title="Grid sparse hexagons",
        tagline="Hexagon twists set far apart, turned a quarter",
        about="Hexagon twists set far apart, turned a quarter. A Happy Folding style twist "
              "tessellation on a triangle grid: 1 hexagon twist and 12 triangle twists per "
              "repeat, joined by pleats one grid spacing wide and 1, 2, 3 grid units long. "
              "The tiling behind it has vertices 3.3.3.3.6, 3.3.3.3.3.3. tools/gridtwist.py "
              "computed it; it folds flat and its layers stack (tools/check_all.py).",
        steps=GRID_STEPS,
        tips=GRID_TIPS + FLAT_TWIST_TIPS[1:],
        kind="flat", table=20, folds=[0.15, 0.3, "stack"], hero=[("stack", -60, 40)],
    ),
    "grid-hexagon-weave": dict(
        title="Grid hexagon weave",
        tagline="Hexagon twists woven with pairs of triangle twists",
        about="Hexagon twists woven with pairs of triangle twists. A Happy Folding style "
              "twist tessellation on a triangle grid: 2 hexagon twists and 6 triangle twists "
              "per repeat, joined by pleats one grid spacing wide and 1, 2, 3, 4, 5 grid "
              "units long. The tiling behind it has vertices 3.3.6.6, 3.3.3.3.6, 3.6.3.6. "
              "tools/gridtwist.py computed it; it folds flat and its layers stack "
              "(tools/check_all.py).",
        steps=GRID_STEPS,
        tips=GRID_TIPS + FLAT_TWIST_TIPS[1:],
        kind="flat", table=20, folds=[0.15, 0.3, "stack"], hero=[("stack", -60, 40)],
    ),
    "grid-hexagon-clusters": dict(
        title="Grid hexagon clusters",
        tagline="Clusters of three hexagon twists",
        about="Clusters of three hexagon twists. A Happy Folding style twist tessellation on "
              "a triangle grid: 2 hexagon twists and 6 triangle twists per repeat, joined by "
              "pleats one grid spacing wide and 1, 2, 3, 4 grid units long. The tiling behind "
              "it has vertices 6.6.6, 3.3.6.6, 3.3.3.3.6, 3.3.3.3.3.3. tools/gridtwist.py "
              "computed it; it folds flat and its layers stack (tools/check_all.py).",
        steps=GRID_STEPS,
        tips=GRID_TIPS + FLAT_TWIST_TIPS[1:],
        kind="flat", table=20, folds=[0.15, 0.3, "stack"], hero=[("stack", -60, 40)],
    ),
    "grid-hexagon-braid": dict(
        title="Grid hexagon braid",
        tagline="Braided chains of hexagon twists",
        about="Braided chains of hexagon twists. A Happy Folding style twist tessellation on "
              "a triangle grid: 2 hexagon twists and 6 triangle twists per repeat, joined by "
              "pleats one grid spacing wide and 1, 2, 3, 4 grid units long. The tiling behind "
              "it has vertices 3.3.6.6, 3.3.3.3.6, 3.6.3.6. tools/gridtwist.py computed it; "
              "it folds flat and its layers stack (tools/check_all.py).",
        steps=GRID_STEPS,
        tips=GRID_TIPS + FLAT_TWIST_TIPS[1:],
        kind="flat", table=20, folds=[0.15, 0.3, "stack"], hero=[("stack", -60, 40)],
    ),
    "grid-hexagon-dots": dict(
        title="Grid hexagon dots",
        tagline="Hexagon twists evenly spread, one among twelve triangle twists",
        about="Hexagon twists evenly spread, one among twelve triangle twists. A Happy "
              "Folding style twist tessellation on a triangle grid: 1 hexagon twist and 12 "
              "triangle twists per repeat, joined by pleats one grid spacing wide and 1, 2, 3 "
              "grid units long. The tiling behind it has vertices 3.3.3.3.6, 3.3.3.3.3.3. "
              "tools/gridtwist.py computed it; it folds flat and its layers stack "
              "(tools/check_all.py), and its whole fold is proved for a thin sheet that bends "
              "like paper (tools/foldproof.py).",
        steps=GRID_STEPS,
        tips=GRID_TIPS + FLAT_TWIST_TIPS[1:],
        kind="flat", table=20, folds=[0.15, 0.3, "stack"], hero=[("stack", -60, 40)],
    ),
    "grid-hexagon-rosettes": dict(
        title="Grid hexagon rosettes",
        tagline="Hexagon twists ringed by triangle twists, in slanted lines",
        about="Hexagon twists ringed by triangle twists, in slanted lines. A Happy Folding "
              "style twist tessellation on a triangle grid: 1 hexagon twist and 14 triangle "
              "twists per repeat, joined by pleats one grid spacing wide and 1, 2, 3 grid "
              "units long. The tiling behind it has vertices 3.3.3.3.6, 3.3.3.3.3.3. "
              "tools/gridtwist.py computed it; it folds flat and its layers stack "
              "(tools/check_all.py), and its whole fold is proved for a thin sheet that bends "
              "like paper (tools/foldproof.py).",
        steps=GRID_STEPS,
        tips=GRID_TIPS + FLAT_TWIST_TIPS[1:],
        kind="flat", table=20, folds=[0.15, 0.3, "stack"], hero=[("stack", -60, 40)],
    ),
    "grid-hexagon-islands": dict(
        title="Grid hexagon islands",
        tagline="Lone hexagon twists in a sea of triangle twists",
        about="Lone hexagon twists in a sea of triangle twists. A Happy Folding style twist "
              "tessellation on a triangle grid: 1 hexagon twist and 18 triangle twists per "
              "repeat, joined by pleats one grid spacing wide and 1, 2, 3, 4 grid units long. "
              "The tiling behind it has vertices 3.3.3.3.6, 3.3.3.3.3.3. tools/gridtwist.py "
              "computed it; it folds flat and its layers stack (tools/check_all.py), and its "
              "whole fold is proved for a thin sheet that bends like paper "
              "(tools/foldproof.py).",
        steps=GRID_STEPS,
        tips=GRID_TIPS + FLAT_TWIST_TIPS[1:],
        kind="flat", table=20, folds=[0.15, 0.3, "stack"], hero=[("stack", -60, 40)],
    ),
    "grid-hexagon-ripples": dict(
        title="Grid hexagon ripples",
        tagline="Many triangle twists close together, with a hexagon twist here and there",
        about="Many triangle twists close together, with a hexagon twist here and there. A "
              "Happy Folding style twist tessellation on a triangle grid: 1 hexagon twist and "
              "20 triangle twists per repeat, joined by pleats one grid spacing wide and 1, 2 "
              "grid units long. The tiling behind it has vertices 3.3.3.3.6, 3.3.3.3.3.3. "
              "tools/gridtwist.py computed it; it folds flat and its layers stack "
              "(tools/check_all.py), and its whole fold is proved for a thin sheet that bends "
              "like paper (tools/foldproof.py).",
        steps=GRID_STEPS,
        tips=GRID_TIPS + FLAT_TWIST_TIPS[1:],
        kind="flat", table=20, folds=[0.15, 0.3, "stack"], hero=[("stack", -60, 40)],
    ),
    "grid-hexagon-slats": dict(
        title="Grid hexagon slats",
        tagline="Slanted rows of long narrow panels, with columns of hexagon twists between",
        about="Slanted rows of long narrow panels, with columns of hexagon twists between. A "
              "Happy Folding style twist tessellation on a triangle grid: 1 hexagon twist and "
              "20 triangle twists per repeat, joined by pleats one grid spacing wide and 1, "
              "2, 3, 4 grid units long. The tiling behind it has vertices 3.3.6.6, 3.3.3.3.6, "
              "3.3.3.3.3.3. tools/gridtwist.py computed it; it folds flat and its layers "
              "stack (tools/check_all.py), and its whole fold is proved for a thin sheet that "
              "bends like paper (tools/foldproof.py).",
        steps=GRID_STEPS,
        tips=GRID_TIPS + FLAT_TWIST_TIPS[1:],
        kind="flat", table=20, folds=[0.15, 0.3, "stack"], hero=[("stack", -60, 40)],
    ),
    "grid-hexagon-pairs": dict(
        title="Grid hexagon pairs",
        tagline="Hexagon twists two by two among triangle twists",
        about="Hexagon twists two by two among triangle twists. A Happy Folding style twist "
              "tessellation on a triangle grid: 2 hexagon twists and 14 triangle twists per "
              "repeat, joined by pleats one grid spacing wide and 1, 2, 3, 4 grid units long. "
              "The tiling behind it has vertices 3.3.3.3.6, 3.3.6.6, 3.3.3.3.3.3. "
              "tools/gridtwist.py computed it; it folds flat and its layers stack "
              "(tools/check_all.py), and its whole fold is proved for a thin sheet that bends "
              "like paper (tools/foldproof.py).",
        steps=GRID_STEPS,
        tips=GRID_TIPS + FLAT_TWIST_TIPS[1:],
        kind="flat", table=20, folds=[0.15, 0.3, "stack"], hero=[("stack", -60, 40)],
    ),
    "grid-hexagon-rows-double": dict(
        title="Grid double hexagon rows",
        tagline="Double rows of hexagon twists with triangle twists between",
        about="Double rows of hexagon twists with triangle twists between. A Happy Folding "
              "style twist tessellation on a triangle grid: 2 hexagon twists and 12 triangle "
              "twists per repeat, joined by pleats one grid spacing wide and 1, 2, 3, 4 grid "
              "units long. The tiling behind it has vertices 3.3.6.6, 3.6.3.6, 3.3.3.3.6, "
              "3.3.3.3.3.3. tools/gridtwist.py computed it; it folds flat and its layers "
              "stack (tools/check_all.py), and its whole fold is proved for a thin sheet that "
              "bends like paper (tools/foldproof.py).",
        steps=GRID_STEPS,
        tips=GRID_TIPS + FLAT_TWIST_TIPS[1:],
        kind="flat", table=20, folds=[0.15, 0.3, "stack"], hero=[("stack", -60, 40)],
    ),
    "grid-hexagon-rows-wide": dict(
        title="Grid wide hexagon rows",
        tagline="Rows of hexagon twists far apart, with many triangle twists between",
        about="Rows of hexagon twists far apart, with many triangle twists between. A Happy "
              "Folding style twist tessellation on a triangle grid: 1 hexagon twist and 18 "
              "triangle twists per repeat, joined by pleats one grid spacing wide and 1, 2, 3 "
              "grid units long. The tiling behind it has vertices 3.3.3.3.6, 3.3.3.3.3.3, "
              "3.6.3.6. tools/gridtwist.py computed it; it folds flat and its layers stack "
              "(tools/check_all.py), and its whole fold is proved for a thin sheet that bends "
              "like paper (tools/foldproof.py).",
        steps=GRID_STEPS,
        tips=GRID_TIPS + FLAT_TWIST_TIPS[1:],
        kind="flat", table=20, folds=[0.15, 0.3, "stack"], hero=[("stack", -60, 40)],
    ),
    "flagstone-square": dict(
        title="Square flagstones",
        tagline="Shrink-rotate tessellation of the square grid",
        about="Square flagstones, each turned by the same angle, separated by parallelogram pleats "
              "with a square twist at every grid corner. The flagstones stay flat and face up. "
              "Each twist needs its pleats at 45 degrees or more, so small turns need small "
              "flagstones (the file checks it).",
        steps=["Fold all pleat lines.",
               "Fold the edges of every flagstone and every twist.",
               "Collapse from the centre: turn each flagstone a little; its twists close around it."],
        tips=["rotation and shrink set the look; aspect = 1.5 gives rectangles."] + FLAT_TWIST_TIPS[1:],
        kind="flat", table=20, folds=[0.15, 0.3, "stack"], hero=[("stack", -60, 40)],
    ),
    "rigid-flagstone-square": dict(
        title="Rigid square flagstones",
        tagline="Shrink-rotate flagstones that fold in one motion",
        about="The square flagstone tessellation with the valleys and mountains rearranged so that "
              "it folds rigidly: every flagstone, pleat and twist stays flat while the whole sheet "
              "turns and shrinks in one motion. Every tile is the same: top and left creases "
              "valleys, bottom and right creases mountains. The usual assignment, with all edges of a "
              "twist alike, can only fold by bending the panels (tools/rigid.py, tools/foldsim.py: "
              "0.4 % peak strain here, 16 % and a jam there).",
        steps=["Fold all pleat lines.",
               "Fold the edges of every flagstone and every twist: valleys on the top and left "
               "of each tile, mountains on the bottom and right.",
               "Push two opposite edges together: all flagstones turn at once and the sheet "
               "shrinks evenly until it lies flat."],
        tips=["rotation, shrink, tiles and aspect change the pattern; every variation stays rigid.",
              "Held against a window, the folded layers show the pattern."],
        kind="flat", folds=[0.25, 0.5, "stack"], hero=[(0.5, -60, 35)],
    ),
    "rigid-triangle-hexagon": dict(
        title="Rigid triangle-hexagon twists",
        tagline="Hexagon and triangle twists reshaped to fold in one motion",
        about="The twist tessellation of the trihexagonal tiling: a hexagon twist on every hexagon, "
              "a triangle twist on every triangle, pleats between them. In the regular pattern no "
              "choice of valleys and mountains folds rigidly: round a triangle three alike corners "
              "can't balance the fold rates. Here every crease vertex has been moved a few degrees "
              "(tools/rigidify.py) until the rates balance round every panel, so the whole sheet "
              "folds with every panel flat, in one motion, from flat to flat (tools/rigid.py, "
              "tools/foldsim.py).",
        steps=["Fold all pleat lines (the long lines joining the twists).",
               "Fold the sides of every hexagon and every triangle, as drawn: their kinds alternate "
               "irregularly, follow the pattern.",
               "Hold two opposite edges and push them slowly together: every twist turns at once. "
               "Keep going until the sheet lies flat, then press it."],
        tips=["cellsize scales the pattern; shift moves the sheet's edges over it "
              "(tools/rigidify.py --shift gives a shift that keeps them clear of the vertices).",
              "The vertex positions are what makes it fold rigidly: change them only with "
              "tools/rigidify.py."],
        kind="flat", folds=[0.25, 0.5, "stack"], hero=[(0.5, -60, 35)],
    ),
    "rigid-square-triangle-hexagon": dict(
        title="Rigid square, triangle and hexagon twists",
        tagline="Square and triangle twists in one sheet, folding in one motion",
        about="Square twists, triangle twists and hexagon twists together: the trihexagonal tiling "
              "with a row of squares along every horizontal line of edges, every tile a twist. The "
              "usual square-and-triangle tilings (snub square, elongated triangular, 3.4.6.4) can't "
              "be made to fold rigidly whatever the valleys and mountains; this one can, once every "
              "crease vertex has been moved a few degrees (tools/rigidify.py). The whole sheet then "
              "folds with every panel flat, in one motion, from flat to flat (tools/rigid.py, "
              "tools/foldsim.py).",
        steps=["Fold all pleat lines (the lines joining neighbouring twists).",
               "Fold the sides of every square, triangle and hexagon, as drawn: their kinds don't "
               "follow a simple rule, follow the pattern.",
               "Hold the top and bottom edges and push them slowly together: every twist turns at "
               "once. Keep going until the sheet lies flat, then press it."],
        tips=["cellsize scales the pattern; shift moves the sheet's edges over it "
              "(tools/rigidify.py --shift gives a shift that keeps them clear of the vertices).",
              "The vertex positions are what makes it fold rigidly: change them only with "
              "tools/rigidify.py."],
        kind="flat", folds=[0.25, 0.5, "stack"], hero=[(0.5, -60, 35)],
    ),
    "rigid-square-rows": dict(
        title="Rigid square rows",
        tagline="Double rows of square twists between triangle-hexagon strips",
        about="The next step from the rigid square, triangle and hexagon twists: two rows of square "
              "twists between strips of triangle and hexagon twists, every tile a twist. A bigger "
              "repeating cell, with its crease vertices moved by tools/rigidify.py until the fold "
              "rates balance round every panel: the whole sheet folds with every panel flat, in one "
              "motion, from flat to flat (tools/rigid.py, tools/foldsim.py). 200 mm sheet.",
        steps=["Fold all pleat lines (the lines joining neighbouring twists).",
               "Fold the sides of every square, triangle and hexagon, as drawn.",
               "Hold the top and bottom edges and push them slowly together: every twist turns at "
               "once. Keep going until the sheet lies flat, then press it."],
        tips=["cellsize scales the pattern; shift moves the sheet's edges over it "
              "(tools/rigidify.py --shift gives a shift that keeps them clear of the vertices).",
              "The vertex positions are what makes it fold rigidly: change them only with "
              "tools/rigidify.py."],
        kind="flat", folds=[0.25, 0.5, "stack"], hero=[(0.5, -60, 35)],
    ),
    "resch-triangle": dict(
        title="Resch triangles",
        tagline="Ron Resch's triangle relief: tiles rise, stars tuck under",
        about="A grid of triangles whose lines are valleys; one downward triangle in three is a "
              "star of three valleys and three mountains. Folding closes every star into a "
              "three-bladed fin under the sheet, and the triangles around it rise into a relief of "
              "tiles. It folds rigidly, in one motion, into its 3D shape: star mountains flat, star "
              "valleys to 60 degrees, grid lines to 90 degrees. Not meant to be pressed flat.",
        steps=["Fold the star mountains (solid) all the way.",
               "Fold the three short valleys of each star, and the grid lines, half way.",
               "Starting at the centre, pinch each star closed: push its centre under the sheet "
               "while its three neighbouring triangles tilt together. Work outwards, star by star, "
               "until the tiles meet."],
        tips=["side sets the tile size; columns and rows the sheet size (its edges stay on crease lines).",
              "The stars lock each other when all are closed: the relief keeps its shape."],
        kind="3d", folds=[0.3, 0.6, 1.0], hero=[(1.0, -60, 35), (1.0, -30, 70)],
    ),
    "flagstone-hexagon": dict(
        title="Hexagon flagstones",
        tagline="Shrink-rotate tessellation of the honeycomb",
        about="Hexagonal flagstones turned in place, with a triangle twist at every corner of the "
              "honeycomb. The checker maps which turn and shrink settings fold flat: big flagstones "
              "turned too little don't (see the table in the file).",
        steps=["Fold all pleat lines.",
               "Fold the edges of every flagstone and every twist.",
               "Collapse from the centre outwards, turning each flagstone a little."],
        tips=["rotation and shrink set the look; run the checker after changing them."] + FLAT_TWIST_TIPS[1:],
        kind="flat", table=20, folds=[0.15, 0.3, "stack"], hero=[("stack", -60, 40)],
    ),
    "flagstone-octagon": dict(
        title="Octagon flagstones",
        tagline="Shrink-rotate tessellation of octagons and squares",
        about="Octagon and square flagstones (the 4.8.8 tiling) with a triangle twist at every "
              "vertex. It folds flat when the twists' pleats leave at 45 degrees or more, the same "
              "limit as square flagstones (the file checks it).",
        steps=["Fold all pleat lines.",
               "Fold the edges of every flagstone and every twist.",
               "Collapse from the centre outwards, turning each flagstone a little."],
        tips=["rotation and shrink set the look."] + FLAT_TWIST_TIPS[1:],
        kind="flat", table=20, folds=[0.15, 0.3, "stack"], hero=[("stack", -60, 40)],
    ),
    "flagstone-dodecagon": dict(
        title="Dodecagon flagstones",
        tagline="Shrink-rotate tessellation of dodecagons, hexagons and squares",
        about="The 4.6.12 tiling, shrunk and turned: dodecagon, hexagon and square flagstones with "
              "a twist at every vertex. The most complex pattern here (about a thousand creases), "
              "for patient folders.",
        steps=["Fold all pleat lines.",
               "Fold the edges of every flagstone and every twist.",
               "Collapse one dodecagon at a time, from the centre outwards."],
        tips=["rotation and shrink set the look; run the checker after changing them."] + FLAT_TWIST_TIPS[1:],
        kind="flat", table=20, folds=[0.15, 0.3, "stack"], hero=[("stack", -60, 40)],
    ),
}
