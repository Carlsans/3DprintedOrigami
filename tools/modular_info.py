"""The modular origami units: folding sequences, shapes and guide texts.

Each module has
  folder, scad        : where it lives (modular/<folder>/<scad>)
  variants            : [(name, OpenSCAD -D overrides)]: one STL each
                        (the first is the file's defaults)
  sequence(params)    : the folding sequence (tools/foldseq.py), in the
                        coordinates of the .scad file (mm), built from the
                        CP_PARAM values the file echoes. The crease pattern it
                        ends with must be the file's: tools/check_all.py
                        compares them.
  shapes              : what to build: (name, units, variant, model)
  texts               : title, tagline, about, assembly steps, tips
"""
import math

import numpy as np

from foldseq import Sheet


# ------------------------------------------------------------------ Sonobe
def sonobe_sequence(p):
    u = p["side"] / 4

    def P(x, y):
        return (x * u, y * u)

    s = Sheet([[P(0, 0), P(4, 0), P(4, 4), P(0, 4)]])
    Fb = lambda f: f.centroid()[1] < 1 * u           # the bottom flap (paper coordinates)
    Ft = lambda f: f.centroid()[1] > 3 * u
    s.fold(P(0, 1), P(4, 1), P(2, 0.5), "valley", caption="Valley-fold the bottom edge to the middle.")
    s.fold(P(0, 3), P(4, 3), P(2, 3.5), "valley", caption="Valley-fold the top edge to the middle.")
    s.fold(P(0, 1), P(1, 2), P(0.2, 1.8), "valley", select=Fb,
           caption="Fold the corner of the bottom flap down over the flap.")
    s.fold(P(3, 2), P(4, 3), P(3.8, 2.2), "valley", select=Ft,
           caption="Same with the corner of the top flap.")
    s.fold(P(2, 1), P(4, 3), P(3.5, 1.2), "tuck", under=Ft,
           caption="Fold the bottom right corner up and tuck it under the top flap.")
    s.fold(P(0, 1), P(2, 3), P(0.5, 2.5), "tuck", under=Fb,
           caption="Fold the top left corner down and tuck it under the bottom flap.")
    s.mark([(P(2, 1), P(1, 2), "mountain"), (P(2, 3), P(3, 2), "mountain"), (P(2, 1), P(2, 3), "valley")],
           caption="Crease the tabs behind and the square in half, then open them.")
    s.fold(P(2, 1), P(1, 2), P(0.5, 1.2), "mountain", record=False)
    s.fold(P(2, 3), P(3, 2), P(3.5, 2.8), "mountain", record=False)
    s.fold(P(2, 0), P(2, 4), P(3, 2), "valley", record=False)
    return s


# ------------------------------------------------------------ pyramid unit
def pyramid_geometry(a1, a2, e):
    """The unit's points (before the shift into the sheet), as in pyramidunit.scad."""
    r1, r2 = math.radians(a1), math.radians(a2)
    h1, h2 = (e / 2) / math.tan(r1 / 2), (e / 2) / math.tan(r2 / 2)
    B, D = np.array([0.0, 0.0]), np.array([0.0, e])
    M1, M2 = np.array([-h1, e / 2]), np.array([h2, e / 2])
    A = e * np.array([-math.sin(r1), -math.cos(r1)])
    C = np.array([0.0, e]) + e * np.array([math.sin(r2), math.cos(r2)])

    def refl(p, q, x):
        d = (q - p) / np.linalg.norm(q - p)
        v = x - p
        return p + 2 * (v @ d) * d - v

    return dict(B=B, D=D, M1=M1, M2=M2, A=A, C=C, O=np.array([0.0, e / 2]),
                M1b=refl(A, B, M1), M2b=refl(A, B, M2), M2t=refl(C, D, M2), M1t=refl(C, D, M1),
                straightb=abs(a1 + a2 / 2 - 90) < 1e-6, straightt=abs(a2 + a1 / 2 - 90) < 1e-6)


def pyramid_sequence(p):
    g = pyramid_geometry(p["apexangle"], p.get("apexangle2", p["apexangle"]), p["edge"])
    off = np.array([p["ox"], p["oy"]])
    G = {k: (v + off if isinstance(v, np.ndarray) else v) for k, v in g.items()}
    A, B, C, D, M1, M2 = (G[k] for k in ("A", "B", "C", "D", "M1", "M2"))
    pieces = [[A, B, M1], [B, D, M1], [B, M2, D], [D, C, M2]]
    pieces.append([A, G["M1b"], M2] if G["straightb"] else [A, G["M1b"], G["M2b"], B])
    pieces.append([C, G["M2t"], M1] if G["straightt"] else [C, G["M2t"], G["M1t"], D])
    s = Sheet(pieces)
    fb = (G["M1b"] + G["M2b"]) / 2
    ft = (G["M1t"] + G["M2t"]) / 2
    s.fold(A, B, fb, "valley", caption="Grooved face up. Valley-fold the bottom flap over its tab and "
                                       "the lower half of the middle diamond.")
    s.fold(C, D, ft, "valley", caption="Same with the top flap: the flaps meet across the diamond. Under "
                                       "each flap is a pocket.")
    s.mark([(B, M1, "mountain"), (D, M2, "mountain"), (B, D, "valley")],
           caption="Pre-crease: the tabs behind (mountain), the middle line (valley). Open them flat again.")
    s.fold(B, M1, A, "mountain", record=False)
    s.fold(D, M2, C, "mountain", record=False)
    s.fold(B, D, M2, "valley", record=False)
    return s


MODULES = {
    "sonobe": dict(
        scad="sonobe.scad",
        title="Sonobe unit",
        tagline="The classic modular unit, folded from a square",
        about="Mitsunobu Sonobe's unit (1960s) is the most versatile unit of modular origami. "
              "Each unit is a parallelogram: a square in the middle, with a pocket under each flap, and "
              "a triangular tab at each end. Every tab slides into the pocket of another unit, and the "
              "units lock each other: no glue. Three units make Toshie's jewel, six a cube, twelve a "
              "stellated octahedron, thirty a stellated icosahedron.",
        variants=[("", [])],
        sequence=sonobe_sequence,
        step_view=None,
        shapes=[
            ("Toshie's jewel", 3, "", dict(solid="dihedron", apex=90)),
            ("Cube", 6, "", dict(solid="sonobe-cube")),
            ("Stellated octahedron", 12, "", dict(solid="octahedron", apex=90)),
            ("Stellated icosahedron", 30, "", dict(solid="icosahedron", apex=90)),
        ],
        assembly=[
            "Pyramids (jewel, octahedron, icosahedron): fold each unit's square in half (valley, "
            "the flaps outside) and its tabs behind, to about 90 degrees.",
            "Slide a tab into the pocket of the next unit, under its flap, until the tab's tip reaches "
            "the far corner. Three half-squares make a pyramid (a cube corner).",
            "Add units so that three meet at every pyramid tip; each pyramid sits on a triangle, "
            "and the base edges are the valleys between pyramids.",
            "Cube: leave the squares flat and fold the tabs to 90 degrees. Each square is a face; "
            "its tabs go round the cube edges into the pockets of the two neighbouring faces.",
        ],
        tips=[
            "Fold a few units first and build Toshie's jewel (3 units) to learn the lock.",
            "Print the units in two or three filament colours: the patterns of a Sonobe ball show "
            "best that way (stellated octahedron: 3 colours x 4).",
            "side sets the square (75 mm: a 26.5 mm cube); copies prints several units at once.",
            "Valley creases close their groove; mvsides = true moves the valley grooves to the back.",
        ],
    ),
    "pyramid-unit": dict(
        scad="pyramidunit.scad",
        title="Pyramid unit",
        tagline="A Sonobe unit cut to shape: Platonic solids, stars and Archimedean solids",
        about="The same lock as the Sonobe unit, printed as its outline: the parts the folded square "
              "hides inside are left out, so each unit has two layers at most and four creases. "
              "Because the outline is free, the angle of the triangles is too: with an apex angle of "
              "360/n the triangles of n units lie flat and make an n-sided face, so one unit shape "
              "builds the tetrahedron, octahedron and icosahedron (120), the cube (90), the "
              "dodecahedron (72); smaller angles raise a pyramid on every face (stars), and a unit with "
              "two different angles joins two kinds of face (Archimedean solids).",
        variants=[("90", ["apexangle=90"]), ("120", ["apexangle=120"]), ("72", ["apexangle=72"]),
                  ("60", ["apexangle=60"]), ("120-90", ["apexangle=120", "apexangle2=90"]),
                  ("120-72", ["apexangle=120", "apexangle2=72"])],
        sequence=pyramid_sequence,
        shapes=[
            ("Tetrahedron", 6, "120", dict(solid="tetrahedron", apex=120, pose="face")),
            ("Octahedron", 12, "120", dict(solid="octahedron", apex=120)),
            ("Icosahedron", 30, "120", dict(solid="icosahedron", apex=120, pose="vertex")),
            ("Cube", 12, "90", dict(solid="cube", apex=90)),
            ("Dodecahedron", 30, "72", dict(solid="dodecahedron", apex=72, pose="face")),
            ("Stellated octahedron", 12, "90", dict(solid="octahedron", apex=90)),
            ("Stella octangula", 12, "60", dict(solid="octahedron", apex=60)),
            ("Spiked icosahedron", 30, "60", dict(solid="icosahedron", apex=60, pose="vertex")),
            ("Cuboctahedron", 24, "120-90", dict(solid="cuboctahedron", apex={3: 120, 4: 90}, pose="face")),
            ("Icosidodecahedron", 60, "120-72", dict(solid="icosidodecahedron", apex={3: 120, 5: 72},
                                                    pose="face")),
        ],
        assembly_page=dict(
            lock=[
                "The folded unit, seen from the flaps (outside). Each half of the diamond has a pocket: "
                "under its two flaps, open along its thick side (the mouth).",
                "A pocket cut through: the tab of 1 (with the flap on it) slides in between unit 2 and both "
                "its flaps, up to the middle line of 2.",
                "Round a face, each tab goes into the next unit, clockwise seen from outside. Pages 3 to 5: "
                "every unit, step by step.",
            ],
            steps=[
                "Fold every unit (page 1) and press the flaps down firmly: a flap that springs up hides "
                "the pocket under it. The flaps are always on the outside of the shape.",
                "Bend each unit for the shape (table on the last page). Flat faces: the middle line is "
                "a mountain (the two triangles go back, away from the flaps) and the tabs stay flat; it "
                "bends against its printed groove, which the 0.2 mm hinge does as well. Stars: the "
                "middle line is a valley and both tabs fold behind (mountain).",
                "Mixed units (120/90, 120/72): the 120 degree half and its tab always go on a triangle, "
                "the other half on the square or pentagon.",
                "Start with one face (or one spike), as in the diagrams of your unit (pages 3 to 5): "
                "slide the tab of 1 into the pocket of 2, the tab of 2 into 3, and so on. The last unit "
                "slides in toward the centre of the face: its tab and the tab before go in together.",
                "Each unit's other half now sticks out along an edge: it is one triangle of the next "
                "face. Close the faces round one corner of the first face, then go on face by face.",
                "The last units: squeeze the solid a little to open their pockets, slide the tabs in "
                "and push them home with a fingernail. No glue: the ring of tabs round every face "
                "holds the solid together.",
            ],
            trouble=[
                "Every tab must vanish under two flaps of the next unit. A tab lying over a flap, or "
                "under the next unit, does not lock.",
                "The gap between a tab and its own flap is not a pocket: keep that flap closed on the "
                "tab; the two go in together.",
                "The tip will not pass the seam: lift the edge of the second flap with a fingernail.",
                "A gap at a corner: a tab is not pushed into the far corner, or a middle line is bent "
                "to the wrong angle.",
                "A face that will not close: one unit has its flaps inside. Turn it over.",
                "Mixed units: a 120 triangle on a square or pentagon leaves a gap. Turn the unit end "
                "for end.",
                "A hinge that cracks: print in PETG (ASA breaks instead of folding), and fold the "
                "hinges slowly, no more often than needed.",
            ],
        ),
        flavours=[
            dict(variant="120", shape="Octahedron", head="120\u00b0 units: triangles",
                 also="Tetrahedron (6): 3 units at a corner; icosahedron (30): 5."),
            dict(variant="90", shape="Cube", head="90\u00b0 units: squares",
                 also="Stellated octahedron (12): spikes of 3, as the 60\u00b0 unit."),
            dict(variant="72", shape="Dodecahedron", head="72\u00b0 units: pentagons", also=""),
            dict(variant="60", shape="Stella octangula", head="60\u00b0 units: spikes",
                 also="Spiked icosahedron (30): 5 at a corner."),
            dict(variant="120-90", shape="Cuboctahedron", head="120/90\u00b0 units: triangles and squares",
                 also=""),
            dict(variant="120-72", shape="Icosidodecahedron",
                 head="120/72\u00b0 units: triangles and pentagons", also=""),
        ],
        tips=[
            "One STL per apex angle (two for the mixed units): pick the one named under the shape.",
            "edge sets the size: the solid's edge (40 mm: a 112 mm dodecahedron).",
            "Below 60 degrees (or apexangle + apexangle2 / 2 under 90) a flap would fold across "
            "its own unit: the file refuses it.",
            "Colours: with 3 colours, the tetrahedron's opposite edges alike, or the octahedron's "
            "4-edge rings round its middle each in one colour, give every face all three; the "
            "cube coloured by edge direction gives every corner all three.",
        ],
    ),
}
